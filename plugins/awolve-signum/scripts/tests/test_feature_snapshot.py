"""Unit tests for `feature-snapshot`: the printed form shows the shared state.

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

CFG = {"service_url": "https://specs.example.com", "projects": []}
HEADERS = {"Authorization": "Bearer x"}

SNAPSHOT = {
    "project": "alpha",
    "feature": "001-auth",
    "featureStatus": "in_progress",
    "docs": [{"name": "plan.md", "status": "specifying", "unresolvedComments": 0}],
}


def _run(lookup, as_json=False):
    """Run feature_snapshot with the lookup route answering `lookup` (status, body)."""
    def fake(url, headers=None, **_):
        if "/lookup/snapshot?" in url:
            return 200, json.dumps(SNAPSHOT)
        if "/lookup?" in url:
            if isinstance(lookup, Exception):
                raise lookup
            return lookup
        raise AssertionError(url)

    out = io.StringIO()
    with mock.patch.object(specs_cli.config, "read_config", return_value=CFG), \
         mock.patch.object(specs_cli.auth, "get_headers", return_value=HEADERS), \
         mock.patch.object(specs_cli, "api_request", side_effect=fake) as req, \
         contextlib.redirect_stdout(out):
        specs_cli.feature_snapshot("alpha", "001-auth", as_json=as_json)
    return out.getvalue(), req


class FeatureSnapshotStateTest(unittest.TestCase):
    def test_prints_the_shared_state_not_the_old_status(self):
        out, _ = _run((200, json.dumps({"status": "in_progress", "state": "ready_for_testing"})))
        self.assertIn("alpha/001-auth — ready_for_testing", out)

    def test_falls_back_to_the_old_status_on_an_older_service(self):
        out, _ = _run((200, json.dumps({"status": "in_progress"})))
        self.assertIn("alpha/001-auth — in_progress", out)

    def test_falls_back_when_the_lookup_fails(self):
        out, _ = _run((500, "boom"))
        self.assertIn("alpha/001-auth — in_progress", out)
        out, _ = _run(ConnectionError("down"))
        self.assertIn("alpha/001-auth — in_progress", out)

    def test_json_is_the_snapshot_unchanged_and_makes_one_call(self):
        out, req = _run((200, json.dumps({"state": "ready_for_testing"})), as_json=True)
        self.assertEqual(json.loads(out), SNAPSHOT)
        self.assertEqual(req.call_count, 1)


if __name__ == "__main__":
    unittest.main()
