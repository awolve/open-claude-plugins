"""Unit tests: Visuals (`visuals/<name>.html`, spec 067). A Visual in a
feature lives at `<feature>/visuals/<name>.html`; one with no feature at
`<specs>/visuals/<name>.html`. A pull follows a document the service renamed
(a mockup that became a Visual, a Visual moved between features), keeping its
sync header. A Done or Archived Visual refuses a push.

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("specs_cli", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)

HTML_BODY = "<!doctype html>\n<html><body><a href=\"prototype:shop#cart\">Cart</a></body></html>"


def _hash(body):
    return hashlib.sha256(body.strip().encode("utf-8")).hexdigest()


class PathRulesTest(unittest.TestCase):
    def test_visual_paths_at_both_depths_and_the_old_folder(self):
        self.assertTrue(specs_cli.is_spec_file("/s/001-x/visuals/login.html"))
        self.assertTrue(specs_cli.is_spec_file("/s/visuals/overview.html"))
        self.assertTrue(specs_cli.is_spec_file("/s/001-x/mockups/login.html"))
        self.assertFalse(specs_cli.is_spec_file("/s/001-x/login.html"))
        self.assertFalse(specs_cli.is_spec_file("/s/visuals/.tmp-x.html"))


class VisualSyncTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="visual-proj-")
        self.cache = tempfile.mkdtemp(prefix="visual-cache-")
        os.environ["CORTEX_OFFLINE_CACHE"] = self.cache
        self.specs = os.path.join(self.root, "specs")
        self.feature = os.path.join(self.specs, "001-thing")
        os.makedirs(self.feature)
        self.cfg = {"service_url": "https://example.invalid", "projects": [{"id": "demo", "path": self.specs}], "project_root": self.root}
        # doc_id -> (feature or None, filename, body, version)
        self.server = {"m1": ("001-thing", "mockups/login.html", HTML_BODY, 2)}
        self.urls = []
        self.locked = False
        self._saved = (specs_cli.config.read_config, specs_cli.config.find_project_for_file,
                       specs_cli.auth.get_headers, specs_cli.api_request)
        specs_cli.config.read_config = lambda: self.cfg
        specs_cli.config.find_project_for_file = lambda cfg, p: cfg["projects"][0]
        specs_cli.auth.get_headers = lambda: {"Authorization": "Bearer x"}
        specs_cli.api_request = self._api

    def tearDown(self):
        (specs_cli.config.read_config, specs_cli.config.find_project_for_file,
         specs_cli.auth.get_headers, specs_cli.api_request) = self._saved
        os.environ.pop("CORTEX_OFFLINE_CACHE", None)
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.rmtree(self.cache, ignore_errors=True)

    def _api(self, url, method="GET", headers=None, data=None):
        self.urls.append(url)
        if method == "PUT":
            if self.locked:
                return 409, json.dumps({"error": "login.html is Done. Its owner sets it back to In review to change it.", "code": "visual_locked", "status": "done"})
            doc_id = url.split("/documents/")[1].split("/")[0]
            f, fn, _, v = self.server[doc_id]
            self.server[doc_id] = (f, fn, data, v + 1)
            return 201, json.dumps({"documentId": doc_id, "version": v + 1})
        if "/manifest" in url:
            return 200, json.dumps({"documents": [{
                "id": doc_id, "feature": f, "filename": fn, "feature_status": "", "doc_status": "draft",
                "version": v, "content_hash": _hash(body), "source_url": "",
            } for doc_id, (f, fn, body, v) in self.server.items()], "attachments": []})
        if url.endswith("/content"):
            return 200, self.server[url.split("/documents/")[1].split("/")[0]][2]
        return 404, ""

    def _pull(self):
        with redirect_stderr(io.StringIO()):
            return specs_cli.pull_project("demo", self.specs, self.cfg["service_url"], {"Authorization": "Bearer x"}, force_full=True, quiet=True)

    def _path(self, *parts):
        return os.path.join(self.specs, *parts)

    def test_pull_asks_for_visuals_with_no_feature(self):
        self._pull()
        self.assertTrue(any("/manifest?visuals=1" in u for u in self.urls))

    def test_a_visual_with_no_feature_lands_beside_the_feature_folders(self):
        self.server = {"v1": (None, "visuals/overview.html", HTML_BODY, 1)}
        self._pull()
        path = self._path("visuals", "overview.html")
        self.assertTrue(os.path.isfile(path))
        with open(path, encoding="utf-8") as f:
            self.assertEqual(specs_cli.parse_frontmatter(f.read())[0]["spec_doc_id"], "v1")

    def test_a_mockup_the_service_renamed_moves_to_visuals_and_keeps_its_header(self):
        self._pull()
        old = self._path("001-thing", "mockups", "login.html")
        self.assertTrue(os.path.isfile(old))
        self.server["m1"] = ("001-thing", "visuals/login.html", HTML_BODY, 2)
        report = self._pull()
        new = self._path("001-thing", "visuals", "login.html")
        self.assertTrue(os.path.isfile(new))
        self.assertFalse(os.path.exists(old))
        self.assertFalse(os.path.exists(os.path.dirname(old)))  # the emptied mockups/ folder is gone
        self.assertEqual(report.get("moved"), 1)
        self.assertEqual(report["synced"], 0)  # moved, not downloaded again
        with open(new, encoding="utf-8") as f:
            self.assertEqual(specs_cli.parse_frontmatter(f.read())[0]["spec_doc_id"], "m1")

    def test_a_visual_moved_out_of_its_feature_follows(self):
        self.server["m1"] = ("001-thing", "visuals/login.html", HTML_BODY, 2)
        self._pull()
        self.server["m1"] = (None, "visuals/login.html", HTML_BODY, 2)
        self._pull()
        self.assertTrue(os.path.isfile(self._path("visuals", "login.html")))
        self.assertFalse(os.path.exists(self._path("001-thing", "visuals", "login.html")))

    def test_unsynced_edits_stay_where_they_are(self):
        self._pull()
        old = self._path("001-thing", "mockups", "login.html")
        with open(old, encoding="utf-8") as f:
            text = f.read()
        with open(old, "w", encoding="utf-8") as f:
            f.write(text.replace("Cart", "Basket"))
        self.server["m1"] = ("001-thing", "visuals/login.html", HTML_BODY, 2)
        self._pull()
        with open(old, encoding="utf-8") as f:
            self.assertIn("Basket", f.read())

    def test_an_old_copy_beside_the_new_one_is_cleared_away(self):
        # An older plugin pulled the renamed Visual as a new file and kept the old one.
        self._pull()
        self.server["m1"] = ("001-thing", "visuals/login.html", HTML_BODY, 2)
        os.makedirs(self._path("001-thing", "visuals"))
        shutil.copy(self._path("001-thing", "mockups", "login.html"), self._path("001-thing", "visuals", "login.html"))
        index = specs_cli._scan_local_specs(self.specs)
        index["m1"] = self._path("001-thing", "mockups", "login.html")  # the scan found the old one last
        moved = specs_cli._follow_moved_doc("m1", self._path("001-thing", "visuals", "login.html"), index, self.specs, "demo", quiet=True)
        self.assertTrue(moved)
        self.assertFalse(os.path.exists(self._path("001-thing", "mockups", "login.html")))
        self.assertTrue(os.path.isfile(self._path("001-thing", "visuals", "login.html")))

    def test_a_pull_clears_the_old_copy_an_older_plugin_left_beside_the_new_one(self):
        # The service renamed the mockup and an older plugin pulled visuals/login.html
        # next to mockups/login.html (same doc id). The next pull keeps only the new one.
        self._pull()
        self.server["m1"] = ("001-thing", "visuals/login.html", HTML_BODY, 2)
        os.makedirs(self._path("001-thing", "visuals"))
        shutil.copy(self._path("001-thing", "mockups", "login.html"), self._path("001-thing", "visuals", "login.html"))
        report = self._pull()
        self.assertFalse(os.path.exists(self._path("001-thing", "mockups")))
        self.assertTrue(os.path.isfile(self._path("001-thing", "visuals", "login.html")))
        self.assertEqual(report.get("moved"), 1)

    def test_a_locked_visual_refuses_the_push_and_says_why(self):
        self.server["m1"] = ("001-thing", "visuals/login.html", HTML_BODY, 2)
        self._pull()
        path = self._path("001-thing", "visuals", "login.html")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("Cart", "Basket"))
        self.locked = True
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertFalse(specs_cli.push(path))
        self.assertIn("is Done", err.getvalue())
        self.assertNotIn("CONFLICT", err.getvalue())


class VisualCommandsTest(unittest.TestCase):
    """`visual create | status | move | link | unlink` against a fake service."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="visual-cmd-")
        self.specs = os.path.join(self.root, "specs")
        os.makedirs(os.path.join(self.specs, "001-thing"))
        self.cfg = {"service_url": "https://example.invalid", "projects": [{"id": "demo", "path": self.specs}], "project_root": self.root}
        self.calls = []
        self._saved = (specs_cli.config.read_config, specs_cli.config.read_api_config, specs_cli.config.find_project_for_file,
                       specs_cli.auth.get_headers, specs_cli.api_request)
        specs_cli.config.read_config = lambda: self.cfg
        specs_cli.config.read_api_config = lambda: self.cfg
        specs_cli.config.find_project_for_file = lambda cfg, p: cfg["projects"][0]
        specs_cli.auth.get_headers = lambda: {"Authorization": "Bearer x"}
        specs_cli.api_request = self._api

    def tearDown(self):
        (specs_cli.config.read_config, specs_cli.config.read_api_config, specs_cli.config.find_project_for_file,
         specs_cli.auth.get_headers, specs_cli.api_request) = self._saved
        shutil.rmtree(self.root, ignore_errors=True)

    def _api(self, url, method="GET", headers=None, data=None):
        self.calls.append((method, url.replace("https://example.invalid", ""), data))
        if method == "POST" and url.endswith("/api/projects/demo/visuals"):
            return 201, json.dumps({"id": "v9", "filename": "visuals/overview.html"})
        if method == "PATCH":
            return 200, json.dumps({"id": "v9", "status": (data or {}).get("status", "draft")})
        if "/links" in url:
            return 200, json.dumps({"links": [{"entityType": "item", "entityId": "i1", "number": 7, "title": "An item"}]})
        return 404, ""

    def _quiet(self, fn, *a):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            return fn(*a)

    def test_create_with_no_feature_posts_to_the_project_and_writes_the_header(self):
        self._quiet(specs_cli.visual_create, "demo", None, "overview")
        method, path, data = self.calls[0]
        self.assertEqual((method, path, data["name"]), ("POST", "/api/projects/demo/visuals", "overview.html"))
        local = os.path.join(self.specs, "visuals", "overview.html")
        with open(local, encoding="utf-8") as f:
            self.assertEqual(specs_cli.parse_frontmatter(f.read())[0]["spec_doc_id"], "v9")

    def test_status_move_and_links_go_to_the_visual_routes(self):
        self._quiet(specs_cli.visual_create, "demo", None, "overview")
        path = os.path.join(self.specs, "visuals", "overview.html")
        self._quiet(specs_cli.visual_status, path, "in_review")
        self._quiet(specs_cli.visual_link, path, "7")
        self._quiet(specs_cli.visual_link, path, "e3", True)
        self._quiet(specs_cli.visual_move, path, "001-thing")
        self.assertEqual(self.calls[1], ("PATCH", "/api/visuals/v9", {"status": "in_review"}))
        self.assertEqual(self.calls[2], ("POST", "/api/visuals/v9/links", {"entityType": "item", "entityId": "#7"}))
        self.assertEqual(self.calls[3][:2], ("DELETE", "/api/visuals/v9/links?entityType=epic&entityId=E3"))
        self.assertEqual(self.calls[4], ("PATCH", "/api/visuals/v9", {"feature": "001-thing"}))
        self.assertTrue(os.path.isfile(os.path.join(self.specs, "001-thing", "visuals", "overview.html")))
        self.assertFalse(os.path.exists(path))

    def test_a_reference_that_is_neither_item_nor_epic_is_refused(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            specs_cli._visual_ref("X7")


if __name__ == "__main__":
    unittest.main()
