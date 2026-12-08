"""
Authentication for Awolve Signum.

Supports two auth methods:
1. Azure CLI (Awolve users) — auto-refreshes token on each request, never expires
2. Stored API key (external users) — long-lived, stored in the login file

The login file:
{
    "method": "azure-cli" | "api-key",
    "service_url": "https://signum.awolve.ai",
    "email": "user@awolve.ai",
    "api_key": "..." (only for api-key method)
}

Where it lives: ~/.claude-specs/auth.json for the default Claude config folder
(~/.claude, or CLAUDE_CONFIG_DIR unset). A session started with CLAUDE_CONFIG_DIR
set to another folder, which is how a second Claude account runs on one machine,
keeps its own at $CLAUDE_CONFIG_DIR/signum/auth.json, so a login in one account
never changes who another account's sessions are. The first time such a folder is
used it starts from a copy of the default file.
"""

import json
import os
import subprocess
import sys

AUTH_DIR = os.path.expanduser("~/.claude-specs")
AUTH_FILE = os.path.join(AUTH_DIR, "auth.json")  # the default config folder's login
DEFAULT_SERVICE_URL = "https://signum.awolve.ai"
# The service's former address. It still answers, but a config or a login that
# names it is read as the current one, so links and messages show one address.
LEGACY_SERVICE_URLS = ("https://specs.awolve.ai", "http://specs.awolve.ai")


def canonical_service_url(url):
    """`url` without a trailing slash, with the service's former address replaced by the current one."""
    url = (url or "").strip().rstrip("/")
    if url.lower() in LEGACY_SERVICE_URLS:
        return DEFAULT_SERVICE_URL
    return url


def _own_config_dir():
    """The Claude config folder this session runs in, when it is not the default one.

    Returns None for the default folder (CLAUDE_CONFIG_DIR unset, or ~/.claude).
    """
    raw = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
    if not raw:
        return None
    path = os.path.realpath(os.path.expanduser(raw))
    if path == os.path.realpath(os.path.expanduser("~/.claude")):
        return None
    return path


def auth_file():
    """The login file this session reads and writes."""
    own = _own_config_dir()
    if own:
        return os.path.join(own, "signum", "auth.json")
    return AUTH_FILE


def _load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}
    if not isinstance(data, dict):
        return {}
    if data.get("service_url"):
        data["service_url"] = canonical_service_url(data["service_url"])
    return data


def _read_auth():
    """Read stored auth config. Returns dict or empty dict.

    A config folder with no login file of its own starts from a copy of the
    default one, so a machine that was logged in before logins were kept apart
    stays logged in. From then on the two files change separately.
    """
    path = auth_file()
    if os.path.isfile(path):
        return _load(path)
    if path == AUTH_FILE or not os.path.isfile(AUTH_FILE):
        return {}
    data = _load(AUTH_FILE)
    if data:
        try:
            _write_auth(data)
        except OSError:
            pass  # read-only config folder: use the default login as it is
    return data


def _write_auth(data):
    """Write auth config to disk, whole or not at all."""
    path = auth_file()
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


