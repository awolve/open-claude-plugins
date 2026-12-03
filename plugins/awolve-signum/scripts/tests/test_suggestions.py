"""Unit tests for suggestions in the CLI (Signum spec 065).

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


def _run(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **kw)
            code = None
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class SuggestionTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.specs = os.path.join(self.tmp, "specs")
        os.makedirs(os.path.join(self.specs, "001-feat"))
        self.outside = os.path.join(self.tmp, "outside")
        os.makedirs(self.outside)
        self.cfg = {"service_url": "https://specs.example.com", "projects": [{"id": "alpha", "path": self.specs}]}
        self.spec_file = os.path.join(self.specs, "001-feat", "design.md")
        with open(self.spec_file, "w", encoding="utf-8") as f:
            f.write("---\nspec_doc_id: d1\nspec_version: 4\n---\n\n# Design\n\nOld.")
        self.calls = []
        self.reply = (201, "{}")
        patches = [
            mock.patch.object(specs_cli.config, "read_config", return_value=self.cfg),
            mock.patch.object(specs_cli.auth, "get_headers", return_value=dict(HEADERS)),
            mock.patch.object(specs_cli, "api_request", side_effect=self._api),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _api(self, url, method="GET", headers=None, data=None):
        self.calls.append((method, url, data))
        return self.reply

    def _copy(self, text, where=None):
        path = os.path.join(where or self.outside, "design.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path


class CreateTest(SuggestionTestBase):
    def test_sends_the_copy_with_the_synced_files_base_version(self):
        copy = self._copy("---\nspec_doc_id: d1\nspec_version: 4\n---\n\n# Design\n\nNew.")
        self.reply = (201, json.dumps({"kind": "suggestion", "suggestion": {"id": "s-1", "number": 3, "baseVersion": 4, "url": "https://x/s"}}))
        code, out, _ = _run(specs_cli.suggestion_create, self.spec_file, copy, "Shorter intro")
        self.assertIsNone(code)
        method, url, data = self.calls[-1]
        self.assertEqual((method, url), ("POST", "https://specs.example.com/api/documents/d1/suggestions"))
        self.assertEqual(data, {"content": "# Design\n\nNew.", "baseVersion": 4, "note": "Shorter intro"})
        self.assertIn("suggested S3 on v4", out)
        self.assertIn("s-1", out)

    def test_refuses_a_copy_inside_the_synced_folder(self):
        inside = self._copy("# Design\n\nNew.", where=os.path.join(self.specs, "001-feat"))
        code, _, err = _run(specs_cli.suggestion_create, self.spec_file, inside)
        self.assertEqual(code, 1)
        self.assertIn("inside the synced specs folder", err)
        self.assertEqual(self.calls, [])

    def test_unchanged_text_stores_nothing_and_says_so(self):
        copy = self._copy("# Design\n\nOld.")
        self.reply = (200, json.dumps({"kind": "unchanged", "message": "Nothing stored: the text matches the latest version."}))
        code, out, _ = _run(specs_cli.suggestion_create, self.spec_file, copy)
        self.assertIsNone(code)
        self.assertIn("Nothing stored", out)

    def test_service_error_is_shown(self):
        copy = self._copy("# Design\n\nNew.")
        self.reply = (403, json.dumps({"error": "No access"}))
        code, _, err = _run(specs_cli.suggestion_create, self.spec_file, copy)
        self.assertEqual(code, 1)
        self.assertIn("HTTP 403", err)
        self.assertIn("No access", err)


class CommandTest(SuggestionTestBase):
    def _main(self, *argv):
        return _run(specs_cli.suggestion_main, list(argv))

    def test_accept_merge_and_force(self):
        self.reply = (200, json.dumps({"state": "accepted", "version": 6}))
        code, out, _ = self._main("accept", "s-1", "--merge")
        self.assertIsNone(code)
        self.assertEqual(self.calls[-1], ("POST", "https://specs.example.com/api/suggestions/s-1/accept", {"force": False, "merge": True}))
        self.assertIn("accepted as v6", out)
        self._main("accept", "s-1", "--force")
        self.assertEqual(self.calls[-1][2], {"force": True, "merge": False})

    def test_stale_accept_shows_the_services_reason(self):
        self.reply = (409, json.dumps({"error": "Suggestion S3 is based on v4; the latest is v5.", "stale": True}))
        code, _, err = self._main("accept", "s-1")
        self.assertEqual(code, 1)
        self.assertIn("based on v4", err)

    def test_link_takes_v_prefix(self):
        self.reply = (200, json.dumps({"state": "accepted", "version": 7}))
        code, out, _ = self._main("link", "s-1", "v7")
        self.assertIsNone(code)
        self.assertEqual(self.calls[-1], ("POST", "https://specs.example.com/api/suggestions/s-1/link", {"version": 7}))
        self.assertIn("linked to v7", out)

    def test_reject_with_reason(self):
        self.reply = (200, json.dumps({"state": "rejected"}))
        self._main("reject", "s-1", "Out", "of", "scope")
        self.assertEqual(self.calls[-1][2], {"reason": "Out of scope"})

    def test_withdraw(self):
        self.reply = (200, json.dumps({"state": "withdrawn"}))
        self._main("withdraw", "s-1")
        self.assertEqual(self.calls[-1], ("PATCH", "https://specs.example.com/api/suggestions/s-1", {"state": "withdrawn"}))

    def test_show_prints_header_and_text(self):
        self.reply = (200, json.dumps({"id": "s-1", "number": 3, "author": "a@x", "state": "open", "baseVersion": 4, "latestVersion": 5, "note": "n", "content": "# New"}))
        code, out, _ = self._main("show", "s-1")
        self.assertIsNone(code)
        self.assertIn("made on v4 · the document is now v5", out)
        self.assertTrue(out.rstrip().endswith("# New"))

    def test_list_to_me_uses_the_portal_list(self):
        self.reply = (200, json.dumps({"items": [{"id": "s-1", "number": 3, "state": "open", "author": "a@x", "baseVersion": 4, "project": "alpha", "featureId": "alpha/001-feat", "filename": "design.md", "createdAt": "2026-12-03T10:00:00Z"}]}))
        code, out, _ = self._main("list", "--to-me")
        self.assertIsNone(code)
        self.assertEqual(self.calls[-1][1], "https://specs.example.com/api/portal/suggestions?to=me")
        self.assertIn("alpha/001-feat/design.md", out)

    def test_unknown_subcommand_prints_usage(self):
        code, _, err = self._main("frobnicate")
        self.assertEqual(code, 1)
        self.assertIn("suggestion create", err)


class PushNoticeTest(unittest.TestCase):
    def test_202_prints_the_services_notice(self):
        body = json.dumps({"notice": "Your edit was saved as a suggestion to Anna. See it at https://x/s", "suggestion": {"number": 2}})
        self.assertEqual(specs_cli._suggestion_notice(body), "Your edit was saved as a suggestion to Anna. See it at https://x/s")

    def test_202_without_a_body_still_explains(self):
        self.assertIn("suggestion", specs_cli._suggestion_notice(""))


if __name__ == "__main__":
    unittest.main()
