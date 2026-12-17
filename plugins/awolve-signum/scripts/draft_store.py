"""Where this machine's draft copies are (Signum spec 069, personal drafts).

A draft is text beside a Signum document that only its author sees. The
author works on a private copy outside the synced specs folder; the copy's own
header (`signum_draft: <id>`) links it to its draft, and every Write or Edit
of the copy updates the draft. That header is the source of truth.

This list only says where to look: the Stop hook reads it to find copies that
a Bash command changed (no Write or Edit names them), and `draft show` uses it
to say where the copy is. It lives in the per-machine cache beside the
conflict store, never in a synced folder. Losing it is safe: a copy's next
Write or Edit adds it back.

    <cache>/specs/drafts.json
      { "<draft id>": { "path": "...", "service_url": "...", "hash": "<last pushed>" } }

Stdlib only, importable on its own, like conflict_store.
"""

import hashlib
import json
import os
import tempfile
import time

import conflict_store


def _path():
    return os.path.join(conflict_store.specs_cache_dir(), "drafts.json")


def load():
    """Every entry, by draft id. Empty when the file is missing or unreadable."""
    try:
        with open(_path(), "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(data):
    path = _path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)
        os.replace(tmp, path)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass


def get(draft_id):
    return load().get(draft_id)


def put(draft_id, path, service_url, pushed_hash=None):
    """Record (or move) a draft's copy. `pushed_hash` None keeps the last one."""
    data = load()
    entry = data.get(draft_id) or {}
    entry["path"] = os.path.abspath(path)
    entry["service_url"] = service_url
    if pushed_hash is not None:
        entry["hash"] = pushed_hash
        entry.pop("missed_at", None)
    data[draft_id] = entry
    _save(data)


def mark_missed(draft_id, path, service_url):
    """The service did not know the draft (another login, lost access). The
    text is not marked as pushed, so it goes again once the draft is back;
    the Stop hook waits RETRY_MISSED_S before trying again."""
    data = load()
    entry = data.get(draft_id) or {}
    entry["path"] = os.path.abspath(path)
    entry["service_url"] = service_url
    entry["missed_at"] = time.time()
    data[draft_id] = entry
    _save(data)


RETRY_MISSED_S = 15 * 60


def recently_missed(entry, now=None):
    at = entry.get("missed_at")
    return isinstance(at, (int, float)) and ((now or time.time()) - at) < RETRY_MISSED_S


def remove(draft_id):
    data = load()
    if data.pop(draft_id, None) is not None:
        _save(data)


def content_hash(content, base):
    """What a push sends: the text and the base it claims."""
    return hashlib.sha256(f"{base}\n{content}".encode("utf-8")).hexdigest()