def _get_azure_token():
    """Get a fresh token from Azure CLI. Returns (token, env_name) or (None, None).

    Tries in order:
    1. SPECS_AZURE_CONFIG_DIR env var (explicit override)
    2. ~/.cortex-envs/cortex-web/.azure (Cortex terminals — always logged in)
    3. Default az CLI (uses AZURE_CONFIG_DIR or ~/.azure)
    """
    alt_azure_config = os.environ.get("SPECS_AZURE_CONFIG_DIR", "")
    if alt_azure_config:
        alt_azure_config = os.path.expanduser(alt_azure_config)
    cortex_web_config = os.path.expanduser("~/.cortex-envs/cortex-web/.azure")
    envs_to_try = []
    if alt_azure_config and os.path.isdir(alt_azure_config):
        envs_to_try.append(({**os.environ, "AZURE_CONFIG_DIR": alt_azure_config}, "alternate"))
    if os.path.isdir(cortex_web_config):
        envs_to_try.append(({**os.environ, "AZURE_CONFIG_DIR": cortex_web_config}, "cortex-web"))
    envs_to_try.append((None, "default"))

    for env, name in envs_to_try:
        try:
            result = subprocess.run(
                ["az", "account", "get-access-token",
                 "--resource", "https://graph.microsoft.com",
                 "--query", "accessToken", "-o", "tsv"],
                capture_output=True, text=True, env=env, timeout=15
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip(), name
        except (subprocess.TimeoutExpired, FileNotFoundError):
            continue
    return None, None


def _get_azure_email():
    """Get current Azure CLI user email. Uses same config dir resolution as _get_azure_token."""
    alt_azure_config = os.environ.get("SPECS_AZURE_CONFIG_DIR", "")
    if alt_azure_config:
        alt_azure_config = os.path.expanduser(alt_azure_config)
    cortex_web_config = os.path.expanduser("~/.cortex-envs/cortex-web/.azure")
    if alt_azure_config and os.path.isdir(alt_azure_config):
        env = {**os.environ, "AZURE_CONFIG_DIR": alt_azure_config}
    elif os.path.isdir(cortex_web_config):
        env = {**os.environ, "AZURE_CONFIG_DIR": cortex_web_config}
    else:
        env = None
    try:
        result = subprocess.run(
            ["az", "account", "show", "--query", "user.name", "-o", "tsv"],
            capture_output=True, text=True, env=env, timeout=10
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    return None


def get_auth():
    """Get stored auth info. Returns dict or None."""
    data = _read_auth()
    method = data.get("method")
    if not method:
        return None
    return data


def get_headers():
    """
    Get HTTP headers for authenticated requests.
    For azure-cli: fetches a fresh token each time (auto-refresh, never expires).
    For api-key: uses stored key.
    Returns dict with Authorization header, or None if not authenticated.
    """
    data = _read_auth()
    method = data.get("method")

    if method == "azure-cli":
        token, _ = _get_azure_token()
        if not token:
            print("Signum: Azure CLI token unavailable — run 'az login' or '/awolve-signum:login'", file=sys.stderr)
            return None
        return {"Authorization": f"Bearer {token}"}

    elif method == "api-key":
        key = data.get("api_key")
        if not key:
            return None
        return {"Authorization": f"Bearer {key}"}

    return None


def _verify_token(token, service_url):
    """Verify a token works against Signum. Returns True if valid."""
    import urllib.request
    import urllib.error
    try:
        req = urllib.request.Request(
            f"{service_url}/api/portal/projects",
            headers={"Authorization": f"Bearer {token}"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            return False
        return True  # other errors (500, etc.) — token might be fine
    except Exception:
        return False


def _whoami(headers, service_url):
    """Ask the service who these credentials are.

    Returns ("ok", {"email", "name", "userType"}), ("rejected", None) when the
    service refuses them, or ("unreachable", None).
    """
    import urllib.request
    import urllib.error
    try:
        req = urllib.request.Request(f"{service_url}/api/auth/me", headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            me = json.loads(resp.read().decode("utf-8"))
        if isinstance(me, dict) and me.get("email"):
            return "ok", me
        return "unreachable", None
    except urllib.error.HTTPError as e:
        return ("rejected" if e.code in (401, 403) else "unreachable"), None
    except Exception:
        return "unreachable", None


def login_azure(service_url=None):
    """Set up Azure CLI auth method. Tries alternate Azure config first, then default."""
    token, env_name = _get_azure_token()
    if not token:
        print("Signum: Azure CLI not available or not logged in", file=sys.stderr)
        print("Signum: run 'az login' first", file=sys.stderr)
        return False

    url = canonical_service_url(service_url or _read_auth().get("service_url") or DEFAULT_SERVICE_URL)

    # Verify the token works against Signum
    if not _verify_token(token, url):
        email = _get_azure_email() or "unknown"
        print(f"Signum: Azure CLI token ({email}, env: {env_name}) was rejected by {url}", file=sys.stderr)
        print(f"Signum: your Azure account may not have access to this Signum instance", file=sys.stderr)
        print(f"Signum: use an API key instead: /awolve-signum:login with --api-key", file=sys.stderr)
        return False

    email = _get_azure_email() or "unknown"

    # A new login replaces the file: nothing of the previous one is kept.
    _write_auth({
        "method": "azure-cli",
        "email": email,
        "service_url": url,
        "azure_env": env_name,
    })
    print(f"Signum: logged in as {email} (Azure CLI, env: {env_name} — token auto-refreshes)")
    return True


def login_apikey(api_key=None, email=None, service_url=None, from_clipboard=False):
    """Set up API key auth method.

    Resolution order: api_key arg > SPECS_API_KEY env > clipboard (if --from-clipboard) > getpass.
    """
    if not api_key:
        api_key = os.environ.get("SPECS_API_KEY", "").strip()

    if not api_key and from_clipboard:
        try:
            result = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                api_key = result.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            print("Signum: clipboard not available (pbpaste not found)", file=sys.stderr)
            return False

    if not api_key:
        try:
            import getpass
            api_key = getpass.getpass("API key: ").strip()
        except (EOFError, OSError):
            print("Signum: cannot read key interactively", file=sys.stderr)
            print("Signum: copy key to clipboard and retry with --from-clipboard", file=sys.stderr)
            return False

    if not api_key:
        print("Signum: no key provided — aborting", file=sys.stderr)
        return False

    if not api_key.startswith("sk_"):
        print("Signum: invalid key — must start with sk_", file=sys.stderr)
        return False

    url = canonical_service_url(service_url or _read_auth().get("service_url") or DEFAULT_SERVICE_URL)

    # Verify the key works before saving
    if not _verify_token(api_key, url):
        print(f"Signum: API key rejected by {url} — check the key and try again", file=sys.stderr)
        return False

    # The email is the one the service gives for this key. A new login replaces
    # the file, so an earlier login's email never stays behind.
    _, me = _whoami({"Authorization": f"Bearer {api_key}"}, url)
    data = {"method": "api-key", "api_key": api_key, "service_url": url}
    if me:
        data["email"] = me["email"]
    _write_auth(data)

    # Clear clipboard if we read from it
    if from_clipboard:
        try:
            subprocess.run(["pbcopy"], input=b"", timeout=5)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    who = f" as {data['email']}" if data.get("email") else ""
    print(f"Signum: logged in{who} (API key)")
    return True


def login(token, email=None, service_url=None):
    """Legacy login with raw token. Stored as api-key method."""
    return login_apikey(token, email, service_url)


def logout():
    """Remove stored credentials."""
    path = auth_file()
    if path != AUTH_FILE:
        # Keep an empty file: without one, this config folder would start again
        # from a copy of the default login.
        _write_auth({})
    elif os.path.isfile(path):
        os.remove(path)
    print("Signum: logged out")


def status():
    """Print current auth status: who the service says we are, and the login file read."""
    data = _read_auth()
    method = data.get("method")
    url = data.get("service_url") or DEFAULT_SERVICE_URL

    if method == "azure-cli":
        env_name = data.get("azure_env", "default")
        token, _ = _get_azure_token()
        if not token:
            print(f"Signum: Azure CLI configured (env: {env_name}) but token unavailable — run 'az login'")
        else:
            email = _status_email(data, {"Authorization": f"Bearer {token}"}, url)
            if email:
                print(f"Signum: authenticated as {email} via Azure CLI, env: {env_name} ({url})")
                print(f"Signum: token auto-refreshes — no expiry")
    elif method == "api-key":
        email = _status_email(data, {"Authorization": f"Bearer {data.get('api_key', '')}"}, url)
        if email:
            print(f"Signum: authenticated as {email} via API key ({url})")
    else:
        print("Signum: not authenticated — run /awolve-signum:login")
    print(f"Signum: login file: {auth_file()}")


def _status_email(data, headers, url):
    """The email to show in status, from the service. None when it refused the login.

    Corrects the stored email when it differs. If the service can't be reached,
    the stored email is shown and marked as such.
    """
    state, me = _whoami(headers, url)
    if state == "rejected":
        print(f"Signum: the stored login was rejected by {url} — run /awolve-signum:login")
        return None
    if state == "ok":
        if me["email"] != data.get("email"):
            try:
                _write_auth({**data, "email": me["email"]})
            except OSError:
                pass
        kind = me.get("userType")
        return f"{me['email']} ({kind} user)" if kind == "external" else me["email"]
    return f"{data.get('email', 'unknown')} (stored; {url} did not answer)"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        status()
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd == "login-azure":
        ok = login_azure()
        sys.exit(0 if ok else 1)
    elif cmd == "login-apikey":
        # Secure: reads key from clipboard, env var, or getpass — never in args
        url = None
        for i, a in enumerate(sys.argv):
            if a == "--service-url" and i + 1 < len(sys.argv):
                url = sys.argv[i + 1]
        clipboard = "--from-clipboard" in sys.argv
        ok = login_apikey(service_url=url, from_clipboard=clipboard)
        sys.exit(0 if ok else 1)
    elif cmd == "login":
        if len(sys.argv) < 3:
            # Default: try Azure CLI
            ok = login_azure()
            sys.exit(0 if ok else 1)
        t = sys.argv[2]
        e = sys.argv[3] if len(sys.argv) > 3 else None
        u = sys.argv[4] if len(sys.argv) > 4 else None
        login_apikey(t, e, u)
    elif cmd == "logout":
        logout()
    elif cmd == "status":
        status()
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)
