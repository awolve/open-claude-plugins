"""Unit tests: a command that only talks to the service works without a local config.

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import contextlib
import importlib.util
import io
import json
import os
import unittest
from unittest import mock

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("specs_cli", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)
config = specs_cli.config

HEADERS = {"Authorization": "Bearer sk_test"}
STORED = {"method": "api-key", "api_key": "sk_test", "service_url": "https://signum.example/"}


def no_local_config(stored=STORED):
    """No .claude/specs.md anywhere, and `stored` as the login."""
    return contextlib.ExitStack(), [
        mock.patch.object(config, "read_config", return_value=None),
        mock.patch.object(specs_cli.auth, "get_auth", return_value=stored),
        mock.patch.object(specs_cli.auth, "get_headers", return_value=HEADERS),
    ]


class NoLocalConfigTest(unittest.TestCase):
    def setUp(self):
        stack, patchers = no_local_config()
        self.addCleanup(stack.close)
        for patcher in patchers:
            stack.enter_context(patcher)
        self.calls = []

    def api(self, responses):
        def fake(url, method="GET", headers=None, data=None):
            self.calls.append((method, url, data))
            return responses.pop(0)
        return mock.patch.object(specs_cli, "api_request", side_effect=fake)

    def run_cli(self, fn, *args, **kwargs):
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                fn(*args, **kwargs)
            except SystemExit as e:
                code = e.code or 0
        return code, out.getvalue(), err.getvalue()

    def test_stand_in_takes_the_service_url_from_the_login(self):
        cfg = config.read_api_config()
        self.assertEqual(cfg["service_url"], "https://signum.example")
        self.assertEqual(cfg["projects"], [])
        self.assertTrue(cfg["implicit"])

    def test_stand_in_falls_back_to_the_default_service(self):
        with mock.patch.object(specs_cli.auth, "get_auth", return_value=None):
            self.assertEqual(config.read_api_config()["service_url"], config.DEFAULT_SERVICE_URL)

    def test_a_local_config_wins(self):
        local = {"service_url": "https://local.example", "projects": [{"id": "p", "path": "/x"}], "project_root": "/"}
        with mock.patch.object(config, "read_config", return_value=local):
            cfg = config.read_api_config()
        self.assertIs(cfg, local)
        self.assertEqual(config.api_projects(cfg, "p"), local["projects"])
        self.assertEqual(config.api_projects(cfg, "other"), [])

    def test_any_project_id_is_taken_as_given(self):
        self.assertEqual(config.api_projects(config.read_api_config(), "demo"), [{"id": "demo", "path": None}])

    def test_a_bug_is_filed_for_the_project_named(self):
        with self.api([(201, json.dumps({"id": "b1", "number": 7}))]):
            code, _out, err = self.run_cli(specs_cli.create_bug, "demo", "A title", "What happened", "medium")
        self.assertEqual(code, 0, err)
        method, url, data = self.calls[0]
        self.assertEqual(method, "POST")
        self.assertTrue(url.startswith("https://signum.example/api/"), url)
        self.assertIn("demo", url)
        self.assertEqual(data["title"], "A title")

    def test_bugs_are_listed_for_the_project_named(self):
        with self.api([(200, "[]")]):
            code, _out, err = self.run_cli(specs_cli.list_bugs, "demo")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.calls[0][1], "https://signum.example/api/portal/projects/demo/bugs")

    def test_a_list_across_projects_asks_for_a_project_id(self):
        with self.api([]):
            code, _out, err = self.run_cli(specs_cli.list_bugs)
        self.assertEqual(code, 1)
        self.assertIn("give a project id", err)
        self.assertEqual(self.calls, [])

    def test_pull_still_needs_a_config_and_says_what_to_create(self):
        code, _out, err = self.run_cli(specs_cli.pull)
        self.assertEqual(code, 1)
        self.assertIn(".claude/specs.md", err)
        self.assertIn("projects:", err)

    def test_creating_a_feature_says_what_to_create(self):
        with self.api([]):
            code, _out, err = self.run_cli(specs_cli.create_feature, "demo", "thing")
        self.assertEqual(code, 1)
        self.assertIn("projects:", err)
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
