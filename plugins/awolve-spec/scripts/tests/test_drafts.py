"""Unit tests for personal drafts in the CLI and the hooks (Signum spec 069).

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
_spec = importlib.util.spec_from_file_location("specs_cli_drafts", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)
draft_store = specs_cli.draft_store

HEADERS = {"Authorization": "Bearer x"}
SERVICE = "https://specs.example.com"


def _run(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **kw)
            code = None
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class DraftTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.specs = os.path.join(self.tmp, "specs")
        os.makedirs(os.path.join(self.specs, "001-feat"))
        self.outside = os.path.join(self.tmp, "outside")
        os.makedirs(self.outside)
        self.cfg = {"service_url": SERVICE, "projects": [{"id": "alpha", "path": self.specs}], "project_root": self.tmp}
        self.spec_file = os.path.join(self.specs, "001-feat", "design.md")
        with open(self.spec_file, "w", encoding="utf-8") as f:
            f.write("---\nspec_doc_id: d1\nspec_version: 4\n---\n\n# Design\n\nOld.")
        self.calls = []
        self.replies = []
        self.default_reply = (200, "{}")
        patches = [
            mock.patch.dict(os.environ, {"CORTEX_OFFLINE_CACHE": os.path.join(self.tmp, "cache")}),
            mock.patch.object(specs_cli.config, "read_config", return_value=self.cfg),
            mock.patch.object(specs_cli.config, "read_api_config", return_value=self.cfg),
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
        return self.replies.pop(0) if self.replies else self.default_reply

    def _copy(self, text, name="design.md", where=None):
        path = os.path.join(where or self.outside, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def _linked_copy(self, body="# Design\n\nNew.", draft_id="dr-1", base=4):
        path = self._copy(f"---\nspec_doc_id: d1\nspec_version: 4\nsignum_draft: {draft_id}\nsignum_base: {base}\n---\n\n{body}")
        draft_store.put(draft_id, path, SERVICE)
        return path

    def _hook(self, file_path, tool="Write"):
        stdin = io.StringIO(json.dumps({"tool_name": tool, "tool_input": {"file_path": file_path}}))
        with mock.patch.object(specs_cli.sys, "stdin", stdin):
            return _run(specs_cli.handle_post_tool_use)


class CreateTest(DraftTestBase):
    def test_create_posts_the_copy_and_links_it(self):
        copy = self._copy("---\nspec_doc_id: d1\nspec_version: 4\n---\n\n# Design\n\nNew.")
        self.replies = [(201, json.dumps({"draft": {"id": "dr-1", "number": 1, "baseVersion": 4}, "url": "https://x/?draft=dr-1"}))]
        code, out, _ = _run(specs_cli.draft_create, self.spec_file, copy, "Retry rules")
        self.assertIsNone(code)
        self.assertEqual(self.calls[-1], ("POST", f"{SERVICE}/api/documents/d1/drafts", {"content": "# Design\n\nNew.", "baseVersion": 4, "note": "Retry rules"}))
        meta, body = specs_cli.parse_frontmatter(_read(copy))
        self.assertEqual((meta["signum_draft"], meta["signum_base"], meta["spec_doc_id"]), ("dr-1", 4, "d1"))
        self.assertEqual(body.strip(), "# Design\n\nNew.")
        self.assertEqual(draft_store.get("dr-1")["path"], os.path.abspath(copy))
        self.assertIn("Draft 1", out)
        self.assertIn("read the file again", out)

    def test_create_writes_a_header_into_a_copy_without_one(self):
        copy = self._copy("# Design\n\nNew.")
        self.replies = [(201, json.dumps({"draft": {"id": "dr-2", "number": 2, "baseVersion": 4}}))]
        _run(specs_cli.draft_create, self.spec_file, copy)
        self.assertTrue(_read(copy).startswith("---\nsignum_draft: dr-2\nsignum_base: 4\n---\n"))

    def test_create_links_an_html_copy_in_a_comment_header(self):
        copy = self._copy("<html><body>New</body></html>", name="flow.html")
        self.replies = [(201, json.dumps({"draft": {"id": "dr-3", "number": 1, "baseVersion": 4}}))]
        _run(specs_cli.draft_create, self.spec_file, copy)
        text = _read(copy)
        self.assertTrue(text.startswith("<!--\n---\nsignum_draft: dr-3\n"))
        self.assertTrue(text.rstrip().endswith("<html><body>New</body></html>"))

    def test_create_refuses_a_copy_inside_the_synced_folder(self):
        inside = self._copy("# Design\n\nNew.", name="copy.md", where=os.path.join(self.specs, "001-feat"))
        code, _, err = _run(specs_cli.draft_create, self.spec_file, inside)
        self.assertEqual(code, 1)
        self.assertIn("inside the synced specs folder", err)
        self.assertEqual(self.calls, [])


class HookTest(DraftTestBase):
    def test_a_save_of_a_linked_copy_updates_the_draft(self):
        copy = self._linked_copy()
        self.replies = [(200, json.dumps({"draft": {"id": "dr-1"}, "changed": True}))]
        _, out, _ = self._hook(copy)
        self.assertEqual(self.calls, [("PUT", f"{SERVICE}/api/drafts/dr-1", {"content": "# Design\n\nNew.", "baseVersion": 4})])
        self.assertIn("updated your draft", out)

    def test_the_same_text_is_not_sent_twice(self):
        copy = self._linked_copy()
        self.replies = [(200, json.dumps({"changed": True}))]
        self._hook(copy)
        self._hook(copy)
        self.assertEqual(len(self.calls), 1)

    def test_a_file_without_the_header_sends_nothing(self):
        plain = self._copy("# Notes\n\nNothing to do with Signum.")
        self._hook(plain)
        self.assertEqual(self.calls, [])

    def test_a_header_id_that_is_not_an_id_sends_nothing(self):
        for bad in ["../documents/d1/versions", "dr-1/send", "dr 1", "dr-1?x=1"]:
            path = self._copy(f"---\nsignum_draft: {bad}\n---\n\n# Design\n\nNew.", name="evil.md")
            self._hook(path)
        self.assertEqual(self.calls, [])

    def test_works_with_no_specs_config(self):
        copy = self._linked_copy()
        with mock.patch.object(specs_cli.config, "read_config", return_value=None):
            self.replies = [(200, json.dumps({"changed": True}))]
            self._hook(copy)
        self.assertEqual(self.calls[0][0:2], ("PUT", f"{SERVICE}/api/drafts/dr-1"))

    def test_a_finished_draft_unlinks_the_copy(self):
        copy = self._linked_copy()
        self.replies = [(409, json.dumps({"error": "sent", "state": "sent"}))]
        _, out, _ = self._hook(copy)
        meta, body = specs_cli.parse_frontmatter(_read(copy))
        self.assertNotIn("signum_draft", meta)
        self.assertNotIn("signum_base", meta)
        self.assertEqual(meta["spec_doc_id"], "d1")
        self.assertEqual(body.strip(), "# Design\n\nNew.")
        self.assertIsNone(draft_store.get("dr-1"))
        self.assertIn("is sent", out)

    def test_not_found_keeps_the_link(self):
        copy = self._linked_copy()
        self.replies = [(404, json.dumps({"error": "Draft not found"}))]
        _, _, err = self._hook(copy)
        self.assertEqual(specs_cli.parse_frontmatter(_read(copy))[0]["signum_draft"], "dr-1")
        self.assertIn("keeps its link", err)

    def test_after_a_404_the_same_text_goes_again_once_the_draft_is_back(self):
        copy = self._linked_copy()
        self.replies = [(404, json.dumps({"error": "Draft not found"}))]
        self._hook(copy)
        # The Stop hook waits a while after a miss...
        with mock.patch.object(specs_cli.sys, "stdin", io.StringIO("")), mock.patch.object(specs_cli, "sweep_changed_specs"):
            _run(specs_cli.handle_stop)
        self.assertEqual(len(self.calls), 1)
        # ...but the next save sends the unchanged text again, and it lands.
        self.replies = [(200, json.dumps({"changed": True}))]
        self._hook(copy)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.calls[-1][0:2], ("PUT", f"{SERVICE}/api/drafts/dr-1"))
        self.assertNotIn("missed_at", draft_store.get("dr-1"))

    def test_the_stop_hook_retries_a_miss_after_the_wait(self):
        copy = self._linked_copy()
        self.replies = [(404, json.dumps({"error": "Draft not found"}))]
        self._hook(copy)
        later = draft_store.get("dr-1")["missed_at"] + draft_store.RETRY_MISSED_S + 1
        self.replies = [(200, json.dumps({"changed": True}))]
        with mock.patch.object(draft_store.time, "time", return_value=later), \
                mock.patch.object(specs_cli.sys, "stdin", io.StringIO("")), mock.patch.object(specs_cli, "sweep_changed_specs"):
            _run(specs_cli.handle_stop)
        self.assertEqual(len(self.calls), 2)

    def test_a_network_failure_is_retried_by_the_stop_hook(self):
        copy = self._linked_copy()

        def fail(*a, **kw):
            raise ConnectionError("offline")
        with mock.patch.object(specs_cli, "api_request", side_effect=fail):
            _, _, err = self._hook(copy)
        self.assertIn("tried again when the turn ends", err)
        self.replies = [(200, json.dumps({"changed": True}))]
        with mock.patch.object(specs_cli.sys, "stdin", io.StringIO("")), mock.patch.object(specs_cli, "sweep_changed_specs"):
            _run(specs_cli.handle_stop)
        self.assertEqual(self.calls[-1][0:2], ("PUT", f"{SERVICE}/api/drafts/dr-1"))

    def test_the_stop_hook_pushes_a_copy_changed_by_bash(self):
        copy = self._linked_copy()
        self.replies = [(200, json.dumps({"changed": True}))]
        self._hook(copy)
        with open(copy, "a", encoding="utf-8") as f:
            f.write("\n\nAdded by sed.")
        self.replies = [(200, json.dumps({"changed": True}))]
        with mock.patch.object(specs_cli.sys, "stdin", io.StringIO("")), mock.patch.object(specs_cli, "sweep_changed_specs"):
            _run(specs_cli.handle_stop)
        self.assertEqual(self.calls[-1][2]["content"], "# Design\n\nNew.\n\nAdded by sed.")

    def test_the_stop_hook_skips_copies_for_another_service(self):
        copy = self._linked_copy()
        draft_store.put("dr-1", copy, "http://localhost:5684")
        with mock.patch.object(specs_cli.sys, "stdin", io.StringIO("")), mock.patch.object(specs_cli, "sweep_changed_specs"):
            _run(specs_cli.handle_stop)
        self.assertEqual(self.calls, [])

    def test_a_synced_spec_file_is_never_treated_as_a_draft_copy(self):
        with open(self.spec_file, "w", encoding="utf-8") as f:
            f.write("---\nspec_doc_id: d1\nspec_version: 4\nsignum_draft: dr-1\nsignum_base: 4\n---\n\n# Design\n\nMoved over.")
        self.replies = [(201, json.dumps({"version": 5}))]
        with mock.patch.object(specs_cli, "_synced_status_fields", return_value={}):
            self._hook(self.spec_file)
        method, url, _ = self.calls[0]
        self.assertEqual(method, "PUT")
        self.assertIn("/api/sync/documents/d1/content", url)
        meta, _ = specs_cli.parse_frontmatter(_read(self.spec_file))
        self.assertNotIn("signum_draft", meta)
        self.assertNotIn("signum_base", meta)


class FinishTest(DraftTestBase):
    def _main(self, *argv):
        return _run(specs_cli.draft_main, list(argv))

    def test_send_publish_and_discard_unlink_the_copy(self):
        for action, reply, extra in [
            ("send", (201, json.dumps({"kind": "suggestion", "suggestion": {"id": "s-1", "number": 2, "baseVersion": 4}})), []),
            ("publish", (201, json.dumps({"version": 5, "merged": False})), ["--force"]),
            ("discard", (200, json.dumps({"state": "discarded"})), []),
        ]:
            copy = self._linked_copy()
            self.replies = [reply]
            code, out, _ = self._main(action, "dr-1", *extra)
            self.assertIsNone(code, action)
            self.assertNotIn("signum_draft", specs_cli.parse_frontmatter(_read(copy))[0], action)
            self.assertIsNone(draft_store.get("dr-1"), action)
            self.assertIn("no longer updates the draft", out, action)

    def test_a_bad_id_on_the_command_line_is_refused(self):
        code, _, err = self._main("publish", "../suggestions/s-1/accept")
        self.assertEqual(code, 1)
        self.assertIn("is not a draft id", err)
        self.assertEqual(self.calls, [])

    def test_publish_sends_merge_or_force(self):
        self._linked_copy()
        self.replies = [(201, json.dumps({"version": 5, "merged": True}))]
        self._main("publish", "dr-1", "--merge")
        self.assertEqual(self.calls[-1], ("POST", f"{SERVICE}/api/drafts/dr-1/publish", {"force": False, "merge": True}))

    def test_unchanged_keeps_the_draft_and_the_link(self):
        copy = self._linked_copy()
        self.replies = [(200, json.dumps({"kind": "unchanged", "message": "Nothing sent: the text matches v4."}))]
        _, out, _ = self._main("send", "dr-1")
        self.assertIn("Nothing sent", out)
        self.assertEqual(specs_cli.parse_frontmatter(_read(copy))[0]["signum_draft"], "dr-1")

    def test_a_stale_publish_shows_the_reason(self):
        self._linked_copy()
        self.replies = [(409, json.dumps({"error": "Draft 1 was made on v4; the latest is v5.", "stale": True}))]
        code, _, err = self._main("publish", "dr-1")
        self.assertEqual(code, 1)
        self.assertIn("the latest is v5", err)

    def test_update_links_a_new_copy_and_moves_the_base(self):
        old = self._linked_copy()
        new = self._copy("# Design\n\nRewritten.", name="design-2.md")
        self.replies = [(200, json.dumps({"draft": {"id": "dr-1", "number": 1, "baseVersion": 5}, "changed": True}))]
        code, _, _ = self._main("update", "dr-1", new, "--base", "5")
        self.assertIsNone(code)
        self.assertEqual(self.calls[-1], ("PUT", f"{SERVICE}/api/drafts/dr-1", {"content": "# Design\n\nRewritten.", "baseVersion": 5}))
        self.assertEqual(specs_cli.parse_frontmatter(_read(new))[0], {"signum_draft": "dr-1", "signum_base": 5})
        self.assertNotIn("signum_draft", specs_cli.parse_frontmatter(_read(old))[0])
        self.assertEqual(draft_store.get("dr-1")["path"], os.path.abspath(new))

    def test_show_says_where_the_copy_is(self):
        copy = self._linked_copy()
        self.replies = [(200, json.dumps({"id": "dr-1", "number": 1, "state": "draft", "baseVersion": 4, "latestVersion": 5, "filename": "design.md", "content": "# Design"}))]
        _, out, _ = self._main("show", "dr-1")
        self.assertIn(f"copy: {os.path.abspath(copy)}", out)
        self.assertIn("now v5", out)

    def test_show_out_refuses_the_synced_folder(self):
        self.replies = [(200, json.dumps({"id": "dr-1", "number": 1, "state": "draft", "baseVersion": 4, "latestVersion": 4, "filename": "design.md", "content": "# Design"}))]
        code, _, err = self._main("show", "dr-1", "--out", os.path.join(self.specs, "001-feat", "x.md"))
        self.assertEqual(code, 1)
        self.assertIn("inside the synced specs folder", err)


if __name__ == "__main__":
    unittest.main()
