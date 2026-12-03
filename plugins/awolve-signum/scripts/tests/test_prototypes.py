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
        code, out, err = _run(specs_cli.prototype_main, ["comments", "alpha/recruit", "--open"])
        self.assertIsNone(code, err)
        self.assertIn("#1  [open]  screen Candidate list  v1  spot 25%, 50%  — ann@example.com", out)
        self.assertIn("Button too small", out)
        self.assertIn("↳ dev@example.com: Bigger in v2", out)
        self.assertIn(f"screenshot: {os.path.join('.signum', 'proto', 'recruit', 'c1.png')}", out)
        self.assertNotIn("#2", out)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, ".signum", "proto", "recruit", "c1.png")))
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


if __name__ == "__main__":
    unittest.main()
