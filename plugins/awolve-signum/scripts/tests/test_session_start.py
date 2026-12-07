"""Unit tests for the session-start hook: the pull runs in its own process and the hook does not wait for a slow one.

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import contextlib
import importlib.util
import io
import os
import shutil
import tempfile
import time
import unittest

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("specs_cli", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)


class SessionStartTest(unittest.TestCase):
    def setUp(self):
        self.cache = tempfile.mkdtemp(prefix="session-start-cache-")
        self.project = tempfile.mkdtemp(prefix="session-start-proj-")
        self._prev = specs_cli.conflict_store.specs_cache_dir
        specs_cli.conflict_store.specs_cache_dir = lambda: self.cache
        self.lock = specs_cli._session_pull_lock_path(self.project)

    def tearDown(self):
        specs_cli.conflict_store.specs_cache_dir = self._prev
        shutil.rmtree(self.cache, ignore_errors=True)
        shutil.rmtree(self.project, ignore_errors=True)

    def test_one_pull_per_folder_at_a_time(self):
        self.assertTrue(specs_cli._session_pull_take_lock(self.lock))
        self.assertFalse(specs_cli._session_pull_take_lock(self.lock))
        other = specs_cli._session_pull_lock_path(self.project + "-other")
        self.assertTrue(specs_cli._session_pull_take_lock(other))

    def test_a_lock_left_by_a_dead_pull_is_taken_over(self):
        self.assertTrue(specs_cli._session_pull_take_lock(self.lock))
        old = time.time() - specs_cli.SESSION_PULL_LOCK_MAX_S - 1
        os.utime(self.lock, (old, old))
        self.assertTrue(specs_cli._session_pull_take_lock(self.lock))

    def test_hook_does_nothing_while_another_pull_runs(self):
        self.assertTrue(specs_cli._session_pull_take_lock(self.lock))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = specs_cli.handle_session_start(self.project, wait_s=0.1)
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "")

    def test_the_pull_releases_the_lock_even_when_it_fails(self):
        self.assertTrue(specs_cli._session_pull_take_lock(self.lock))
        prev = specs_cli.pull

        def failing(**_kwargs):
            raise SystemExit(1)

        specs_cli.pull = failing
        try:
            with self.assertRaises(SystemExit):
                specs_cli.run_session_start_pull(self.lock)
        finally:
            specs_cli.pull = prev
        self.assertFalse(os.path.exists(self.lock))

    def test_a_quick_pull_is_relayed_with_its_exit_code(self):
        # No config in this folder: the real pull ends at once, quietly, with exit 1.
        out = io.StringIO()
        prev_home, prev_cwd = os.environ.get("HOME"), os.getcwd()
        os.environ["HOME"] = self.project
        os.chdir(self.project)
        try:
            with contextlib.redirect_stdout(out):
                code = specs_cli.handle_session_start(self.project, wait_s=20)
        finally:
            os.chdir(prev_cwd)
            if prev_home is None:
                os.environ.pop("HOME", None)
            else:
                os.environ["HOME"] = prev_home
        self.assertEqual(code, 1)
        self.assertNotIn("background", out.getvalue())


if __name__ == "__main__":
    unittest.main()
