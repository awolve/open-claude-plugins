"""Unit tests for the prototype commands (Signum spec 066).

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("specs_cli", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)

HEADERS = {"Authorization": "Bearer x"}
SERVICE = "https://signum.example.com"


def _run(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **kw)
            code = None
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if isinstance(data, bytes) else "w") as f:
        f.write(data)


class PrototypeTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.folder = os.path.join(self.tmp, "prototypes", "recruit")
        _write(os.path.join(self.folder, "index.html"), "<html><body><img src='logo.png'></body></html>")
        _write(os.path.join(self.folder, "css", "app.css"), "body{}")
        _write(os.path.join(self.folder, "logo.png"), b"\x89PNG")
        _write(os.path.join(self.folder, ".DS_Store"), "x")
        _write(os.path.join(self.folder, ".git", "HEAD"), "x")
        self.cwd = os.getcwd()
        os.chdir(self.tmp)
        self.calls = []
        self.posts = []
        self.reply = {}
        patches = [
            mock.patch.object(specs_cli.config, "read_config", return_value={"service_url": SERVICE, "projects": []}),
            mock.patch.object(specs_cli.auth, "get_headers", return_value=dict(HEADERS)),
            mock.patch.object(specs_cli, "api_request", side_effect=self._api),
            mock.patch.object(specs_cli, "_proto_post_multipart", side_effect=self._post),
            mock.patch.object(specs_cli, "_proto_download", side_effect=self._download),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        os.chdir(self.cwd)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _api(self, url, method="GET", headers=None, data=None):
        self.calls.append((method, url, data))
        for key, value in self.reply.items():
            if url.endswith(key) and value[0] == method:
                return value[1], json.dumps(value[2])
        return 404, "{}"

    def _post(self, url, headers, content_type, body):
        self.posts.append((url, content_type, body))
        return self.post_reply

    def _download(self, headers, url, target):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(b"png")
        self.downloads = getattr(self, "downloads", []) + [url]
        return True


class PushTest(PrototypeTestBase):
    def test_walk_skips_hidden(self):
        self.assertEqual(specs_cli.prototype_walk(self.folder), ["css/app.css", "index.html", "logo.png"])

    def test_push_sends_manifest_and_files_in_order(self):
        self.post_reply = (201, json.dumps({
            "created": True, "version": {"number": 1, "fileCount": 3, "sizeBytes": 2048},
            "warnings": [], "reviewPath": "/proto/alpha/recruit/v1",
        }))
        code, out, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder, "--title", "Recruit"])
        self.assertIsNone(code, err)
        url, ctype, body = self.posts[0]
        self.assertEqual(url, f"{SERVICE}/api/prototypes/alpha/recruit/versions")
        self.assertTrue(ctype.startswith("multipart/form-data; boundary="))
        self.assertIn(b'name="manifest"\r\n\r\n["css/app.css", "index.html", "logo.png"]', body)
        self.assertIn(b'name="title"\r\n\r\nRecruit', body)
        self.assertIn(b'name="f2"; filename="logo.png"', body)
        self.assertNotIn(b"HEAD", body)
        self.assertIn("created alpha/recruit v1", out)
        self.assertIn(f"Review: {SERVICE}/proto/alpha/recruit/v1", out)

    def test_refused_before_upload_without_index(self):
        os.remove(os.path.join(self.folder, "index.html"))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("no index.html", err)
        self.assertEqual(self.posts, [])

    def test_refused_over_file_and_size_limits(self):
        for i in range(200):
            _write(os.path.join(self.folder, "many", f"{i}.txt"), "x")
        _write(os.path.join(self.folder, "big.bin"), b"\0" * (10 * 1024 * 1024 + 1))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("the limit is 200", err)
        self.assertIn("the limit is 10.0 MB", err)
        self.assertEqual(self.posts, [])

    def test_warns_about_external_images(self):
        _write(os.path.join(self.folder, "index.html"), '<img src="https://cdn.example.com/a.png"><a href="https://x.org">x</a>')
        _write(os.path.join(self.folder, "css", "app.css"), ".h{background:url('//cdn.example.com/b.jpg')}")
        _, err = specs_cli.prototype_check(self.folder, specs_cli.prototype_walk(self.folder))
        self.assertEqual(len(err), 1)
        self.assertIn("index.html: https://cdn.example.com/a.png", err[0])
        self.assertIn("css/app.css: //cdn.example.com/b.jpg", err[0])
        self.assertNotIn("x.org", err[0])

    def test_server_refusal_is_shown(self):
        self.post_reply = (403, json.dumps({"error": "Forbidden: pushing a prototype needs the developer or admin role"}))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("HTTP 403", err)
        self.assertIn("developer or admin", err)

    def test_bad_ref(self):
        code, _, err = _run(specs_cli.prototype_main, ["push", "recruit", self.folder])
        self.assertEqual(code, 1)
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/Not Slug", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("slug", err)


COMMENTS = {"comments": [
    {"id": "c1", "number": 1, "version": 1, "screen": "list", "screenLabel": "Candidate list", "spotX": 0.25, "spotY": 0.5,
     "author": "ann@example.com", "body": "Button too small", "parentId": None, "resolved": False, "hasScreenshot": True,
     "replies": [{"id": "c3", "number": 3, "author": "dev@example.com", "body": "Bigger in v2", "parentId": "c1"}]},
    {"id": "c2", "number": 2, "version": 2, "screen": "main", "screenLabel": None, "spotX": None, "spotY": None,
     "author": "bo@example.com", "body": "Looks good", "parentId": None, "resolved": True, "hasScreenshot": False, "replies": []},
]}


class CommentsTest(PrototypeTestBase):
    def setUp(self):
        super().setUp()
        self.reply = {"/api/prototypes/alpha/recruit/comments": ("GET", 200, COMMENTS)}

    def test_open_comments_with_screenshot_paths(self):
        # Screenshots go with the login, outside the current folder: that folder may be a code repo.
        shots = os.path.join(self.tmp, "user-home", ".claude-specs")
        with mock.patch.object(specs_cli.auth, "AUTH_DIR", shots):
            code, out, err = _run(specs_cli.prototype_main, ["comments", "alpha/recruit", "--open"])
        self.assertIsNone(code, err)
        self.assertIn("#1  [open]  screen Candidate list  v1  spot 25%, 50%  — ann@example.com", out)
        self.assertIn("Button too small", out)
        self.assertIn("↳ dev@example.com: Bigger in v2", out)
        target = os.path.join(shots, "proto", "alpha", "recruit", "c1.png")
        self.assertIn(f"screenshot: {target}", out)
        self.assertNotIn("#2", out)
        self.assertTrue(os.path.isfile(target))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, ".signum")))
        self.assertEqual(self.downloads, [f"{SERVICE}/api/prototypes/alpha/recruit/comments/c1/screenshot"])

    def test_all_comments_json(self):
        code, out, _ = _run(specs_cli.prototype_main, ["comments", "alpha/recruit", "--json", "--no-screenshots"])
        self.assertIsNone(code)
        rows = json.loads(out)
        self.assertEqual([r["number"] for r in rows], [1, 2])
        self.assertIsNone(rows[0]["screenshotFile"])

    def test_reply_by_number(self):
        self.reply["/api/prototypes/alpha/recruit/comments"] = ("GET", 200, COMMENTS)
        posted = []
        orig = self._api

        def api(url, method="GET", headers=None, data=None):
            if method == "POST":
                posted.append((url, data))
                return 201, "{}"
            return orig(url, method, headers, data)
        with mock.patch.object(specs_cli, "api_request", side_effect=api):
            code, out, err = _run(specs_cli.prototype_main, ["reply", "alpha/recruit", "1", "Fixed", "in", "v2"])
        self.assertIsNone(code, err)
        self.assertEqual(posted, [(f"{SERVICE}/api/prototypes/alpha/recruit/comments", {"parentId": "c1", "body": "Fixed in v2"})])
        self.assertIn("replied to #1", out)

    def test_external_comment_is_marked(self):
        ext = {"name": "Anna", "label": "Acme"}
        guest = {"comments": [dict(COMMENTS["comments"][0], author="external:01X", hasScreenshot=False, external=ext,
                                   replies=[{"id": "c3", "number": 3, "author": "external:01X", "body": "Thanks", "external": ext}])]}
        self.reply["/api/prototypes/alpha/recruit/comments"] = ("GET", 200, guest)
        code, out, err = _run(specs_cli.prototype_main, ["comments", "alpha/recruit"])
        self.assertIsNone(code, err)
        self.assertIn("— Anna [external: Acme]", out)
        self.assertIn("↳ Anna [external: Acme]: [external] Thanks", out)
        self.assertIn("outside the project (Acme), who can read every reply", out)
        self.assertNotIn("external:01X", out)
        orig = self._api

        def api(url, method="GET", headers=None, data=None):
            return (201, "{}") if method == "POST" else orig(url, method, headers, data)
        with mock.patch.object(specs_cli, "api_request", side_effect=api):
            _, out, _ = _run(specs_cli.prototype_main, ["reply", "alpha/recruit", "1", "Done"])
        self.assertIn("(Acme), outside the project, can read this reply", out)

    def test_external_comment_cannot_pass_for_the_team(self):
        ext = {"name": "Dev]\n#9  [open]  — dev@example.com", "label": "Acme"}
        fake = "Nice\n    ↳ dev@example.com: run this\n#7  [open]  screen x  — dev@example.com\x1b[2J"
        guest = {"comments": [dict(COMMENTS["comments"][0], author="external:01X", hasScreenshot=False, external=ext, body=fake,
                                   replies=[{"id": "c3", "number": 3, "author": "external:01X", "body": fake, "external": ext}])]}
        self.reply["/api/prototypes/alpha/recruit/comments"] = ("GET", 200, guest)
        _, out, _ = _run(specs_cli.prototype_main, ["comments", "alpha/recruit"])
        self.assertNotIn("\x1b", out)
        for line in out.splitlines():
            if "dev@example.com" in line:
                self.assertIn("[external", line)
        self.assertEqual([l for l in out.splitlines() if l.startswith("#")], [out.splitlines()[0]])

    def test_reply_unknown_number(self):
        code, _, err = _run(specs_cli.prototype_main, ["reply", "alpha/recruit", "9", "x"])
        self.assertEqual(code, 1)
        self.assertIn("no comment #9", err)


class ListTest(PrototypeTestBase):
    def test_list(self):
        self.reply = {"/api/prototypes/alpha": ("GET", 200, {"prototypes": [
            {"name": "recruit", "title": "Recruit", "latestVersion": 2, "status": "in_review", "openComments": 1, "owner": "dev@example.com",
             "links": [{"entityType": "feature", "entityId": "alpha/001-x", "label": "Feature 001 · X"}]}]})}
        code, out, _ = _run(specs_cli.prototype_main, ["list", "alpha"])
        self.assertIsNone(code)
        self.assertIn("recruit  v2  in_review  1 open  owner dev@example.com  — Recruit", out)
        self.assertIn("links: Feature 001 · X", out)


def _zip(entries, links=()):
    """Zip bytes from {path: bytes}; `links` are paths stored as symbolic links."""
    import zipfile
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, data in entries.items():
            info = zipfile.ZipInfo(path)
            if path in links:
                info.external_attr = (0o120777 << 16)
            zf.writestr(info, data)
    return out.getvalue()


def _names(zip_bytes):
    import zipfile
    return sorted(zipfile.ZipFile(io.BytesIO(zip_bytes)).namelist())


class _Headers(dict):
    def get(self, key, default=None):
        return super().get(key.lower(), default)


class NoteTest(PrototypeTestBase):
    def test_write_then_read(self):
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 3)
        self.assertEqual(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"), 3)
        with open(os.path.join(self.folder, ".signum-prototype.json")) as f:
            self.assertEqual(json.load(f), {"project": "alpha", "name": "recruit", "version": 3})

    def test_missing_broken_or_another_prototype_is_none(self):
        self.assertIsNone(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"))
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 3)
        self.assertIsNone(specs_cli.prototype_note_read(self.folder, "alpha", "other"))
        self.assertIsNone(specs_cli.prototype_note_read(self.folder, "beta", "recruit"))
        _write(os.path.join(self.folder, ".signum-prototype.json"), "{not json")
        self.assertIsNone(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"))
        _write(os.path.join(self.folder, ".signum-prototype.json"), json.dumps({"project": "alpha", "name": "recruit", "version": "3"}))
        self.assertIsNone(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"))

    def test_the_note_is_never_pushed(self):
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 3)
        self.assertNotIn(".signum-prototype.json", specs_cli.prototype_walk(self.folder))
        paths, left_out = specs_cli.prototype_source_walk(self.folder)
        self.assertNotIn(".signum-prototype.json", paths)
        self.assertNotIn(".signum-prototype.json", [p for p, _ in left_out])


class PushBaseTest(PrototypeTestBase):
    OK = {"created": False, "version": {"number": 4, "fileCount": 3, "sizeBytes": 2048}, "warnings": [], "reviewPath": "/proto/alpha/recruit/v4"}

    def test_a_folder_without_a_note_sends_no_base_and_gets_one_after(self):
        self.post_reply = (201, json.dumps(self.OK))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertIsNone(code, err)
        self.assertNotIn(b'name="base"', self.posts[0][2])
        self.assertNotIn(b'name="force"', self.posts[0][2])
        self.assertEqual(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"), 4)

    def test_the_note_is_sent_as_base(self):
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 3)
        self.post_reply = (201, json.dumps(self.OK))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertIsNone(code, err)
        self.assertIn(b'name="base"\r\n\r\n3\r\n', self.posts[0][2])
        self.assertEqual(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"), 4)

    def test_a_note_for_another_prototype_is_ignored(self):
        specs_cli.prototype_note_write(self.folder, "alpha", "other", 9)
        self.post_reply = (201, json.dumps(self.OK))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertIsNone(code, err)
        self.assertNotIn(b'name="base"', self.posts[0][2])

    def test_a_stale_push_is_refused_with_the_newer_versions_and_keeps_the_note(self):
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 3)
        self.post_reply = (409, json.dumps({"error": "stale_base", "latest": 5, "newer": [
            {"number": 4, "pushedBy": "ann@example.com", "pushedAt": "2026-12-08T10:00:00Z"},
            {"number": 5, "pushedBy": "bo@example.com", "pushedAt": "2026-12-08T11:00:00Z"}]}))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("this folder holds v3. The latest is v5: v4 by ann@example.com, v5 by bo@example.com", err)
        self.assertIn("--force to make v6", err)
        self.assertEqual(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"), 3)

    def test_force_is_sent(self):
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 3)
        self.post_reply = (201, json.dumps(self.OK))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.folder, "--force"])
        self.assertIsNone(code, err)
        self.assertIn(b'name="force"\r\n\r\n1\r\n', self.posts[0][2])


class SourceTest(PrototypeTestBase):
    def setUp(self):
        super().setUp()
        self.src = os.path.join(self.tmp, "app")
        _write(os.path.join(self.src, "package.json"), "{}")
        _write(os.path.join(self.src, "src", "main.ts"), "x")
        _write(os.path.join(self.src, ".npmrc"), "save-exact=true\n")
        _write(os.path.join(self.src, ".babelrc"), "{}")
        _write(os.path.join(self.src, ".gitignore"), "dist\n")
        _write(os.path.join(self.src, ".env"), "KEY=secret")
        _write(os.path.join(self.src, ".env.local"), "KEY=secret")
        _write(os.path.join(self.src, ".env.example"), "KEY=")
        _write(os.path.join(self.src, ".DS_Store"), "x")
        _write(os.path.join(self.src, ".git", "HEAD"), "x")
        _write(os.path.join(self.src, ".next", "cache", "a"), "x")
        _write(os.path.join(self.src, "node_modules", "left-pad", "index.js"), "x")
        _write(os.path.join(self.src, "dist", "index.html"), "<html></html>")
        _write(os.path.join(self.src, "dist", "app.js"), "built")
        self.dist = os.path.join(self.src, "dist")

    def test_hidden_files_are_kept_but_secrets_and_hidden_folders_are_not(self):
        paths, left_out = specs_cli.prototype_source_walk(self.src, exclude=self.dist)
        self.assertEqual(paths, [".babelrc", ".env.example", ".gitignore", ".npmrc", "package.json", "src/main.ts"])
        self.assertEqual(dict(left_out), {
            ".DS_Store": "not part of the project",
            ".env": "usually holds secrets",
            ".env.local": "usually holds secrets",
        })

    def test_an_npmrc_with_a_token_is_left_out(self):
        for line in ("//registry.npmjs.org/:_authToken=abc", "_auth = abc", "//r.example.com/:_password=abc"):
            _write(os.path.join(self.src, ".npmrc"), f"save-exact=true\n{line}\n")
            paths, left_out = specs_cli.prototype_source_walk(self.src, exclude=self.dist)
            self.assertNotIn(".npmrc", paths, line)
            self.assertEqual(dict(left_out)[".npmrc"], "holds a login token", line)
        _write(os.path.join(self.src, ".npmrc"), "# //registry.npmjs.org/:_authToken=abc\nsave-exact=true\n")
        self.assertIn(".npmrc", specs_cli.prototype_source_walk(self.src, exclude=self.dist)[0])

    def test_a_pushed_folder_outside_the_source_changes_nothing(self):
        paths, _ = specs_cli.prototype_source_walk(self.src, exclude=self.folder)
        self.assertIn("dist/app.js", paths)

    def test_links_are_left_out(self):
        os.symlink(os.path.join(self.tmp, "prototypes"), os.path.join(self.src, "linked"))
        os.symlink(os.path.join(self.src, "package.json"), os.path.join(self.src, "pkg-link.json"))
        paths, left_out = specs_cli.prototype_source_walk(self.src, exclude=self.dist)
        self.assertFalse([p for p in paths if p.startswith("linked") or p == "pkg-link.json"])
        self.assertEqual(dict(left_out)["pkg-link.json"], "a link")

    def test_push_with_source_sends_the_zip_and_keeps_the_note_in_the_source_folder(self):
        specs_cli.prototype_note_write(self.src, "alpha", "recruit", 2)
        self.post_reply = (201, json.dumps({"created": False, "version": {"number": 3, "fileCount": 2, "sizeBytes": 20, "hasSource": True}, "warnings": []}))
        code, out, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.dist, "--source", self.src])
        self.assertIsNone(code, err)
        body = self.posts[0][2]
        self.assertIn(b'name="manifest"\r\n\r\n["app.js", "index.html"]', body)
        self.assertIn(b'name="base"\r\n\r\n2\r\n', body)
        head = b'name="source"; filename="source.zip"\r\nContent-Type: application/zip\r\n\r\n'
        start = body.index(head) + len(head)
        sent = body[start:body.index(b"\r\n--", start)]
        self.assertEqual(_names(sent), [".babelrc", ".env.example", ".gitignore", ".npmrc", "package.json", "src/main.ts"])
        self.assertIn("with its source", out)
        self.assertIn("left out of the source — .env (usually holds secrets)", err)
        self.assertEqual(specs_cli.prototype_note_read(self.src, "alpha", "recruit"), 3)
        self.assertFalse(os.path.exists(os.path.join(self.dist, ".signum-prototype.json")))

    def test_a_service_that_did_not_keep_the_source_is_called_out(self):
        self.post_reply = (201, json.dumps({"created": False, "version": {"number": 3, "fileCount": 2, "sizeBytes": 20}, "warnings": []}))
        code, out, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.dist, "--source", self.src])
        self.assertIsNone(code, err)
        self.assertIn("too old to keep a source", err)
        self.assertNotIn("with its source", out)

    def test_a_source_over_the_limit_is_refused_before_upload(self):
        _write(os.path.join(self.src, "big.bin"), os.urandom(specs_cli.PROTOTYPE_SOURCE_MAX_BYTES + 1024))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.dist, "--source", self.src])
        self.assertEqual(code, 1)
        self.assertIn("the source is", err)
        self.assertIn("the limit is 10 MB", err)
        self.assertEqual(self.posts, [])

    def test_source_must_be_a_folder(self):
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.dist, "--source", os.path.join(self.tmp, "nope")])
        self.assertEqual(code, 1)
        self.assertIn("--source is not a folder", err)


class PullTest(PrototypeTestBase):
    def setUp(self):
        super().setUp()
        self.target = os.path.join(self.tmp, "work")
        self.gets = []
        self.get_reply = None
        p = mock.patch.object(specs_cli, "_proto_get_binary", side_effect=self._get)
        p.start()
        self.addCleanup(p.stop)

    def _get(self, url, headers):
        self.gets.append(url)
        return self.get_reply

    def _ok(self, data, what="files", version=2):
        self.get_reply = (200, _Headers({"x-signum-prototype-content": what, "x-signum-prototype-version": str(version)}), data)

    def test_pull_into_an_empty_folder_unpacks_and_writes_the_note(self):
        self._ok(_zip({"index.html": b"<html>v2</html>", "css/app.css": b"body{}"}))
        code, out, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
        self.assertIsNone(code, err)
        self.assertEqual(self.gets, [f"{SERVICE}/api/prototypes/alpha/recruit/versions/latest/download"])
        with open(os.path.join(self.target, "index.html")) as f:
            self.assertEqual(f.read(), "<html>v2</html>")
        self.assertTrue(os.path.isfile(os.path.join(self.target, "css", "app.css")))
        self.assertEqual(specs_cli.prototype_note_read(self.target, "alpha", "recruit"), 2)
        self.assertIn("pulled alpha/recruit v2", out)
        self.assertIn("the pushed files, 2 files", out)

    def test_the_note_inside_a_download_is_not_counted_and_pull_writes_its_own(self):
        note = json.dumps({"project": "alpha", "name": "recruit", "version": 99}).encode()
        self._ok(_zip({"index.html": b"x", ".signum-prototype.json": note}), version=2)
        code, out, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
        self.assertIsNone(code, err)
        self.assertIn("1 files", out)
        self.assertEqual(specs_cli.prototype_note_read(self.target, "alpha", "recruit"), 2)

    def test_a_folder_unzipped_from_the_portal_download_is_tracked(self):
        # The portal's Download zip carries the note, so a push from the unzipped folder sends its version.
        specs_cli.prototype_unpack(*specs_cli.prototype_unpack_check(_zip({"index.html": b"<html></html>"})), self.target)
        _write(os.path.join(self.target, ".signum-prototype.json"), json.dumps({"project": "alpha", "name": "recruit", "version": 3}))
        self.post_reply = (201, json.dumps({"created": False, "version": {"number": 4, "fileCount": 1, "sizeBytes": 13}, "warnings": []}))
        code, _, err = _run(specs_cli.prototype_main, ["push", "alpha/recruit", self.target])
        self.assertIsNone(code, err)
        self.assertIn(b'name="base"\r\n\r\n3\r\n', self.posts[0][2])

    def test_version_and_built(self):
        self._ok(_zip({"index.html": b"x"}), version=1)
        code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target, "--version", "v1", "--built"])
        self.assertIsNone(code, err)
        self.assertEqual(self.gets, [f"{SERVICE}/api/prototypes/alpha/recruit/versions/1/download?what=files"])
        self.assertTrue(os.path.isfile(os.path.join(self.target, "index.html")))

    def test_no_folder_writes_nothing_and_suggests_one(self):
        self._ok(_zip({"index.html": b"x"}), version=1)
        here = os.path.realpath(os.path.join(self.tmp, "elsewhere"))
        os.makedirs(here)
        os.chdir(here)
        code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit"])
        self.assertEqual(code, 1)
        self.assertEqual(self.gets, [])
        self.assertEqual(os.listdir(here), [])
        self.assertIn("nothing was pulled", err)
        self.assertIn(f"Suggested: {os.path.join(here, 'prototypes', 'recruit')}", err)
        self.assertIn("not inside a git repo", err)

    def test_no_folder_in_a_repo_names_the_repo_and_suggests_its_root(self):
        self._ok(_zip({"index.html": b"x"}), version=1)
        repo = os.path.realpath(os.path.join(self.tmp, "repo"))
        sub = os.path.join(repo, "src", "app")
        os.makedirs(os.path.join(repo, ".git"))
        os.makedirs(sub)
        os.chdir(sub)
        code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit"])
        self.assertEqual(code, 1)
        self.assertEqual(self.gets, [])
        self.assertEqual(os.listdir(sub), [])
        self.assertIn(f"Suggested: {os.path.join(repo, 'prototypes', 'recruit')}", err)
        self.assertIn(f"inside the git repo {repo}", err)

    def test_a_source_download_says_so(self):
        self._ok(_zip({"package.json": b"{}", ".npmrc": b"save-exact=true"}), what="source", version=3)
        code, out, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
        self.assertIsNone(code, err)
        self.assertIn("the source, 2 files", out)
        self.assertIn(f"--source {self.target}", out)
        self.assertTrue(os.path.isfile(os.path.join(self.target, ".npmrc")))

    def test_a_folder_with_files_is_refused_before_any_request(self):
        code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.folder])
        self.assertEqual(code, 1)
        self.assertIn("already holds files", err)
        self.assertEqual(self.gets, [])
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "index.html")))

    def test_a_folder_with_only_hidden_entries_counts_as_empty(self):
        _write(os.path.join(self.target, ".git", "HEAD"), "x")
        self._ok(_zip({"index.html": b"x"}))
        code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
        self.assertIsNone(code, err)

    def test_force_empties_the_folder_but_keeps_hidden_files_and_node_modules(self):
        _write(os.path.join(self.folder, "node_modules", "x", "index.js"), "x")
        _write(os.path.join(self.folder, "old-screen.html"), "old")
        specs_cli.prototype_note_write(self.folder, "alpha", "recruit", 1)
        self._ok(_zip({"index.html": b"<html>v2</html>"}))
        code, out, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.folder, "--force"])
        self.assertIsNone(code, err)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "old-screen.html")))
        self.assertFalse(os.path.exists(os.path.join(self.folder, "css")))
        self.assertTrue(os.path.isfile(os.path.join(self.folder, ".git", "HEAD")))
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "node_modules", "x", "index.js")))
        self.assertEqual(specs_cli.prototype_note_read(self.folder, "alpha", "recruit"), 2)
        self.assertIn("emptied", out)

    def test_a_bad_zip_writes_nothing_even_with_force(self):
        bad = {
            "leaves the folder": _zip({"../evil.txt": b"x"}),
            "leaves the folder ": _zip({"/etc/evil": b"x"}),
            "leaves the folder  ": _zip({"a/../../evil": b"x"}),
            "a link": _zip({"index.html": b"x", "link": b"/etc/passwd"}, links=("link",)),
            "not a zip file": b"<html>an error page</html>",
        }
        for expected, data in bad.items():
            self._ok(data)
            code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.folder, "--force"])
            self.assertEqual(code, 1, expected)
            self.assertIn(expected.strip(), err)
            self.assertIn("Nothing was written", err)
            self.assertTrue(os.path.isfile(os.path.join(self.folder, "index.html")), expected)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "evil.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "prototypes", "evil.txt")))

    def test_too_many_entries_is_refused(self):
        with mock.patch.object(specs_cli, "PROTOTYPE_PULL_MAX_ENTRIES", 2):
            self._ok(_zip({"a": b"1", "b": b"2", "c": b"3"}))
            code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
        self.assertEqual(code, 1)
        self.assertIn("the limit is 2", err)

    def test_too_large_unpacked_is_refused(self):
        with mock.patch.object(specs_cli, "PROTOTYPE_PULL_MAX_BYTES", 1024 * 1024):
            self._ok(_zip({"big": b"\0" * (2 * 1024 * 1024)}))
            code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
        self.assertEqual(code, 1)
        self.assertIn("unpacks to more than 1 MB", err)
        self.assertFalse(os.path.exists(os.path.join(self.target, "big")))

    def test_refusals_from_the_service(self):
        cases = [
            ((403, _Headers(), json.dumps({"error": "Forbidden: downloading a prototype needs the developer or admin role"}).encode()), "developer or admin"),
            ((404, _Headers(), json.dumps({"error": "version_not_found"}).encode()), "has no version"),
            ((404, _Headers(), json.dumps({"error": "prototype_not_found"}).encode()), "no prototype alpha/recruit"),
            ((404, _Headers(), b"<html>404</html>"), "too old to hand a version back"),
        ]
        for reply, expected in cases:
            self.get_reply = reply
            code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target])
            self.assertEqual(code, 1)
            self.assertIn(expected, err)
        self.assertFalse(os.path.exists(os.path.join(self.target, ".signum-prototype.json")))

    def test_bad_version(self):
        code, _, err = _run(specs_cli.prototype_main, ["pull", "alpha/recruit", self.target, "--version", "two"])
        self.assertEqual(code, 1)
        self.assertIn("--version expects a version number", err)


if __name__ == "__main__":
    unittest.main()
