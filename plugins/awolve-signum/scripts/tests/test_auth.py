"""Unit tests for login: one login file per Claude config folder, no stale email, quoted hook paths.

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN_DIR = os.path.dirname(SCRIPTS_DIR)
_spec = importlib.util.spec_from_file_location("auth_under_test", os.path.join(SCRIPTS_DIR, "auth.py"))
auth = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(auth)

INTERNAL = {"method": "azure-cli", "email": "internal@example.com",
            "service_url": "https://signum.example", "azure_env": "default"}
EXTERNAL_ME = {"email": "external@example.org", "name": "Ext", "userType": "external"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class AuthTestCase(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="auth-home-")
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.shared = os.path.join(self.home, ".claude-specs", "auth.json")
        self.other = os.path.join(self.home, "accounts", "second")
        os.makedirs(self.other)
        for patcher in (
            mock.patch.object(auth, "AUTH_DIR", os.path.dirname(self.shared)),
            mock.patch.object(auth, "AUTH_FILE", self.shared),
            mock.patch.dict(os.environ, {"HOME": self.home}),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        os.environ.pop("CLAUDE_CONFIG_DIR", None)

    def use(self, config_dir):
        if config_dir is None:
            os.environ.pop("CLAUDE_CONFIG_DIR", None)
        else:
            os.environ["CLAUDE_CONFIG_DIR"] = config_dir

    def write_shared(self, data):
        os.makedirs(os.path.dirname(self.shared), exist_ok=True)
        with open(self.shared, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def login_external(self):
        with mock.patch.object(auth, "_verify_token", return_value=True), \
             mock.patch.object(auth, "_whoami", return_value=("ok", EXTERNAL_ME)), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(auth.login_apikey("sk_test"))

    def status(self, whoami):
        out = io.StringIO()
        with mock.patch.object(auth, "_whoami", return_value=whoami), contextlib.redirect_stdout(out):
            auth.status()
        return out.getvalue()


class LoginFilePerConfigFolderTest(AuthTestCase):
    def test_default_folder_uses_the_shared_file(self):
        self.assertEqual(auth.auth_file(), self.shared)
        self.use(os.path.join(self.home, ".claude"))
        self.assertEqual(auth.auth_file(), self.shared)

    def test_another_folder_has_its_own_file(self):
        self.use(self.other)
        self.assertEqual(auth.auth_file(),
                         os.path.join(os.path.realpath(self.other), "signum", "auth.json"))

    def test_login_in_another_folder_leaves_the_default_login_alone(self):
        self.write_shared(INTERNAL)
        self.use(self.other)
        self.login_external()
        self.assertEqual(read(self.shared), INTERNAL)
        self.assertEqual(auth.get_auth()["email"], "external@example.org")
        self.use(None)
        self.assertEqual(auth.get_auth()["email"], "internal@example.com")

    def test_another_folder_starts_from_a_copy_then_stays_apart(self):
        self.write_shared(INTERNAL)
        self.use(self.other)
        self.assertEqual(auth.get_auth(), INTERNAL)
        self.assertTrue(os.path.isfile(auth.auth_file()))
        self.use(None)
        self.login_external()
        self.use(self.other)
        self.assertEqual(auth.get_auth()["email"], "internal@example.com")

    def test_logout_in_another_folder_stays_logged_out(self):
        self.write_shared(INTERNAL)
        self.use(self.other)
        self.assertIsNotNone(auth.get_auth())
        with contextlib.redirect_stdout(io.StringIO()):
            auth.logout()
        self.assertIsNone(auth.get_auth())
        self.assertEqual(read(self.shared), INTERNAL)

    def test_login_file_is_private(self):
        self.use(self.other)
        self.login_external()
        self.assertEqual(os.stat(auth.auth_file()).st_mode & 0o777, 0o600)


class NoStaleEmailTest(AuthTestCase):
    def test_api_key_login_stores_the_services_email_and_drops_azure_fields(self):
        self.write_shared(INTERNAL)
        self.login_external()
        self.assertEqual(read(self.shared), {
            "method": "api-key", "api_key": "sk_test",
            "service_url": "https://signum.example", "email": "external@example.org",
        })

    def test_api_key_login_keeps_no_email_when_the_service_gives_none(self):
        self.write_shared(INTERNAL)
        with mock.patch.object(auth, "_verify_token", return_value=True), \
             mock.patch.object(auth, "_whoami", return_value=("unreachable", None)), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(auth.login_apikey("sk_test"))
        self.assertNotIn("email", read(self.shared))

    def test_azure_login_drops_the_api_key(self):
        self.write_shared({"method": "api-key", "api_key": "sk_old",
                           "service_url": "https://signum.example", "email": "external@example.org"})
        with mock.patch.object(auth, "_get_azure_token", return_value=("tok", "default")), \
             mock.patch.object(auth, "_get_azure_email", return_value="internal@example.com"), \
             mock.patch.object(auth, "_verify_token", return_value=True), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(auth.login_azure())
        self.assertEqual(read(self.shared), INTERNAL)

    def test_status_shows_who_the_service_sees_and_corrects_the_file(self):
        self.write_shared({"method": "api-key", "api_key": "sk_test",
                           "service_url": "https://signum.example", "email": "internal@example.com"})
        out = self.status(("ok", EXTERNAL_ME))
        self.assertIn("authenticated as external@example.org (external user) via API key", out)
        self.assertNotIn("internal@example.com", out)
        self.assertIn(f"login file: {self.shared}", out)
        self.assertEqual(read(self.shared)["email"], "external@example.org")

    def test_status_marks_a_stored_email_when_the_service_does_not_answer(self):
        self.write_shared({"method": "api-key", "api_key": "sk_test",
                           "service_url": "https://signum.example", "email": "external@example.org"})
        out = self.status(("unreachable", None))
        self.assertIn("external@example.org (stored;", out)

    def test_status_says_so_when_the_login_is_rejected(self):
        self.write_shared({"method": "api-key", "api_key": "sk_test",
                           "service_url": "https://signum.example", "email": "external@example.org"})
        out = self.status(("rejected", None))
        self.assertIn("rejected", out)
        self.assertNotIn("authenticated as", out)


class QuotedPluginRootTest(unittest.TestCase):
    """A plugin installed under a path with a space must still run (Claude Desktop does that)."""

    UNQUOTED = re.compile(r'(?<!")\$\{CLAUDE_PLUGIN_ROOT\}/')

    def test_hook_commands_quote_the_plugin_path(self):
        with open(os.path.join(PLUGIN_DIR, "hooks", "hooks.json"), encoding="utf-8") as f:
            hooks = json.load(f)["hooks"]
        commands = [h["command"] for entries in hooks.values() for e in entries for h in e["hooks"]]
        self.assertTrue(commands)
        for command in commands:
            self.assertIsNone(self.UNQUOTED.search(command), command)

    def test_command_and_skill_examples_quote_the_plugin_path(self):
        unquoted = []
        for base, _dirs, files in os.walk(PLUGIN_DIR):
            for name in files:
                if not name.endswith(".md"):
                    continue
                path = os.path.join(base, name)
                with open(path, encoding="utf-8") as f:
                    for number, line in enumerate(f, 1):
                        if "python3" in line and self.UNQUOTED.search(line):
                            unquoted.append(f"{os.path.relpath(path, PLUGIN_DIR)}:{number}")
        self.assertEqual(unquoted, [])


if __name__ == "__main__":
    unittest.main()
