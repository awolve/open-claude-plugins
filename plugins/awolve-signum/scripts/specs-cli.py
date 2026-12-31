#!/usr/bin/env python3
"""
Specs CLI — sync, review, and manage spec documents.

Usage:
    specs-cli.py pull [project-id] [--prune|--keep] [--force-full]
                                       — Pull latest specs (all projects, or specific one)
                                         --prune        permanently delete orphaned local files
                                         --keep         leave orphans alone (no trash)
                                         --force-full   bypass delta sync, always fetch manifest
    specs-cli.py log <project-id|--all> [--since DUR] [--author EMAIL] [--entity TYPE]
                                       [--limit N] [--json] [--since-last-visit] [--mark-read]
                                       — Stream audit events (one project, or --all for every configured project)
    specs-cli.py push <file_path>      — Push a single spec file
    specs-cli.py conflicts [project-id] [--json]
                                       — List sync conflicts staged out-of-tree (per-machine cache)
    specs-cli.py conflict show <doc>   — Print the staged remote side of a conflict (doc_id or local path)
    specs-cli.py conflict diff <doc>   — Unified diff: local doc vs staged remote
    specs-cli.py conflict resolve <doc> --theirs|--mine|--merged <file>
                                       — Resolve a conflict: take remote, push local, or push a merged file
    specs-cli.py suggestion create <spec-file> <edited-copy> [--note "..."]
                                       — Suggest a new version without changing the document (copy must be
                                         outside the synced folder); also: list, show, diff, update, withdraw,
                                         accept [--merge|--force], reject, link — `suggestion --help`
    specs-cli.py draft create <spec-file> <private-copy> [--note "..."]
                                       — A personal draft only you see in Signum; every save of the copy
                                         updates it. Also: list, show, diff, update, send, publish, discard
                                         — `draft --help`
    specs-cli.py prototype push <project>/<name> <folder> [--title "..."] [--description "..."] [--source <folder>] [--force]
                                       — Push a prototype folder as its next version; also: list <project>,
                                         pull <project>/<name> [<folder>] [--version <n>] [--built] [--force],
                                         comments <project>/<name> [--open], reply <project>/<name> <n> "<text>",
                                         describe <project>/<name> "<text>" [--title "..."]
                                         — `prototype --help`
    specs-cli.py visual create <project> [<feature>] <name>
                                       — A new Visual (static HTML, box/arrow review); with no feature it lives
                                         in the project; also: status <path> <status>, move <path> <feature>|--no-feature,
                                         describe <path> "<text>" [--title "..."],
                                         link|unlink <path> '#N'|E<n>, list <project> — `visual --help`
    specs-cli.py cleanup-synced-tree [--dry-run] [--include-venv]
                                       — Purge legacy in-tree sync/build artifacts (.remote, conflict copies,
                                         .specs-trash/, and with --include-venv, _gen/.venv/)
    specs-cli.py status                — Show sync status of local spec files
    specs-cli.py set-status <id> <status> — Set feature or document status
    specs-cli.py set-description <feature-id> <text>
                                       — Set or clear a feature's shortDescription (pass "" to clear)
    specs-cli.py set-title <feature-id> <text>
                                       — Update a feature's display title without renaming the slug
    specs-cli.py set-responsible <feature-id> <email>
    specs-cli.py set-responsible <feature-id> --unassign
                                       — Set or clear the person responsible for a feature
    specs-cli.py feature-tags <feature-id> [--tags a,b | --add-tag T | --remove-tag T | --clear-tags]
                                       — Tag a feature, from the project's tags (create them with tag-create).
                                         --tags replaces the set; --add-tag/--remove-tag are repeatable
    specs-cli.py create-feature <project-id> <name> [--status STATUS] [--description TEXT] [--responsible EMAIL]
                                       — Create a new feature in a project
    specs-cli.py create-feature <project-id> --from-item <item-#N> [--name SLUG] [--status STATUS] [--responsible EMAIL]
                                       — Create a feature from a backlog item and link the item to it.
                                         Keeps the item's title and status; refuses an epic or a linked item
    specs-cli.py create-doc <project-id> <feature-name> <filename>
                                       — Add a document to an existing feature
                                         (<name>.md, or a Visual visuals/<name>.html)
    specs-cli.py rename-feature <project-id> <old-name> <new-name>
                                       — Rename a feature folder and update the service
    specs-cli.py rename-doc <file-path> <new-filename>
                                       — Rename a document file and update the service
    specs-cli.py delete-doc <file-path>
                                       — Delete a document from filesystem and service
    specs-cli.py delete-feature <project-id> <feature-name>
                                       — Delete a feature and all its documents
    specs-cli.py list-features <project-id> [--mine | --responsible EMAIL | --unassigned] [--all]
    specs-cli.py list-features --mine | --responsible EMAIL | --unassigned [--all]
                                       — List features with who is responsible. A filter hides completed
                                         features unless --all; with no project id it sweeps every
                                         configured project in one call
    specs-cli.py list-docs <project-id> <feature-name>
                                       — List all documents in a feature
    specs-cli.py feature-snapshot <project-id> <feature-name> [--json]
                                       — One-call snapshot: feature status, doc statuses, unresolved comment counts
    specs-cli.py backlog [project-id] [--epics|--flat] [--status STATUS] [--priority PRIORITY] [--assignee EMAIL|--unassigned] [--tag TAG ...] [--untagged] [--source widget]
                                       — List backlog items (default: tree view, grouped by epic (E<n>),
                                         then feature, sub-items under their item; then items with no epic.
                                         --epics lists the epics. --assignee and --tag force flat view so
                                         no match is hidden under a filtered-out parent; --tag is repeatable
                                         and OR-ed. A service without real epics groups by parent item)
    specs-cli.py view-backlog <project-id> <item-id-or-#N> [--json]
                                       — Show full details of a single backlog item (description, parent, epic, etc.)
    specs-cli.py backlog-add <project-id> <title> [description] [priority] [--parent <id-or-#N> | --epic E<n>] [--assignee EMAIL] [--tags a,b]
                                       — Create a backlog item; --parent makes it a sub-item of any top-level
                                         item, --epic files it under a real epic.
                                         --tags applies existing tags (create them first with tag-create)
    specs-cli.py backlog-set-parent <project-id> <item-id-or-#N> <parent-id-or-#N|none>
                                       — Make an item a sub-item of a top-level item (or 'none' to clear)
    specs-cli.py epics <project-id> [--all] [--json]
                                       — List the project's epics: number, title, status, owner, feature and
                                         item counts, due date (--all includes archived ones)
    specs-cli.py epic-create <project-id> <title> [--description T] [--status S] [--due YYYY-MM-DD] [--owner EMAIL]
                                       — Create an epic (status: idea|planned|in_progress|completed|archived)
    specs-cli.py epic-set <project-id> <#item | feature-name-or-number> <E<n>|none>
                                       — Put an item or a feature under an epic. An item under a feature or
                                         a parent takes theirs; the service refuses and says what to move
    specs-cli.py epic-promote <project-id> <#item> [--yes]
                                       — Turn an item with sub-items into an epic. Shows the plan; changes
                                         nothing without --yes (internal users only)
    specs-cli.py phase <project-id> [--all] [--json]
                                       — The current phase(s) and their dates; --all lists every phase
    specs-cli.py phase-add <project-id> <name> --start YYYY-MM-DD [--end YYYY-MM-DD] [--color C]
                                       — Add a phase. Phases may overlap; no other phase changes
                                         (colours: blue|teal|violet|amber|red|green|pink|slate; internal users only)
    specs-cli.py phase-update <project-id> <phase> [--name N] [--start D] [--end D | --open-ended] [--color C | --auto-color]
    specs-cli.py phase-delete <project-id> <phase>
                                       — A phase is named by its name or id
    specs-cli.py milestones <project-id> [--json]
                                       — Deadlines and dates by date, with progress and overdue
    specs-cli.py milestone-create <project-id> <name> --date YYYY-MM-DD --kind deadline|date [--description T]
    specs-cli.py milestone-update <project-id> <milestone> [--name N] [--date D] [--kind K] [--description T | --clear-description]
    specs-cli.py milestone-delete <project-id> <milestone>
                                       — Deleting a deadline puts its items back in Unplanned
    specs-cli.py milestone-add <project-id> <deadline> (--epic E3 | --feature <name> | --items 12,15 | --epic-items E3 | --feature-items <name>)
                                       — Plan an epic or a feature itself into a deadline (its items follow),
                                         or put items in one; --epic-items/--feature-items add the open items one by one
    specs-cli.py projects [--json]     — The projects you can reach, with the id every other command takes
    specs-cli.py programmes [--json]   — Programmes: projects that hold member projects (internal users only)
    specs-cli.py programme <programme-id> [--json]
                                       — Members, current phases, milestones with progress and linked overdue
    specs-cli.py project-kind <project-id> programme|project
    specs-cli.py programme-add <programme-id> <project-id>
    specs-cli.py programme-remove <programme-id> <project-id> [--yes]
                                       — Says first how many deadline links go with it; --yes removes
    specs-cli.py milestone-link <programme-id> <deadline> <project-id>:<deadline>
    specs-cli.py milestone-unlink <programme-id> <deadline> <project-id>:<deadline>
                                       — A programme deadline delivered by a member deadline
    specs-cli.py backlog-update <project-id> <item-id-or-#N> [--title T] [--description T] [--priority P] [--status S] [--assignee EMAIL|--unassign]
                                       [--tags a,b | --add-tag T | --remove-tag T | --clear-tags]
                                       [--deployed-stage preview|staging|production --deployed-url U | --clear-deployment]
                                       [--feature NAME|PROJECT/NAME | --clear-feature]
                                       [--milestone <deadline name or id> | --unmilestone]
                                       — Update fields on an existing backlog item.
                                         --tags replaces the set; --add-tag/--remove-tag are repeatable deltas.
                                         --deployed-stage/--deployed-url record where the fix runs (set together)
                                         --feature links the item to the feature it delivers (one per item)
    specs-cli.py --version
                                       — Print the installed plugin version (compare it with the
                                         one the portal changelog names as latest)
    specs-cli.py backlog-depend <project-id> <item-id-or-#N> <blocker-id-or-#N>
                                       — Make an item wait for another. The service sets its status to
                                         blocked, and clears it when the last blocker is done
    specs-cli.py backlog-undepend <project-id> <item-id-or-#N> <blocker-id-or-#N>
                                       — Drop a dependency (restores the status the item had before)
    specs-cli.py backlog-delete <project-id> <item-id-or-#N>
                                       — Soft-delete a backlog item (cascades to children)
    specs-cli.py backlog-comments <project-id> <item-id-or-#N> [--json]
                                       — List comments on a backlog item
    specs-cli.py backlog-comment <project-id> <item-id-or-#N> <body> [--attach image ...]
                                       — Add a comment to a backlog item, with images when given
    specs-cli.py edit-backlog-comment <project-id> <item-id-or-#N> <comment-id> <body> [--attach image ...]
    specs-cli.py delete-backlog-comment <project-id> <item-id-or-#N> <comment-id>
                                       — Delete a backlog comment (author only)
    specs-cli.py restore-backlog <project-id> <item-uuid>
                                       — Restore a soft-deleted backlog item (internal users only)
    specs-cli.py my-daily [--since DATE] [--kind bug|backlog] [--json]
                                       — What was assigned to you recently, across every project you can open
                                         (the daily notification mail's list; default window: since 07:00 on the previous weekday)
    specs-cli.py my-weekly [--json]    — Everything open assigned to you, across every project you can open
                                         (the weekly mail "My current things in Signum")
    specs-cli.py my-work [--person EMAIL] [--json]
                                       — Your own order across projects (or another person's); the first is the Now
    specs-cli.py order-move <project-id> '#N' (--now | --top | --after <project>/#M) [--person EMAIL]
                                       — Move one item in your (or a person's) order
    specs-cli.py bugs [project-id] [--source widget] [--assignee EMAIL|--unassigned] [--tag TAG ...] [--untagged]
                                       — List open bugs for a project (or all configured projects);
                                         --tag is repeatable and OR-ed
    specs-cli.py bug <project-id> <title> <description> [severity] [--attach file ...] [--tags a,b]
                                       — Create a bug
    specs-cli.py view-bug <project-id> <bug-number> [--json] [--images [dir]]
                                       — Show full details of a single bug (description, severity, repro, etc.)
    specs-cli.py bug-report <project-id> --from YYYY-MM-DD --to YYYY-MM-DD [--json]
                                       — Bug SLA report: bugs filed in the period, time to handled,
                                         fixed and done, and what became of each
    specs-cli.py set-bug-status <project-id> <bug-number> <status>
                                       — Change a bug's status (open|triaged|in_progress|ready_for_retest|resolved|closed,
                                         or a shared status: new|acknowledged|planned|in_progress|blocked|ready_for_testing|completed|archived)
    specs-cli.py update-bug <project-id> <bug-number> [--title T] [--description T] [--severity S] [--assignee EMAIL|--unassign]
                                       [--tags a,b | --add-tag T | --remove-tag T | --clear-tags]
                                       [--deployed-stage preview|staging|production --deployed-url U | --clear-deployment]
                                       [--epic E<n> | none]
                                       — Edit a bug's title, description, severity, assignee, tags, deployment info, or epic
    specs-cli.py bug-comments <project-id> <bug-number> [--json]
                                       — List comments on a bug
    specs-cli.py bug-comment <project-id> <bug-number> <body> [--attach image ...]
                                       — Add a comment to a bug, with images when given
    specs-cli.py edit-bug-comment <project-id> <bug-number> <comment-id> <body> [--attach image ...]
                                       — Edit a bug comment, adding images when given (author only). Audited.
    specs-cli.py delete-bug-comment <project-id> <bug-number> <comment-id>
                                       — Delete a bug comment (author only). Hard delete, audited.
    specs-cli.py delete-bug <project-id> <bug-number>
                                       — Soft-delete a bug (internal users only)
    specs-cli.py items [project-id] [--kind implementation,bug,activity] [--state S] [--source widget] [--all] [--json]
                                       — List items of every kind in the project's single number series, with
                                         kind and shared status; open ones unless --all or --state (needs a
                                         Signum with item types)
    specs-cli.py item <project-id> <#N> [--bug] [--json]
                                       — Show one item of any kind; --bug reads N as a bug number. A bug
                                         shows its bug number beside its item number
    specs-cli.py item-kind <project-id> <#N> <implementation|bug|activity> [--bug]
                                       — Change an item's kind (internal users). It keeps its number; its
                                         status moves to the nearest one the new kind has
    specs-cli.py feedback-users <project-id> [--json]
                                       — Feedback users of a project: the credential an app's backend
                                         holds so its users can file bugs and ideas (project admin)
    specs-cli.py feedback-user-create <project-id> <name>
    specs-cli.py feedback-user-update <project-id> <user-ref> [--name N] [--origins a.com,b.com|none] [--per-minute N|default] [--per-hour N|default]
    specs-cli.py feedback-user-delete <project-id> <user-ref>
                                       — Revokes every key; the reports it filed stay
    specs-cli.py feedback-key-create <project-id> <user-ref> [--label L]
                                       — Prints the key once; store it in the app's backend, never in a page
    specs-cli.py feedback-key-revoke <project-id> <user-ref> <key-id-or-prefix>
    specs-cli.py tags <project-id> [--json]
                                       — List a project's tags with how many items wear each one
    specs-cli.py tag-create <project-id> <name> [--color C] [--description D] [--force]
                                       — Create a tag. Refuses (exit 2) and lists close matches when a
                                         similar tag already exists; --force creates it anyway
    specs-cli.py tag-update <project-id> <tag> [--name N] [--color C] [--description D] [--force]
                                       — Rename, recolour, or re-describe a tag. Assignments are kept
    specs-cli.py tag-delete <project-id> <tag> [--force]
                                       — Delete a tag. A tag in use needs --force, which detaches it everywhere
    specs-cli.py comments <file-path>  — List comments on a spec document
    specs-cli.py comment <file-path> <body> [--inline --anchor <text>] [--attach image ...]
                                       — Add a comment to a spec document
    specs-cli.py resolve-comment <comment-id> — Resolve a comment
    specs-cli.py edit-comment <comment-id> <body> [--attach image ...]
                                       — Edit a spec-doc comment (author only). Audited.
    specs-cli.py delete-comment <comment-id>
                                       — Delete a spec-doc comment (author only). Hard delete, audited.
    specs-cli.py reviews <file-path>   — List reviews on a spec document
    specs-cli.py review <file-path> <verdict> [body]
                                       — Submit a review (approved|changes_requested)
    specs-cli.py versions <file-path>  — List version history
    specs-cli.py save <file-path> <summary> [--source <source>]
                                       — Save current file as a named version
    specs-cli.py service-status        — Check Signum health
    specs-cli.py post-tool-use         — Hook: read tool use JSON from stdin, push if spec
    specs-cli.py attach <file-path> [<project-id>/<feature-name>]
                                       — Upload a binary file as an attachment to a feature
                                         (if no feature id given, inferred from file path)
    specs-cli.py attach <file-path> --bug <project-id> <bug-#N>
                                       — Attach a file to an existing bug (post-creation)
    specs-cli.py attach <file-path> --backlog <project-id> <backlog-#N>
                                       — Attach a file to a backlog item
    specs-cli.py list-attachments <feature|bug|backlog> <entity-uuid> [--json]
                                       — List attachments on an entity
    specs-cli.py download-attachment <attachment-id> <out-path>
                                       — Download an attachment by id (out_path may be a dir or file)
    specs-cli.py delete-attachment <attachment-id>
                                       — Delete an attachment by id
    specs-cli.py --help                — Show this help
"""

import hashlib
import io
import json
import base64
import binascii
import os
import random
import re
import shutil
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

# Add scripts dir to path for sibling imports
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS_DIR)

import auth
import config
import conflict_store
import draft_store
import office_content


# ---------------------------------------------------------------------------
# Frontmatter helpers
# ---------------------------------------------------------------------------

# Tolerant: optional BOM, \r\n or \n, optional trailing whitespace on delimiter lines
FM_PATTERN = re.compile(
    r"^\ufeff?"           # optional BOM
    r"---[ \t]*\r?\n"     # opening ---
    r"(.*?)\r?\n"         # frontmatter body (lazy)
    r"---[ \t]*\r?\n?",   # closing ---
    re.DOTALL,
)

# A mockup (`mockups/<name>.html`) carries the same YAML block inside an HTML
# comment, so a browser shows nothing of it:
#   <!--
#   ---
#   spec_doc_id: …
#   ---
#   -->
HTML_FM_PATTERN = re.compile(
    r"^﻿?"           # optional BOM
    r"<!--[ \t]*\r?\n"    # opening comment
    r"---[ \t]*\r?\n"     # opening ---
    r"(.*?)\r?\n"         # frontmatter body (lazy)
    r"---[ \t]*\r?\n"     # closing ---
    r"-->[ \t]*\r?\n?",   # closing comment
    re.DOTALL,
)

# A Visual's filename (spec 067): `visuals/<name>.html`, relative to its
# feature folder, or to the project's specs folder for a Visual with no
# feature. Spec 062 called them mockups and kept them under `mockups/`; a
# service from before spec 067 still names them so, and the sync reads both.
VISUAL_FILENAME = re.compile(r"^visuals/[a-z0-9][a-z0-9._-]*\.html$")
LEGACY_MOCKUP_FILENAME = re.compile(r"^mockups/[a-z0-9][a-z0-9._-]*\.html$")
VISUAL_FOLDERS = ("visuals", "mockups")
# Spec 062's name, kept for callers and tests that still use it.
MOCKUP_FILENAME = LEGACY_MOCKUP_FILENAME


def is_html_doc(path):
    """True when `path` is a file whose sync header lives in an HTML comment."""
    return bool(path) and path.lower().endswith(".html")


def is_visual_path(path):
    """True for `<anything>/visuals/<name>.html` (or the older `mockups/`), the only HTML a spec tree syncs."""
    if not path or not path.endswith(".html"):
        return False
    return os.path.basename(os.path.dirname(path)) in VISUAL_FOLDERS


# Spec 062's name, kept for callers and tests that still use it.
is_mockup_path = is_visual_path


def _json_or_none(text):
    """A response body as JSON, or None when it is not JSON."""
    try:
        return json.loads(text) if text and str(text).strip() else None
    except (ValueError, TypeError):
        return None


def is_spec_file(path):
    """A file the sync handles: any `.md`, or a Visual under `visuals/` (or `mockups/`)."""
    name = os.path.basename(path)
    if name.startswith("."):
        return False
    return name.endswith(".md") or is_visual_path(path)


def _match_header(content):
    return FM_PATTERN.match(content) or HTML_FM_PATTERN.match(content)


def parse_frontmatter(content):
    """Parse YAML frontmatter. Returns (metadata_dict, body_without_frontmatter).

    Tolerates BOM, \\r\\n line endings, and trailing whitespace on delimiters.
    Reads both the markdown form and the mockup form (the same block inside
    an HTML comment).
    """
    m = _match_header(content)
    if not m:
        return {}, content
    fm_text = m.group(1)
    body = content[m.end():]
    meta = {}
    for line in fm_text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"^([\w_]+)\s*:\s*(.+)$", line)
        if match:
            key = match.group(1)
            val = match.group(2).strip().strip("\"'")
            try:
                val = int(val)
            except (ValueError, TypeError):
                pass
            meta[key] = val
    return meta, body


def render_frontmatter(meta, body, path=None):
    """Render metadata dict and body back into markdown with frontmatter.

    Normalises the join: body always starts with exactly one blank line.
    When `path` is an `.html` file, the block goes inside an HTML comment and
    the body follows on the next line.
    """
    lines = ["---"]
    for k, v in meta.items():
        lines.append(f"{k}: {v}")
    lines.append("---")
    body = body.lstrip("\r\n")
    if is_html_doc(path):
        return "<!--\n" + "\n".join(lines) + "\n-->\n" + body
    # Ensure exactly one blank line between frontmatter and body
    lines.append("")
    return "\n".join(lines) + "\n" + body


def strip_frontmatter(content):
    """Remove any leading frontmatter block(s) from content.

    Handles the case where frontmatter leaked into body (double frontmatter).
    """
    while True:
        m = _match_header(content)
        if not m:
            return content
        content = content[m.end():]


def file_content_hash(content):
    """SHA-256 hash of body content (without frontmatter)."""
    _, body = parse_frontmatter(content)
    return hashlib.sha256(body.strip().encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def signum_client():
    """`<plugin name>/<version>` from this copy's own plugin.json.

    Sent as X-Signum-Client on every call, so the service's API usage page can
    tell which client and version still call which endpoint (at Awolve: Signum
    spec 050). The legacy copy reports its own name.
    """
    return f"{_plugin_name() or SUCCESSOR_PLUGIN}/{_plugin_version()}"


def with_client_header(headers):
    """A copy of `headers` with X-Signum-Client and User-Agent set, unless given."""
    headers = dict(headers or {})
    client = signum_client()
    headers.setdefault("X-Signum-Client", client)
    headers.setdefault("User-Agent", client)
    return headers


def api_request(url, method="GET", headers=None, data=None):
    """Make an HTTP request with transient-failure retries.

    Returns (status_code, response_body_str).

    Retry policy (spec 010 phase 3b):
    - GET: retry on ConnectionError and 502/503/504, up to 3 attempts total.
      Backoff 0.5s → 1s → 2s with ±25% jitter.
    - PUT/POST/PATCH/DELETE: retry on ConnectionError only, once, and only
      if the error happened *before* the request was sent. After the server
      has returned any status code we trust it and do not retry.
    - 409 Conflict and 401 Unauthorized are never retried — they're semantic
      signals the caller needs to handle.
    """
    headers = with_client_header(headers)

    body_bytes = None
    if data is not None:
        if isinstance(data, str):
            body_bytes = data.encode("utf-8")
            headers.setdefault("Content-Type", "text/markdown; charset=utf-8")
        elif isinstance(data, dict):
            body_bytes = json.dumps(data).encode("utf-8")
            headers.setdefault("Content-Type", "application/json")
        else:
            # Fail loud: a non-None data of any other type (e.g. pre-encoded
            # bytes) would otherwise leave body_bytes=None and silently send an
            # empty body — the trap behind the 0.17.2 backlog-comment bug. Pass
            # a dict (JSON) or str (markdown); use data=None for a body-less POST.
            raise TypeError(
                f"api_request: unsupported data type {type(data).__name__}; "
                "pass a dict (JSON), str (markdown), or None (no body)"
            )

    is_get = method.upper() == "GET"
    max_attempts = 3 if is_get else 2
    backoff_base = 0.5

    last_exc: Exception | None = None
    for attempt in range(max_attempts):
        req = urllib.request.Request(url, data=body_bytes, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8")
            except Exception:
                pass
            # Only retry GETs on 502/503/504, and only if attempts remain.
            if is_get and e.code in (502, 503, 504) and attempt + 1 < max_attempts:
                _sleep_with_jitter(backoff_base * (2 ** attempt))
                continue
            return e.code, body
        except urllib.error.URLError as e:
            last_exc = ConnectionError(f"Network error: {e.reason}")
            # URLError before we got any response — safe to retry for both
            # GET and mutating methods (the request was never accepted).
            if attempt + 1 < max_attempts:
                _sleep_with_jitter(backoff_base * (2 ** attempt))
                continue
            raise last_exc from e

    # Unreachable, but keeps mypy happy
    raise last_exc or ConnectionError("Network error (no attempts made)")


def _sleep_with_jitter(base_seconds):
    """Sleep for `base_seconds` ± 25% jitter. Used by the retry backoff."""
    jitter = base_seconds * 0.25
    time.sleep(max(0.05, base_seconds + random.uniform(-jitter, jitter)))


# ---------------------------------------------------------------------------
# Atomic file writes (spec 010 phase 3b)
# ---------------------------------------------------------------------------

def atomic_write(path, content, binary=False):
    """Write `content` to `path` atomically: tempfile → fsync → os.replace.

    Prevents half-written files if the process crashes or the disk fills up
    mid-write. The tempfile is created in the same directory as the target
    so the final `os.replace` is a same-filesystem rename (atomic on POSIX
    and modern Windows).
    """
    d = os.path.dirname(path) or "."
    os.makedirs(d, exist_ok=True)
    mode = "wb" if binary else "w"
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=d)
    try:
        if binary:
            os.close(fd)
            with open(tmp, mode) as f:
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
        else:
            with os.fdopen(fd, mode, encoding="utf-8") as f:
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------
# State file — per-project sync + visit cursors (spec 010 phase 4)
# ---------------------------------------------------------------------------

_STATE_FILENAME = "specs.state.json"
_FULL_SYNC_INTERVAL = timedelta(days=7)


def _state_path(project_root):
    """Return the absolute path to .claude/specs.state.json for a project root."""
    return os.path.join(project_root, ".claude", _STATE_FILENAME)


def state_load(project_root):
    """Load the state file. Returns a dict; empty if missing or corrupt."""
    path = _state_path(project_root)
    if not os.path.isfile(path):
        return {"version": 1, "projects": {}}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "projects" not in data:
            return {"version": 1, "projects": {}}
        return data
    except (OSError, json.JSONDecodeError):
        return {"version": 1, "projects": {}}


def state_save(project_root, state):
    """Persist the state file atomically."""
    path = _state_path(project_root)
    atomic_write(path, json.dumps(state, indent=2, sort_keys=True))


def state_get_project(state, project_id):
    """Get the state record for a project, creating an empty one if missing."""
    projects = state.setdefault("projects", {})
    return projects.setdefault(project_id, {})


def state_update_project(state, project_id, **kwargs):
    """Shallow-merge kwargs into the project's state record."""
    rec = state_get_project(state, project_id)
    rec.update(kwargs)
    return rec


def state_needs_full_sync(project_state):
    """True if the project has never been fully synced or is past the interval."""
    last = project_state.get("last_full_sync")
    if not last:
        return True
    try:
        dt = datetime.fromisoformat(last.replace("Z", "+00:00"))
    except ValueError:
        return True
    return (datetime.now(timezone.utc) - dt) > _FULL_SYNC_INTERVAL


# Trash relocation now lives in conflict_store.trash_move (feature 016): orphans
# move to the per-machine cache, never into the synced specs tree. The legacy
# in-tree implementation (spec 010 phase 3b) was removed here.


# ---------------------------------------------------------------------------
# Doc ID resolution
# ---------------------------------------------------------------------------

def resolve_doc_id(file_path):
    """Resolve a local spec file path to a Signum document ID.

    Returns (cfg, headers, service_url, doc_id, project_id, feature_name, filename).
    Exits on error.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    abs_path = os.path.abspath(file_path)

    # Try frontmatter first
    if os.path.isfile(abs_path):
        try:
            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read(2048)
            meta, _ = parse_frontmatter(content)
            if meta.get("spec_doc_id"):
                proj = config.find_project_for_file(cfg, abs_path)
                project_id = proj["id"] if proj else "unknown"
                return cfg, headers, service_url, meta["spec_doc_id"], project_id, "", os.path.basename(abs_path)
        except (IOError, OSError):
            pass

    # Fall back to API lookup
    proj = config.find_project_for_file(cfg, abs_path)
    if not proj:
        print(f"Signum: {file_path} is not inside any configured specs path", file=sys.stderr)
        sys.exit(1)

    # Extract feature name from path: .../specs/{feature-name}/{filename}
    rel = os.path.relpath(abs_path, proj["path"])
    parts = rel.replace("\\", "/").split("/")
    if len(parts) < 2:
        print(f"Signum: cannot determine feature from path {file_path}", file=sys.stderr)
        sys.exit(1)

    feature_name = parts[0]
    filename = parts[-1]
    feature_id = f"{proj['id']}/{feature_name}"

    import urllib.parse
    encoded_id = urllib.parse.quote(feature_id, safe="")

    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to look up feature — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: feature '{feature_id}' not found (HTTP {status_code})", file=sys.stderr)
        sys.exit(1)

    feature_data = json.loads(body)
    documents = feature_data.get("documents", [])
    for doc in documents:
        if doc.get("filename") == filename:
            return cfg, headers, service_url, doc["id"], proj["id"], feature_name, filename

    print(f"Signum: document '{filename}' not found in feature '{feature_id}'", file=sys.stderr)
    sys.exit(1)


def _init_and_auth():
    """Common init: read config, get auth headers. Returns (cfg, headers, service_url)."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    return cfg, headers, cfg["service_url"]


# ---------------------------------------------------------------------------
# Comments
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Suggestions (Signum spec 065)
#
# A suggestion is a proposed new version of a document that only becomes a
# version when the feature's reviewer accepts it (or merges it). Outside users'
# pushes become suggestions on the service by themselves; anyone can choose to
# suggest with `suggestion create`, from a copy outside the synced folder so
# the synced file (and the auto-push) never carries the proposed text.
# ---------------------------------------------------------------------------

SUGGESTION_USAGE = """Usage:
  specs-cli.py suggestion create <spec-file> <edited-copy> [--note "..."]
  specs-cli.py suggestion list <spec-file> [--all] [--json]
  specs-cli.py suggestion list --to-me|--mine [--json]
  specs-cli.py suggestion show <id> [--out <file>] [--json]
  specs-cli.py suggestion diff <id> [--against base|latest]
  specs-cli.py suggestion update <id> <edited-copy>
  specs-cli.py suggestion withdraw <id>
  specs-cli.py suggestion accept <id> [--merge|--force]
  specs-cli.py suggestion reject <id> [reason]
  specs-cli.py suggestion link <id> <version>"""


def _suggestion_service():
    """(headers, service_url, cfg) or exit. Works without a local config: these commands name what they act on."""
    cfg = config.read_api_config()
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    return headers, cfg["service_url"], cfg


def _suggestion_call(url, headers, what, method="GET", data=None):
    """(status, payload dict/list, raw body). Exits on a network error or 401."""
    try:
        status, body = api_request(url, method=method, headers=headers, data=data)
    except ConnectionError as e:
        print(f"Signum: {what} failed — {e}", file=sys.stderr)
        sys.exit(1)
    if status == 401:
        print("Signum: authentication expired — run /awolve-signum:login", file=sys.stderr)
        sys.exit(1)
    try:
        payload = json.loads(body) if body and body.strip() else {}
    except json.JSONDecodeError:
        payload = {}
    return status, payload, body


def _suggestion_fail(what, status, payload, body):
    msg = payload.get("error") if isinstance(payload, dict) else None
    print(f"Signum: {what} failed (HTTP {status}): {msg or (body or '')[:300]}", file=sys.stderr)
    sys.exit(1)


def inside_synced_specs(cfg, path):
    """True when `path` lies in a configured specs folder (edits there are auto-pushed)."""
    for candidate in {os.path.abspath(path), os.path.realpath(path)}:
        if config.find_project_for_file(cfg, candidate):
            return True
    return False


def _read_copy(cfg, path):
    """The text of an edited copy, without any sync header. Refuses a file in the synced folder."""
    if inside_synced_specs(cfg, path):
        print(
            f"Signum: {path} is inside the synced specs folder, where every edit is pushed as it is. "
            "Copy the document somewhere outside it (your home folder or a temp folder), edit the copy, "
            "and pass the copy's path.",
            file=sys.stderr,
        )
        sys.exit(1)
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except (IOError, OSError) as e:
        print(f"Signum: cannot read {path} — {e}", file=sys.stderr)
        sys.exit(1)
    _, body = parse_frontmatter(text)
    return strip_frontmatter(body).strip()


def suggestion_create(spec_file, copy_path, note=None):
    """Suggest the text of `copy_path` as the next version of `spec_file`."""
    headers, service_url, cfg = _suggestion_service()
    content = _read_copy(cfg, copy_path)
    if not content:
        print(f"Signum: {copy_path} is empty", file=sys.stderr)
        sys.exit(1)
    _, headers, service_url, doc_id, *_ = resolve_doc_id(spec_file)
    try:
        with open(os.path.abspath(spec_file), "r", encoding="utf-8") as f:
            meta, _ = parse_frontmatter(f.read())
    except (IOError, OSError) as e:
        print(f"Signum: cannot read {spec_file} — {e}", file=sys.stderr)
        sys.exit(1)
    base = meta.get("spec_version")
    if not isinstance(base, int):
        print(f"Signum: {spec_file} has no spec_version — pull it first", file=sys.stderr)
        sys.exit(1)
    data = {"content": content, "baseVersion": base}
    if note:
        data["note"] = note
    status, payload, body = _suggestion_call(
        f"{service_url}/api/documents/{doc_id}/suggestions", headers, "suggestion", method="POST", data=data)
    if status == 200 and payload.get("kind") == "unchanged":
        print(f"Signum: {payload.get('message') or 'nothing stored: the text is unchanged.'}")
        return
    if status != 201:
        _suggestion_fail("suggestion", status, payload, body)
    s = payload.get("suggestion") or {}
    print(f"Signum: suggested S{s.get('number')} on v{s.get('baseVersion')} — it waits for the feature's reviewer.")
    print(f"  id:  {s.get('id')}")
    if s.get("url"):
        print(f"  url: {s['url']}")


def _suggestion_line(s, with_doc=False):
    state = s.get("state", "?")
    if state == "accepted" and s.get("acceptedVersion"):
        state = f"accepted as v{s['acceptedVersion']}"
    elif state == "rejected" and s.get("reason"):
        state = f"rejected: {s['reason']}"
    when = (s.get("createdAt") or "")[:10]
    where = f"{s.get('project')}/{s.get('featureId', '').split('/')[-1]}/{s.get('filename')}  " if with_doc else ""
    line = f"S{s.get('number')}  {where}{state}  by {s.get('author')}  on v{s.get('baseVersion')}  {when}  [{s.get('id')}]"
    if s.get("note"):
        line += f"\n      “{s['note']}”"
    return line


def suggestion_list(spec_file=None, scope=None, show_all=False, as_json=False):
    """Suggestions on one document, or the caller's (`mine`) or for the caller to review (`to-me`)."""
    headers, service_url, _ = _suggestion_service()
    if scope:
        query = "to=me" if scope == "to-me" else "by=me"
        status, payload, body = _suggestion_call(f"{service_url}/api/portal/suggestions?{query}", headers, "list")
        if status != 200:
            _suggestion_fail("list", status, payload, body)
        rows = payload.get("items", []) if isinstance(payload, dict) else []
    else:
        _, headers, service_url, doc_id, *_ = resolve_doc_id(spec_file)
        url = f"{service_url}/api/documents/{doc_id}/suggestions" + ("" if show_all else "?state=open")
        status, payload, body = _suggestion_call(url, headers, "list")
        if status != 200:
            _suggestion_fail("list", status, payload, body)
        rows = payload if isinstance(payload, list) else []
    if as_json:
        print(json.dumps(rows, indent=2))
        return
    if not rows:
        print("Signum: no suggestions" + ("" if scope or show_all else " open (--all shows decided ones)"))
        return
    for s in rows:
        print(_suggestion_line(s, with_doc=bool(scope)))


def suggestion_show(sid, out=None, as_json=False):
    """One suggestion: who, which version it was made on, and its text."""
    headers, service_url, _ = _suggestion_service()
    status, s, body = _suggestion_call(f"{service_url}/api/suggestions/{sid}", headers, "show")
    if status != 200:
        _suggestion_fail("show", status, s, body)
    if as_json:
        print(json.dumps(s, indent=2))
        return
    latest = s.get("latestVersion")
    stale = isinstance(latest, int) and latest > s.get("baseVersion", 0)
    print(f"S{s.get('number')} by {s.get('author')} · {s.get('state')} · made on v{s.get('baseVersion')}"
          + (f" · the document is now v{latest} (changed since)" if stale else f" · v{latest} is still the latest"))
    if s.get("note"):
        print(f"note: {s['note']}")
    print(f"id: {s.get('id')}")
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(s.get("content", ""))
        print(f"Signum: suggested text written to {out}")
        return
    print("--- suggested text ---")
    print(s.get("content", ""))


def suggestion_diff(sid, against="base"):
    headers, service_url, _ = _suggestion_service()
    status, payload, body = _suggestion_call(f"{service_url}/api/suggestions/{sid}/diff?against={against}", headers, "diff")
    if status != 200:
        _suggestion_fail("diff", status, payload, body)
    print(payload.get("diff", ""))


def suggestion_act(sid, action, value=None):
    """update / withdraw / accept / reject / link."""
    headers, service_url, cfg = _suggestion_service()
    base = f"{service_url}/api/suggestions/{sid}"
    if action == "update":
        status, payload, body = _suggestion_call(base, headers, "update", "PATCH", {"content": _read_copy(cfg, value)})
        done = "Signum: suggestion updated"
    elif action == "withdraw":
        status, payload, body = _suggestion_call(base, headers, "withdraw", "PATCH", {"state": "withdrawn"})
        done = "Signum: suggestion withdrawn"
    elif action == "accept":
        status, payload, body = _suggestion_call(f"{base}/accept", headers, "accept", "POST",
                                                 {"force": value == "force", "merge": value == "merge"})
        done = f"Signum: accepted as v{payload.get('version') if isinstance(payload, dict) else '?'} — pull to get it"
    elif action == "reject":
        status, payload, body = _suggestion_call(f"{base}/reject", headers, "reject", "POST", {"reason": value or None})
        done = "Signum: suggestion rejected"
    elif action == "link":
        status, payload, body = _suggestion_call(f"{base}/link", headers, "link", "POST", {"version": value})
        done = f"Signum: suggestion linked to v{value}; it shows as accepted"
    else:
        print(SUGGESTION_USAGE, file=sys.stderr)
        sys.exit(1)
    if status != 200:
        _suggestion_fail(action, status, payload, body)
    print(done)


def suggestion_main(args):
    """`specs-cli.py suggestion <sub> ...` — args start after 'suggestion'."""
    if not args or args[0] in ("-h", "--help"):
        print(SUGGESTION_USAGE)
        return
    sub, rest = args[0], args[1:]

    def opt(name):
        if name in rest:
            i = rest.index(name)
            if i + 1 < len(rest):
                val = rest[i + 1]
                del rest[i:i + 2]
                return val
        return None

    def flag(name):
        if name in rest:
            rest.remove(name)
            return True
        return False

    def need(n):
        if len(rest) < n:
            print(SUGGESTION_USAGE, file=sys.stderr)
            sys.exit(1)

    if sub == "create":
        note = opt("--note")
        need(2)
        suggestion_create(rest[0], rest[1], note)
    elif sub == "list":
        as_json = flag("--json")
        show_all = flag("--all")
        scope = "to-me" if flag("--to-me") else "mine" if flag("--mine") else None
        if not scope:
            need(1)
        suggestion_list(rest[0] if rest else None, scope=scope, show_all=show_all, as_json=as_json)
    elif sub == "show":
        out = opt("--out")
        as_json = flag("--json")
        need(1)
        suggestion_show(rest[0], out=out, as_json=as_json)
    elif sub == "diff":
        against = opt("--against") or "base"
        need(1)
        suggestion_diff(rest[0], "latest" if against == "latest" else "base")
    elif sub == "update":
        need(2)
        suggestion_act(rest[0], "update", rest[1])
    elif sub == "withdraw":
        need(1)
        suggestion_act(rest[0], "withdraw")
    elif sub == "accept":
        merge, force = flag("--merge"), flag("--force")
        need(1)
        suggestion_act(rest[0], "accept", "merge" if merge else "force" if force else None)
    elif sub == "reject":
        need(1)
        suggestion_act(rest[0], "reject", " ".join(rest[1:]) or None)
    elif sub == "link":
        need(2)
        try:
            version = int(rest[1].lstrip("vV"))
        except ValueError:
            print(f"Signum: '{rest[1]}' is not a version number", file=sys.stderr)
            sys.exit(1)
        suggestion_act(rest[0], "link", version)
    else:
        print(SUGGESTION_USAGE, file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Drafts (Signum spec 069)
#
# A draft is text beside a document that only its author sees in Signum. The
# author works on a private copy outside the synced folder; `draft create`
# links the copy by writing `signum_draft: <id>` into its header, and from
# then on every Write or Edit of the copy updates the draft (the PostToolUse
# hook), as does a change made by Bash (the Stop hook, through draft_store).
# Sending, publishing or discarding the draft removes the link.
# ---------------------------------------------------------------------------

DRAFT_USAGE = """Usage:
  specs-cli.py draft create <spec-file> <private-copy> [--note "..."]
  specs-cli.py draft list [<spec-file>] [--json]
  specs-cli.py draft show <id> [--out <file>] [--json]
  specs-cli.py draft diff <id> [--against base|latest]
  specs-cli.py draft update <id> <private-copy> [--base <version>]
  specs-cli.py draft send <id> [--note "..."]
  specs-cli.py draft publish <id> [--merge|--force]
  specs-cli.py draft discard <id>"""

DRAFT_HEADER_KEYS = ("signum_draft", "signum_base")

# A draft id is a UUID (letters, digits, dashes). Anything else in a header or on the command line is
# refused: the id goes into an authenticated request's path, and a file's
# header is text anyone could have written.
DRAFT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,63}$")


def valid_draft_id(value):
    return isinstance(value, str) and bool(DRAFT_ID.match(value))


def _draft_url(service_url, draft_id, tail=""):
    return f"{service_url}/api/drafts/{urllib.parse.quote(draft_id, safe='')}{tail}"


def set_draft_header(path, draft_id=None, base=None):
    """Write the draft lines into a copy's header, or remove them (draft_id None). The rest of the file stays."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except (IOError, OSError):
        return False
    meta, body = parse_frontmatter(text)
    for key in DRAFT_HEADER_KEYS:
        meta.pop(key, None)
    if draft_id:
        meta["signum_draft"] = draft_id
        if base is not None:
            meta["signum_base"] = base
    new = render_frontmatter(meta, body, path) if meta else body.lstrip("\r\n")
    if new != text:
        atomic_write(path, new)
    return True


def _draft_of_copy(path):
    """(draft id, base, text) from a copy, or None when it is not linked to a draft."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except (IOError, OSError, UnicodeDecodeError):
        return None
    meta, body = parse_frontmatter(text)
    draft_id = meta.get("signum_draft")
    if not draft_id or not valid_draft_id(str(draft_id)):
        return None
    base = meta.get("signum_base")
    return str(draft_id), base if isinstance(base, int) else None, strip_frontmatter(body).strip()


def _copy_where(draft_id):
    """The linked copy on this machine, if it is still there and still linked."""
    entry = draft_store.get(draft_id) or {}
    path = entry.get("path")
    if path and os.path.isfile(path):
        linked = _draft_of_copy(path)
        if linked and linked[0] == draft_id:
            return path
    return None


def _unlink_copy(draft_id, say=True):
    """Remove the link from the copy (if it is here) and forget it."""
    path = _copy_where(draft_id)
    if path:
        set_draft_header(path, None)
        if say:
            print(f"  {path} no longer updates the draft.")
    draft_store.remove(draft_id)


def _draft_label(d):
    return f"Draft {d.get('number')}" + (f" “{d['note']}”" if d.get("note") else "")


def draft_create(spec_file, copy_path, note=None):
    """Make a draft of `spec_file` from the private copy, and link the copy to it."""
    headers, service_url, cfg = _suggestion_service()
    content = _read_copy(cfg, copy_path)
    if not content:
        print(f"Signum: {copy_path} is empty", file=sys.stderr)
        sys.exit(1)
    _, headers, service_url, doc_id, *_ = resolve_doc_id(spec_file)
    try:
        with open(os.path.abspath(spec_file), "r", encoding="utf-8") as f:
            meta, _ = parse_frontmatter(f.read())
    except (IOError, OSError) as e:
        print(f"Signum: cannot read {spec_file} — {e}", file=sys.stderr)
        sys.exit(1)
    base = meta.get("spec_version")
    if not isinstance(base, int):
        print(f"Signum: {spec_file} has no spec_version — pull it first", file=sys.stderr)
        sys.exit(1)
    data = {"content": content, "baseVersion": base}
    if note:
        data["note"] = note
    status, payload, body = _suggestion_call(f"{service_url}/api/documents/{doc_id}/drafts", headers, "draft", method="POST", data=data)
    if status != 201:
        _suggestion_fail("draft", status, payload, body)
    d = payload.get("draft") or {}
    draft_id = d.get("id")
    set_draft_header(copy_path, draft_id, d.get("baseVersion"))
    draft_store.put(draft_id, copy_path, service_url, draft_store.content_hash(content, d.get("baseVersion")))
    print(f"Signum: made Draft {d.get('number')} on v{d.get('baseVersion')}. Only you can see it.")
    print(f"  Every save of {copy_path} now updates it. Its header changed: read the file again before editing it.")
    print(f"  id:  {draft_id}")
    if payload.get("url"):
        print(f"  url: {payload['url']}")


def draft_list(spec_file=None, as_json=False):
    """Your open drafts on one document, or all of them."""
    headers, service_url, _ = _suggestion_service()
    if spec_file:
        _, headers, service_url, doc_id, *_ = resolve_doc_id(spec_file)
        status, payload, body = _suggestion_call(f"{service_url}/api/documents/{doc_id}/drafts", headers, "list")
        rows = payload if isinstance(payload, list) else []
    else:
        status, payload, body = _suggestion_call(f"{service_url}/api/portal/drafts", headers, "list")
        rows = payload.get("items", []) if isinstance(payload, dict) else []
    if status != 200:
        _suggestion_fail("list", status, payload, body)
    if as_json:
        print(json.dumps(rows, indent=2))
        return
    if not rows:
        print("Signum: you have no open drafts" + (" on this document" if spec_file else ""))
        return
    for d in rows:
        where = "" if spec_file else f"{d.get('project')}/{(d.get('featureId') or '').split('/')[-1] or 'visuals'}/{d.get('filename')}  "
        latest = d.get("latestVersion")
        stale = f", latest is v{latest}" if isinstance(latest, int) and latest > d.get("baseVersion", 0) else ""
        print(f"{_draft_label(d)}  {where}on v{d.get('baseVersion')}{stale}  updated {(d.get('updatedAt') or '')[:16].replace('T', ' ')}  [{d.get('id')}]")
        copy = _copy_where(d.get("id"))
        if copy:
            print(f"      copy: {copy}")


def draft_show(draft_id, out=None, as_json=False):
    """One draft: its state, base, link, the copy on this machine, and its text."""
    headers, service_url, cfg = _suggestion_service()
    status, d, body = _suggestion_call(_draft_url(service_url, draft_id), headers, "show")
    if status != 200:
        _suggestion_fail("show", status, d, body)
    if as_json:
        print(json.dumps({**d, "copy": _copy_where(draft_id)}, indent=2))
        return
    latest = d.get("latestVersion")
    stale = isinstance(latest, int) and latest > d.get("baseVersion", 0)
    print(f"{_draft_label(d)} on {d.get('filename')} · {d.get('state')} · made on v{d.get('baseVersion')}"
          + (f" · the document is now v{latest}" if stale else " · still the latest"))
    print(f"id: {d.get('id')}")
    if d.get("url"):
        print(f"url: {d['url']}")
    copy = _copy_where(draft_id)
    print(f"copy: {copy}" if copy else "copy: none linked on this machine (write one with --out, then `draft update <id> <file>`)")
    if out:
        if inside_synced_specs(cfg, out):
            print(f"Signum: {out} is inside the synced specs folder. Write the copy somewhere outside it.", file=sys.stderr)
            sys.exit(1)
        with open(out, "w", encoding="utf-8") as f:
            f.write(d.get("content", ""))
        print(f"Signum: draft text written to {out}")
        return
    print("--- draft text ---")
    print(d.get("content", ""))


def draft_diff(draft_id, against="base"):
    headers, service_url, _ = _suggestion_service()
    status, payload, body = _suggestion_call(_draft_url(service_url, draft_id, f"/diff?against={against}"), headers, "diff")
    if status != 200:
        _suggestion_fail("diff", status, payload, body)
    print(payload.get("diff", ""))


def draft_update(draft_id, copy_path, base=None):
    """Push a copy by hand, and link it (a moved or new copy). `base` moves the draft's base version."""
    headers, service_url, cfg = _suggestion_service()
    content = _read_copy(cfg, copy_path)
    if not content:
        print(f"Signum: {copy_path} is empty", file=sys.stderr)
        sys.exit(1)
    data = {"content": content}
    if base is not None:
        data["baseVersion"] = base
    status, payload, body = _suggestion_call(_draft_url(service_url, draft_id), headers, "update", method="PUT", data=data)
    if status == 409:
        print(f"Signum: this draft is {payload.get('state', 'finished')}; it takes no more changes. Nothing was linked.", file=sys.stderr)
        sys.exit(1)
    if status != 200:
        _suggestion_fail("update", status, payload, body)
    d = payload.get("draft") or {}
    old = draft_store.get(draft_id) or {}
    if old.get("path") and os.path.abspath(old["path"]) != os.path.abspath(copy_path) and os.path.isfile(old["path"]):
        linked = _draft_of_copy(old["path"])
        if linked and linked[0] == draft_id:
            set_draft_header(old["path"], None)
    set_draft_header(copy_path, draft_id, d.get("baseVersion"))
    draft_store.put(draft_id, copy_path, service_url, draft_store.content_hash(content, d.get("baseVersion")))
    what = "updated" if payload.get("changed") else "already up to date"
    print(f"Signum: Draft {d.get('number')} {what} (on v{d.get('baseVersion')}); {copy_path} updates it from now on.")


def draft_finish(draft_id, action, value=None):
    """send / publish / discard. Each ends the draft and unlinks its copy."""
    headers, service_url, _ = _suggestion_service()
    base = _draft_url(service_url, draft_id)
    if action == "send":
        status, payload, body = _suggestion_call(f"{base}/send", headers, "send", "POST", {"note": value} if value is not None else {})
    elif action == "publish":
        status, payload, body = _suggestion_call(f"{base}/publish", headers, "publish", "POST", {"force": value == "force", "merge": value == "merge"})
    elif action == "discard":
        status, payload, body = _suggestion_call(f"{base}/discard", headers, "discard", "POST", {})
    else:
        print(DRAFT_USAGE, file=sys.stderr)
        sys.exit(1)
    if status == 200 and isinstance(payload, dict) and payload.get("kind") == "unchanged":
        print(f"Signum: {payload.get('message') or 'nothing changed; it stays a draft.'}")
        return
    if status not in (200, 201):
        _suggestion_fail(action, status, payload, body)
    if action == "send":
        s = payload.get("suggestion") or {}
        print(f"Signum: sent as suggestion S{s.get('number')} on v{s.get('baseVersion')}. The feature's reviewer decides.")
        if s.get("url"):
            print(f"  url: {s['url']}")
    elif action == "publish":
        print(f"Signum: published as v{payload.get('version')}" + (" (merged with the newer version)" if payload.get("merged") else "") + ". Pull to get it.")
    else:
        print("Signum: draft discarded.")
    _unlink_copy(draft_id)


def push_draft_copy(path):
    """The hooks' push: send a linked copy's text to its draft when it changed. Never raises or exits."""
    try:
        linked = _draft_of_copy(path)
        if not linked:
            return
        draft_id, base, content = linked
        if not content:
            return
        abs_path = os.path.abspath(path)
        entry = draft_store.get(draft_id) or {}
        service_url = entry.get("service_url") or config.read_api_config()["service_url"]
        pushed = draft_store.content_hash(content, base)
        if entry.get("hash") == pushed and entry.get("path") == abs_path:
            return
        headers = auth.get_headers()
        if not headers:
            print("Signum: draft not updated — not authenticated. Run /awolve-signum:login.", file=sys.stderr)
            return
        data = {"content": content}
        if base is not None:
            data["baseVersion"] = base
        name = os.path.basename(path)
        try:
            status, body = api_request(_draft_url(service_url, draft_id), method="PUT", headers=headers, data=data)
        except ConnectionError as e:
            print(f"Signum: draft not updated from {name} — {e}. It is tried again when the turn ends.", file=sys.stderr)
            return
        payload = _json_or_none(body)
        payload = payload if isinstance(payload, dict) else {}
        if status == 200:
            draft_store.put(draft_id, abs_path, service_url, pushed)
            if payload.get("changed"):
                print(f"Signum: updated your draft from {name} (only you can see it)")
        elif status == 409:
            set_draft_header(abs_path, None)
            draft_store.remove(draft_id)
            print(f"Signum: the draft behind {name} is {payload.get('state', 'finished')}; this copy no longer updates it.")
        elif status == 404:
            # Drafts are never deleted: a 404 is another login, another service,
            # or lost project access, which may come back. Keep the link.
            draft_store.mark_missed(draft_id, abs_path, service_url)
            print(f"Signum: no draft {draft_id} for this login at {service_url}; {name} keeps its link. Check /awolve-signum:status.", file=sys.stderr)
        elif status == 401:
            print("Signum: draft not updated — authentication expired. Run /awolve-signum:login.", file=sys.stderr)
        else:
            print(f"Signum: draft not updated from {name} (HTTP {status}): {payload.get('error') or (body or '')[:200]}", file=sys.stderr)
    except Exception as e:  # a hook never stops Claude
        print(f"Signum: draft not updated — {e}", file=sys.stderr)


def maybe_push_draft(file_path):
    """PostToolUse: True when the file is a linked draft copy (pushed), False to go on as before."""
    if not file_path or not file_path.lower().endswith((".md", ".html")):
        return False
    abs_path = os.path.abspath(file_path)
    if not os.path.isfile(abs_path):
        return False
    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            meta, _ = parse_frontmatter(f.read(2048))
    except (IOError, OSError, UnicodeDecodeError):
        return False
    if not meta.get("signum_draft") or not valid_draft_id(str(meta.get("signum_draft"))):
        return False
    cfg = config.read_config()
    if cfg and config.find_project_for_file(cfg, abs_path):
        return False  # a synced spec file is never a draft copy; the spec push drops these lines
    push_draft_copy(abs_path)
    return True


def sweep_draft_copies():
    """Stop hook: push linked copies changed by anything but Write or Edit. Never raises."""
    try:
        entries = draft_store.load()
        if not entries:
            return
        current = config.read_api_config()["service_url"]
        for draft_id, entry in entries.items():
            if entry.get("service_url") and entry["service_url"] != current:
                continue
            if draft_store.recently_missed(entry):
                continue  # the service did not know it a moment ago; a save, or a later turn, tries again
            if _copy_where(draft_id):
                push_draft_copy(entry["path"])
    except Exception as e:
        print(f"Signum: draft sweep failed — {e}", file=sys.stderr)


def draft_main(args):
    """`specs-cli.py draft <sub> ...` — args start after 'draft'."""
    if not args or args[0] in ("-h", "--help"):
        print(DRAFT_USAGE)
        return
    sub, rest = args[0], args[1:]

    def opt(name):
        if name in rest:
            i = rest.index(name)
            if i + 1 < len(rest):
                val = rest[i + 1]
                del rest[i:i + 2]
                return val
        return None

    def flag(name):
        if name in rest:
            rest.remove(name)
            return True
        return False

    def need(n):
        if len(rest) < n:
            print(DRAFT_USAGE, file=sys.stderr)
            sys.exit(1)

    def need_id(n):
        need(n)
        if not valid_draft_id(rest[0]):
            print(f"Signum: '{rest[0]}' is not a draft id (see `draft list`)", file=sys.stderr)
            sys.exit(1)

    if sub == "create":
        note = opt("--note")
        need(2)
        draft_create(rest[0], rest[1], note)
    elif sub == "list":
        as_json = flag("--json")
        draft_list(rest[0] if rest else None, as_json=as_json)
    elif sub == "show":
        out = opt("--out")
        as_json = flag("--json")
        need_id(1)
        draft_show(rest[0], out=out, as_json=as_json)
    elif sub == "diff":
        against = opt("--against") or "base"
        need_id(1)
        draft_diff(rest[0], "latest" if against == "latest" else "base")
    elif sub == "update":
        base = opt("--base")
        need_id(2)
        if base is not None:
            try:
                base = int(base.lstrip("vV"))
            except ValueError:
                print(f"Signum: '{base}' is not a version number", file=sys.stderr)
                sys.exit(1)
        draft_update(rest[0], rest[1], base)
    elif sub == "send":
        note = opt("--note")
        need_id(1)
        draft_finish(rest[0], "send", note)
    elif sub == "publish":
        merge, force = flag("--merge"), flag("--force")
        need_id(1)
        draft_finish(rest[0], "publish", "merge" if merge else "force" if force else None)
    elif sub == "discard":
        need_id(1)
        draft_finish(rest[0], "discard")
    else:
        print(DRAFT_USAGE, file=sys.stderr)
        sys.exit(1)


def list_comments(file_path, as_json=False):
    """List comments on a spec document."""
    _, headers, service_url, doc_id, *_ = resolve_doc_id(file_path)

    try:
        status_code, body = api_request(
            f"{service_url}/api/documents/{doc_id}/comments",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to fetch comments — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: failed to fetch comments (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    comments = json.loads(body)

    if as_json:
        print(json.dumps(comments, indent=2))
        return

    unresolved = [c for c in comments if not c.get("resolved")]
    resolved = [c for c in comments if c.get("resolved")]

    if not comments:
        print("Signum: no comments")
        return

    if unresolved:
        print(f"=== Unresolved ({len(unresolved)}) ===\n")
        for c in unresolved:
            _print_comment(c)

    if resolved:
        print(f"=== Resolved ({len(resolved)}) ===\n")
        for c in resolved:
            _print_comment(c)


def _print_comment(c):
    """Print a single comment."""
    author = c.get("author", "?")
    date = c.get("createdAt", "?")[:10]
    body = c.get("body", "")
    ctype = c.get("type", "thread")
    anchor = c.get("anchorText", "")
    comment_id = c.get("id", "?")

    # A reply to an area comment comes back as type "area" with parentId set
    # and no shape: print it as a reply, not as a new mark.
    is_area_reply = ctype == "area" and c.get("parentId")
    if is_area_reply:
        prefix = "  [reply]"
    else:
        prefix = f"  [{ctype}]" if ctype in ("inline", "area") else "  "
    suffix = f" → re [{c['parentId']}]" if is_area_reply else ""
    print(f"{prefix} {author} ({date}) [{comment_id}]{suffix}")
    if anchor:
        print(f"    anchor: \"{anchor}\"")
    shape = _format_area(c) if ctype == "area" and not is_area_reply else None
    if shape:
        print(f"    {shape}: {body}")
    else:
        print(f"    {body}")
    # The service nests replies under their parent; a reply carries no anchor.
    _print_comment_images(c.get("attachments"))
    for r in c.get("replies") or []:
        print(f"      ↳ {r.get('author', '?')} ({(r.get('createdAt') or '?')[:10]}) [{r.get('id', '?')}]")
        print(f"        {r.get('body', '')}")
        _print_comment_images(r.get("attachments"), indent="        ")
    print()


def _format_area(c):
    """`#3 box (596,118)–(684,170) on v1` for an area comment on a mockup
    (spec 062): design pixels from the page's top-left, so a session can find
    the element at that spot in the HTML. None when the shape is missing."""
    s = c.get("anchorShape")
    if not isinstance(s, dict):
        return None

    def n(v):
        try:
            f = float(v)
        except (TypeError, ValueError):
            return "?"
        return str(int(f)) if f.is_integer() else f"{f:.1f}"

    kind = s.get("kind", "box")
    sep = "→" if kind == "arrow" else "–"
    out = f"{kind} ({n(s.get('x1'))},{n(s.get('y1'))}){sep}({n(s.get('x2'))},{n(s.get('y2'))})"
    if c.get("number") is not None:
        out = f"#{c['number']} {out}"
    if c.get("version") is not None:
        out += f" on v{c['version']}"
    width = s.get("designWidth")
    if width and n(width) != "1280":
        out += f" (design width {n(width)})"
    return out


def add_comment(file_path, body, inline=False, anchor_text=None, images=None):
    """Add a comment to a spec document, with images when given."""
    if not images and not (body or "").strip():
        print("Signum: comment body is required", file=sys.stderr)
        sys.exit(1)
    _, headers, service_url, doc_id, *_ = resolve_doc_id(file_path)

    payload = {"body": body, "type": "inline" if inline else "thread"}
    if inline and anchor_text:
        payload["anchorText"] = anchor_text

    if images:
        fields = {k: v for k, v in payload.items() if k != "body"}
        comment = _send_comment_form(headers, f"{service_url}/api/documents/{doc_id}/comments", "POST", (body or "").strip(), images, fields)
        print(f"Signum: comment added with {len(images)} image(s) — id {comment.get('id', '?')}")
        return

    try:
        status_code, resp = api_request(
            f"{service_url}/api/documents/{doc_id}/comments",
            method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to add comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        print(f"Signum: failed to add comment (HTTP {status_code}): {resp}", file=sys.stderr)
        sys.exit(1)

    print("Signum: comment added")


def resolve_comment(comment_id):
    """Mark a comment as resolved."""
    _, headers, service_url = _init_and_auth()

    try:
        status_code, resp = api_request(
            f"{service_url}/api/comments/{comment_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"resolved": True},
        )
    except ConnectionError as e:
        print(f"Signum: failed to resolve comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        print(f"Signum: failed to resolve comment (HTTP {status_code}): {resp}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment {comment_id} resolved")


def edit_comment(comment_id, body_text, images=None):
    """Edit the body of a spec-doc comment, adding images when given. Author-only on the server."""
    if not images and (not body_text or not body_text.strip()):
        print("Signum: comment body is required", file=sys.stderr)
        sys.exit(1)

    _, headers, service_url = _init_and_auth()

    if images:
        _send_comment_form(headers, f"{service_url}/api/comments/{comment_id}", "PATCH", (body_text or "").strip(), images)
        print(f"Signum: comment {comment_id} edited, {len(images)} image(s) added")
        return

    try:
        status_code, resp = api_request(
            f"{service_url}/api/comments/{comment_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"body": body_text},
        )
    except ConnectionError as e:
        print(f"Signum: failed to edit comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 403:
        print(f"Signum: only the author can edit comment {comment_id}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to edit comment (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment {comment_id} edited")


def delete_comment(comment_id):
    """Delete a spec-doc comment. Author-only on the server. Hard delete."""
    _, headers, service_url = _init_and_auth()

    try:
        status_code, resp = api_request(
            f"{service_url}/api/comments/{comment_id}",
            method="DELETE",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to delete comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 403:
        print(f"Signum: only the author can delete comment {comment_id}", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: comment {comment_id} not found", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 204):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to delete comment (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment {comment_id} deleted")


# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------

def list_reviews(file_path, as_json=False):
    """List reviews on a spec document."""
    _, headers, service_url, doc_id, *_ = resolve_doc_id(file_path)

    try:
        status_code, body = api_request(
            f"{service_url}/api/documents/{doc_id}/reviews",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to fetch reviews — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: failed to fetch reviews (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    reviews = json.loads(body)

    if as_json:
        print(json.dumps(reviews, indent=2))
        return

    if not reviews:
        print("Signum: no reviews")
        return

    for r in reviews:
        author = r.get("author", "?")
        date = r.get("createdAt", "?")[:10]
        verdict = r.get("verdict", "?")
        rbody = r.get("body", "")
        version = r.get("version", "?")
        marker = "+" if verdict == "approved" else "!"
        print(f"  [{marker}] {author} ({date}) — {verdict} (v{version})")
        if rbody:
            print(f"      {rbody}")
        print()


def submit_review(file_path, verdict, body=None):
    """Submit a review on a spec document."""
    _, headers, service_url, doc_id, *_ = resolve_doc_id(file_path)

    if verdict not in ("approved", "changes_requested"):
        print(f"Signum: verdict must be 'approved' or 'changes_requested', got '{verdict}'", file=sys.stderr)
        sys.exit(1)

    payload = {"verdict": verdict}
    if body:
        payload["body"] = body

    try:
        status_code, resp = api_request(
            f"{service_url}/api/documents/{doc_id}/reviews",
            method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to submit review — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        print(f"Signum: failed to submit review (HTTP {status_code}): {resp}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: review submitted — {verdict}")


# ---------------------------------------------------------------------------
# Versions
# ---------------------------------------------------------------------------

def list_versions(file_path, as_json=False):
    """List version history of a spec document."""
    _, headers, service_url, doc_id, *_ = resolve_doc_id(file_path)

    try:
        status_code, body = api_request(
            f"{service_url}/api/documents/{doc_id}/versions",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to fetch versions — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: failed to fetch versions (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    versions = json.loads(body)

    if as_json:
        print(json.dumps(versions, indent=2))
        return

    if not versions:
        print("Signum: no versions")
        return

    for v in versions:
        num = v.get("version", "?")
        author = v.get("author", "?")
        date = v.get("createdAt", "?")[:10]
        summary = v.get("summary", "")
        source = v.get("source", "?")
        print(f"  v{num}  {author} ({date})  [{source}]")
        if summary:
            print(f"    {summary}")
        print()


def save_version(file_path, summary, source="manual"):
    """Save the current file as a new named version in Signum."""
    _, headers, service_url, doc_id, *_ = resolve_doc_id(file_path)

    abs_path = os.path.abspath(file_path)
    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            content = f.read()
    except (IOError, OSError) as e:
        print(f"Signum: cannot read {file_path} — {e}", file=sys.stderr)
        sys.exit(1)

    _, body = parse_frontmatter(content)

    payload = {
        "content": body.strip(),
        "summary": summary,
        "source": source,
    }

    try:
        status_code, resp = api_request(
            f"{service_url}/api/documents/{doc_id}/versions",
            method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to save version — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        print(f"Signum: failed to save version (HTTP {status_code}): {resp}", file=sys.stderr)
        sys.exit(1)

    try:
        resp_data = json.loads(resp)
        version_num = resp_data.get("version", "?")
    except (json.JSONDecodeError, AttributeError):
        version_num = "?"

    print(f"Signum: saved version v{version_num} — {summary}")


# ---------------------------------------------------------------------------
# Service status
# ---------------------------------------------------------------------------

def service_status():
    """Check Signum health."""
    _, headers, service_url = _init_and_auth()

    try:
        status_code, body = api_request(f"{service_url}/api/status", headers=headers)
    except ConnectionError as e:
        print(f"Signum: service unreachable — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: service returned HTTP {status_code}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: service OK")
    try:
        data = json.loads(body)
        for k, v in data.items():
            print(f"  {k}: {v}")
    except json.JSONDecodeError:
        pass


# ---------------------------------------------------------------------------
# Pull (single project)
# ---------------------------------------------------------------------------

def _has_local_drift(path):
    """True when the file was changed since its last sync (its body no longer matches `last_synced_hash`)."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except (IOError, OSError):
        return True
    meta, _ = parse_frontmatter(content)
    synced = meta.get("last_synced_hash")
    return bool(synced) and synced != file_content_hash(content)


def _follow_moved_doc(doc_id, local_path, local_index, specs_path, project_id, quiet=False):
    """Spec 067: a document the service now names elsewhere (a mockup that
    became `visuals/<name>.html`, a Visual moved between features) moves to
    its new local path, keeping its sync header. A file with unsynced edits
    is left where it is: the push sends it first, and a later pull moves it.
    An old copy beside an existing new one (an older plugin pulled both) goes
    to the trash. An emptied `mockups/` or `visuals/` folder is removed.
    Returns True when a file moved or was cleared away.

    `local_index` maps doc id to its local path, or to every local copy
    (`_scan_local_spec_paths`)."""
    found = local_index.get(doc_id)
    copies = found if isinstance(found, list) else ([found] if found else [])
    target = os.path.abspath(local_path)
    others = [p for p in copies if os.path.abspath(p) != target and os.path.isfile(p)]
    changed = False
    for old_path in others:
        if _has_local_drift(old_path):
            if not quiet:
                print(f"Signum: '{old_path}' now lives at '{local_path}' on the service; it has unsynced edits, so it stays until they are pushed", file=sys.stderr)
            continue
        try:
            if os.path.exists(local_path):
                conflict_store.trash_move(project_id, old_path, specs_path)
            else:
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                os.replace(old_path, local_path)
            changed = True
            old_dir = os.path.dirname(old_path)
            if os.path.basename(old_dir) in VISUAL_FOLDERS and os.path.isdir(old_dir) and not os.listdir(old_dir):
                os.rmdir(old_dir)
        except OSError as e:
            if not quiet:
                print(f"Signum: could not move '{old_path}' to '{local_path}' — {e}", file=sys.stderr)
    if changed:
        local_index[doc_id] = [local_path] if isinstance(found, list) else local_path
    return changed


def _scan_local_specs(specs_path):
    """Walk a specs directory and index existing files by spec_doc_id.

    Returns a dict: { doc_id: absolute_path }. Files without a spec_doc_id
    in their frontmatter are skipped — they're either draft specs not yet
    registered with the service, or unrelated markdown.
    """
    return {doc_id: paths[-1] for doc_id, paths in _scan_local_spec_paths(specs_path).items()}


def _scan_local_spec_paths(specs_path):
    """Like `_scan_local_specs`, but every local copy of each doc id:
    { doc_id: [absolute_path, ...] } in walk order (spec 067: a renamed
    Visual may have been pulled to its new path beside its old one)."""
    index = {}
    if not os.path.isdir(specs_path):
        return index
    for root, dirs, files in os.walk(specs_path):
        # Never recurse into the trash
        if ".specs-trash" in dirs:
            dirs.remove(".specs-trash")
        for fname in files:
            fpath = os.path.join(root, fname)
            if not is_spec_file(fpath):
                continue
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read(4096)
            except (IOError, OSError):
                continue
            meta, _ = parse_frontmatter(content)
            doc_id = meta.get("spec_doc_id")
            if doc_id:
                index.setdefault(doc_id, []).append(fpath)
    return index


def _migrate_in_tree_sidecars(specs_path, project_id, quiet=False):
    """Relocate any legacy in-tree `*.remote` sidecars into the conflict store.

    Feature 016: older plugin versions wrote `<doc>.md.remote` beside the local
    doc, inside the synced tree. On the first pull after upgrade we read each
    one, stage it out-of-tree (keyed by its `spec_doc_id`), and delete the
    in-tree file — so OneDrive stops forking it. Best-effort: anything we can't
    parse is left for `cleanup-synced-tree` to remove.

    Returns the number of sidecars migrated.
    """
    if not os.path.isdir(specs_path):
        return 0
    migrated = 0
    for root, dirs, files in os.walk(specs_path):
        if ".specs-trash" in dirs:
            dirs.remove(".specs-trash")
        for fname in files:
            if not fname.endswith(".remote"):
                continue
            sidecar = os.path.join(root, fname)
            try:
                with open(sidecar, "r", encoding="utf-8") as f:
                    remote_text = f.read()
            except (IOError, OSError):
                continue
            meta, _ = parse_frontmatter(remote_text)
            doc_id = meta.get("spec_doc_id")
            local_path = sidecar[: -len(".remote")]  # strip the suffix
            if not doc_id or not conflict_store.ensure_writable():
                continue
            # base_hash = the local doc's last-synced hash at conflict time, if
            # we can still read it; otherwise fall back to the remote hash.
            base_hash = meta.get("last_synced_hash", "")
            try:
                with open(local_path, "r", encoding="utf-8") as f:
                    lmeta, _ = parse_frontmatter(f.read())
                base_hash = lmeta.get("last_synced_hash", base_hash)
            except (IOError, OSError):
                pass
            try:
                conflict_store.stage(
                    doc_id, remote_text,
                    local_path=local_path,
                    project_id=project_id,
                    remote_hash=meta.get("last_synced_hash", ""),
                    base_hash=base_hash,
                )
                os.unlink(sidecar)
                migrated += 1
            except OSError:
                continue
    if migrated and not quiet:
        print(f"Signum: {project_id} — migrated {migrated} in-tree .remote sidecar(s) to the conflict store")
    return migrated


def pull_project(
    project_id,
    specs_path,
    service_url,
    headers,
    state=None,
    delete_mode="trash",
    force_full=False,
    quiet=False,
):
    """Pull specs for a single project.

    Returns a dict with counts and outcomes:
        {
            "synced": int,          # files written (new or updated)
            "unchanged": int,       # hash matched, possibly frontmatter retouched
            "trashed": int,         # local files orphaned by remote deletion
            "conflicts": list[str], # local paths whose remote side was staged out-of-tree
            "skipped_errors": int,  # transient failures mid-pull
            "cursor": str | None,   # advanced if the manifest returned one
        }

    Parameters (spec 010 phase 3b + 4):
      state        — the loaded state dict (from state_load); mutated in place
                     to record last_sync_cursor and last_full_sync. Pass None
                     to skip state management.
      delete_mode  — "trash" (default), "prune" (hard delete), or "keep"
                     (leave orphans alone)
      force_full   — bypass delta sync and always fetch the full manifest
    """
    report = {
        "synced": 0,
        "unchanged": 0,
        "trashed": 0,
        "conflicts": [],
        "skipped_errors": 0,
        "cursor": None,
    }

    # Spec 067: `visuals=1` asks for Visuals with no feature too (entries with
    # `feature: null`); a service from before spec 067 ignores it.
    manifest_url = f"{service_url}/api/sync/projects/{project_id}/manifest?visuals=1"
    try:
        status, body = api_request(manifest_url, headers=headers)
    except ConnectionError as e:
        if not quiet:
            print(f"Signum: pull failed for '{project_id}' — {e}", file=sys.stderr)
        return report

    if status == 401:
        if not quiet:
            print("Signum: authentication expired — run /awolve-signum:login", file=sys.stderr)
        return report
    if status == 404:
        if not quiet:
            print(f"Signum: project '{project_id}' not found", file=sys.stderr)
        return report
    if status != 200:
        if not quiet:
            print(f"Signum: manifest failed for '{project_id}' (HTTP {status})", file=sys.stderr)
        return report

    manifest = json.loads(body)
    documents = manifest.get("documents", [])
    remote_attachments = manifest.get("attachments", [])
    manifest_cursor = manifest.get("cursor")

    os.makedirs(specs_path, exist_ok=True)

    # Feature 016: relocate any legacy in-tree `.remote` sidecars before we
    # process docs, then pre-load the set of staged conflicts so the self-heal
    # below (clear-on-reconcile) costs no I/O for the common no-conflict doc.
    _migrate_in_tree_sidecars(specs_path, project_id, quiet=quiet)
    staged_conflicts = conflict_store.staged_ids()

    # Index remote doc ids so we can find local orphans at the end.
    remote_doc_ids = {doc["id"] for doc in documents}
    # Spec 067: where each document lives locally today, to follow renames.
    moved_index = _scan_local_spec_paths(specs_path)

    for doc in documents:
        doc_id = doc["id"]
        feature_name = doc.get("feature", "general")
        filename = doc.get("filename", f"{doc_id}.md")
        remote_hash = doc.get("content_hash", "")
        version = doc.get("version", 1)
        feature_status = doc.get("feature_status", "")
        doc_status = doc.get("doc_status", "")
        source_url = doc.get("source_url", "")

        # Spec 067: a Visual with no feature (`feature: null`) lives at
        # `<specs>/visuals/<name>.html`, beside the feature folders.
        local_dir = specs_path if feature_name is None else os.path.join(specs_path, feature_name)
        local_path = os.path.join(local_dir, filename)
        if _follow_moved_doc(doc_id, local_path, moved_index, specs_path, project_id, quiet=quiet):
            report["moved"] = report.get("moved", 0) + 1

        # ---- Hash-match fast path ----
        if os.path.isfile(local_path):
            try:
                with open(local_path, "r", encoding="utf-8") as f:
                    local_content = f.read()
                local_hash = file_content_hash(local_content)
                if local_hash == remote_hash:
                    # Content matches — update frontmatter if version/status drifted
                    local_meta, local_body = parse_frontmatter(local_content)
                    if (local_meta.get("spec_version") != version or
                        local_meta.get("feature_status", "") != feature_status or
                        local_meta.get("doc_status", "") != doc_status or
                        local_meta.get("last_synced_hash") != remote_hash):
                        local_meta["spec_version"] = version
                        local_meta["last_synced_hash"] = remote_hash
                        if feature_status:
                            local_meta["feature_status"] = feature_status
                        if doc_status:
                            local_meta["doc_status"] = doc_status
                        atomic_write(local_path, render_frontmatter(local_meta, local_body, local_path))
                    # Self-heal: local now matches remote, so any previously
                    # staged conflict for this doc is reconciled — clear it.
                    if doc_id in staged_conflicts:
                        conflict_store.clear(doc_id)
                    report["unchanged"] += 1
                    continue

                # ---- Hash mismatch: check for local drift before overwriting ----
                local_meta, _ = parse_frontmatter(local_content)
                last_synced_hash = local_meta.get("last_synced_hash")
                if last_synced_hash and last_synced_hash != local_hash:
                    # Local was modified since last sync AND remote has also
                    # changed. Feature 016: stage the remote side OUT OF TREE
                    # (in the per-machine cache, keyed by doc_id), leave local
                    # alone, report the conflict. We never write beside the
                    # local doc — that is what OneDrive forks across machines.
                    content_url = f"{service_url}/api/sync/documents/{doc_id}/content"
                    try:
                        dl_status, dl_body = api_request(content_url, headers=headers)
                    except ConnectionError:
                        report["skipped_errors"] += 1
                        continue
                    if dl_status != 200:
                        report["skipped_errors"] += 1
                        continue
                    sidecar_meta = {
                        "spec_version": version,
                        "spec_doc_id": doc_id,
                        "last_synced_hash": remote_hash,
                    }
                    if feature_status:
                        sidecar_meta["feature_status"] = feature_status
                    if doc_status:
                        sidecar_meta["doc_status"] = doc_status
                    if source_url:
                        sidecar_meta["source"] = source_url
                    remote_text = render_frontmatter(sidecar_meta, dl_body, local_path)
                    if conflict_store.ensure_writable():
                        try:
                            conflict_store.stage(
                                doc_id, remote_text,
                                local_path=local_path,
                                project_id=project_id,
                                remote_hash=remote_hash,
                                base_hash=last_synced_hash,
                            )
                            staged_conflicts.add(doc_id)
                        except OSError:
                            # Cache write failed — never fall back to an
                            # in-tree write; just report the conflict.
                            report["conflict_unstaged"] = report.get("conflict_unstaged", 0) + 1
                    else:
                        report["conflict_unstaged"] = report.get("conflict_unstaged", 0) + 1
                    report["conflicts"].append(local_path)
                    continue
            except (IOError, OSError):
                pass

        # ---- Download + write (new file or remote-newer, no local drift) ----
        content_url = f"{service_url}/api/sync/documents/{doc_id}/content"
        try:
            dl_status, dl_body = api_request(content_url, headers=headers)
        except ConnectionError:
            report["skipped_errors"] += 1
            continue

        if dl_status != 200:
            report["skipped_errors"] += 1
            continue

        # No wall-clock timestamp in the file: every machine that pulls this
        # version must write the same bytes, or OneDrive forks the file into
        # `<name>-<Machine>.md` conflict copies.
        meta = {
            "spec_version": version,
            "spec_doc_id": doc_id,
            "last_synced_hash": remote_hash,
        }
        if feature_status:
            meta["feature_status"] = feature_status
        if doc_status:
            meta["doc_status"] = doc_status
        if source_url:
            meta["source"] = source_url

        atomic_write(local_path, render_frontmatter(meta, dl_body, local_path))
        # Self-heal: we just wrote remote over local, so any staged conflict
        # for this doc is now reconciled — clear it.
        if doc_id in staged_conflicts:
            conflict_store.clear(doc_id)
        report["synced"] += 1

    # ---- Binary attachments ----
    for att in remote_attachments:
        att_id = att.get("id")
        feature_name = att.get("feature")
        filename = att.get("filename")
        size = att.get("size_bytes", 0)
        if not att_id or not feature_name or not filename:
            continue

        local_dir = os.path.join(specs_path, feature_name)
        local_path = os.path.join(local_dir, filename)

        if os.path.isfile(local_path):
            try:
                if os.path.getsize(local_path) == size:
                    report["unchanged"] += 1
                    continue
            except OSError:
                pass
            # SharePoint changes the size of an Office file it stores, so the
            # check above never passes for one in a synced folder.
            if conflict_store.attachment_verified(local_path, att_id, att.get("updated_at")):
                report["unchanged"] += 1
                continue

        dl_url = f"{service_url}/api/sync/attachments/{att_id}"
        try:
            req = urllib.request.Request(dl_url, headers=with_client_header(headers), method="GET")
            with urllib.request.urlopen(req, timeout=60) as resp:
                content = resp.read()
        except (urllib.error.HTTPError, urllib.error.URLError, ConnectionError) as e:
            if not quiet:
                print(f"Signum: attachment download failed for '{filename}' — {e}", file=sys.stderr)
            report["skipped_errors"] += 1
            continue

        # The same document with SharePoint's metadata in it is left alone.
        # Writing it again on every pull, from every machine, is what made
        # OneDrive fork it into `<name>-<Machine>` copies.
        if office_content.is_office(filename) and os.path.isfile(local_path):
            try:
                before = os.stat(local_path)
                with open(local_path, "rb") as f:
                    local_bytes = f.read()
            except OSError:
                local_bytes = b""
            if office_content.same_content(content, local_bytes):
                conflict_store.attachment_remember(local_path, att_id, att.get("updated_at"), before)
                report["unchanged"] += 1
                continue

        try:
            atomic_write(local_path, content, binary=True)
            report["synced"] += 1
        except OSError as e:
            if not quiet:
                print(f"Signum: failed to write attachment '{local_path}' — {e}", file=sys.stderr)
            report["skipped_errors"] += 1
            continue

    # ---- Deletion handling: trash / prune / keep ----
    if delete_mode != "keep":
        local_index = _scan_local_specs(specs_path)
        for doc_id, local_path in local_index.items():
            if doc_id in remote_doc_ids:
                continue
            # Orphan — not in remote manifest
            try:
                if delete_mode == "prune":
                    os.unlink(local_path)
                else:
                    # Feature 016: trash lands in the per-machine cache, never
                    # in the synced tree.
                    conflict_store.trash_move(project_id, local_path, specs_path)
                report["trashed"] += 1
            except OSError as e:
                if not quiet:
                    print(f"Signum: could not {delete_mode} orphan '{local_path}' — {e}", file=sys.stderr)

    # ---- Advance sync cursor + full-sync timestamp ----
    if manifest_cursor:
        report["cursor"] = manifest_cursor
        if state is not None:
            now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            state_update_project(
                state,
                project_id,
                last_sync_cursor=manifest_cursor,
                last_full_sync=now_iso,
                last_pulled_at=now_iso,
            )

    return report


# ---------------------------------------------------------------------------
# Pull (all projects)
# ---------------------------------------------------------------------------

def pull(project_filter=None, quiet=False, delete_mode="trash", force_full=False):
    """Pull specs for all configured projects (or a specific one)."""
    cfg = config.read_config()
    if not cfg:
        if not quiet:
            print(config.NO_CONFIG_HELP, file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        if not quiet:
            print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = cfg["projects"]
    project_root = cfg["project_root"]

    if project_filter:
        projects = [p for p in projects if p["id"] == project_filter]
        if not projects:
            print(f"Signum: project '{project_filter}' not in config", file=sys.stderr)
            sys.exit(1)

    # Load the sync state file once; pull_project mutates it per project.
    state = state_load(project_root)

    total_synced = 0
    total_unchanged = 0
    total_trashed = 0
    total_conflicts = []
    total_errors = 0

    for proj in projects:
        report = pull_project(
            proj["id"], proj["path"], service_url, headers,
            state=state,
            delete_mode=delete_mode,
            force_full=force_full,
            quiet=quiet,
        )
        total_synced += report["synced"]
        total_unchanged += report["unchanged"]
        total_trashed += report["trashed"]
        total_conflicts.extend(report["conflicts"])
        total_errors += report["skipped_errors"]

        if not quiet:
            parts = []
            if report["synced"]:
                parts.append(f"{report['synced']} updated")
            if report["unchanged"]:
                parts.append(f"{report['unchanged']} unchanged")
            if report["trashed"]:
                label = "pruned" if delete_mode == "prune" else "trashed"
                parts.append(f"{report['trashed']} {label}")
            if report["conflicts"]:
                parts.append(f"{len(report['conflicts'])} conflict{'s' if len(report['conflicts']) != 1 else ''}")
            if report["skipped_errors"]:
                parts.append(f"{report['skipped_errors']} errors")
            if parts:
                print(f"Signum: {proj['id']} — {', '.join(parts)}")

    # Persist state after all projects processed so partial failures don't
    # leave a stale cursor (we still advance per-project in pull_project).
    try:
        state_save(project_root, state)
    except OSError as e:
        if not quiet:
            print(f"Signum: warning — failed to save state: {e}", file=sys.stderr)

    if not quiet:
        if total_conflicts:
            print()
            print(f"Signum: {len(total_conflicts)} conflict{'s' if len(total_conflicts) != 1 else ''} — local drift + remote change:", file=sys.stderr)
            for path in total_conflicts:
                print(f"  {path}", file=sys.stderr)
            print("  The remote side is staged out-of-tree (nothing written beside your files).", file=sys.stderr)
            print("  Inspect with:  specs-cli.py conflicts", file=sys.stderr)
            print("  Resolve with:  specs-cli.py conflict resolve <doc> --theirs|--mine|--merged <file>", file=sys.stderr)
        if total_synced == 0 and total_unchanged == 0 and total_trashed == 0 and not total_conflicts:
            print(f"Signum: pulled {len(projects)} project(s) — no changes")


# ---------------------------------------------------------------------------
# Log — stream audit events for a project (spec 010 phase 4)
# ---------------------------------------------------------------------------

_ENTITY_BADGES = {
    "feature":        ("feat",   "\033[35m"),
    "document":       ("doc",    "\033[34m"),
    "version":        ("ver",    "\033[32m"),
    "comment":        ("cmt",    "\033[33m"),
    "review":         ("rev",    "\033[95m"),
    "backlog":        ("bklg",   "\033[36m"),
    "bug":            ("bug",    "\033[31m"),
    "bug_comment":    ("bug·c",  "\033[31m"),
    "attachment":     ("att",    "\033[37m"),
    "project":        ("proj",   "\033[96m"),
    "project_access": ("access", "\033[91m"),
    "project_domain": ("domain", "\033[92m"),
    "client":         ("client", "\033[35m"),
    "portal_user":    ("user",   "\033[95m"),
    "api_key":        ("key",    "\033[33m"),
    "auth_token":     ("token",  "\033[33m"),
    "system":         ("sys",    "\033[90m"),
}
_RESET = "\033[0m"
_DIM = "\033[2m"
_BOLD = "\033[1m"


def _parse_since(since_str):
    """Parse '--since' into a duration or absolute date.

    Accepts:
      '7d', '24h', '30m'  — durations relative to now
      '2026-04-01'         — absolute ISO date

    Returns a datetime in UTC, or None if the string can't be parsed.
    """
    if not since_str:
        return None
    s = since_str.strip()
    # Duration: Nd, Nh, Nm, Nw
    m = re.match(r"^(\d+)([smhdw])$", s)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        delta = {
            "s": timedelta(seconds=n),
            "m": timedelta(minutes=n),
            "h": timedelta(hours=n),
            "d": timedelta(days=n),
            "w": timedelta(weeks=n),
        }[unit]
        return datetime.now(timezone.utc) - delta
    # Absolute ISO date/datetime
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def _relative_time(iso_str):
    """Relative time for log display — e.g. '3m ago', '2h ago', '5d ago'."""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    except ValueError:
        return iso_str
    diff = datetime.now(timezone.utc) - dt
    secs = int(diff.total_seconds())
    if secs < 60:
        return "just now"
    if secs < 3600:
        return f"{secs // 60}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    if secs < 86400 * 7:
        return f"{secs // 86400}d ago"
    return dt.strftime("%Y-%m-%d")


def specs_log(
    project_id,
    since=None,
    author=None,
    entity_type=None,
    limit=50,
    as_json=False,
    since_last_visit=False,
    mark_read=False,
):
    """Stream audit events for a project, or for all configured projects when
    project_id is None (`--all`). Events from every project are merged and
    sorted by timestamp so "what happened yesterday" works across the whole
    workspace.
    """
    cfg = config.read_config()
    if not cfg:
        print(config.NO_CONFIG_HELP, file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    # Pick the project list: one specific project, or all configured ones
    if project_id is None:
        projects_to_query = cfg["projects"]
        if not projects_to_query:
            print("Signum: no projects configured", file=sys.stderr)
            sys.exit(1)
    else:
        if not any(p["id"] == project_id for p in cfg["projects"]):
            print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
            sys.exit(1)
        projects_to_query = [p for p in cfg["projects"] if p["id"] == project_id]

    service_url = cfg["service_url"]
    project_root = cfg["project_root"]
    state = state_load(project_root)

    # Build the per-project query params (same for each project except since-cursor)
    base_qs = {"limit": str(min(max(limit, 1), 1000))}

    # Only apply current-user filter for --since-last-visit (matches prior behavior)
    if since_last_visit:
        base_qs["order"] = "asc"  # chronological so we can find the newest event
        current_actor = headers.get("X-Actor") or _current_user_email(headers)
        if current_actor:
            base_qs["actor_not"] = current_actor
    else:
        base_qs["order"] = "desc"

    if author:
        base_qs["actor"] = author
    if entity_type:
        base_qs["entity_type"] = entity_type

    from urllib.parse import urlencode

    # Fetch from every selected project, attach project_id to each event so
    # the display can call it out, and merge.
    all_events = []
    per_project_newest = {}  # project_id → newest event id (for --mark-read)
    errors = []

    for proj in projects_to_query:
        pid = proj["id"]
        qs = dict(base_qs)
        if since_last_visit:
            proj_state = state_get_project(state, pid)
            cursor = proj_state.get("last_visit_cursor")
            if cursor:
                qs["since"] = cursor

        url = f"{service_url}/api/sync/projects/{pid}/changes?{urlencode(qs)}"
        try:
            status, body = api_request(url, headers=headers)
        except ConnectionError as e:
            errors.append(f"{pid}: {e}")
            continue

        if status == 401:
            print("Signum: authentication expired — run /awolve-signum:login", file=sys.stderr)
            sys.exit(1)
        if status != 200:
            errors.append(f"{pid}: HTTP {status}")
            continue

        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            errors.append(f"{pid}: invalid JSON response")
            continue

        project_events = data.get("events", [])
        # Tag each event with its project id so multi-project output can show it
        for ev in project_events:
            ev["_projectId"] = pid
        all_events.extend(project_events)

        if project_events:
            # Record newest id for --mark-read regardless of order direction
            ids = [e["id"] for e in project_events]
            per_project_newest[pid] = max(ids)

    # Client-side --since filter (display convenience; server pages on ids, not timestamps)
    since_dt = _parse_since(since)
    if since_dt:
        all_events = [
            e for e in all_events
            if _parse_iso(e.get("createdAt", "")) and _parse_iso(e["createdAt"]) >= since_dt
        ]

    # Merge: sort by id (ULIDs sort lexicographically by time). Display order
    # matches the per-project order chosen above.
    all_events.sort(key=lambda e: e["id"], reverse=(base_qs["order"] == "desc"))

    # Apply the combined limit after the merge — otherwise "--limit 50 --all"
    # would return up to 50 × N projects events.
    all_events = all_events[: int(base_qs["limit"])]

    if as_json:
        print(json.dumps(all_events, indent=2))
    else:
        multi_project = len(projects_to_query) > 1
        _print_log_events(all_events, since_last_visit=since_last_visit, multi_project=multi_project)

    # --mark-read: advance the visit cursor per project
    if mark_read and per_project_newest:
        for pid, newest_id in per_project_newest.items():
            state_update_project(state, pid, last_visit_cursor=newest_id)
        try:
            state_save(project_root, state)
            if project_id is None:
                print(f"\nSignum: marked {len(per_project_newest)} project(s) read", file=sys.stderr)
            else:
                print(f"\nSignum: marked read up to {per_project_newest[project_id]}", file=sys.stderr)
        except OSError as e:
            print(f"Signum: warning — failed to save state: {e}", file=sys.stderr)

    # Surface per-project errors at the end so they don't drown out successes
    for err in errors:
        print(f"Signum: log skipped {err}", file=sys.stderr)


# A cascade is one operation that changed many records: a feature rename moving its items, a tag delete
# untagging them. On services that log one event per changed record, each of those carries
# metadata.cascadeId, and the operation's own event carries the same value as metadata.cascadeRoot.
# `log` shows the operation as one line with its records under it, as the portal's history does.
_CASCADE_LABEL = {
    "feature.rename": "moved with a feature rename",
    "feature.rekey": "re-keyed with a deleted feature",
    "feature.delete": "deleted with a feature",
    "feature.restore": "restored with a feature",
    "tag.delete": "untagged when a tag was deleted",
    "comment.delete": "deleted with a comment",
    "item.delete": "changed when an item was deleted",
    "milestone.delete": "unplanned when a deadline was deleted",
    "epic.delete": "moved out of a deleted epic",
    "item.promote": "moved by a promotion to epic",
}
_CASCADE_NOUN = {
    "backlog": ("item", "items"), "bug": ("bug", "bugs"), "document": ("document", "documents"),
    "feature": ("feature", "features"), "epic": ("epic", "epics"), "comment": ("reply", "replies"),
}
_CASCADE_SHOWN = 5  # children listed under a cascade line; `--json` has them all


def _cascade_label(children):
    """'3 items untagged when tag 'Legacy' was deleted', for a cascade whose own event is not in the list."""
    counts = {}
    for c in children:
        counts[c["entityType"]] = counts.get(c["entityType"], 0) + 1
    parts = [f"{n} {_CASCADE_NOUN.get(t, (t, t + 's'))[0 if n == 1 else 1]}" for t, n in counts.items()]
    listed = parts[0] if len(parts) <= 1 else f"{', '.join(parts[:-1])} and {parts[-1]}"
    of = (children[0].get("metadata") or {}).get("cascadeOf") or {}
    op = of.get("op", "")
    return f"{listed} {of.get('cause') or _CASCADE_LABEL.get(op) or f'changed by {op}'}"


def _fold_cascades(events):
    """Group a cascade's events into one row, placed where its first event falls in `events`.

    Returns (event, children) pairs. A cascade's row is its operation's own event (the oldest, if it logged
    several; the rest join the children) or None when that event isn't in the list. Ordinary events have
    no children. Events without these keys (older services, older events) pass through unchanged.
    """
    groups, order = {}, []
    for ev in events:
        md = ev.get("metadata") or {}
        key = md.get("cascadeId") or md.get("cascadeRoot")
        if not key:
            order.append(("one", ev))
            continue
        if key not in groups:
            groups[key] = {"heads": [], "children": []}
            order.append(("group", key))
        groups[key]["heads" if not md.get("cascadeId") else "children"].append(ev)
    rows = []
    for kind, val in order:
        if kind == "one":
            rows.append((val, []))
            continue
        g = groups[val]
        heads = sorted(g["heads"], key=lambda e: e["id"])
        children = sorted(heads[1:] + g["children"], key=lambda e: e["id"])
        rows.append((heads[0] if heads else None, children))
    return rows


def _print_log_events(events, since_last_visit=False, multi_project=False):
    """Render log events in human-readable colored output.

    When `multi_project` is True, each row is prefixed with the originating
    project id so a merged cross-project feed stays legible. A cascade is one
    row with the records it changed listed under it (`_fold_cascades`).
    """
    if not events:
        if since_last_visit:
            print("(no new events since your last visit)")
        else:
            print("(no events)")
        return

    # Compute column width for project id so the output stays aligned
    proj_width = 0
    if multi_project:
        proj_width = max((len(ev.get("_projectId", "")) for ev in events), default=0)

    # Group by day
    last_day = None
    for head, children in _fold_cascades(events):
        ev = head
        if ev is None:
            # The operation's own event isn't in this list: a row that names the cause.
            first = children[0]
            of = (first.get("metadata") or {}).get("cascadeOf") or {}
            ev = dict(first, entityType=of.get("entityType") or first["entityType"], summary=_cascade_label(children))
        if children:
            ev = dict(ev, summary=f"{ev['summary']}  {_DIM}(+{len(children)} change{'' if len(children) == 1 else 's'}){_RESET}")
        try:
            dt = datetime.fromisoformat(ev["createdAt"].replace("Z", "+00:00"))
        except ValueError:
            continue
        day = dt.strftime("%Y-%m-%d")
        if day != last_day:
            if last_day is not None:
                print()
            print(f"{_BOLD}{day}{_RESET}")
            last_day = day

        badge_label, badge_color = _ENTITY_BADGES.get(
            ev["entityType"], (ev["entityType"][:6], "\033[37m"),
        )
        time_str = dt.strftime("%H:%M")
        relative = _relative_time(ev["createdAt"])
        proj_prefix = ""
        if multi_project:
            proj_prefix = f"{_DIM}[{ev.get('_projectId', '?'):{proj_width}}]{_RESET}  "
        print(
            f"  {_DIM}{time_str}{_RESET}  "
            f"{proj_prefix}"
            f"{badge_color}{badge_label:>8}{_RESET}  "
            f"{ev['summary']}  "
            f"{_DIM}— {ev['actor']} · {relative}{_RESET}"
        )
        indent = " " * (2 + 5 + 2 + (proj_width + 4 if multi_project else 0) + 8 + 2)
        for child in children[:_CASCADE_SHOWN]:
            print(f"{indent}{_DIM}↳{_RESET} {child['summary']}")
        if len(children) > _CASCADE_SHOWN:
            print(f"{indent}{_DIM}… and {len(children) - _CASCADE_SHOWN} more (--json lists them all){_RESET}")


def _parse_iso(s):
    """Parse an ISO timestamp, returning None on failure."""
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def _current_user_email(headers):
    """Best-effort lookup of the current user's email from the auth state.

    Used by `--since-last-visit` to set actor_not. Falls back to None if we
    can't determine it — in which case the user will see their own events
    in the feed, but nothing breaks.
    """
    try:
        return auth.get_current_user_email()  # type: ignore[attr-defined]
    except AttributeError:
        return None


# ---------------------------------------------------------------------------
# Push
# ---------------------------------------------------------------------------

def _synced_status_fields(service_url, headers, project_id, doc_id):
    """The status frontmatter pull writes for one doc, from the project manifest.

    Returns {} when the manifest cannot be read; the next pull fills the fields in.
    """
    get_headers = {k: v for k, v in headers.items() if k != "Content-Type"}
    try:
        status, body = api_request(
            f"{service_url}/api/sync/projects/{project_id}/manifest?visuals=1", headers=get_headers)
        if status != 200:
            return {}
        docs = json.loads(body).get("documents", [])
    except (ConnectionError, ValueError, AttributeError):
        return {}
    for doc in docs:
        if doc.get("id") == doc_id:
            fields = {}
            if doc.get("feature_status"):
                fields["feature_status"] = doc["feature_status"]
            if doc.get("doc_status"):
                fields["doc_status"] = doc["doc_status"]
            if doc.get("source_url"):
                fields["source"] = doc["source_url"]
            return fields
    return {}


def _suggestion_notice(resp_body):
    """The plain-language line for a push the service kept as a suggestion (HTTP 202)."""
    try:
        data = json.loads(resp_body) if resp_body and resp_body.strip() else {}
    except json.JSONDecodeError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    # The service's notice already names the reviewer and links the suggestion.
    return data.get("notice") or "Your edit was saved as a suggestion, not a new version. The feature's reviewer decides."


def push(file_path, base_version_override=None):
    """Push a single spec file to the service.

    Returns True on success (or a no-op skip — server already has this exact
    content), False on a 409 conflict. `base_version_override` forces the
    base_version sent to the server (used by `conflict resolve --mine/--merged`
    to push the local side over a remote that advanced past the local
    frontmatter's recorded version).
    """
    cfg = config.read_config()
    if not cfg:
        print(config.NO_CONFIG_HELP, file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    abs_path = os.path.abspath(file_path)

    # Find which project this file belongs to
    proj = config.find_project_for_file(cfg, abs_path)
    if not proj:
        print(f"Signum: {file_path} is not inside any configured specs path", file=sys.stderr)
        sys.exit(1)

    # Read file
    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            content = f.read()
    except (IOError, OSError) as e:
        print(f"Signum: cannot read {file_path} — {e}", file=sys.stderr)
        sys.exit(1)

    meta, body = parse_frontmatter(content)
    doc_id = meta.get("spec_doc_id")
    base_version = meta.get("spec_version")

    if not doc_id:
        print(f"Signum: {file_path} has no spec_doc_id — skipping", file=sys.stderr)
        return False

    if base_version_override is not None:
        base_version = base_version_override

    if base_version is None:
        print(f"Signum: {file_path} has no spec_version — skipping", file=sys.stderr)
        return False

    # Safety: strip any leaked frontmatter from body (e.g. double frontmatter)
    body = strip_frontmatter(body)

    # Bug #2: skip push + writeback when body hash matches last_synced_hash.
    # Server already has this exact content; pushing anyway re-runs the
    # frontmatter writeback (atomic_write of tempfile + rename), which OneDrive
    # observes as a write event. Concurrent writers + repeated no-op writes are
    # exactly what produces .remote conflict copies. This skip-on-no-change
    # gate cuts the rate of OneDrive-visible writes to roughly the rate of
    # *real* content changes.
    body_hash = hashlib.sha256(body.strip().encode("utf-8")).hexdigest()
    last_hash = meta.get("last_synced_hash")
    if last_hash and last_hash == body_hash:
        return True

    # Push
    push_url = f"{service_url}/api/sync/documents/{doc_id}/content?base_version={base_version}"
    headers["Content-Type"] = ("text/html" if is_html_doc(abs_path) else "text/markdown") + "; charset=utf-8"

    try:
        status_code, resp_body = api_request(push_url, method="PUT", headers=headers, data=body.strip())
    except ConnectionError as e:
        print(f"Signum: push failed — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        # Spec 067: a Done or Archived Visual takes no new versions.
        locked = _json_or_none(resp_body)
        if isinstance(locked, dict) and locked.get("code") == "visual_locked":
            print(f"Signum: not pushed — {locked.get('error', 'this Visual is locked')}", file=sys.stderr)
            return False
        print(f"Signum: CONFLICT — remote has newer version. Pull first.", file=sys.stderr)
        return False
    if status_code == 401:
        print("Signum: authentication expired — run /awolve-signum:login", file=sys.stderr)
        sys.exit(1)
    if status_code == 202:
        # Spec 065: the service stored the push as a suggestion for the
        # feature's reviewer, not as a version. Say so; the local file keeps
        # its base version, so the next edit updates the same suggestion.
        print(f"Signum: {_suggestion_notice(resp_body)}")
        return True
    if status_code not in (200, 201, 204):
        print(f"Signum: push failed (HTTP {status_code}): {resp_body}", file=sys.stderr)
        sys.exit(1)

    # Update local frontmatter
    try:
        resp_data = json.loads(resp_body) if resp_body.strip() else {}
    except json.JSONDecodeError:
        resp_data = {}

    new_version = resp_data.get("version", base_version + 1)
    meta["spec_version"] = new_version
    # Spec 069: a synced file never carries a draft link, even when a private
    # copy was moved over it; the folder is shared and the id is personal.
    for key in DRAFT_HEADER_KEYS:
        meta.pop(key, None)
    # Drop the legacy wall-clock field (see pull): it made every machine's
    # copy differ and OneDrive fork the file.
    meta.pop("last_synced", None)
    # Record the body hash we just pushed so future pulls can detect local
    # drift correctly. Without this, a subsequent manual edit would look
    # indistinguishable from an unmodified synced file.
    meta["last_synced_hash"] = hashlib.sha256(body.strip().encode("utf-8")).hexdigest()
    # Write the status fields pull would write, so the next pull on any other
    # machine finds nothing to change. Otherwise the first teammate to start a
    # session rewrites the frontmatter and the file host shows them as the
    # last editor of a document they never opened.
    meta.update(_synced_status_fields(service_url, headers, proj["id"], doc_id))

    atomic_write(abs_path, render_frontmatter(meta, body, abs_path))

    rel = os.path.relpath(abs_path, proj["path"])
    print(f"Signum: pushed {proj['id']}/{rel} (v{new_version})")
    return True


# ---------------------------------------------------------------------------
# Conflicts — staged out-of-tree (feature 016)
# ---------------------------------------------------------------------------

def list_conflicts_cmd(project_filter=None, as_json=False):
    """List staged conflicts from the out-of-tree store."""
    entries = conflict_store.list_conflicts(project_filter=project_filter)
    if as_json:
        out = [
            {"doc_id": doc_id, **entry}
            for doc_id, entry in entries
        ]
        print(json.dumps(out, indent=2))
        return
    if not entries:
        print("Signum: no staged conflicts")
        return
    print(f"Signum: {len(entries)} staged conflict{'s' if len(entries) != 1 else ''}:")
    for doc_id, entry in entries:
        local = entry.get("local_path", "?")
        proj = entry.get("project_id", "?")
        staged = entry.get("staged_at", "?")
        print(f"  [{proj}] {local}")
        print(f"      doc {doc_id} · staged {staged}")
    print()
    print("  conflict show <doc> | conflict diff <doc> | conflict resolve <doc> --theirs|--mine|--merged <file>")


def _resolve_conflict_ref(ref):
    """Resolve a conflict command arg to (doc_id, entry, remote_text). Exits on miss."""
    doc_id = conflict_store.find_by_ref(ref)
    if not doc_id:
        print(f"Signum: no staged conflict for '{ref}' — run 'specs-cli.py conflicts' to list", file=sys.stderr)
        sys.exit(1)
    entry, remote_text = conflict_store.get(doc_id)
    if remote_text is None:
        print(f"Signum: staged remote for '{ref}' is missing — re-run 'specs-cli.py pull'", file=sys.stderr)
        sys.exit(1)
    return doc_id, entry, remote_text


def conflict_show(ref):
    """Print the staged remote side of a conflict."""
    _doc_id, _entry, remote_text = _resolve_conflict_ref(ref)
    sys.stdout.write(remote_text)
    if not remote_text.endswith("\n"):
        sys.stdout.write("\n")


def conflict_diff(ref):
    """Print a unified diff: local doc vs staged remote."""
    import difflib
    _doc_id, entry, remote_text = _resolve_conflict_ref(ref)
    local_path = entry.get("local_path", "")
    try:
        with open(local_path, "r", encoding="utf-8") as f:
            local_text = f.read()
    except (IOError, OSError):
        local_text = ""
    diff = difflib.unified_diff(
        local_text.splitlines(keepends=True),
        remote_text.splitlines(keepends=True),
        fromfile=f"{local_path} (local)",
        tofile=f"{local_path} (remote/staged)",
    )
    sys.stdout.writelines(diff)


def conflict_resolve(ref, mode, merged_file=None):
    """Resolve a staged conflict.

    --theirs   overwrite the local doc with the staged remote, clear the entry.
    --mine     push the local doc over the remote (advancing past its version).
    --merged   write a hand-merged file into the local doc, then push it.
    """
    doc_id, entry, remote_text = _resolve_conflict_ref(ref)
    local_path = entry.get("local_path", "")

    if mode == "theirs":
        atomic_write(local_path, remote_text)
        conflict_store.clear(doc_id)
        print(f"Signum: resolved {doc_id} with the remote copy ({local_path})")
        return

    # --mine / --merged both push the local side. The remote advanced past the
    # local frontmatter's spec_version, so push with the staged remote version
    # as the base (parsed from the staged remote text).
    remote_meta, _ = parse_frontmatter(remote_text)
    remote_version = remote_meta.get("spec_version")
    if remote_version is None:
        print("Signum: staged remote has no spec_version — re-run pull", file=sys.stderr)
        sys.exit(1)

    if mode == "merged":
        if not merged_file:
            print("Signum: --merged requires a file path", file=sys.stderr)
            sys.exit(1)
        try:
            with open(merged_file, "r", encoding="utf-8") as f:
                merged_content = f.read()
        except (IOError, OSError) as e:
            print(f"Signum: cannot read merged file '{merged_file}' — {e}", file=sys.stderr)
            sys.exit(1)
        # Write the merged body into the local doc, preserving its identity
        # frontmatter (spec_doc_id), so push() sends the merged content.
        try:
            with open(local_path, "r", encoding="utf-8") as f:
                local_meta, _ = parse_frontmatter(f.read())
        except (IOError, OSError):
            local_meta = {}
        merged_meta, merged_body = parse_frontmatter(merged_content)
        # Caller may pass either a full doc or just a body; prefer the local
        # identity fields, fall back to whatever the merged file carried.
        local_meta.setdefault("spec_doc_id", merged_meta.get("spec_doc_id", doc_id))
        atomic_write(local_path, render_frontmatter(local_meta, merged_body, local_path))

    ok = push(local_path, base_version_override=remote_version)
    if ok:
        conflict_store.clear(doc_id)
        print(f"Signum: resolved {doc_id} with the local copy")
    else:
        print("Signum: remote moved again — run 'specs-cli.py pull' then resolve once more.", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# cleanup-synced-tree — purge legacy in-tree artifacts (feature 016)
# ---------------------------------------------------------------------------

def cleanup_synced_tree(dry_run=False, include_venv=False):
    """Remove sync/build artifacts wrongly left inside the synced tree.

    Targets: `*.remote` sidecars, OneDrive conflict copies, legacy
    `.specs-trash/` dirs, and (with --include-venv) `_gen/.venv/` build dirs in
    the wider libraries. Canonical docs, `_gen/*.py` scripts, and generated
    outputs are never matched (classification is anchored in conflict_store).

    Single-machine deletion loses the race against peers' session-start pulls,
    so this prints a coordination warning — a durable purge needs peers'
    OneDrive paused (or a server-side delete).
    """
    cfg = config.read_config()
    if not cfg:
        print(config.NO_CONFIG_HELP, file=sys.stderr)
        sys.exit(1)

    # Roots: every configured specs path; with --include-venv also the wider
    # synced libraries that sit beside the repo (files/, *-context/), reached
    # via the project_root's siblings if present.
    roots = [p["path"] for p in cfg["projects"]]
    if include_venv:
        project_root = cfg.get("project_root", "")
        for name in ("files", "founders-files", "awolve-context",
                     "founders-context", "handbook-context", "my-cortex"):
            candidate = os.path.join(project_root, name)
            if os.path.isdir(candidate) and candidate not in roots:
                roots.append(candidate)

    counts = {"remote_sidecar": 0, "conflict_copy": 0, "artifact_dir": 0}
    targets = []  # (category, path, is_dir)
    seen_roots = set()

    for root in roots:
        if not os.path.isdir(root) or root in seen_roots:
            continue
        seen_roots.add(root)
        for dirpath, dirnames, filenames in os.walk(root):
            # Match artifact dirs and prune them from the walk so we don't
            # descend into a .venv with thousands of files.
            for d in list(dirnames):
                # `.venv` only counts when --include-venv (it's a build dir,
                # not a specs artifact); `.specs-trash` always counts.
                if conflict_store.is_artifact_dir(d) and (include_venv or d == ".specs-trash"):
                    targets.append(("artifact_dir", os.path.join(dirpath, d), True))
                    counts["artifact_dir"] += 1
                    dirnames.remove(d)
            for fname in filenames:
                cat = conflict_store.classify(fname, is_dir=False)
                if cat:
                    targets.append((cat, os.path.join(dirpath, fname), False))
                    counts[cat] += 1

    total = len(targets)
    label = "Would remove" if dry_run else "Removed"
    if total == 0:
        print("Signum: synced tree is clean — no artifacts found")
        return

    for cat, path, is_dir in targets:
        if not dry_run:
            try:
                if is_dir:
                    shutil.rmtree(path)
                else:
                    os.unlink(path)
            except OSError as e:
                print(f"Signum: could not remove {path} — {e}", file=sys.stderr)
                continue
        kind = "dir " if is_dir else "file"
        print(f"  {kind} [{cat}] {path}")

    print()
    print(f"Signum: {label} {total} artifact(s) — "
          f"{counts['remote_sidecar']} .remote, "
          f"{counts['conflict_copy']} conflict copies, "
          f"{counts['artifact_dir']} dirs")
    if not dry_run:
        print()
        print("  NOTE: single-machine deletion loses the race against peers' session-start", file=sys.stderr)
        print("  pulls. For a durable purge, run with every peer's OneDrive paused (or", file=sys.stderr)
        print("  delete server-side), then confirm with /cortex-doctor-content.", file=sys.stderr)


# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------

def show_status():
    """Show sync status of all configured projects."""
    cfg = config.read_config()
    if not cfg:
        print(config.NO_CONFIG_HELP, file=sys.stderr)
        sys.exit(1)

    print(f"Signum: {len(cfg['projects'])} project(s) configured")
    print(f"  service: {cfg['service_url']}")
    print()

    for proj in cfg["projects"]:
        specs_path = proj["path"]
        print(f"  {proj['id']}")
        print(f"    path: {specs_path}")

        if not os.path.isdir(specs_path):
            print(f"    (directory not found)")
            print()
            continue

        found = 0
        for root, _dirs, files in os.walk(specs_path):
            for fname in sorted(files):
                fpath = os.path.join(root, fname)
                if not is_spec_file(fpath):
                    continue
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        content = f.read(2048)
                except (IOError, OSError):
                    continue
                meta, _ = parse_frontmatter(content)
                if not meta.get("spec_doc_id"):
                    continue
                rel = os.path.relpath(fpath, specs_path)
                version = meta.get("spec_version", "?")
                print(f"    {rel:40s}  v{version}")
                found += 1

        if found == 0:
            print(f"    (no synced spec files)")
        print()


# ---------------------------------------------------------------------------
# PostToolUse hook
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Hooks: one sync client per session
# ---------------------------------------------------------------------------
# The plugin ships under two names while the product is renamed: awolve-signum,
# and awolve-spec so existing installs keep working. Both carry the same hooks.
# With both enabled, every spec edit would be pushed twice at once and one push
# would hit a version conflict, so the older name stands down whenever the
# newer one is enabled.

SUCCESSOR_PLUGIN = "awolve-signum"
SUCCESSOR_PLUGIN_KEY = "awolve-signum@awolve-open-claude-plugins"


def _plugin_name():
    """The name in this copy's own plugin.json."""
    manifest = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude-plugin", "plugin.json")
    try:
        with open(manifest, encoding="utf-8") as f:
            return json.load(f).get("name") or ""
    except (OSError, ValueError, AttributeError):
        return ""


def _plugin_enabled(key, project_dir):
    """Whether Claude Code settings enable a plugin.

    Later scopes override earlier ones: user, then project, then project-local.
    """
    paths = [os.path.expanduser("~/.claude/settings.json")]
    if project_dir:
        paths.append(os.path.join(project_dir, ".claude", "settings.json"))
        paths.append(os.path.join(project_dir, ".claude", "settings.local.json"))
    enabled = False
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                plugins = json.load(f).get("enabledPlugins")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(plugins, dict) and key in plugins:
            enabled = bool(plugins[key])
    return enabled


def _hooks_belong_to_successor(project_dir, plugin_name=None):
    """True when this copy is the older name and the newer plugin is enabled."""
    name = _plugin_name() if plugin_name is None else plugin_name
    return name != SUCCESSOR_PLUGIN and _plugin_enabled(SUCCESSOR_PLUGIN_KEY, project_dir)


# The session-start pull runs in its own process, so a session never waits for
# it. Claude Code holds back the first prompt until SessionStart hooks return,
# and cancels a hook at its timeout: a pull longer than that made every session
# wait the full timeout and never finished.
SESSION_PULL_WAIT_S = 3      # how long the hook waits for a quick pull, to relay what it printed
SESSION_PULL_LOCK_MAX_S = 600  # a lock older than this is from a pull that died


def _session_pull_lock_path(project_dir):
    key = hashlib.sha256(os.path.abspath(project_dir).encode("utf-8")).hexdigest()[:16]
    return os.path.join(conflict_store.specs_cache_dir(), "session-pull", f"{key}.lock")


def _session_pull_take_lock(lock_path):
    """Create the lock; False when another session's pull for this folder holds it."""
    os.makedirs(os.path.dirname(lock_path), exist_ok=True)
    try:
        if time.time() - os.path.getmtime(lock_path) < SESSION_PULL_LOCK_MAX_S:
            return False
        os.remove(lock_path)
    except OSError:
        pass
    try:
        os.close(os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except OSError:
        return False
    return True


def handle_session_start(project_dir, wait_s=None):
    """Start the pull in the background; relay its output when it ends within `wait_s`."""
    import subprocess

    wait_s = SESSION_PULL_WAIT_S if wait_s is None else wait_s
    lock_path = _session_pull_lock_path(project_dir)
    if not _session_pull_take_lock(lock_path):
        return 0
    log_path = lock_path[: -len(".lock")] + ".log"
    detach = (
        {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
        if os.name == "nt"
        else {"start_new_session": True}
    )
    try:
        with open(log_path, "w", encoding="utf-8") as log:
            child = subprocess.Popen(
                [sys.executable, os.path.abspath(__file__), "hook", "session-start-run", lock_path],
                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                env={**os.environ, "CLAUDE_PROJECT_DIR": project_dir},
                **detach,
            )
    except OSError:
        try:
            os.remove(lock_path)
        except OSError:
            pass
        return 0
    try:
        code = child.wait(timeout=wait_s)
    except subprocess.TimeoutExpired:
        print("Signum: still pulling specs in the background; spec files may be a minute behind.")
        return 0
    try:
        with open(log_path, encoding="utf-8", errors="replace") as log:
            sys.stdout.write(log.read())
    except OSError:
        pass
    return code


def run_session_start_pull(lock_path):
    """The background half of the session-start hook: pull, then release the lock."""
    try:
        pull(project_filter=None, quiet=True, delete_mode="trash", force_full=False)
    finally:
        try:
            os.remove(lock_path)
        except OSError:
            pass


def handle_post_tool_use():
    """Read PostToolUse JSON from stdin. Push if a spec file was edited."""
    try:
        raw = sys.stdin.read()
    except Exception:
        return

    if not raw.strip():
        return

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {}) or {}
    if tool_name == "Bash":
        # A heredoc, `sed -i`, `cp` or a script names no file in the payload.
        # When the command mentions a configured specs path, sweep for spec
        # files changed since the last sweep; the Stop hook is the net for
        # commands that compute the path.
        cfg = config.read_config()
        if cfg and _command_mentions_specs(cfg, tool_input.get("command", "")):
            sweep_changed_specs(cfg)
        return
    if tool_name not in ("Write", "Edit"):
        return

    file_path = tool_input.get("file_path", "")
    if not file_path:
        return

    # Spec 069: a private copy linked to a draft, anywhere outside the synced
    # folders, even in a folder with no specs config.
    if maybe_push_draft(file_path):
        return

    cfg = config.read_config()
    if not cfg:
        return

    # Check if file is inside any configured project's specs path
    proj = config.find_project_for_file(cfg, file_path)
    if not proj:
        return

    # HTML syncs only as a Visual: `<feature>/visuals/<name>.html`, or
    # `<specs>/visuals/<name>.html` with no feature (spec 067; `mockups/` before it).
    if is_html_doc(file_path) and not is_visual_path(file_path):
        return

    # Check that file has spec frontmatter
    abs_file = os.path.abspath(file_path)
    if not os.path.isfile(abs_file):
        return
    try:
        with open(abs_file, "r", encoding="utf-8") as f:
            content = f.read(2048)
    except (IOError, OSError):
        return

    meta, _ = parse_frontmatter(content)
    if not meta.get("spec_doc_id"):
        return

    try:
        push(file_path)
    except SystemExit as e:
        # push() calls sys.exit(1) on errors — catch it so the error
        # message (already printed to stderr by push()) is visible
        # instead of silently dying
        if e.code != 0:
            print(f"Signum: auto-push failed for {os.path.basename(file_path)} — see error above", file=sys.stderr)
    except Exception as e:
        print(f"Signum: auto-push failed for {os.path.basename(file_path)} — {e}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Sweep — spec files changed by anything other than Write/Edit
#
# The Write/Edit path above knows its file. A Bash command or a script does
# not say which file it wrote, so without this a spec edited that way was
# never pushed, and nothing said so. The sweep looks only under the
# configured project paths, picks files whose mtime is newer than the last
# sweep, and hands each to push(), which skips unchanged content and refuses
# (409) when the service has moved on, so a stale copy can never overwrite a
# newer version.
# ---------------------------------------------------------------------------

SWEEP_CAP = 25
SWEEP_COLD_START_SECONDS = 60


def _sweep_marker_path(cfg):
    key = hashlib.sha256(cfg["project_root"].encode("utf-8")).hexdigest()[:16]
    return os.path.join(conflict_store.specs_cache_dir(), "sweep", f"{key}.json")


def _read_sweep_marker(cfg):
    try:
        with open(_sweep_marker_path(cfg), "r", encoding="utf-8") as f:
            ts = json.load(f).get("ts")
        if isinstance(ts, (int, float)) and ts > 0:
            return ts
    except (IOError, OSError, ValueError):
        pass
    # Cold start: catch the command that just ran, not every historical edit.
    return time.time() - SWEEP_COLD_START_SECONDS


def _write_sweep_marker(cfg, ts):
    path = _sweep_marker_path(cfg)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"ts": ts}, f)
    except (IOError, OSError):
        pass  # losing the marker only means the next sweep looks a bit further back


def _command_mentions_specs(cfg, command):
    """True when the command text names a configured specs path."""
    if not command:
        return False
    for proj in cfg["projects"]:
        path = proj["path"]
        rel = os.path.relpath(path, cfg["project_root"])
        names = {path, rel, os.path.join(os.path.basename(os.path.dirname(path)), os.path.basename(path))}
        if any(n and n != "." and n in command for n in names):
            return True
    return False


def _doc_id_of(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            meta, _ = parse_frontmatter(f.read(2048))
        return meta.get("spec_doc_id")
    except (IOError, OSError, UnicodeDecodeError):
        return None


def _has_twin(path, doc_id):
    """True when another .md in the same folder carries the same spec_doc_id.

    A sync client's conflict copy (`design-<machine>.md`) keeps the original's
    frontmatter, and push() addresses the document by spec_doc_id, so pushing
    either file could overwrite the other's content. Neither is pushed."""
    folder = os.path.dirname(path)
    try:
        names = os.listdir(folder)
    except OSError:
        return False
    for name in names:
        other = os.path.join(folder, name)
        if other != path and is_spec_file(other) and _doc_id_of(other) == doc_id:
            return True
    return False


def _changed_spec_files(cfg, since, twins=None):
    """Spec files (with spec_doc_id) under configured paths, modified after
    `since`, whose body differs from what was last synced. Files that share
    their spec_doc_id with a sibling go to `twins` instead."""
    found = []
    for proj in cfg["projects"]:
        for root, dirs, files in os.walk(proj["path"], followlinks=True):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for name in files:
                full = os.path.join(root, name)
                if not is_spec_file(full):
                    continue
                try:
                    if os.path.getmtime(full) <= since:
                        continue
                    with open(full, "r", encoding="utf-8") as f:
                        content = f.read()
                except (IOError, OSError, UnicodeDecodeError):
                    continue
                meta, body = parse_frontmatter(content)
                if not meta.get("spec_doc_id"):
                    continue
                body_hash = hashlib.sha256(strip_frontmatter(body).strip().encode("utf-8")).hexdigest()
                if meta.get("last_synced_hash") == body_hash:
                    continue
                if _has_twin(full, meta["spec_doc_id"]):
                    if twins is not None:
                        twins.append(full)
                    continue
                found.append(full)
    return found


def sweep_changed_specs(cfg):
    """Push spec files changed since the last sweep. Never raises."""
    started = time.time()
    since = _read_sweep_marker(cfg)
    twins = []
    try:
        candidates = _changed_spec_files(cfg, since, twins)
    except Exception as e:
        print(f"Signum: sweep failed — {e}", file=sys.stderr)
        return
    _write_sweep_marker(cfg, started)
    for path in twins:
        print(
            f"Signum: not pushing {os.path.relpath(path, cfg['project_root'])} — another file in its "
            f"folder has the same spec_doc_id (a sync conflict copy?). Keep one, delete the other.",
            file=sys.stderr,
        )
    if len(candidates) > SWEEP_CAP:
        print(
            f"Signum: {len(candidates)} spec files changed outside Write/Edit; pushing the first "
            f"{SWEEP_CAP}. Run /awolve-signum:pull to see the rest.",
            file=sys.stderr,
        )
        candidates = candidates[:SWEEP_CAP]
    for path in candidates:
        name = os.path.relpath(path, cfg["project_root"])
        try:
            ok = push(path)
        except SystemExit as e:
            ok = e.code == 0
        except Exception as e:
            print(f"Signum: auto-push failed for {name} — {e}", file=sys.stderr)
            continue
        if ok:
            print(f"Signum: pushed {name} (edited outside Write/Edit)", file=sys.stderr)
        else:
            print(f"Signum: could not push {name} — run /awolve-signum:pull and resolve", file=sys.stderr)


def handle_stop():
    """Stop hook: one sweep per turn, whatever wrote the file."""
    try:
        sys.stdin.read()
    except Exception:
        pass
    sweep_draft_copies()
    cfg = config.read_config()
    if cfg:
        sweep_changed_specs(cfg)


# ---------------------------------------------------------------------------
# Set status
# ---------------------------------------------------------------------------

FEATURE_STATUSES = ["idea", "specifying", "in_progress", "completed", "archived"]
DOCUMENT_STATUSES = ["specifying", "ready", "approved"]
# Backlog items have their own lifecycle (mirror of BACKLOG_STATUSES in the
# service's StatusBadge.tsx). Order is the workflow order — the histograms below
# render in this sequence.
BACKLOG_STATUSES = ["idea", "planned", "blocked", "in_progress", "ready_for_testing", "completed", "archived"]

# The shared statuses: one list for items, bugs, features and documents, each
# kind using part of it (at Awolve: Signum spec 050). A server that has them
# accepts them on every endpoint beside the old values, which stay accepted
# for good. The old lists above stay the old endpoints' vocabulary.
ITEM_KINDS = ["implementation", "bug", "activity"]
# `acknowledged` (at Awolve: Signum spec 059): received by the team, not yet
# triaged. It has no old twin, so it needs a server that knows it.
ITEM_STATES = ["new", "acknowledged", "planned", "in_progress", "blocked", "ready_for_testing", "completed", "archived"]
SHARED_STATUSES = {
    "backlog": ITEM_STATES,
    "bug": ITEM_STATES,
    "feature": ["new", "specifying", "planned", "in_progress", "blocked", "ready_for_testing", "completed", "archived"],
    "document": ["in_progress", "ready_for_testing", "completed", "archived"],
}
# A shared status → the old value that means the same thing. The CLI sends the
# old value, so a server without the shared statuses takes it too. A shared
# status missing here has no old twin and needs a server that has them.
OLD_TWIN = {
    "backlog": {"new": "idea"},
    "bug": {"new": "open", "planned": "triaged", "ready_for_testing": "ready_for_retest",
            "completed": "resolved", "archived": "closed"},
    "feature": {"new": "idea"},
    "document": {"in_progress": "specifying", "ready_for_testing": "ready", "completed": "approved"},
}
NEWER_SIGNUM = ("this needs a newer Signum server, one with item types and shared statuses "
                "(at Awolve: Signum spec 050)")


def _hint_newer_signum(record, value, status_code):
    """After a refused write: say so when the value was one only a newer server knows."""
    if status_code == 400 and needs_shared_statuses(record, value):
        print(f"  '{value}' is a shared status: {NEWER_SIGNUM}", file=sys.stderr)


def _old_statuses(record):
    return {"backlog": BACKLOG_STATUSES, "bug": BUG_STATUSES,
            "feature": FEATURE_STATUSES, "document": DOCUMENT_STATUSES}[record]


def accepted_statuses(record):
    """The old values, then the shared ones not among them. `record` is
    backlog, bug, feature or document."""
    old = _old_statuses(record)
    return list(old) + [s for s in SHARED_STATUSES[record] if s not in old]


def status_to_send(record, value):
    """The value to send for `value`: its old twin when it has one, else itself."""
    return OLD_TWIN[record].get(value, value)


def _bug_has_status(bug, value):
    """Does a bug row match a status filter? Rows carry the old value and, on a
    newer server, the shared `state`; a shared filter is matched on the state,
    so `new` and `acknowledged` tell apart two bugs that both read `open`."""
    if value in ITEM_STATES and bug.get("state"):
        return bug["state"] == value
    return bug.get("status") == status_to_send("bug", value)


def needs_shared_statuses(record, value):
    """True when `value` means nothing to a server without the shared statuses."""
    return status_to_send(record, value) not in _old_statuses(record)

# "blocked" is settable by hand like any other status, but it is also maintained
# by the service: adding a dependency moves an item to blocked, and finishing
# the last blocker puts back whatever it was before. So a manual --status on an
# item that has unfinished dependencies will not stick.

# ---------------------------------------------------------------------------
# Timing (spec 023) — start date, due date, effort estimate.
#
# These rules MIRROR src/lib/timing.ts in Signum. The service does
# not expose an overdue filter (deliberately — "today" belongs to the viewer,
# and baking a timezone into the API would be wrong for external
# collaborators), so the CLI derives it locally from the returned date
# strings. That means two implementations, and they must move together.
# ---------------------------------------------------------------------------

CLEAR_TIMING_FLAGS = {
    "--clear-start": "startDate",
    "--clear-due": "dueDate",
    "--clear-estimate": "estimateHours",
}

# Spec 033 — deployment tracking. The stage is a machine-maintained fact about
# where a fix currently runs; it is deliberately not a status, so automation
# never fights the item's owner over workflow state.
DEPLOY_STAGES = ["preview", "staging", "production"]

DEPLOY_FLAGS = {
    "--deployed-stage": "deployedStage",
    "--deployed-url": "deployedUrl",
}


def _deployed_line(item):
    """Textual version of the portal's stage chip + URL button, or None.

    Rendering nothing when the stage is null keeps output unchanged for
    projects that don't use deployment tracking (spec 033's invisibility rule).
    """
    stage = item.get("deployedStage")
    if not stage:
        return None
    parts = [f"[{stage}]"]
    if item.get("deployedUrl"):
        parts.append(item["deployedUrl"])
    if item.get("deployedAt"):
        parts.append(f"({item['deployedAt']})")
    return " ".join(parts)


def _feature_ref(item):
    """`#46`, or `other-project #46` when the feature lives elsewhere. None if unlinked.

    An item may deliver a feature in another project (it lives where its
    pipeline deploys it), so the project is shown only when it differs from the
    item's own — the same rule the portal uses for its project tag.
    """
    feature_id = item.get("featureId")
    if not feature_id:
        return None
    feature_project, _, feature_name = feature_id.partition("/")
    number = item.get("featureNumber")
    label = f"#{number}" if number is not None else feature_name
    own_project = item.get("projectId")
    if own_project and feature_project != own_project:
        label = f"{feature_project} {label}"
    return label


def _feature_line(item):
    """The feature this item delivers, for view-backlog, or None.

    Renders nothing when the item is unlinked, so output is unchanged for
    projects that never link anything. The feature's status is labelled as the
    feature's and never stands in for the item's own.
    """
    ref = _feature_ref(item)
    if not ref:
        return None
    title = item.get("featureTitle")
    status = _item_feature_status(item)
    return f"{ref}{' ' + title if title else ''}{f' [{status}]' if status else ''}"


def _item_feature_status(item):
    """The linked feature's status as an item carries it: the shared
    `featureState` when the service sends one, else the old `featureStatus`,
    where blocked, planned and ready_for_testing read as in_progress."""
    return item.get("featureState") or item.get("featureStatus")


def validate_deployment_fields(fields):
    """Guard the spec-033 deploy fields before the PATCH round-trip.

    Stage and URL are always written together — a stage flip that kept the old
    URL would point at a torn-down preview host — and every write stamps
    deployedAt so the chip can say how fresh it is. A --clear-deployment parse
    puts explicit nulls in all three, which passes through untouched.
    """
    if "deployedStage" not in fields and "deployedUrl" not in fields:
        return
    stage = fields.get("deployedStage")
    url = fields.get("deployedUrl")
    if stage is None and url is None:
        return
    if not stage or not url:
        print("Signum: --deployed-stage and --deployed-url must be set together (or use --clear-deployment)", file=sys.stderr)
        sys.exit(1)
    if stage not in DEPLOY_STAGES:
        print(f"Signum: invalid deployment stage '{stage}'. Valid: {', '.join(DEPLOY_STAGES)}", file=sys.stderr)
        sys.exit(1)
    fields["deployedAt"] = datetime.now(timezone.utc).isoformat()

# Statuses meaning "finished" — finished work is never late.
TIMING_TERMINAL = {
    "backlog": ("completed", "archived"),
    "feature": ("completed", "archived"),
    "bug": ("resolved", "closed"),
}

# Statuses meaning "nobody has picked this up yet" — the precondition for
# late-to-start. Features have no `planned`, and `specifying` is real work.
TIMING_NOT_STARTED = {
    "backlog": ("idea", "planned"),
    "feature": ("idea", "draft"),
    "bug": ("open", "triaged"),
}


def _today_iso():
    """Today in the caller's own timezone, matching lib/timing.ts's todayISO()."""
    return datetime.now().date().isoformat()


def _valid_iso_date(value):
    """YYYY-MM-DD and an actual calendar date (rejects 2026-02-30)."""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(value)):
        return False
    try:
        # NB: this module does `from datetime import datetime`, so `datetime`
        # is the class — strptime, not the date module's fromisoformat.
        datetime.strptime(str(value), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_timing_fields(fields):
    """Client-side guard so a bad value fails fast instead of round-tripping a 400."""
    for key, flag in (("startDate", "--start"), ("dueDate", "--due")):
        v = fields.get(key)
        if key in fields and v is not None and not _valid_iso_date(v):
            print(f"Signum: {flag} must be a YYYY-MM-DD date; got '{v}'", file=sys.stderr)
            sys.exit(1)
    if "estimateHours" in fields and fields["estimateHours"] is not None:
        raw = fields["estimateHours"]
        try:
            hours = float(raw)
        except (TypeError, ValueError):
            print(f"Signum: --estimate must be a number of hours; got '{raw}'", file=sys.stderr)
            sys.exit(1)
        if hours < 0 or hours > 9999.99 or round(hours, 2) != hours:
            print(f"Signum: --estimate must be 0..9999.99 with at most two decimals; got '{raw}'", file=sys.stderr)
            sys.exit(1)
        fields["estimateHours"] = hours
    start, due = fields.get("startDate"), fields.get("dueDate")
    if start and due and start > due:
        print(f"Signum: --start {start} is after --due {due}", file=sys.stderr)
        sys.exit(1)


def timing_state(kind, item, today=None):
    """'overdue' | 'late_to_start' | None. Overdue wins when both apply."""
    today = today or _today_iso()
    status = item.get("status") or ""
    if status in TIMING_TERMINAL.get(kind, ()):
        return None
    due = item.get("dueDate")
    if due and due < today:
        return "overdue"
    start = item.get("startDate")
    if start and start < today and status in TIMING_NOT_STARTED.get(kind, ()):
        return "late_to_start"
    return None


def matches_timing_filter(kind, item, want_overdue, want_late, today=None):
    """
    Tests the predicates directly rather than via timing_state: an item that is
    both only *displays* as overdue, but --late-to-start must still find it.
    """
    if not want_overdue and not want_late:
        return True
    today = today or _today_iso()
    status = item.get("status") or ""
    if status in TIMING_TERMINAL.get(kind, ()):
        return False
    due, start = item.get("dueDate"), item.get("startDate")
    if want_overdue and due and due < today:
        return True
    if want_late and start and start < today and status in TIMING_NOT_STARTED.get(kind, ()):
        return True
    return False


def format_timing(item):
    """A compact ` · due 2026-08-28 (overdue) · 8h` suffix for list rows."""
    bits = []
    if item.get("startDate"):
        bits.append(f"start {item['startDate']}")
    if item.get("dueDate"):
        bits.append(f"due {item['dueDate']}")
    hours = item.get("estimateHours")
    if hours is not None:
        h = float(hours)
        bits.append(f"{int(h) if h == int(h) else round(h, 2)}h")
    return (" · " + " · ".join(bits)) if bits else ""


def set_status(identifier, new_status):
    """
    Set the status of a feature or document.

    identifier can be:
    - A feature ID like "my-project/001-feature-name"
    - A document UUID (spec_doc_id from frontmatter)
    - A local file path (reads doc_id from frontmatter)
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    # Determine if this is a feature or document
    is_file_path = os.path.isfile(identifier)
    is_feature_id = "/" in identifier and not is_file_path

    if is_file_path:
        # Read doc_id from frontmatter
        with open(identifier, "r", encoding="utf-8") as f:
            content = f.read()
        meta, _ = parse_frontmatter(content)
        doc_id = meta.get("spec_doc_id")
        if not doc_id:
            print(f"Signum: {identifier} has no spec_doc_id in frontmatter", file=sys.stderr)
            sys.exit(1)

        if new_status not in accepted_statuses("document"):
            print(f"Signum: invalid document status '{new_status}'. Must be one of: {', '.join(accepted_statuses('document'))}", file=sys.stderr)
            sys.exit(1)

        status_code, resp_body = api_request(
            f"{service_url}/api/documents/{doc_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"status": status_to_send("document", new_status)},
        )
        if status_code not in (200, 201):
            print(f"Signum: failed to update document status (HTTP {status_code}): {resp_body}", file=sys.stderr)
            _hint_newer_signum("document", new_status, status_code)
            sys.exit(1)

        rel = os.path.basename(identifier)
        print(f"Signum: document {rel} → {new_status}")

    elif is_feature_id:
        if new_status not in accepted_statuses("feature"):
            print(f"Signum: invalid feature status '{new_status}'. Must be one of: {', '.join(accepted_statuses('feature'))}", file=sys.stderr)
            sys.exit(1)

        import urllib.parse
        encoded_id = urllib.parse.quote(identifier, safe="")
        status_code, resp_body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"status": status_to_send("feature", new_status)},
        )
        if status_code not in (200, 201):
            print(f"Signum: failed to update feature status (HTTP {status_code}): {resp_body}", file=sys.stderr)
            _hint_newer_signum("feature", new_status, status_code)
            sys.exit(1)

        print(f"Signum: feature {identifier} → {new_status}")

    else:
        # Try as document UUID
        if new_status in accepted_statuses("document"):
            status_code, resp_body = api_request(
                f"{service_url}/api/documents/{identifier}",
                method="PATCH",
                headers={**headers, "Content-Type": "application/json"},
                data={"status": status_to_send("document", new_status)},
            )
            if status_code in (200, 201):
                print(f"Signum: document {identifier} → {new_status}")
                return

        # Try as feature ID without slash — collect all matches first to
        # detect ambiguity (bug #9: same feature name in multiple projects).
        if new_status in accepted_statuses("feature"):
            import urllib.parse
            matches = []  # [(feature_id, project_id, entry), ...]
            for proj in cfg["projects"]:
                specs_path = proj["path"]
                if not os.path.isdir(specs_path):
                    continue
                for entry in os.listdir(specs_path):
                    if entry == identifier or entry.endswith(identifier):
                        matches.append((f"{proj['id']}/{entry}", proj["id"], entry))

            if len(matches) > 1:
                projects_list = ", ".join(m[1] for m in matches)
                print(
                    f"Signum: feature name '{identifier}' exists in multiple projects: {projects_list}\n"
                    f"  Use the qualified form: specs-cli.py set-status <project>/<feature> <status>",
                    file=sys.stderr,
                )
                sys.exit(1)

            if len(matches) == 1:
                feature_id = matches[0][0]
                encoded_id = urllib.parse.quote(feature_id, safe="")
                status_code, resp_body = api_request(
                    f"{service_url}/api/features/lookup?id={encoded_id}",
                    method="PATCH",
                    headers={**headers, "Content-Type": "application/json"},
                    data={"status": status_to_send("feature", new_status)},
                )
                if status_code in (200, 201):
                    print(f"Signum: feature {feature_id} → {new_status}")
                    return
                if status_code == 400 and needs_shared_statuses("feature", new_status):
                    print(f"Signum: failed to update feature status (HTTP 400): {resp_body}", file=sys.stderr)
                    _hint_newer_signum("feature", new_status, status_code)
                    sys.exit(1)

        print(f"Signum: could not find feature or document '{identifier}'", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Bugs
# ---------------------------------------------------------------------------

BUG_SEVERITIES = ["low", "medium", "high", "critical"]
BUG_STATUSES = ["open", "triaged", "in_progress", "ready_for_retest", "resolved", "closed"]


# --- Tags (spec 027) ---
#
# Tags are per-project labels shared by backlog items and bugs. The service
# owns the vocabulary and the near-duplicate check; the CLI's job is to make
# the nudge readable in a terminal and to turn --add-tag/--remove-tag into the
# replace-set the API actually takes.

TAG_COLORS = ["slate", "blue", "teal", "green", "amber", "orange", "red", "pink", "violet"]


def _slugify_tag(raw):
    """Identity form of a tag name. Mirrors slugifyTag() in the service."""
    s = unicodedata.normalize("NFC", str(raw or "").lower())
    s = re.sub(r"[^\w]+", "-", s, flags=re.UNICODE)
    s = s.replace("_", "-")
    s = re.sub(r"-+", "-", s)
    return s.strip("-")


def _tag_names(item):
    """The tag names on a backlog item or bug, in display order."""
    return [t.get("name") or t.get("slug") or "" for t in (item.get("tags") or [])]


def _tag_suffix(item):
    """Compact one-line tag rendering for list rows: '  #billing #auth'."""
    names = _tag_names(item)
    if not names:
        return ""
    return "  " + " ".join(f"#{n}" for n in names)


def _matches_tag_filter(item, tag_filters, untagged=False):
    """Client-side tag filter, matching the portal's OR semantics.

    Filters are compared on slug, so `--tag "Needs UX"` and `--tag needs-ux`
    behave the same. `untagged` ORs in the rows carrying no labels at all.
    """
    if not tag_filters and not untagged:
        return True
    present = {t.get("slug") for t in (item.get("tags") or [])}
    if untagged and not present:
        return True
    return any(_slugify_tag(f) in present for f in tag_filters)


def _fetch_project_tags(headers, service_url, project_id, usage=False):
    """The project's tag vocabulary. Returns (tags, can_manage) or (None, False)."""
    suffix = "?usage=1" if usage else ""
    url = f"{service_url}/api/portal/projects/{project_id}/tags{suffix}"
    try:
        status_code, body = api_request(url, headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to fetch tags for '{project_id}' — {e}", file=sys.stderr)
        return None, False
    if status_code != 200:
        print(f"Signum: failed to fetch tags for '{project_id}' (HTTP {status_code})", file=sys.stderr)
        return None, False
    payload = json.loads(body)
    return payload.get("tags", []), bool(payload.get("canManage"))


def _resolve_tag(headers, service_url, project_id, ref):
    """Resolve a tag reference (uuid, slug, or display name) to its row."""
    tags, _ = _fetch_project_tags(headers, service_url, project_id)
    if tags is None:
        return None
    slug = _slugify_tag(ref)
    for t in tags:
        if t.get("id") == ref or t.get("slug") == slug:
            return t
    print(f"Signum: no tag '{ref}' in '{project_id}'", file=sys.stderr)
    close = [t for t in tags if slug and (slug in t.get("slug", "") or t.get("slug", "") in slug)]
    if close:
        print(f"  did you mean: {', '.join(t.get('name', '') for t in close[:5])}", file=sys.stderr)
    return None


def _print_tag_suggestions(payload, prefix="  "):
    """Render the service's similar-tag nudge as readable terminal output."""
    suggestions = payload.get("suggestions") or []
    if not suggestions:
        return
    print(f"{prefix}similar tags already exist:", file=sys.stderr)
    for s in suggestions:
        tag = s.get("tag") or {}
        reason = s.get("reason", "")
        print(f"{prefix}  #{tag.get('name', tag.get('slug', '?'))}  ({reason})", file=sys.stderr)


def _require_config_and_auth():
    """Config + auth headers, or exit. Every tag command starts with this."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    return cfg, headers


def list_tags(project_id, as_json=False):
    """List a project's tags with how many items wear each one."""
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]

    tags, can_manage = _fetch_project_tags(headers, service_url, project_id, usage=True)
    if tags is None:
        sys.exit(1)

    if as_json:
        print(json.dumps({"tags": tags, "canManage": can_manage}, indent=2, ensure_ascii=False))
        return

    print(f"Signum: {len(tags)} tag(s) in '{project_id}'")
    if not tags:
        print("  (none yet — create one with tag-create)")
        return
    print()
    width = max((len(t.get("name", "")) for t in tags), default=4)
    for t in tags:
        name = t.get("name", "?")
        usage = t.get("usageCount", 0)
        backlog = t.get("backlogCount", 0)
        bugs = t.get("bugCount", 0)
        breakdown = f"{backlog} backlog · {bugs} bug(s)" if usage else "unused"
        if usage and t.get("featureCount"):
            breakdown += f" · {t['featureCount']} feature(s)"
        print(f"  #{name.ljust(width)}  {t.get('color', '?'):<7} {breakdown}")
        desc = t.get("description")
        if desc:
            print(f"   {' ' * width}  {desc}")
    if not can_manage:
        print("\n  (read-only — creating and renaming tags needs the developer or admin role)")


def create_tag(project_id, name, color=None, description=None, force=False):
    """Create a tag, surfacing the service's near-duplicate nudge."""
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]

    payload = {"name": name}
    if color:
        if color not in TAG_COLORS:
            print(f"Signum: --color must be one of {', '.join(TAG_COLORS)}", file=sys.stderr)
            sys.exit(1)
        payload["color"] = color
    if description:
        payload["description"] = description
    if force:
        payload["force"] = True

    url = f"{service_url}/api/portal/projects/{project_id}/tags"
    try:
        status_code, body = api_request(url, method="POST", headers=headers, data=payload)
    except ConnectionError as e:
        print(f"Signum: failed to create tag — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        # The whole point of the feature: stop, show what already exists, and
        # let the human decide. Exit non-zero so a script doesn't sail past it.
        data = json.loads(body)
        print(f"Signum: not creating '{name}' — a similar tag already exists", file=sys.stderr)
        _print_tag_suggestions(data)
        print("  reuse one of those, or repeat with --force to create it anyway", file=sys.stderr)
        sys.exit(2)

    if status_code not in (200, 201):
        print(f"Signum: failed to create tag (HTTP {status_code}): {body[:300]}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(body)
    tag = data.get("tag", {})
    if data.get("created") is False:
        print(f"Signum: tag '#{tag.get('name')}' already exists in '{project_id}'")
    else:
        print(f"Signum: created tag '#{tag.get('name')}' ({tag.get('color')}) in '{project_id}'")


def update_tag(project_id, ref, name=None, color=None, description=None, force=False):
    """Rename, recolour, or re-describe a tag. Assignments are preserved."""
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]

    tag = _resolve_tag(headers, service_url, project_id, ref)
    if not tag:
        sys.exit(1)

    payload = {}
    if name is not None:
        payload["name"] = name
    if color is not None:
        if color not in TAG_COLORS:
            print(f"Signum: --color must be one of {', '.join(TAG_COLORS)}", file=sys.stderr)
            sys.exit(1)
        payload["color"] = color
    if description is not None:
        payload["description"] = description
    if not payload:
        print("Signum: nothing to update — pass --name, --color, or --description", file=sys.stderr)
        sys.exit(1)
    if force:
        payload["force"] = True

    url = f"{service_url}/api/portal/tags/{tag['id']}"
    try:
        status_code, body = api_request(url, method="PATCH", headers=headers, data=payload)
    except ConnectionError as e:
        print(f"Signum: failed to update tag — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        data = json.loads(body)
        if data.get("error") == "tag_slug_taken":
            print(f"Signum: {data.get('detail', 'that name is already taken')}", file=sys.stderr)
        else:
            print(f"Signum: not renaming '{tag.get('name')}' — a similar tag already exists", file=sys.stderr)
            _print_tag_suggestions(data)
            print("  repeat with --force to rename anyway", file=sys.stderr)
        sys.exit(2)

    if status_code != 200:
        print(f"Signum: failed to update tag (HTTP {status_code}): {body[:300]}", file=sys.stderr)
        sys.exit(1)

    updated = json.loads(body)
    print(f"Signum: updated tag '#{updated.get('name')}' in '{project_id}'")


def delete_tag(project_id, ref, force=False):
    """Delete a tag. A tag in use needs --force, which detaches it everywhere."""
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]

    tag = _resolve_tag(headers, service_url, project_id, ref)
    if not tag:
        sys.exit(1)

    url = f"{service_url}/api/portal/tags/{tag['id']}" + ("?force=1" if force else "")
    try:
        status_code, body = api_request(url, method="DELETE", headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to delete tag — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        data = json.loads(body)
        print(f"Signum: {data.get('detail', 'tag is in use')}", file=sys.stderr)
        sys.exit(2)
    if status_code != 200:
        print(f"Signum: failed to delete tag (HTTP {status_code}): {body[:300]}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(body)
    detached = data.get("detachedFrom", 0)
    tail = f" (removed from {detached} item(s))" if detached else ""
    print(f"Signum: deleted tag '#{tag.get('name')}' from '{project_id}'{tail}")


def _resolve_tag_edit(current_tags, replace=None, add=None, remove=None, clear=False):
    """Turn --tags/--add-tag/--remove-tag/--clear-tags into a replace-set.

    The API takes the resulting set, not a delta, so add/remove are applied
    against whatever the item wears right now. Returns a list of slugs/names
    the service will resolve, or None when no tag flag was passed at all
    (which must leave the item's tags untouched).
    """
    if clear:
        return []
    if replace is not None:
        return [v for v in (s.strip() for s in replace.split(",")) if v]
    if not add and not remove:
        return None

    current = [t.get("slug") for t in (current_tags or [])]
    removed = {_slugify_tag(r) for r in (remove or [])}
    result = [s for s in current if s not in removed]
    for a in (add or []):
        slug = _slugify_tag(a)
        if slug not in result:
            # Keep what the user typed: an unknown name should come back as a
            # `tag_not_found` naming their word, not a slug they never wrote.
            result.append(a)
    return result


def _print_tag_error(status_code, body):
    """Explain a tag_not_found rejection, with the service's suggestions."""
    if status_code != 400:
        return False
    try:
        data = json.loads(body)
    except (json.JSONDecodeError, TypeError):
        return False
    if data.get("error") != "tag_not_found":
        return False
    unknown = ", ".join(data.get("unknown") or [])
    print(f"Signum: no such tag: {unknown}", file=sys.stderr)
    _print_tag_suggestions(data)
    print("  create it first with `tag-create`, or use an existing tag", file=sys.stderr)
    return True


def _my_assignments(path, params=None):
    """GET one of the caller's own assignment lists (spec-service spec 041).

    The service builds these with the same code as the daily and weekly
    notification mails, so the CLI shows exactly what the mail would. They span
    every project the caller can open, not only the projects in local config.
    """
    import urllib.parse
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    url = f"{cfg['service_url']}{path}{query}"
    try:
        status_code, body = api_request(url, headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to fetch your assignments — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print("Signum: this Signum instance does not have assignment lists yet (needs spec-service 0.127.0)", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        try:
            message = json.loads(body).get("error") or f"HTTP {status_code}"
        except ValueError:
            message = f"HTTP {status_code}"
        print(f"Signum: failed to fetch your assignments — {message}", file=sys.stderr)
        sys.exit(1)
    return json.loads(body)


def _local_time(iso):
    """'2026-09-10T12:47:20.000Z' → '2026-09-10 14:47' in this machine's time zone."""
    from datetime import datetime
    if not iso:
        return ""
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return iso


_KIND_LABELS = {"bug": "Bug", "feature": "Feature"}


def _item_label(item):
    kind = _KIND_LABELS.get(item.get("kind"), "Backlog")
    return f"{kind} #{item['number']}" if item.get("number") is not None else kind


def _print_by_project(items, detail):
    project = None
    for item in items:
        if item.get("projectName") != project:
            project = item.get("projectName")
            print(f"\n{project}")
        # Features have no severity or priority, so no rank bracket.
        rank = f"  [{item['rank']}]" if item.get("rank") else ""
        print(f"  {_item_label(item)}{rank}  {item.get('title')}")
        print(f"    {detail(item)}")
        print(f"    {item.get('url')}")


def my_daily(since=None, kind=None, as_json=False):
    """The daily mail's list: assigned to you by someone else, still yours."""
    params = {}
    if since:
        params["since"] = since
    if kind:
        params["kind"] = kind
    data = _my_assignments("/api/portal/my-assignments/recent", params)
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    items = data.get("items") or []
    print(f"Signum: {len(items)} item(s) assigned to you since {_local_time(data.get('since'))}")
    if not items:
        print("  (nothing new)")
        return
    _print_by_project(items, lambda i: f"from {i.get('assignerName')} · {_local_time(i.get('assignedAt'))}")


def my_weekly(as_json=False):
    """The weekly mail's list: everything open assigned to you."""
    data = _my_assignments("/api/portal/my-assignments/current")
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    items = data.get("items") or []
    print(f"Signum: {len(items)} open item(s) assigned to you")
    if not items:
        print("  (nothing is assigned to you right now)")
        return
    def detail(i):
        parts = [i.get("status") or ""]
        if i.get("dueDate"):
            parts.append(f"due {i['dueDate']}")
        if i.get("overdue"):
            parts.append("OVERDUE")
        return " · ".join(p for p in parts if p)
    _print_by_project(items, detail)


def _work_order(method, path, params=None, body=None):
    """Call the personal work order routes (spec-service spec 053).

    One person's open bugs and items from every project, in their own order;
    the first is their Now. Returns (status_code, parsed_body).
    """
    import urllib.parse
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    url = f"{cfg['service_url']}{path}{query}"
    try:
        # A dict body is sent as JSON by api_request.
        status_code, raw = api_request(url, method=method, headers=headers, data=body)
    except ConnectionError as e:
        print(f"Signum: failed to reach the work order — {e}", file=sys.stderr)
        sys.exit(1)
    try:
        parsed = json.loads(raw) if raw else {}
    except ValueError:
        parsed = {}
    if status_code == 404 and not parsed.get("error"):
        print("Signum: this Signum instance has no personal work order yet (needs spec-service with spec 053)", file=sys.stderr)
        sys.exit(1)
    return status_code, parsed


def _order_ref(item):
    # A feature by its folder name: `#N` names an item, and the two can share a number.
    if item.get("type") == "feature" and item.get("featureName"):
        return f"{item.get('projectId')}/{item.get('featureName')}"
    return f"{item.get('projectId')}/#{item.get('number')}"


def _print_work_order(data):
    person = data.get("person") or {}
    items = data.get("items") or []
    print(f"Signum: {person.get('name') or person.get('email')} — {len(items)} open item(s), in their order")
    if not items:
        print("  (no open items)")
        return
    for i in items:
        label = "NOW" if i.get("now") else f"{i.get('rank')}."
        kind = "bug" if i.get("kind") == "bug" else (i.get("kind") or "item")
        date = i.get("date") or ""
        if date and i.get("dateSource") == "milestone":
            date += " (milestone)"
        warn = "  ! due before an item above it" if i.get("warning") else ""
        print(f"  {label:>4} {_order_ref(i):<24} {kind:<14} {i.get('status') or '':<16} {date:<22} {i.get('title')}{warn}")


def my_work(person=None, as_json=False):
    """A person's own order across every project (spec-service spec 053): the first is their Now."""
    status_code, data = _work_order("GET", "/api/portal/work-order", {"person": person or "me"})
    if status_code != 200:
        print(f"Signum: failed to fetch the work order — {data.get('error') or f'HTTP {status_code}'}", file=sys.stderr)
        sys.exit(1)
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    _print_work_order(data)


def order_move(project_id, ref, after=None, top=False, now=False, person=None):
    """Move one item in a person's order: right after another item, to the top, or into the Now.

    The Now is set by hand only (spec 054): the row pinned under `now`. `--top`
    puts a row first without making it the Now.

    Looked up in the person's own order, since only rows in it can be moved
    within it. An item or bug is `#N`; a feature is its folder name
    (`038-pocket-recorder`) or its spec number (`038`). Either may carry
    `<project>/` in front. A feature and an item can share a number in one
    project, so `#N` only ever finds an item, and a bare number that fits both
    is refused rather than guessed.
    """
    who = person or "me"
    status_code, data = _work_order("GET", "/api/portal/work-order", {"person": who})
    if status_code != 200:
        print(f"Signum: failed to fetch the work order — {data.get('error') or f'HTTP {status_code}'}", file=sys.stderr)
        sys.exit(1)
    items = data.get("items") or []

    def find(text, default_project):
        project, _, name = text.rpartition("/")
        project = project or default_project
        rows = [i for i in items if i.get("projectId") == project]
        if name.startswith("#"):
            number = name[1:]
            hits = [i for i in rows if i.get("type") != "feature" and str(i.get("number")) == number]
        elif re.match(r"^\d{1,4}-", name):
            hits = [i for i in rows if i.get("type") == "feature" and i.get("featureName") == name]
        elif name.isdigit():
            hits = [i for i in rows if str(i.get("number")) == str(int(name))]
            if len({i.get("type") == "feature" for i in hits}) > 1:
                print(f"Signum: {project}/{name} is both a feature and an item in this order — write '#{int(name)}' for the item, "
                      f"or the feature's folder name ({next(i.get('featureName') for i in hits if i.get('type') == 'feature')})", file=sys.stderr)
                sys.exit(1)
        else:
            hits = []
        if not hits:
            print(f"Signum: {project}/{name} is not in this person's open order", file=sys.stderr)
            sys.exit(1)
        return hits[0]

    item = find(ref, project_id)
    after = None if top or now else find(after, project_id)
    # Spec 054's shape moves any row by its key (`item:<id>`, `feature:<id>`);
    # itemId/afterId is the spec 053 shape, kept for a service from before it,
    # which can only move items.
    body = {
        "person": who,
        "key": item.get("key") or f"item:{item['id']}",
        "under": "now" if now else (after.get("key") or f"item:{after['id']}") if after else None,
        "itemId": item["id"],
        "afterId": after["id"] if after else None,
    }
    status_code, data = _work_order("PUT", "/api/portal/work-order/move", body=body)
    if status_code == 409:
        print("Signum: the order changed meanwhile — run my-work and try again", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: failed to move it — {data.get('error') or f'HTTP {status_code}'}", file=sys.stderr)
        sys.exit(1)
    moved = next((i for i in data.get("items") or [] if i.get("id") == item["id"]), None)
    where = "the top (Now)" if moved and moved.get("now") else f"place {moved.get('rank')}" if moved else "its new place"
    print(f"Signum: moved {_order_ref(item)} to {where}")


def list_bugs(project_id=None, assignee_filter=None, tag_filters=None, untagged=False,
              status_filter=None, include_all=False, as_json=False, source_filter=None):
    """List bugs for a project or all configured projects.

    Default is open bugs only (everything but `resolved`/`closed`). `status_filter`
    shows exactly that status — including `resolved` and `closed`, which is how a
    "what did the tester sign off?" question gets answered — and `include_all`
    shows every bug regardless of status. The CLI never hides something you
    asked for by name.

    `assignee_filter` (spec 022) is an email or name fragment, or the literal
    'none'/'unassigned' for bugs nobody owns.

    `tag_filters` (spec 027) is a list of tag slugs or names, OR-ed together;
    `untagged` ORs in the bugs carrying no labels. Filtered here rather than
    server-side, like every other filter in this CLI — the list is already in
    hand, and the service has no tag query parameter by design.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = cfg["projects"]

    if not project_id and cfg.get("implicit"):
        print("Signum: give a project id — there is no local config to take a list of projects from", file=sys.stderr)
        sys.exit(1)
    if project_id:
        projects = config.api_projects(cfg, project_id)
        if not projects:
            print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
            sys.exit(1)

    json_out = {}
    for proj in projects:
        url = f"{service_url}/api/portal/projects/{proj['id']}/bugs"
        try:
            status_code, body = api_request(url, headers=headers)
        except ConnectionError as e:
            print(f"Signum: failed to fetch bugs for '{proj['id']}' — {e}", file=sys.stderr)
            continue

        if status_code != 200:
            print(f"Signum: failed to fetch bugs for '{proj['id']}' (HTTP {status_code})", file=sys.stderr)
            continue

        bugs = json.loads(body)
        if include_all:
            open_bugs = list(bugs)
        elif status_filter:
            # The rows carry old values; a shared one is matched by its twin.
            open_bugs = [b for b in bugs if _bug_has_status(b, status_filter)]
        else:
            open_bugs = [b for b in bugs if b.get("status") not in ("closed", "resolved")]
        scope = "" if include_all else (status_filter or "open")
        if assignee_filter:
            open_bugs = _filter_by_assignee(open_bugs, assignee_filter)
        if tag_filters or untagged:
            open_bugs = [b for b in open_bugs if _matches_tag_filter(b, tag_filters or [], untagged)]
        if source_filter:
            # Spec 039: `widget` = filed through a project's feedback key.
            open_bugs = [b for b in open_bugs if (b.get("source") or "") == source_filter]
        if as_json:
            # Machine-readable: the filtered rows, verbatim from the service,
            # so tooling never has to scrape the text layout. One array per
            # project; a multi-project run prints one object keyed by id.
            json_out.setdefault(proj["id"], open_bugs)
            continue

        label = f"{scope} " if scope else ""
        if len(projects) > 1:
            print(f"\n{proj['id']} ({len(open_bugs)} {label.strip() or 'total'})")
        else:
            print(f"Signum: {len(open_bugs)} {label}bug(s) in '{proj['id']}'")

        if not open_bugs:
            print(f"  (no {label}bugs)")
            continue

        print()
        for bug in open_bugs:
            severity = bug.get("severity", "?")
            status = bug.get("status", "?")
            # An old bug status has no word for acknowledged; it reads `open`.
            if bug.get("state") == "acknowledged":
                status = "acknowledged"
            number = bug.get("number", "?")
            title = bug.get("title", "untitled")
            reporter = bug.get("reporterName") or bug.get("reporterEmail", "?")
            sev_marker = {"critical": "!!!", "high": "!!", "medium": "!", "low": "."}.get(severity, "?")
            assignee = _assignee_label(bug)
            assigned = f"  · @{assignee}" if assignee else ""
            dep_stage = bug.get("deployedStage")
            dep = f" [{dep_stage}]" if dep_stage else ""
            print(f"  #{number:<4} [{sev_marker}] {title}{_tag_suffix(bug)}")
            print(f"        {status}{dep} — reported by {reporter}{assigned}")


# Markdown image carrying an inline base64 data URI:
# ![alt](data:image/png;base64,AAAA...)
    if as_json:
        print(json.dumps(json_out[project_id] if project_id and project_id in json_out else json_out,
                         indent=2, ensure_ascii=False))

_INLINE_IMG_RE = re.compile(
    r"!\[([^\]]*)\]\(data:image/([A-Za-z0-9.+-]+);base64,([A-Za-z0-9+/=\s]+?)\)"
)


def _strip_inline_images(text, collect=None):
    """Replace inline base64 data-URI images with a compact placeholder.

    Bug/backlog bodies often carry pasted screenshots inline in the
    description as `![alt](data:image/png;base64,...)` — hundreds of KB each.
    Dumping the raw base64 to the terminal is useless and floods the reader,
    so each becomes a one-line marker carrying the alt text and decoded size.

    Pass a list as `collect` to also capture the images themselves as
    (alt, fmt, base64) tuples. The marker used to end with "open portal to
    view", which is no help at all to the reader most likely to be looking:
    a terminal session that cannot open a browser. `--images` writes them to
    files instead, and the marker now says so.

    Returns (clean_text, image_count).
    """
    if not text:
        return text, 0
    count = 0

    def _repl(m):
        nonlocal count
        count += 1
        alt = (m.group(1) or "").strip() or "image"
        fmt = m.group(2)
        b64 = re.sub(r"\s+", "", m.group(3))
        kb = max(1, (len(b64) * 3 // 4) // 1024)
        if collect is not None:
            collect.append((alt, fmt, b64))
        return f"[image {count}: {alt} — inline {fmt}, ~{kb} KB — save with --images]"

    return _INLINE_IMG_RE.sub(_repl, text), count


def _bug_image_dir(project_id, number, requested):
    """Where saved bug images go.

    A directory under the system temp dir by default: these are scratch copies
    for reading, and they must not land inside a synced folder where a file
    manager would try to replicate them.
    """
    if requested:
        return requested
    return os.path.join(
        tempfile.gettempdir(), "awolve-spec-images", f"{project_id}-bug-{number}"
    )


def _save_bug_images(project_id, number, bug_id, inline_images, out_dir, comment_images=None):
    """Write every image the bug carries to disk and print the paths.

    Two sources, and both used to be invisible from the terminal: screenshots
    pasted inline into the body as data URIs, and files uploaded as
    attachments. A reader who cannot open the portal could see that an image
    existed but had no way to look at it.
    """
    target = _bug_image_dir(project_id, number, out_dir)
    try:
        os.makedirs(target, exist_ok=True)
    except OSError as e:
        print(f"Signum: could not create image directory '{target}' — {e}", file=sys.stderr)
        return

    written = []

    for index, (alt, fmt, b64) in enumerate(inline_images, start=1):
        ext = "jpg" if fmt.lower() in ("jpeg", "jpg") else re.sub(r"[^a-z0-9]", "", fmt.lower()) or "png"
        path = os.path.join(target, f"inline-{index}.{ext}")
        try:
            with open(path, "wb") as f:
                f.write(base64.b64decode(b64))
        except (OSError, ValueError, binascii.Error) as e:
            print(f"Signum: could not save inline image {index} — {e}", file=sys.stderr)
            continue
        written.append((path, f"inline: {alt}"))

    # Uploaded attachments. Non-images are saved too — a reader asking for the
    # pictures usually wants whatever else was attached to the report.
    for att in _bug_attachments(bug_id):
        name = att.get("filename") or f"attachment-{att.get('id', '')}"
        path = os.path.join(target, re.sub(r"[/\\]", "_", name))
        try:
            data, _server_name = _fetch_attachment(att["id"])
            with open(path, "wb") as f:
                f.write(data)
        except SystemExit:
            print(f"Signum: could not download attachment '{name}'", file=sys.stderr)
            continue
        except OSError as e:
            print(f"Signum: could not save attachment '{name}' — {e}", file=sys.stderr)
            continue
        written.append((path, f"attachment: {att.get('contentType', '?')}"))

    # Images on the bug's comments: a tester's screenshot is often there and
    # not on the report. The id leads the name, since two comments may each
    # hold a `image.png`.
    for att in comment_images or []:
        name = att.get("filename") or "image"
        path = os.path.join(target, f"comment-{str(att.get('id', ''))[:8]}-" + re.sub(r"[/\\]", "_", name))
        try:
            data, _server_name = _fetch_attachment(att["id"])
            with open(path, "wb") as f:
                f.write(data)
        except SystemExit:
            print(f"Signum: could not download comment image '{name}'", file=sys.stderr)
            continue
        except OSError as e:
            print(f"Signum: could not save comment image '{name}' — {e}", file=sys.stderr)
            continue
        written.append((path, "comment image"))

    if not written:
        print("\nImages: none")
        return

    print(f"\nImages ({len(written)}) saved to {target}:")
    for path, label in written:
        print(f"  {path}   ({label})")


def _bug_attachments(bug_id):
    """Attachments on a bug, or [] if they cannot be fetched.

    Never fatal: a bug should still render when the attachment listing fails.
    """
    if not bug_id:
        return []
    cfg = config.read_api_config()
    headers = auth.get_headers()
    if not cfg or not headers:
        return []
    url = (
        f"{cfg['service_url']}/api/portal/attachments"
        f"?entityType=bug&entityId={urllib.parse.quote(str(bug_id), safe='')}"
    )
    try:
        sc, body = api_request(url, headers=headers)
    except ConnectionError:
        return []
    if sc != 200:
        return []
    try:
        atts = json.loads(body)
    except json.JSONDecodeError:
        return []
    return atts if isinstance(atts, list) else []


def _route_missing(status_code, body):
    """True when a 404 means the server has no such route, not no such record.

    A route that exists answers a missing record with a JSON error
    (`{"error": "Bug not found"}`); a path with no route gets the server's
    HTML not-found page.
    """
    if status_code != 404:
        return False
    try:
        return not isinstance(json.loads(body), dict)
    except (TypeError, ValueError):
        return True


def _find_bug(headers, service_url, project_id, number):
    """Find a bug by its bug number. Returns (http_status, bug, full).

    `http_status` is 200 when found, 404 when there is no such bug, and the
    failing status otherwise. `full` says whether `bug` is the whole record
    or a slim list row.

    Asks `bugs/by-number/<n>`, which answers with the whole record. A server
    without that route (at Awolve: Signum before spec 050) gets the old way:
    download the project's bug list and pick the number out. A bug that moved
    into the single item series is still found by the number it had as a bug.
    Raises ConnectionError.
    """
    status_code, body = api_request(
        f"{service_url}/api/portal/projects/{project_id}/bugs/by-number/{number}", headers=headers
    )
    if status_code == 200:
        return 200, json.loads(body), True
    if not _route_missing(status_code, body):
        return status_code, None, False

    status_code, body = api_request(f"{service_url}/api/portal/projects/{project_id}/bugs", headers=headers)
    if status_code != 200:
        return status_code, None, False
    match = next((b for b in json.loads(body) if b.get("number") == number), None)
    return (200, match, False) if match else (404, None, False)


def _require_bug(headers, service_url, project_id, number):
    """_find_bug, exiting with the reason when the bug cannot be had. Returns (bug, full)."""
    try:
        status_code, bug, full = _find_bug(headers, service_url, project_id, number)
    except ConnectionError as e:
        print(f"Signum: failed to fetch bugs — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: bug #{number} not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: failed to fetch bugs (HTTP {status_code})", file=sys.stderr)
        sys.exit(1)
    return bug, full


def _duration(seconds):
    """Seconds as a short duration: 45m, 6h 10m, 3d 4h."""
    if seconds is None:
        return "-"
    minutes = int(seconds) // 60
    if minutes < 60:
        return f"{minutes}m"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}h {minutes}m" if minutes else f"{hours}h"
    days, hours = divmod(hours, 24)
    return f"{days}d {hours}h" if hours else f"{days}d"


def bug_report(project_id, date_from, date_to, as_json=False):
    """Bug SLA report for one project and period (spec 057).

    Every item that was a bug when it was filed in the period, including bugs
    later turned into other kinds. Times are calendar time from filing.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    query = urllib.parse.urlencode({"from": date_from, "to": date_to})
    url = f"{cfg['service_url']}/api/portal/projects/{urllib.parse.quote(project_id)}/bug-report?{query}"
    try:
        status_code, body = api_request(url, headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to fetch the bug report — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print("Signum: this Signum server has no bug report yet (needs spec 057)", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: failed to fetch the bug report (HTTP {status_code}) {body[:300]}", file=sys.stderr)
        sys.exit(1)

    report = json.loads(body)
    if as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    s = report["summary"]
    print(f"Bug report — {project_id}, {report['from']} to {report['to']} (Stockholm days)")
    if report.get("incomplete"):
        print(f"  Note: history starts {report['historyStartsAt']}; bugs filed before that have no times.")
    print()
    acked = f"   acknowledged: {s['acknowledged']}" if "acknowledged" in s else ""
    print(f"  New bugs: {s['newBugs']}{acked}   handled: {s['handled']}   fixed: {s['fixed']}   done: {s['done']}   still open: {s['open']}")
    outcomes = ", ".join(f"{k} {v}" for k, v in s["outcomes"].items() if v)
    if outcomes:
        print(f"  Now: {outcomes}")
    print()
    print("  Time from filing    median     longest")
    for step in ("acknowledged", "handled", "fixed", "done"):
        t = s["times"].get(step)
        if t is None:  # a server from before the acknowledged step
            continue
        print(f"    {step:<17} {_duration(t['median']):<10} {_duration(t['max'])}")
    if len(s["bySeverity"]) > 1:
        print()
        print("  By severity         new   median to handled   median to done")
        order = ["critical", "high", "medium", "low", "none"]
        for sev in sorted(s["bySeverity"], key=lambda k: order.index(k) if k in order else 99):
            b = s["bySeverity"][sev]
            print(f"    {sev:<17} {b['newBugs']:<5} {_duration(b['times']['handled']['median']):<19} {_duration(b['times']['done']['median'])}")

    bugs = report["bugs"]
    if not bugs:
        return
    print()
    print("  #      sev       ack'd     handled   fixed     done      now")
    for b in bugs:
        now = b["outcome"]
        if b["outcome"] == "converted":
            now = f"now {b['kind']} ({b['state']})"
        elif b["outcome"] == "open":
            now = f"open ({b['state']})"
        if b.get("reopened"):
            now += ", reopened"
        def step(name):
            after = b.get(f"{name}After")
            if after is not None:
                return _duration(after)
            waited = b["waiting"].get(name)
            return f"({_duration(waited)})" if waited is not None else "-"
        handled = step("handled")
        print(f"  #{b['number']:<5} {(b['severity'] or '-'):<9} {step('acknowledged'):<9} {handled:<9} {_duration(b['fixedAfter']):<9} {_duration(b['doneAfter']):<9} {now}")
        print(f"         {b['title'][:70]}")
    print()
    print("  (time) in brackets = still waiting. Times are calendar time from filing.")


def view_bug(project_id, bug_number, as_json=False, save_images=False, images_dir=None):
    """Show full details for a single bug by its short number."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = config.api_projects(cfg, project_id)
    if not projects:
        print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
        sys.exit(1)

    try:
        number = int(str(bug_number).lstrip("#"))
    except ValueError:
        print(f"Signum: bug number must be an integer, got '{bug_number}'", file=sys.stderr)
        sys.exit(1)

    match, full = _require_bug(headers, service_url, project_id, number)

    # The list endpoint returns a deliberately slim shape — it omits the body
    # fields (description, steps, expected, actual, environment), which can be
    # hundreds of KB of inline base64 screenshots. Fetch the detail endpoint
    # for the full record; without this every bug rendered "(no description)"
    # and pasted screenshots were invisible to the CLI. The by-number lookup
    # already answered with the full record.
    bug_id = match.get("id")
    detail = match
    if bug_id and not full:
        try:
            d_status, d_body = api_request(
                f"{service_url}/api/portal/bugs/{bug_id}", headers=headers
            )
            if d_status == 200:
                detail = json.loads(d_body)
            else:
                print(
                    f"Signum: could not fetch bug body (HTTP {d_status}); showing metadata only",
                    file=sys.stderr,
                )
        except ConnectionError as e:
            print(
                f"Signum: could not fetch bug body ({e}); showing metadata only",
                file=sys.stderr,
            )

    if as_json:
        print(json.dumps(detail, indent=2))
        return

    severity = detail.get("severity", "?")
    sev_marker = {"critical": "!!!", "high": "!!", "medium": "!", "low": "."}.get(severity, "?")
    reporter = _reporter_label(detail)
    title = detail.get("title", "untitled")
    status = detail.get("status", "?")
    created = detail.get("createdAt", "?")
    updated = detail.get("updatedAt", "?")
    # Collect the inline screenshots rather than only counting them, so
    # --images can write them out.
    inline_images = []
    description, _desc_imgs = _strip_inline_images(detail.get("description") or "", inline_images)
    if not description:
        description = "(no description)"
    steps, _ = _strip_inline_images(detail.get("steps"), inline_images)
    expected, _ = _strip_inline_images(detail.get("expected"), inline_images)
    actual, _ = _strip_inline_images(detail.get("actual"), inline_images)
    attachments = _bug_attachments(bug_id)
    environment = detail.get("environment")
    comments = detail.get("comments")
    comment_count = len(comments) if isinstance(comments, list) else match.get("commentCount", 0)
    comment_images = [
        att for atts in (_comment_images_by_id(headers, service_url, bug_id) if comment_count else {}).values() for att in atts
    ]

    print(f"#{number} [{sev_marker} {severity}] {title}")
    if detail.get("item_number") not in (None, number):
        # Its number in the project's single item series (`item` shows it).
        print(f"  item:      #{detail['item_number']}")
    print(f"  status:    {status}")
    print(f"  reporter:  {reporter}")
    print(f"  assignee:  {_assignee_label(detail) or '(unassigned)'}")
    tag_names = _tag_names(detail)
    if tag_names:
        print(f"  tags:      {' '.join('#' + n for n in tag_names)}")
    print(f"  created:   {created}")
    if updated != created:
        print(f"  updated:   {updated}")
    if environment:
        print(f"  env:       {environment}")
    deployed = _deployed_line(detail)
    if deployed:
        print(f"  deployed:  {deployed}")
    print(f"  comments:  {comment_count}")
    print(f"  portal:    {service_url}/portal/{project_id}/bugs/{match.get('id', '')}")
    print()
    print("Description:")
    print(description)
    if steps:
        print("\nSteps to reproduce:")
        print(steps)
    if expected:
        print("\nExpected:")
        print(expected)
    if actual:
        print("\nActual:")
        print(actual)

    if attachments:
        print(f"\nAttachments ({len(attachments)}):")
        for att in attachments:
            size = att.get("sizeBytes")
            size_label = f"{size // 1024} KB" if isinstance(size, int) and size >= 1024 else f"{size} B" if isinstance(size, int) else "?"
            print(f"  {att.get('filename', '?')}  [{att.get('contentType', '?')}, {size_label}]  id: {att.get('id', '?')}")

    if comment_images:
        print(f"\nImages on comments ({len(comment_images)}) — `bug-comments` shows which comment each is on:")
        for att in comment_images:
            print(f"  {att.get('filename', '?')}  id: {att.get('id', '?')}")

    total_images = len(inline_images) + len(attachments) + len(comment_images)
    if save_images:
        _save_bug_images(project_id, number, bug_id, inline_images, images_dir, comment_images)
    elif total_images:
        # Say how to actually look at them. Pointing at the portal is no use
        # to a terminal session, which is where this command is usually read.
        print(
            f"\n{total_images} image/attachment(s) — re-run with --images to save them locally:"
            f"\n  specs-cli.py view-bug {project_id} {number} --images"
        )


def set_bug_status(project_id, bug_number, status):
    """Update a bug's status by its short number."""
    if status not in accepted_statuses("bug"):
        print(f"Signum: invalid status '{status}'. Valid: {', '.join(accepted_statuses('bug'))}", file=sys.stderr)
        sys.exit(1)

    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = config.api_projects(cfg, project_id)
    if not projects:
        print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
        sys.exit(1)

    try:
        number = int(str(bug_number).lstrip("#"))
    except ValueError:
        print(f"Signum: bug number must be an integer, got '{bug_number}'", file=sys.stderr)
        sys.exit(1)

    match, _ = _require_bug(headers, service_url, project_id, number)

    bug_id = match["id"]
    # A shared status with no old twin (`blocked`) goes through the item
    # endpoint: an older server's bug endpoint would store any string it got.
    if needs_shared_statuses("bug", status):
        patch_url, data = f"{service_url}/api/portal/items/{bug_id}", {"state": status}
    else:
        patch_url, data = f"{service_url}/api/portal/bugs/{bug_id}", {"status": status_to_send("bug", status)}
    try:
        status_code, body = api_request(patch_url, method="PATCH", headers=headers, data=data)
    except ConnectionError as e:
        print(f"Signum: failed to update bug — {e}", file=sys.stderr)
        sys.exit(1)

    if _route_missing(status_code, body):
        print(f"Signum: cannot set bug #{number} to '{status}': {NEWER_SIGNUM}", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: failed to update bug #{number} (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: bug #{number} '{match.get('title', '')}' → {status}")


def _resolve_bug(project_id, bug_number):
    """Resolve a bug short number to its full row. Returns (cfg, headers, service_url, bug).

    Exits with a helpful error if config/auth/project/number are wrong or the bug
    is missing. Used by every bug command that takes a `#N` argument.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = config.api_projects(cfg, project_id)
    if not projects:
        print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
        sys.exit(1)

    try:
        number = int(str(bug_number).lstrip("#"))
    except ValueError:
        print(f"Signum: bug number must be an integer, got '{bug_number}'", file=sys.stderr)
        sys.exit(1)

    match, _ = _require_bug(headers, service_url, project_id, number)
    return cfg, headers, service_url, match


def update_bug(project_id, bug_number, fields, tag_edit=None, epic_ref=None):
    """Update title/description/severity/assignedTo on an existing bug.

    `fields` is a dict of {api_key: value} to PATCH. Status changes go via
    set_bug_status for clearer audit semantics. assignedTo=None unassigns
    (spec 022); assigning needs bug:write:any on the project.

    `tag_edit` (spec 027) is {replace, add, remove, clear} — see
    update_backlog_item for why it is folded after the bug is resolved.

    `epic_ref` (spec 049) is 'E3' to put the bug under that epic, or 'none'
    to take it out. It lives here and not in epic-set because a bare #N there
    already means an item, and bugs number separately.
    """
    if not fields and not tag_edit and epic_ref is None:
        print("Signum: nothing to update — pass at least one of --title/--description/--severity/--assignee/--unassign/--epic", file=sys.stderr)
        sys.exit(1)

    if "severity" in fields and fields["severity"] not in BUG_SEVERITIES:
        print(f"Signum: invalid severity '{fields['severity']}'. Valid: {', '.join(BUG_SEVERITIES)}", file=sys.stderr)
        sys.exit(1)

    _, headers, service_url, bug = _resolve_bug(project_id, bug_number)
    bug_id = bug["id"]
    number = bug["number"]

    if tag_edit:
        next_tags = _resolve_tag_edit(bug.get("tags"), **tag_edit)
        if next_tags is not None:
            fields = {**fields, "tags": next_tags}

    epic = None
    if epic_ref is not None:
        epics = _require_epics(headers, service_url, project_id)
        clear = str(epic_ref).lower() in ("none", "null", "-")
        epic = None if clear else _find_epic(epics, epic_ref, project_id)
        fields = {**fields, "epicId": epic["id"] if epic else None}

    url = f"{service_url}/api/portal/bugs/{bug_id}"
    try:
        status_code, body = api_request(
            url, method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data=fields,
        )
    except ConnectionError as e:
        print(f"Signum: failed to update bug — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        _print_assignee_error(status_code, body, fields.get("assignedTo"))
        if _print_tag_error(status_code, body):
            sys.exit(1)
        if "epicId" in fields and _error_code(body)[0] in EPIC_ERROR_HINTS:
            _print_epic_refusal(status_code, body, what=f"updating bug #{number}")
            sys.exit(1)
        try:
            err = json.loads(body).get("error", body)
        except (json.JSONDecodeError, AttributeError):
            err = body
        print(f"Signum: failed to update bug #{number} (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    if "epicId" in fields:
        # Read the epic back: a service that predates the field would ignore
        # it and still answer 200.
        try:
            row = json.loads(body)
        except (json.JSONDecodeError, TypeError):
            row = None
        if not isinstance(row, dict) or "epicId" not in row:
            print(f"Signum: {NO_EPICS_YET} — the epic was not set", file=sys.stderr)
            sys.exit(1)
        if row["epicId"] != fields["epicId"]:
            print(f"Signum: bug #{number} came back with epicId {row['epicId']!r}, not {fields['epicId']!r}",
                  file=sys.stderr)
            sys.exit(1)

    shown = {k: v for k, v in fields.items() if k != "epicId"}
    if "epicId" in fields:
        shown["epic"] = _epic_label(epic) if epic else None
    changed = ", ".join(f"{k}={v!r}" for k, v in shown.items())
    print(f"Signum: updated bug #{number} ({changed})")


# ---------------------------------------------------------------------------
# Images on item comments
# ---------------------------------------------------------------------------
#
# A comment on a bug or a backlog item can carry images (`--attach <file>`,
# repeatable). They go to the item endpoints as multipart/form-data with the
# text, so the comment and its images are saved together. The same limits as
# the service: raster images only, at most ten on a comment.

COMMENT_IMAGE_TYPES = ("image/png", "image/jpeg", "image/gif", "image/webp")
MAX_COMMENT_IMAGES = 10


def _split_attach(args):
    """Take the `--attach <file>` pairs out of a command's arguments.

    Returns (remaining_args, files)."""
    rest, files = [], []
    i = 0
    while i < len(args):
        if args[i] == "--attach":
            if i + 1 >= len(args):
                print("Signum: --attach requires a file path", file=sys.stderr)
                sys.exit(1)
            files.append(args[i + 1])
            i += 2
        else:
            rest.append(args[i])
            i += 1
    return rest, files


def _comment_body_for(body_text, images, command):
    """The comment text to send. It may be empty only when there is an image."""
    if images and not (body_text or "").strip():
        return ""
    return _require_comment_body(body_text, command)


def _comment_images_form(body_text, files, fields=None):
    """A multipart/form-data body with the comment text and its images, and
    any other text `fields` the route takes (a document comment's `type`).

    Returns (content_type, body_bytes). Exits when a file is missing or is
    not an image the service takes."""
    import mimetypes
    import uuid
    if len(files) > MAX_COMMENT_IMAGES:
        print(f"Signum: a comment takes at most {MAX_COMMENT_IMAGES} images", file=sys.stderr)
        sys.exit(1)
    boundary = f"----awolve-signum-{uuid.uuid4().hex}"
    parts = [
        f"--{boundary}".encode(),
        b'Content-Disposition: form-data; name="body"',
        b"",
        (body_text or "").encode("utf-8"),
    ]
    for name, value in (fields or {}).items():
        if value is None:
            continue
        parts += [
            f"--{boundary}".encode(),
            f'Content-Disposition: form-data; name="{name}"'.encode(),
            b"",
            str(value).encode("utf-8"),
        ]
    for path in files:
        if not os.path.isfile(path):
            print(f"Signum: file not found: {path}", file=sys.stderr)
            sys.exit(1)
        filename = os.path.basename(path)
        mime, _ = mimetypes.guess_type(filename)
        if mime not in COMMENT_IMAGE_TYPES:
            print(
                f"Signum: '{filename}' is not a PNG, JPEG, GIF or WebP image. "
                "A comment takes images only; use `attach` to put another file on the item.",
                file=sys.stderr,
            )
            sys.exit(1)
        with open(path, "rb") as f:
            data = f.read()
        safe_name = filename.replace('"', "")
        parts += [
            f"--{boundary}".encode(),
            f'Content-Disposition: form-data; name="images"; filename="{safe_name}"'.encode("utf-8"),
            f"Content-Type: {mime}".encode(),
            b"",
            data,
        ]
    parts += [f"--{boundary}--".encode(), b""]
    return f"multipart/form-data; boundary={boundary}", b"\r\n".join(parts)


def _multipart_request(url, method, headers, content_type, body_bytes):
    """Send a multipart body. Returns (status, text); never raises on an HTTP status."""
    req_headers = with_client_header(headers)
    req_headers["Content-Type"] = content_type
    req_headers["Content-Length"] = str(len(body_bytes))
    req = urllib.request.Request(url, data=body_bytes, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read().decode("utf-8")
        except Exception:
            return e.code, ""
    except urllib.error.URLError as e:
        raise ConnectionError(str(e.reason))


def _send_comment_with_images(headers, service_url, item_id, body_text, files, comment_id=None):
    """Post a comment with images, or add images to one (`comment_id`).

    Returns the comment as the service answers it. Exits on any failure."""
    url = f"{service_url}/api/portal/items/{urllib.parse.quote(item_id, safe='')}/comments"
    if comment_id:
        url += f"/{urllib.parse.quote(comment_id, safe='')}"
    return _send_comment_form(headers, url, "PATCH" if comment_id else "POST", body_text, files)


def _send_comment_form(headers, url, method, body_text, files, fields=None):
    """Send a comment with images as a form to `url`. A PATCH adds images to
    a comment that exists.

    Returns the comment as the service answers it. Exits on any failure."""
    editing = method == "PATCH"
    content_type, body_bytes = _comment_images_form(body_text, files, fields)
    try:
        status_code, resp = _multipart_request(url, method, headers, content_type, body_bytes)
    except ConnectionError as e:
        print(f"Signum: failed to send comment — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code == 403 and editing:
        print("Signum: you can only edit your own comments", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to send comment (HTTP {status_code}): {str(err)[:200]}", file=sys.stderr)
        sys.exit(1)
    try:
        comment = json.loads(resp)
    except json.JSONDecodeError:
        comment = {}
    # A service from before comment images does not read the form: say so
    # rather than report images that are not there.
    if len(comment.get("attachments") or []) < len(files):
        print(
            "Signum: this Signum did not keep the images "
            "(it may be older than comment images).",
            file=sys.stderr,
        )
        sys.exit(1)
    return comment


def _comment_images_by_id(headers, service_url, item_id):
    """The images on each comment of an item: {comment_id: [attachment, ...]}.

    Never fatal, and empty against a service without comment images: the
    comment lists must still print."""
    out = {}
    offset = 0
    try:
        while True:
            status_code, body = api_request(
                f"{service_url}/api/portal/items/{urllib.parse.quote(item_id, safe='')}/comments?limit=50&offset={offset}",
                headers=headers,
            )
            if status_code != 200:
                return out
            page = json.loads(body)
            comments = page.get("comments") or []
            for c in comments:
                if c.get("attachments"):
                    out[c.get("id")] = c["attachments"]
            offset += len(comments)
            if not comments or offset >= (page.get("total") or 0):
                return out
    except Exception:
        return out


def _print_comment_images(images, indent="    "):
    """The image lines under a listed comment."""
    for att in images or []:
        print(f"{indent}image: {att.get('filename', '?')}  [attachment: {att.get('id', '?')}]")


def add_bug_comment(project_id, bug_number, body_text, images=None):
    """Add a comment to a bug by its short number, with images when given."""
    body_text = _comment_body_for(body_text, images, "bug-comment")

    _, headers, service_url, bug = _resolve_bug(project_id, bug_number)
    bug_id = bug["id"]
    number = bug["number"]

    if images:
        comment = _send_comment_with_images(headers, service_url, bug_id, body_text, images)
        print(f"Signum: comment added to bug #{number} with {len(images)} image(s) — id {comment.get('id', '?')}")
        return

    url = f"{service_url}/api/portal/bugs/{bug_id}/comments"
    try:
        status_code, resp = api_request(
            url, method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data={"body": body_text},
        )
    except ConnectionError as e:
        print(f"Signum: failed to add comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to add comment (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment added to bug #{number}")


def list_bug_comments(project_id, bug_number, as_json=False):
    """List comments on a bug by its short number.

    Uses the bug detail endpoint which bundles comments into the response.
    """
    _, headers, service_url, bug = _resolve_bug(project_id, bug_number)
    bug_id = bug["id"]
    number = bug["number"]

    url = f"{service_url}/api/portal/bugs/{bug_id}"
    try:
        status_code, body = api_request(url, headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to fetch bug — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: failed to fetch bug #{number} (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    detail = json.loads(body)
    comments = detail.get("comments") or []
    # Always oldest-first, so the thread reads chronologically. Sorted by
    # createdAt rather than reversed: this used to be a blind reversal of a
    # server that returned newest-first, which meant the CLI's correctness
    # depended on the server's ordering never changing. It changed (bugs now
    # match backlog items and come back oldest-first), and a reversal would
    # have quietly started showing every thread backwards. Sorting is right
    # against either server.
    comments = sorted(comments, key=lambda c: c.get("createdAt") or "")
    images = _comment_images_by_id(headers, service_url, bug_id) if comments else {}
    for c in comments:
        if images.get(c.get("id")):
            c["attachments"] = images[c.get("id")]

    if as_json:
        print(json.dumps(comments, indent=2))
        return

    if not comments:
        print(f"Signum: no comments on bug #{number}")
        return

    print(f"Signum: {len(comments)} comment(s) on bug #{number}")
    print()
    for c in comments:
        author = c.get("author", "?")
        author_type = c.get("authorType", "?")
        date = (c.get("createdAt") or "?")[:19].replace("T", " ")
        body_text = c.get("body", "")
        comment_id = c.get("id", "?")
        tag = "internal" if author_type == "internal" else "external"
        print(f"  {author} ({tag}) — {date}  [{comment_id}]")
        for line in body_text.splitlines() or [""]:
            print(f"    {line}")
        _print_comment_images(c.get("attachments"))
        print()


def edit_bug_comment(project_id, bug_number, comment_id, body_text, images=None):
    """Edit a bug comment by its UUID, adding images when given. Author only on the server."""
    body_text = _comment_body_for(body_text, images, "edit-bug-comment")

    _, headers, service_url, bug = _resolve_bug(project_id, bug_number)
    bug_id = bug["id"]
    number = bug["number"]

    if images:
        _send_comment_with_images(headers, service_url, bug_id, body_text, images, comment_id=comment_id)
        print(f"Signum: comment {comment_id} on bug #{number} edited, {len(images)} image(s) added")
        return

    url = f"{service_url}/api/portal/bugs/{bug_id}/comments/{comment_id}"
    try:
        status_code, resp = api_request(
            url, method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"body": body_text},
        )
    except ConnectionError as e:
        print(f"Signum: failed to edit comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 403:
        print("Signum: you can only edit your own comments", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: comment {comment_id} not found on bug #{number}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to edit comment (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment {comment_id} on bug #{number} edited")


def delete_bug_comment(project_id, bug_number, comment_id):
    """Delete a bug comment by its UUID. Author only. Hard delete."""
    _, headers, service_url, bug = _resolve_bug(project_id, bug_number)
    bug_id = bug["id"]
    number = bug["number"]

    url = f"{service_url}/api/portal/bugs/{bug_id}/comments/{comment_id}"
    try:
        status_code, resp = api_request(url, method="DELETE", headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to delete comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 403:
        print("Signum: you can only delete your own comments", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: comment {comment_id} not found on bug #{number}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 204):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to delete comment (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment {comment_id} on bug #{number} deleted")


def list_backlog(project_id=None, view="tree", status_filter=None, priority_filter=None, assignee_filter=None,
                 overdue=False, late_to_start=False, tag_filters=None, untagged=False, include_all=False,
                 as_json=False, source_filter=None):
    """List backlog items for a project or all configured projects.

    Spec 049 (a service with real epics):
      view='tree'  (default) — group by epic (E<n> header), then by feature,
                     sub-items indented under their item; then items with no epic
      view='epics' — the project's epics, as `epics <project>` prints them
    Spec 013 (a service from before real epics, whose /epics answers 404):
      view='tree'  (default) — group items by parent: epic header + indented children
      view='epics' — show only items marked as epics
    Either way:
      view='flat'  — flat list, no grouping
    Filters: optional status (single value), priority (single value),
    assignee (spec 022 — an email, or the literal 'none' for unassigned),
    spec 023's overdue / late-to-start, which are derived here rather than
    server-side because "today" belongs to whoever is looking, and spec 027's
    tags (slugs or names, OR-ed; `untagged` ORs in the unlabelled).
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = cfg["projects"]

    if not project_id and cfg.get("implicit"):
        print("Signum: give a project id — there is no local config to take a list of projects from", file=sys.stderr)
        sys.exit(1)
    if project_id:
        projects = config.api_projects(cfg, project_id)
        if not projects:
            print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
            sys.exit(1)

    # Tree view renders children only underneath a surviving parent, so an
    # assignee filter would silently swallow any match whose epic doesn't also
    # match. Flat view answers "what is on X's plate" honestly.
    if source_filter and view == "tree":
        view = "flat"  # spec 039: same reasoning as the assignee filter below
    if assignee_filter and view == "tree":
        view = "flat"
    # Same trap as the assignee filter: in tree view a matching child is only
    # rendered under a surviving parent, so a tag filter would silently drop
    # matches whose epic isn't tagged.
    if (tag_filters or untagged) and view == "tree":
        view = "flat"

    json_out = {}
    for proj in projects:
        url = f"{service_url}/api/portal/projects/{proj['id']}/backlog"
        try:
            status_code, body = api_request(url, headers=headers)
        except ConnectionError as e:
            print(f"Signum: failed to fetch backlog for '{proj['id']}' — {e}", file=sys.stderr)
            continue

        if status_code != 200:
            print(f"Signum: failed to fetch backlog for '{proj['id']}' (HTTP {status_code})", file=sys.stderr)
            continue

        items = json.loads(body)
        # `--status completed` used to return nothing: the default exclusion of
        # completed/archived ran BEFORE the status filter. A status you name is
        # what you get; `--all` lifts the exclusion without naming one.
        if include_all:
            active = list(items)
        elif status_filter:
            active = [i for i in items if i.get("status") == status_to_send("backlog", status_filter)]
        else:
            active = [i for i in items if i.get("status") not in ("completed", "archived")]
        if priority_filter:
            active = [i for i in active if i.get("priority") == priority_filter]
        if assignee_filter:
            active = _filter_by_assignee(active, assignee_filter)
        if overdue or late_to_start:
            active = [i for i in active if matches_timing_filter("backlog", i, overdue, late_to_start)]
        if tag_filters or untagged:
            active = [i for i in active if _matches_tag_filter(i, tag_filters or [], untagged)]
        if source_filter:
            # Spec 039: `widget` = filed through a project's feedback key.
            active = [i for i in active if (i.get("source") or "") == source_filter]
        if as_json:
            json_out.setdefault(proj["id"], active)
            continue

        if len(projects) > 1:
            print(f"\n{proj['id']} ({len(active)} active)")
        else:
            scope = "" if include_all else (status_filter or "active")
            print(f"Signum: {len(active)} {scope + ' ' if scope else ''}backlog item(s) in '{proj['id']}'")

        if not active:
            print("  (no active items)")
            continue

        print()
        # Spec 049: real epics. A service that has them answers /epics; one
        # from before them answers 404, and the old isEpic grouping stays.
        epics = None
        if view != "flat":
            epics, epic_err = _fetch_epics(headers, service_url, proj["id"])
            if epic_err:
                print(f"Signum: could not read epics for '{proj['id']}' ({epic_err}) — grouping by parent only", file=sys.stderr)
        if view == "flat":
            epic_model = any("effectiveEpicId" in i for i in active)
            for item in active:
                _print_backlog_row(item, indent=0, epic_model=epic_model)
        elif epics is not None and view == "epics":
            # `--epics` meant "the roadmap level"; that level is now the epics.
            _print_epics_table(epics, include_all=include_all)
        elif epics is not None:
            _print_epic_tree(active, epics, include_all=include_all)
        elif view == "epics":
            epics = [i for i in active if i.get("isEpic")]
            if not epics:
                print("  (no epics)")
            for item in epics:
                _print_backlog_row(item, indent=0)
        else:  # tree
            children_by_parent = {}
            for it in active:
                pid = it.get("parentId")
                if pid:
                    children_by_parent.setdefault(pid, []).append(it)
            for item in active:
                if item.get("parentId"):
                    continue
                _print_backlog_row(item, indent=0)
                kids = children_by_parent.get(item.get("id"), [])
                for k in kids:
                    _print_backlog_row(k, indent=2)
    if as_json:
        print(json.dumps(json_out[project_id] if project_id and project_id in json_out else json_out,
                         indent=2, ensure_ascii=False))

def _assignee_label(item):
    """Human label for an item's assignee, or None when unassigned (spec 022)."""
    return item.get("assignedToName") or item.get("assignedToEmail")


# A feedback user's own address is synthetic and never routable, so it is worth
# no line of output. Anything else is where a triager replies.
FEEDBACK_EMAIL_DOMAIN = "feedback.invalid"


def _reporter_label(item, name_key="reporterName", email_key="reporterEmail"):
    """Name *and* email for whoever filed an item — the reply address is the point.

    A report filed through a feedback widget carries the app's own user in these
    fields, which is usually a different address from the account that holds the
    key (Signum bug #40).
    """
    name = item.get(name_key)
    email = item.get(email_key)
    if email and email.lower().endswith("@" + FEEDBACK_EMAIL_DOMAIN):
        email = None
    if name and email:
        return f"{name} <{email}>"
    return name or email or "?"


def _print_assignee_error(status_code, body, assignee):
    """Turn the server's short assignee error codes into an actionable message.

    Only prints when the failure really is about the assignee — the caller still
    prints its own generic error afterwards for everything else.
    """
    if not assignee or status_code not in (400, 403):
        return
    try:
        err = (json.loads(body) or {}).get("error")
    except (json.JSONDecodeError, TypeError):
        return
    if err == "assignee_not_found":
        print(f"Signum: no portal user found for '{assignee}' — they need to have signed in at least once", file=sys.stderr)
    elif err == "assignee_no_access":
        print(f"Signum: '{assignee}' has no access to this project — grant access first, then assign", file=sys.stderr)


def _filter_by_assignee(items, assignee_filter):
    """Keep items matching an assignee filter.

    `assignee_filter` is an email (matched case-insensitively against the
    assignee's email, or as a substring of their display name so '--assignee
    bjorn' works) or the literal 'none'/'unassigned' for items nobody owns.
    """
    needle = assignee_filter.strip().lower()
    if needle in ("none", "unassigned"):
        return [i for i in items if not i.get("assignedTo")]
    out = []
    for i in items:
        email = (i.get("assignedToEmail") or "").lower()
        name = (i.get("assignedToName") or "").lower()
        if (email and (email == needle or needle in email)) or (name and needle in name):
            out.append(i)
    return out


def _print_backlog_row(item, indent=0, epic_model=False, show_feature=True, show_epic=True):
    """Two lines per item.

    `epic_model` (spec 049): the service has real epics, so an item marked as
    an epic is just an item with sub-items — no [EPIC] tag, and its children
    are counted as `(N sub-items: ...)`. `show_feature` / `show_epic` drop the
    suffixes a grouped view already says in its headers.
    """
    pad = " " * indent
    priority = item.get("priority", "?")
    status = item.get("status", "?")
    title = item.get("title", "untitled")
    number = item.get("number")
    is_epic = item.get("isEpic", False) and not epic_model
    pri_marker = {"high": "!!!", "medium": "!!", "low": "!"}.get(priority, "?")
    # The feature this item delivers, as a number — the list's equivalent of
    # the portal's "Part of" column. Replaces the old "→ project/name" suffix
    # from the promote era.
    feature_ref = _feature_ref(item) if show_feature else None
    feature_suffix = f" · feature {feature_ref}" if feature_ref else ""
    epic_number = item.get("effectiveEpicNumber") if (epic_model and show_epic) else None
    epic_suffix = f" · E{epic_number}" if epic_number else ""
    histogram = ""
    counts = item.get("childStatusCounts") or {}
    if counts:
        order = BACKLOG_STATUSES
        parts = [f"{counts[s]} {s}" for s in order if counts.get(s)]
        if epic_model:
            total = sum(v for v in counts.values() if isinstance(v, int))
            noun = "sub-item" if total == 1 else "sub-items"
            histogram = f" ({total} {noun}: {' · '.join(parts)})" if parts else ""
        else:
            histogram = " · children: " + " · ".join(parts) if parts else ""
    elif is_epic:
        histogram = " · (no items yet)"
    num_str = f"#{number} " if number else ""
    epic_tag = "[EPIC] " if is_epic else ""
    assignee = _assignee_label(item)
    assigned = f"  · @{assignee}" if assignee else ""
    # Spec 023: dates + estimate, with the derived state spelled out. Computed
    # locally — the service has no overdue filter by design.
    timing = format_timing(item)
    state = timing_state("backlog", item)
    if state == "overdue":
        timing += " (OVERDUE)"
    elif state == "late_to_start":
        timing += " (late to start)"
    dep_stage = item.get("deployedStage")
    dep = f" [{dep_stage}]" if dep_stage else ""
    print(f"  {pad}[{pri_marker}] {num_str}{epic_tag}{title}{_tag_suffix(item)}{histogram}")
    print(f"       {pad}{status}{dep}{epic_suffix}{feature_suffix}{assigned}{timing}")


# ── Spec 049: real epics ────────────────────────────────────────────────────
#
# An epic is its own object one level above features: project → epic →
# feature → item (→ one level of sub-items). An item sits under a feature,
# directly under an epic, or at the top; an item under a feature takes the
# feature's epic, and a sub-item its parent's. Epics print as E<n>.
#
# Every command here works against a service from before real epics too: its
# /epics routes answer 404 with the web framework's HTML page, and the CLI
# either falls back to the old "item marked as an epic" behaviour or says the
# service has no real epics yet. `isEpic` is read only on that fallback path.

EPIC_STATUSES = ("idea", "planned", "in_progress", "completed", "archived")
_EPIC_REF_RE = re.compile(r"^[Ee](\d+)$")

NO_EPICS_YET = ("this Signum service has no real epics yet (it predates them). "
                "Update the service, or use the portal")


def _epic_number(ref):
    """3 for 'E3' or 'e3'; None for anything else."""
    m = _EPIC_REF_RE.match(str(ref or "").strip())
    return int(m.group(1)) if m else None


def _is_route_missing(status_code, body):
    """True when a 404 is the 'no such route' page, not the service's own answer.

    A service that has the epic routes answers its 404s (an unknown epic, an
    unknown item) as JSON; one from before them answers with an HTML page.
    """
    if status_code != 404:
        return False
    try:
        json.loads(body)
        return False
    except (json.JSONDecodeError, TypeError, ValueError):
        return True


def _error_code(body):
    """(code, detail) from an error body; the raw body when it isn't JSON."""
    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, TypeError, ValueError):
        return (body, None)
    if isinstance(payload, dict):
        return (payload.get("error", body), payload.get("detail"))
    return (body, None)


def _fetch_epics(headers, service_url, project_id):
    """(epics, error). epics is None with no error when the service has no epics."""
    url = f"{service_url}/api/portal/projects/{urllib.parse.quote(project_id, safe='')}/epics"
    try:
        status_code, body = api_request(url, headers=headers)
    except ConnectionError as e:
        return (None, str(e))
    if status_code == 404:
        return (None, None)
    if status_code != 200:
        return (None, f"HTTP {status_code}: {_error_code(body)[0]}")
    try:
        data = json.loads(body)
    except (json.JSONDecodeError, TypeError):
        return (None, "unreadable answer")
    if isinstance(data, dict):
        data = data.get("epics") or []
    return ([e for e in data if isinstance(e, dict)] if isinstance(data, list) else [], None)


def _require_epics(headers, service_url, project_id):
    """The project's epics, or exit with the reason there are none to work with."""
    epics, err = _fetch_epics(headers, service_url, project_id)
    if err:
        print(f"Signum: failed to read epics for '{project_id}' ({err})", file=sys.stderr)
        sys.exit(1)
    if epics is None:
        print(f"Signum: {NO_EPICS_YET} — nothing was changed", file=sys.stderr)
        sys.exit(1)
    return epics


def _find_epic(epics, ref, project_id):
    """The epic named by 'E3', or exit saying why not."""
    n = _epic_number(ref)
    if n is None:
        print(f"Signum: '{ref}' is not an epic number — write it as E<n>, e.g. E3", file=sys.stderr)
        sys.exit(1)
    for e in epics:
        if e.get("number") == n:
            return e
    print(f"Signum: E{n} not found in '{project_id}' — list the epics with `epics {project_id}`", file=sys.stderr)
    sys.exit(1)


def _epic_label(epic):
    return f"E{epic.get('number')} {epic.get('title', '')}".rstrip()


def _epics_by_id(epics):
    return {e.get("id"): e for e in epics if e.get("id")}


# The service's refusal codes, said plainly with the way out. Codes not listed
# here are printed as the service sent them.
EPIC_ERROR_HINTS = {
    "epic_inherited_from_feature": "the item delivers a feature, and an item under a feature takes the feature's epic. "
                                   "Move the feature instead (epic-set <project> <feature> E<n>), or unlink the item first "
                                   "(backlog-update <project> #N --clear-feature)",
    "epic_inherited_from_parent": "the item is a sub-item, and a sub-item takes its parent's epic. "
                                  "Move the parent instead, or detach it first (backlog-set-parent <project> #N none)",
    "epic_not_found": "that epic does not exist or was deleted (list them with `epics <project>`)",
    "epic_wrong_project": "that epic belongs to another project; an item or feature can only sit under an epic of its own project",
    "has_sub_items": "the item has sub-items of its own, so it cannot become a sub-item (one level only). Move its sub-items first",
    "parent_must_be_top_level": "the parent is itself a sub-item; only a top-level item can have sub-items (one level only)",
    "parent_not_found": "the parent item does not exist or was deleted",
    "parent_wrong_project": "the parent item belongs to another project",
    "parent_self_reference": "an item cannot be its own parent",
    "parent_not_an_epic": "this Signum service only accepts an item marked as an epic as a parent. "
                          "A service with real epics accepts any top-level item",
    "epic_cannot_have_parent": "the item is marked as an epic (the old kind), which cannot have a parent. "
                               "Make it a real epic with epic-promote, or clear the flag in the portal",
    "child_cannot_be_epic": "a sub-item cannot be marked as an epic",
    "feature_differs_from_parent": "the sub-item delivers a different feature from its parent; a sub-item shares its parent's feature",
    "sub_items_have_other_feature": "some sub-items deliver a different feature; a sub-item shares its parent's feature",
    "promote_sub_item": "a sub-item cannot be promoted; promote its parent",
    "promote_needs_sub_items": "only an item with sub-items can be promoted to an epic. "
                               "For a new epic, use epic-create",
    "promote_archived": "an archived item cannot be promoted",
    "invalid_epic_status": f"an epic's status is one of {', '.join(EPIC_STATUSES)}",
    "title_required": "a title is required",
    "invalid_date": "dates are YYYY-MM-DD",
    "timing_forbidden": "only internal users can set dates",
    "owner_not_found": "no portal user with that email; they need to have signed in to Signum at least once",
    "owner_no_access": "that person has no access to this project; grant access first",
}


def _is_epic_refusal(body):
    code = _error_code(body)[0]
    return isinstance(code, str) and code in EPIC_ERROR_HINTS


def _print_epic_refusal(status_code, body, what="request"):
    """Print a refusal with its hint. Always prints something; returns the code."""
    code, _detail = _error_code(body)
    hint = EPIC_ERROR_HINTS.get(code) if isinstance(code, str) else None
    if hint:
        print(f"Signum: refused — {hint} ({code})", file=sys.stderr)
    else:
        print(f"Signum: {what} failed (HTTP {status_code}): {code}", file=sys.stderr)
    return code


def _feature_group_label(item):
    """`012 Advisor onboarding flow`, from the feature fields the backlog list carries."""
    feature_id = item.get("featureId") or ""
    feature_project, _, feature_name = feature_id.partition("/")
    number = item.get("featureNumber")
    label = f"{number:03d}" if isinstance(number, int) else feature_name
    title = item.get("featureTitle")
    if title and title != feature_name:
        label = f"{label} {title}"
    own_project = item.get("projectId")
    if own_project and feature_project and feature_project != own_project:
        label = f"{feature_project} {label}"
    return label


def _count(n, noun):
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def _epic_summary(epic, with_status=True):
    """`in_progress · 2 features · 14 items · @Owner · due 2026-11-30`"""
    parts = [epic.get("status", "?")] if with_status else []
    parts += [_count(epic.get("featureCount") or 0, "feature"), _count(epic.get("itemCount") or 0, "item")]
    owner = epic.get("ownerName") or epic.get("ownerEmail")
    if owner:
        parts.append(f"@{owner}")
    if epic.get("dueDate"):
        parts.append(f"due {str(epic['dueDate'])[:10]}")
    return " · ".join(parts)


def _print_epics_table(epics, include_all=False):
    shown = [e for e in epics if include_all or e.get("status") != "archived"]
    if not shown:
        print("  (no epics)")
        return
    width = min(max(len(_epic_label(e)) for e in shown), 60)
    for e in shown:
        print(f"  {_epic_label(e).ljust(width)}  {_epic_summary(e)}")


def _print_epic_tree(active, epics, include_all=False):
    """The backlog grouped the way the portal's tree shows it (spec 049, M12).

    Epic header, then its features (each with the items delivering it), then
    the items placed directly under it; sub-items indented under their item.
    Then the same for everything with no epic. An item from the old model
    (marked as an epic) is just an item with sub-items here.
    """
    by_id = _epics_by_id(epics)
    present = {i.get("id") for i in active}
    sub_items = {}
    tops = []
    for it in active:
        pid = it.get("parentId")
        if pid and pid in present:
            sub_items.setdefault(pid, []).append(it)
        else:
            tops.append(it)

    groups = {}
    for it in tops:
        eid = it.get("effectiveEpicId")
        # An item delivering a feature in another project may take that
        # project's epic; here it has none.
        groups.setdefault(eid if eid in by_id else None, []).append(it)

    shown = [e for e in epics
             if e.get("id") in groups or include_all or e.get("status") not in ("completed", "archived")]
    for e in shown:
        print(f"  {_epic_label(e)}  [{e.get('status', '?')}] · {_epic_summary(e, with_status=False)}")
        _print_epic_group(groups.get(e.get("id"), []), sub_items, indent=2)
    rest = groups.get(None, [])
    if rest:
        if shown:
            print("  no epic")
            _print_epic_group(rest, sub_items, indent=2)
        else:
            _print_epic_group(rest, sub_items, indent=0)


def _print_epic_group(items, sub_items, indent):
    by_feature = {}
    loose = []
    for it in items:
        if it.get("featureId"):
            by_feature.setdefault(it["featureId"], []).append(it)
        else:
            loose.append(it)
    pad = " " * indent
    for rows in by_feature.values():
        n = len(rows) + sum(len(sub_items.get(r.get("id"), [])) for r in rows)
        status = _item_feature_status(rows[0])
        status_part = f" · {status}" if status else ""
        print(f"  {pad}{_feature_group_label(rows[0])}  feature{status_part} · {_count(n, 'item')}")
        for r in rows:
            _print_tree_item(r, sub_items, indent + 2, show_feature=False)
    for r in loose:
        _print_tree_item(r, sub_items, indent)


def _print_tree_item(item, sub_items, indent, show_feature=True):
    _print_backlog_row(item, indent=indent, epic_model=True, show_feature=show_feature, show_epic=False)
    for k in sub_items.get(item.get("id"), []):
        same_feature = k.get("featureId") == item.get("featureId")
        _print_backlog_row(k, indent=indent + 2, epic_model=True,
                           show_feature=show_feature or not same_feature, show_epic=False)


def _plugin_version():
    """This plugin's version, read from the manifest beside the script.

    The portal shows the latest published version; without this there was no
    way to find out whether the copy you are running is that one.
    """
    manifest = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            ".claude-plugin", "plugin.json")
    try:
        with open(manifest, encoding="utf-8") as fh:
            return json.load(fh).get("version", "unknown")
    except Exception:
        return "unknown"


_CROSS_REF = re.compile(r"^([a-z0-9][a-z0-9-]*)#(\d+)$", re.I)


def _split_cross_ref(project_id, ref):
    """'other-project#12' names an item in another project; anything else
    ('#12', '12', a uuid) stays in project_id. Returns (project, ref)."""
    m = _CROSS_REF.match(str(ref or "").strip())
    if m:
        return (m.group(1).lower(), f"#{m.group(2)}")
    return (project_id, ref)


def _dep_ref(d, home):
    """How a linked item is named: #N at home, project#N elsewhere."""
    if d.get("restricted"):
        return f"(an item in {d.get('projectName') or d.get('projectId')})"
    pid = d.get("projectId") or home
    prefix = "" if pid == home else pid
    return f"{prefix}#{d.get('number')}"


def _dep_label(d, home):
    if d.get("restricted"):
        return _dep_ref(d, home)
    return f"{_dep_ref(d, home)} {d.get('title', '')}".rstrip()


def _resolve_backlog_id(headers, service_url, project_id, ref):
    """Resolve a backlog reference (uuid, '#42', or '42') to its uuid id within a project.

    Returns (id, item_dict) or (None, None) if not found.
    """
    if not ref:
        return (None, None)
    s = str(ref).lstrip("#").strip()
    # If it looks like a UUID (has dashes), treat as id
    if "-" in s and len(s) >= 32:
        # Fetch via list (single round-trip, project-scoped)
        url = f"{service_url}/api/portal/projects/{project_id}/backlog"
        sc, body = api_request(url, headers=headers)
        if sc != 200:
            return (None, None)
        for it in json.loads(body):
            if it.get("id") == s:
                return (s, it)
        return (None, None)
    # Otherwise treat as numeric #N
    try:
        n = int(s)
    except ValueError:
        return (None, None)
    url = f"{service_url}/api/portal/projects/{project_id}/backlog"
    sc, body = api_request(url, headers=headers)
    if sc != 200:
        return (None, None)
    for it in json.loads(body):
        if it.get("number") == n:
            return (it.get("id"), it)
    return (None, None)


def _fetch_backlog_detail(headers, service_url, project_id, ref):
    """Fetch a full backlog item (with parent/children/comments) by ref.

    Uses the `by-number` endpoint which returns the richer payload; falls
    back to the list+filter path for UUID refs. Returns (item_dict, error_str)
    where item_dict is None on miss.
    """
    s = str(ref).lstrip("#").strip()
    # UUID path: list lookup (no single-item-by-uuid portal route)
    if "-" in s and len(s) >= 32:
        _id, item = _resolve_backlog_id(headers, service_url, project_id, ref)
        return (item, None) if item else (None, f"backlog item '{ref}' not found")
    try:
        n = int(s)
    except ValueError:
        return (None, f"invalid backlog reference '{ref}'")
    url = f"{service_url}/api/portal/projects/{project_id}/backlog/by-number/{n}"
    sc, body = api_request(url, headers=headers)
    if sc == 404:
        return (None, f"backlog item #{n} not found in '{project_id}'")
    if sc != 200:
        return (None, f"fetch failed (HTTP {sc})")
    return (json.loads(body), None)


def view_backlog(project_id, ref, as_json=False):
    """Show full details for a single backlog item by uuid, '#N', or 'N'.

    The listing view (`backlog`) intentionally elides description and
    metadata to stay scannable. Anyone implementing an item needs the
    full description — that's what this command surfaces, along with
    parent, children (for epics), and comments.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    projects = config.api_projects(cfg, project_id)
    if not projects:
        print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
        sys.exit(1)

    item, err = _fetch_backlog_detail(headers, service_url, project_id, ref)
    if not item:
        print(f"Signum: {err}", file=sys.stderr)
        sys.exit(1)

    if as_json:
        print(json.dumps(item, indent=2, ensure_ascii=False))
        return

    number = item.get("number")
    title = item.get("title", "untitled")
    status = item.get("status", "?")
    priority = item.get("priority", "?")
    pri_marker = {"high": "!!!", "medium": "!!", "low": "!"}.get(priority, "?")
    # The [EPIC] tag is the old model's; a service with real epics sends
    # effectiveEpicId, and there an item marked as an epic is just an item.
    is_epic = item.get("isEpic", False) and "effectiveEpicId" not in item
    epic_tag = "[EPIC] " if is_epic else ""
    description, _ = _strip_inline_images(item.get("description") or "")
    if not description:
        description = "(no description)"
    parent = item.get("parent")
    children = item.get("children") or []
    comments = item.get("comments") or []
    created_by = _reporter_label(item, "createdByName", "createdByEmail")
    if created_by == "?":
        created_by = item.get("createdBy", "?")
    created = item.get("createdAt", "?")
    updated = item.get("updatedAt", "?")

    num_str = f"#{number} " if number else ""
    print(f"{num_str}[{pri_marker} {priority}] {epic_tag}{title}")
    print(f"  status:    {status}")
    print(f"  author:    {created_by}")
    print(f"  assignee:  {_assignee_label(item) or '(unassigned)'}")
    tag_names = _tag_names(item)
    if tag_names:
        print(f"  tags:      {' '.join('#' + n for n in tag_names)}")
    if parent:
        p_num = parent.get("number")
        p_label = f"#{p_num} {parent.get('title', '')}".strip()
        print(f"  parent:    {p_label}")

    # Dependencies. Printed with each one's own status, because "blocked" on
    # its own tells you that you are stuck without telling you on what — and
    # the whole reason to look is to find out what to chase.
    # A linked item can sit in another project. It is shown as project#N, or —
    # when you cannot read that project — only by the project's name: the
    # service sends nothing more.
    home = item.get("projectId") or project_id
    depends_on = item.get("dependsOn") or []
    if depends_on:
        print("  depends on:")
        for d in depends_on:
            done = d.get("status") in ("completed", "archived")
            tick = "x" if done else " "
            print(f"    [{tick}] {_dep_label(d, home)} — {d.get('status')}")

    blocks = [b for b in (item.get("blocks") or []) if not b.get("restricted")]
    hidden = item.get("blocksRestricted") or []
    if blocks or hidden:
        refs = [_dep_ref(b, home) for b in blocks]
        refs += [f"{g.get('count')} item(s) in {g.get('projectName')}" for g in hidden]
        print(f"  blocking:  {', '.join(refs)}")
    if children:
        order = BACKLOG_STATUSES
        cstat = {s: 0 for s in order}
        for c in children:
            s = c.get("status")
            if s in cstat:
                cstat[s] += 1
        parts = [f"{cstat[s]} {s}" for s in order if cstat[s]]
        if parts:
            print(f"  children:  {' · '.join(parts)}")
    deployed = _deployed_line(item)
    if deployed:
        print(f"  deployed:  {deployed}")
    feature = _feature_line(item)
    if feature:
        print(f"  feature:   {feature}")
    # Spec 049: the epic the item belongs to, and why — an item under a
    # feature or a parent takes theirs, and can't be moved on its own.
    if item.get("effectiveEpicNumber"):
        via = {"feature": " (via its feature)", "parent": " (via its parent)"}.get(item.get("epicInheritedFrom"), "")
        print(f"  epic:      E{item['effectiveEpicNumber']} {item.get('effectiveEpicTitle') or ''}".rstrip() + via)
    if item.get("promotedToEpicNumber"):
        print(f"  promoted:  became epic E{item['promotedToEpicNumber']}")
    print(f"  created:   {created}")
    if updated != created:
        print(f"  updated:   {updated}")
    # The portal detail route is /backlog/[number] (it does Number(params.number)),
    # so the link must use the item number, not its uuid. Legacy items without a
    # number have no detail page — skip the link rather than print a 404.
    if number:
        print(f"  portal:    {service_url}/portal/{project_id}/backlog/{number}")
    print()
    print("Description:")
    print(description)

    if children:
        print()
        print(f"Children ({len(children)}):")
        for c in children:
            cn = c.get("number")
            cpri = {"high": "!!!", "medium": "!!", "low": "!"}.get(c.get("priority", ""), "?")
            print(f"  [{cpri}] #{cn} {c.get('title', 'untitled')}  ({c.get('status', '?')})")

    if comments:
        print()
        print(f"Comments ({len(comments)}):")
        comment_images = _comment_images_by_id(headers, service_url, item["id"]) if item.get("id") else {}
        for c in comments:
            author = c.get("author") or c.get("authorType", "anonymous")
            print(f"  · {author} — {c.get('createdAt', '?')}  [id: {c.get('id', '')}]")
            body = (c.get("body") or "").strip()
            for line in body.splitlines() or [""]:
                print(f"      {line}")
            _print_comment_images(comment_images.get(c.get("id")), indent="      ")


def _require_comment_body(body_text, command):
    """Validate a comment body, rejecting the flag-shaped ones.

    Comment bodies are positional, so `backlog-comment <proj> #18 --body "..."`
    puts the literal string "--body" in the comment and throws the real text
    away without complaint. That is not hypothetical — it happened, and the
    comment sat there reading "--body" until someone listed the thread.
    A body that starts with "--" is a mistyped flag far more often than it is
    something a person meant to say.
    """
    if body_text is None or not body_text.strip():
        print("Signum: comment body is required", file=sys.stderr)
        sys.exit(1)
    if body_text.strip().startswith("--"):
        print(
            f"Signum: '{body_text.strip().split()[0]}' looks like a flag, not a comment.\n"
            f"        The body is positional — pass it directly:\n"
            f'         specs-cli.py {command} <project> <ref> "your comment"',
            file=sys.stderr,
        )
        sys.exit(1)
    return body_text


def add_backlog_comment(project_id, ref, body_text, images=None):
    """Add a comment to a backlog item, with images when given."""
    body_text = _comment_body_for(body_text, images, "backlog-comment")
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, ref)
    if not item_id:
        print(f"Signum: backlog item '{ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)

    if images:
        comment = _send_comment_with_images(headers, service_url, item_id, body_text, images)
        print(f"Signum: comment added to #{item.get('number')} with {len(images)} image(s) — id {comment.get('id', '?')}")
        return

    url = f"{service_url}/api/portal/backlog/{item_id}/comments"
    # Pass a dict, not pre-encoded bytes: api_request only attaches the JSON
    # body + Content-Type for dict/str data (bytes falls through both branches,
    # sending an empty body → server 400 "body is required").
    sc, body = api_request(url, method="POST", headers=headers, data={"body": body_text})
    if sc not in (200, 201):
        print(f"Signum: comment failed (HTTP {sc}): {body[:200] if body else ''}", file=sys.stderr)
        sys.exit(1)
    resp = json.loads(body) if body else {}
    print(f"Signum: comment added to #{item.get('number')} — id {resp.get('id', '?')}")


def depend_backlog(project_id, ref, on_ref, remove=False):
    """Add or remove 'this item waits for that one'.

    The service owns the consequences: it rejects a dependency that would make
    two items wait for each other, and it moves the item's status to blocked
    (or back off it) in the same transaction. This end only resolves the two
    references and reports what the service decided.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, ref)
    if not item_id:
        print(f"Signum: backlog item '{ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)

    # The blocker may be in another project: 'other-project#12'.
    on_project, on_local = _split_cross_ref(project_id, on_ref)
    shown = on_local if on_project == project_id else f"{on_project}{on_local}"
    a = item.get("number")
    base = f"{service_url}/api/portal/backlog/{item_id}/dependencies"

    if remove:
        # Removal is by the link's own id, found on the item itself — which
        # also works for a blocker in a project you cannot read, as long as
        # you can say which one you mean.
        sc, body = api_request(f"{service_url}/api/portal/projects/{project_id}/backlog/by-number/{a}", headers=headers)
        deps = (json.loads(body) or {}).get("dependsOn", []) if sc == 200 else []
        want = str(on_local).lstrip("#")
        match = [
            d for d in deps
            if not d.get("restricted")
            and (d.get("projectId") or project_id) == on_project
            and (str(d.get("number")) == want or d.get("id") == want)
        ]
        if not match:
            hidden = [d for d in deps if d.get("restricted") and d.get("projectId") == on_project]
            if hidden:
                print(f"Signum: #{a} waits on an item in a project you cannot read ({on_project}). "
                      "Remove it with the × on the item's page in the portal.", file=sys.stderr)
            else:
                print(f"Signum: #{a} does not depend on {shown} — nothing to remove")
                return
            sys.exit(1)
        link = match[0]
        q = f"linkId={link['linkId']}" if link.get("linkId") else f"dependsOnId={link.get('id')}"
        sc, body = api_request(f"{base}?{q}", method="DELETE", headers=headers)
        on_item = link
    else:
        on_id, on_item = _resolve_backlog_id(headers, service_url, on_project, on_local)
        if not on_id:
            print(f"Signum: backlog item '{shown}' not found, or you have no access to '{on_project}'", file=sys.stderr)
            sys.exit(1)
        sc, body = api_request(base, method="POST", headers=headers, data={"dependsOnId": on_id})

    if sc not in (200, 201):
        # The cycle check comes back as 400 with a sentence worth showing
        # verbatim — it names both items.
        detail = ""
        try:
            detail = (json.loads(body) or {}).get("error", "")
        except Exception:
            detail = (body or "")[:200]
        print(f"Signum: dependency change failed (HTTP {sc}): {detail}", file=sys.stderr)
        sys.exit(1)

    if remove:
        print(f"Signum: #{a} no longer depends on {shown}")
    else:
        print(f"Signum: #{a} now depends on {shown} — {on_item.get('title', '')}")
    print("Signum: run 'view-backlog' to see the status the service settled on")


def list_backlog_comments(project_id, ref, as_json=False):
    """List comments on a backlog item. Uses the by-number endpoint which
    already returns embedded comments — saves a round trip."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item, err = _fetch_backlog_detail(headers, service_url, project_id, ref)
    if not item:
        print(f"Signum: {err}", file=sys.stderr)
        sys.exit(1)

    comments = item.get("comments") or []
    images = _comment_images_by_id(headers, service_url, item["id"]) if comments and item.get("id") else {}
    for c in comments:
        if images.get(c.get("id")):
            c["attachments"] = images[c.get("id")]
    if as_json:
        print(json.dumps(comments, indent=2, ensure_ascii=False))
        return

    if not comments:
        print(f"Signum: no comments on backlog #{item.get('number')}")
        return
    print(f"Signum: {len(comments)} comment(s) on backlog #{item.get('number')}")
    print()
    for c in comments:
        author = c.get("author") or c.get("authorType", "anonymous")
        print(f"· {author} — {c.get('createdAt', '?')}  [id: {c.get('id', '')}]")
        body = (c.get("body") or "").strip()
        for line in body.splitlines() or [""]:
            print(f"    {line}")
        _print_comment_images(c.get("attachments"))
        print()


def edit_backlog_comment(project_id, ref, comment_id, body_text, images=None):
    """Edit a comment on a backlog item, adding images when given. Author only on the server."""
    body_text = _comment_body_for(body_text, images, "edit-backlog-comment")

    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, ref)
    if not item_id:
        print(f"Signum: backlog item '{ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)

    if images:
        _send_comment_with_images(headers, service_url, item_id, body_text, images, comment_id=comment_id)
        print(f"Signum: comment {comment_id} on backlog #{item.get('number')} edited, {len(images)} image(s) added")
        return

    url = f"{service_url}/api/portal/backlog/{item_id}/comments/{comment_id}"
    try:
        status_code, resp = api_request(
            url, method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"body": body_text},
        )
    except ConnectionError as e:
        print(f"Signum: failed to edit comment — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 403:
        print("Signum: you can only edit your own comments", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: comment {comment_id} not found on backlog #{item.get('number')}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        try:
            err = json.loads(resp).get("error", resp)
        except (json.JSONDecodeError, AttributeError):
            err = resp
        print(f"Signum: failed to edit comment (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: comment {comment_id} on backlog #{item.get('number')} edited")


def delete_backlog_comment(project_id, ref, comment_id):
    """Delete a comment from a backlog item."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, ref)
    if not item_id:
        print(f"Signum: backlog item '{ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)

    url = f"{service_url}/api/portal/backlog/{item_id}/comments/{comment_id}"
    sc, body = api_request(url, method="DELETE", headers=headers)
    if sc not in (200, 204):
        print(f"Signum: delete failed (HTTP {sc}): {body[:200] if body else ''}", file=sys.stderr)
        sys.exit(1)
    print(f"Signum: deleted comment {comment_id} from backlog #{item.get('number')}")


# Spec 023: `promote_backlog` removed along with the endpoint it called. There
# is no hard link between a backlog item and a feature any more — the
# relationship lives in comments and descriptive text. To spec an item:
#
#   specs-cli.py create-feature <project> <NNN-name>
#   specs-cli.py create-doc     <project> <NNN-name> spec.md
#   specs-cli.py backlog-comment <project> #N "Specced as <NNN-name>"


def restore_backlog(project_id, ref):
    """Restore a soft-deleted backlog item (internal users only)."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item_id, _item = _resolve_backlog_id(headers, service_url, project_id, ref)
    if not item_id:
        print(f"Signum: backlog item '{ref}' not found in '{project_id}' (deleted items aren't in the active list — pass the uuid)", file=sys.stderr)
        sys.exit(1)

    url = f"{service_url}/api/portal/backlog/{item_id}/restore"
    sc, body = api_request(url, method="POST", headers=headers, data=None)
    if sc not in (200, 201):
        print(f"Signum: restore failed (HTTP {sc}): {body[:200] if body else ''}", file=sys.stderr)
        sys.exit(1)
    resp = json.loads(body) if body else {}
    print(f"Signum: restored backlog #{resp.get('number', '?')} — {resp.get('title', '?')}")


def create_backlog_item(project_id, title, description=None, priority="medium", parent=None, epic=None, assignee=None, tags=None):
    """Create a new backlog item. `parent` may be a uuid or a numeric #N reference
    to any top-level item (spec 049; older services accept only an item marked
    as an epic, and say so).
    `epic` (spec 049) is a real epic, 'E3', to file the item directly under.
    A sub-item takes its parent's epic, so the two don't combine.
    `assignee` is an email (spec 022) — optional, omitted means unassigned.
    `tags` (spec 027) is a list of existing tag slugs or names; coining a new
    tag is a separate, permission-gated act, so an unknown name fails here
    rather than quietly growing the project's vocabulary."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    if epic and parent:
        print("Signum: --epic and --parent don't combine — a sub-item takes its parent's epic.\n"
              "        Put the parent under the epic instead (epic-set <project> #N E<n>)", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    epic_row = None
    if epic:
        epic_row = _find_epic(_require_epics(headers, service_url, project_id), epic, project_id)

    parent_id = None
    if parent:
        parent_id, parent_item = _resolve_backlog_id(headers, service_url, project_id, parent)
        if not parent_id:
            print(f"Signum: parent '{parent}' not found in project '{project_id}'", file=sys.stderr)
            sys.exit(1)
        if parent_item.get("parentId"):
            print(f"Signum: '#{parent_item.get('number')}' is itself a sub-item — only a top-level item can have sub-items", file=sys.stderr)
            sys.exit(1)

    url = f"{service_url}/api/portal/projects/{project_id}/backlog"
    payload = {"title": title, "description": description, "priority": priority}
    if parent_id:
        payload["parentId"] = parent_id
    if epic_row:
        payload["epicId"] = epic_row["id"]
    if assignee:
        payload["assignedTo"] = assignee
    if tags:
        payload["tags"] = tags

    try:
        status_code, body = api_request(
            url, method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to create backlog item — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 404:
        try:
            err_body = json.loads(body)
        except (json.JSONDecodeError, TypeError):
            err_body = {}
        if err_body.get("error") == "project_not_found":
            print(
                f"Signum: project '{project_id}' is not registered with Signum.\n"
                f"        Your local config lists it, but the server doesn't know about it.\n"
                f"        Run `python3 scripts/bootstrap-specs.py {project_id} <specs-path>` from ops-cortex-core,\n"
                f"        or check the canonical list via the portal at /api/portal/projects.",
                file=sys.stderr,
            )
            sys.exit(1)
    if status_code not in (200, 201):
        _print_assignee_error(status_code, body, assignee)
        if _print_tag_error(status_code, body):
            sys.exit(1)
        if _is_epic_refusal(body):
            _print_epic_refusal(status_code, body)
            sys.exit(1)
        print(f"Signum: failed to create backlog item (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    item = json.loads(body)
    kind = "backlog item"
    if parent_id:
        parent_note = f" under #{parent_item.get('number')}"
    elif epic_row:
        parent_note = f" under {_epic_label(epic_row)}"
    else:
        parent_note = ""
    assigned_note = f", assigned to {_assignee_label(item) or assignee}" if assignee else ""
    tag_note = f", tagged {' '.join('#' + n for n in _tag_names(item))}" if _tag_names(item) else ""
    print(f"Signum: created {kind} '{item.get('title')}' in '{project_id}' (priority: {item.get('priority')}){parent_note}{assigned_note}{tag_note}")
    # The portal detail route takes the item number, not its uuid (see view-backlog).
    # No number in the response means no link, rather than one that 404s.
    if item.get("number"):
        print(f"  portal: {service_url}/portal/{project_id}/backlog/{item['number']}")


def set_backlog_parent(project_id, item_ref, parent_ref):
    """Set or clear the parent of a backlog item. parent_ref of 'none' clears."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, item_ref)
    if not item_id:
        print(f"Signum: item '{item_ref}' not found in project '{project_id}'", file=sys.stderr)
        sys.exit(1)

    if str(parent_ref).lower() in ("none", "null", ""):
        new_parent_id = None
    else:
        new_parent_id, new_parent_item = _resolve_backlog_id(headers, service_url, project_id, parent_ref)
        if not new_parent_id:
            print(f"Signum: parent '{parent_ref}' not found in project '{project_id}'", file=sys.stderr)
            sys.exit(1)
        # Spec 049: any top-level item may have sub-items. An older service
        # still wants an item marked as an epic, and says so (parent_not_an_epic).
        if new_parent_item.get("parentId"):
            print(f"Signum: '#{new_parent_item.get('number')}' is itself a sub-item — only a top-level item can have sub-items", file=sys.stderr)
            sys.exit(1)

    url = f"{service_url}/api/portal/backlog/{item_id}"
    try:
        status_code, body = api_request(
            url, method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"parentId": new_parent_id},
        )
    except ConnectionError as e:
        print(f"Signum: failed to update parent — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        _print_epic_refusal(status_code, body, what="updating the parent")
        sys.exit(1)

    if new_parent_id:
        print(f"Signum: '#{item.get('number')}' is now a sub-item of '#{new_parent_item.get('number')}'")
    else:
        print(f"Signum: '#{item.get('number')}' parent cleared (now top-level)")


def update_backlog_item(project_id, item_ref, fields, tag_edit=None):
    """Update title/description/priority/status/assignedTo and more on an item.

    `fields` is a dict of {api_key: value} to PATCH. Caller is responsible for
    only passing keys the server understands. parentId changes go via
    set_backlog_parent and epic changes via epic-set (spec 049) for clearer
    error reporting; assignedTo flips through here (None unassigns — spec 022).

    `tag_edit` (spec 027) is {replace, add, remove, clear}. The API takes the
    resulting set rather than a delta, so add/remove are folded against the
    item's current tags once it has been resolved — which is why this can't be
    done by the caller before the round-trip.
    """
    if not fields and not tag_edit:
        print("Signum: nothing to update — pass at least one of --title/--description/--priority/--status/--assignee/--unassign/--feature/--clear-feature/--milestone/--unmilestone", file=sys.stderr)
        sys.exit(1)

    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, item_ref)
    if not item_id:
        print(f"Signum: item '{item_ref}' not found in project '{project_id}'", file=sys.stderr)
        sys.exit(1)

    if tag_edit:
        next_tags = _resolve_tag_edit(item.get("tags"), **tag_edit)
        if next_tags is not None:
            fields = {**fields, "tags": next_tags}

    url = f"{service_url}/api/portal/backlog/{item_id}"
    try:
        status_code, body = api_request(
            url, method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data=fields,
        )
    except ConnectionError as e:
        print(f"Signum: failed to update item — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        _print_assignee_error(status_code, body, fields.get("assignedTo"))
        if _print_tag_error(status_code, body):
            sys.exit(1)
        if "feature" in fields and _print_feature_error(status_code, body):
            sys.exit(1)
        if _is_epic_refusal(body):
            _print_epic_refusal(status_code, body)
            sys.exit(1)
        try:
            err = json.loads(body).get("error", body)
        except (json.JSONDecodeError, AttributeError):
            err = body
        print(f"Signum: failed to update item (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    if "feature" in fields:
        _check_feature_took(body, fields["feature"])

    changed = ", ".join(f"{k}={v!r}" for k, v in fields.items())
    print(f"Signum: updated '#{item.get('number')}' ({changed})")


def _print_feature_error(status_code, body):
    """Surface the server's explanation for a refused --feature, if it gave one.

    A bare feature name resolves only inside the item's own project, and the
    server's `detail` says how to name one elsewhere (`project/feature-name`).
    The generic "failed (HTTP 404): feature_not_found" drops exactly that hint.
    """
    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, TypeError):
        return False
    detail = payload.get("detail") if isinstance(payload, dict) else None
    if not detail:
        return False
    print(f"Signum: could not set feature (HTTP {status_code}): {detail}", file=sys.stderr)
    return True


def _check_feature_took(body, requested):
    """Confirm the server actually stored the feature link.

    A service that predates item → feature links answers the PATCH with 200 and
    silently drops the unknown `feature` key, so the status code cannot be
    trusted here. Reading the value back off the response can: it is what the
    service now holds. No version constant to keep in step with a release.
    """
    try:
        stored = json.loads(body).get("featureId")
    except (json.JSONDecodeError, AttributeError):
        stored = None
    if requested is None:
        took = stored is None
    else:
        # The server stores `project/feature-name`; a bare name matches its tail.
        took = stored is not None and (stored == requested or stored.endswith("/" + requested))
    if not took:
        print("Signum: this service does not support item→feature links yet — "
              "update the service, or record the link in a comment for now", file=sys.stderr)
        sys.exit(1)


def _epic_cli_context(project_id):
    """(headers, service_url) for an epic command, or exit with the reason."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    return headers, cfg["service_url"]


def _fetch_backlog_list(headers, service_url, project_id):
    """Every backlog item of a project as the list endpoint returns it, or exit."""
    url = f"{service_url}/api/portal/projects/{project_id}/backlog"
    try:
        status_code, body = api_request(url, headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to fetch backlog for '{project_id}' — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: failed to fetch backlog for '{project_id}' (HTTP {status_code})", file=sys.stderr)
        sys.exit(1)
    data = json.loads(body)
    return data if isinstance(data, list) else []


def _item_by_ref(items, ref):
    """The item named by '#N', 'N' or a uuid, or None."""
    s = str(ref or "").lstrip("#").strip()
    for it in items:
        if it.get("id") == s or (s.isdigit() and it.get("number") == int(s)):
            return it
    return None


def _fetch_project_features(headers, service_url, project_id):
    """The portal's feature list for a project — a bare array on older
    services, `{features, viewer}` from spec 048 on. [] on any failure."""
    try:
        status_code, body = api_request(
            f"{service_url}/api/portal/projects/{urllib.parse.quote(project_id, safe='')}/features",
            headers=headers,
        )
        if status_code != 200:
            return []
        data = json.loads(body)
    except (ConnectionError, json.JSONDecodeError, TypeError):
        return []
    rows = data.get("features") if isinstance(data, dict) else data
    return [f for f in rows if isinstance(f, dict)] if isinstance(rows, list) else []


def _find_feature(features, ref, project_id):
    """A feature by name, `project/name`, or number ('019', '19'). None if no match."""
    s = str(ref or "").strip()
    for f in features:
        if s in (f.get("id"), f.get("name")) or f.get("id") == f"{project_id}/{s}":
            return f
    if s.isdigit():
        for f in features:
            if f.get("number") == int(s):
                return f
    return None


def _feature_short(feature):
    number = feature.get("number")
    return f"{number:03d}" if isinstance(number, int) else (feature.get("name") or feature.get("id", "?"))


def list_epics(project_id, include_all=False, as_json=False):
    """`epics <project>`: the project's real epics (spec 049).

    Against a service from before real epics, lists the items marked as epics
    (the old kind) instead, and says that is what they are.
    """
    headers, service_url = _epic_cli_context(project_id)
    epics, err = _fetch_epics(headers, service_url, project_id)
    if err:
        print(f"Signum: failed to read epics for '{project_id}' ({err})", file=sys.stderr)
        sys.exit(1)
    if epics is None:
        old = [i for i in _fetch_backlog_list(headers, service_url, project_id) if i.get("isEpic")
               and (include_all or i.get("status") not in ("completed", "archived"))]
        if as_json:
            print(json.dumps(old, indent=2, ensure_ascii=False))
            return
        print(f"Signum: {NO_EPICS_YET}.", file=sys.stderr)
        print(f"Signum: {len(old)} item(s) marked as epics (the old kind) in '{project_id}':")
        print()
        if not old:
            print("  (none)")
        for item in old:
            _print_backlog_row(item, indent=0)
        return
    if as_json:
        print(json.dumps(epics, indent=2, ensure_ascii=False))
        return
    shown = [e for e in epics if include_all or e.get("status") != "archived"]
    print(f"Signum: {len(shown)} epic(s) in '{project_id}'")
    print()
    _print_epics_table(epics, include_all=include_all)


def create_epic(project_id, title, description=None, status=None, due=None, owner=None):
    """`epic-create`: a new real epic (spec 049). Needs the right to create backlog items."""
    if status and status not in EPIC_STATUSES:
        print(f"Signum: --status must be one of {', '.join(EPIC_STATUSES)}; got '{status}'", file=sys.stderr)
        sys.exit(1)
    if due and not re.match(r"^\d{4}-\d{2}-\d{2}$", due):
        print(f"Signum: --due must be YYYY-MM-DD; got '{due}'", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    payload = {"title": title}
    if description:
        payload["description"] = description
    if status:
        payload["status"] = status
    if due:
        payload["dueDate"] = due
    if owner:
        payload["ownerId"] = owner
    url = f"{service_url}/api/portal/projects/{urllib.parse.quote(project_id, safe='')}/epics"
    try:
        status_code, body = api_request(url, method="POST",
                                        headers={**headers, "Content-Type": "application/json"}, data=payload)
    except ConnectionError as e:
        print(f"Signum: failed to create epic — {e}", file=sys.stderr)
        sys.exit(1)
    if _is_route_missing(status_code, body):
        print(f"Signum: {NO_EPICS_YET} — nothing was created", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        _print_epic_refusal(status_code, body, what="creating the epic")
        sys.exit(1)
    epic = json.loads(body)
    print(f"Signum: created {_epic_label(epic)} in '{project_id}' [{epic.get('status', 'idea')}]")
    if epic.get("number"):
        print(f"  portal: {service_url}/portal/{project_id}/epics/E{epic['number']}")


def set_epic(project_id, target_ref, epic_ref):
    """`epic-set`: put an item or a feature under an epic, or none (spec 049).

    `#N` names an item; anything else a feature (name, project/name or number).
    An item's own epic can only be set when it is top-level and delivers no
    feature; otherwise it takes its feature's or parent's epic, and the
    service refuses — the refusal is printed with the way out.
    """
    headers, service_url = _epic_cli_context(project_id)
    epics = _require_epics(headers, service_url, project_id)
    clear = str(epic_ref).lower() in ("none", "null", "-")
    epic = None if clear else _find_epic(epics, epic_ref, project_id)
    epic_id = epic["id"] if epic else None
    items = _fetch_backlog_list(headers, service_url, project_id)

    is_item = str(target_ref).startswith("#") or ("-" in str(target_ref) and len(str(target_ref)) >= 32)
    feature = None
    if not is_item:
        feature = _find_feature(_fetch_project_features(headers, service_url, project_id), target_ref, project_id)
        if not feature:
            hint = f" — write #{target_ref} for an item" if str(target_ref).isdigit() and _item_by_ref(items, target_ref) else ""
            print(f"Signum: no feature '{target_ref}' in '{project_id}'{hint}", file=sys.stderr)
            sys.exit(1)

    if feature:
        # A feature id is `<project>/<name>`, so it goes in the query string,
        # as every other feature command sends it; `/api/features/<id>` is no route.
        url = f"{service_url}/api/features/lookup?id={urllib.parse.quote(feature['id'], safe='')}"
        label = f"Feature {_feature_short(feature)}"
    else:
        item = _item_by_ref(items, target_ref)
        if not item:
            print(f"Signum: item '{target_ref}' not found in project '{project_id}'", file=sys.stderr)
            sys.exit(1)
        url = f"{service_url}/api/portal/backlog/{item['id']}"
        label = f"#{item.get('number')}"

    try:
        status_code, body = api_request(url, method="PATCH",
                                        headers={**headers, "Content-Type": "application/json"},
                                        data={"epicId": epic_id})
    except ConnectionError as e:
        print(f"Signum: failed to set the epic — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        code, _detail = _error_code(body)
        if not feature and code == "epic_inherited_from_feature":
            feat = f"feature {item['featureNumber']:03d}" if isinstance(item.get("featureNumber"), int) else "a feature"
            current = item.get("effectiveEpicNumber")
            under = f", which is under E{current}" if current else ""
            print(f"Signum: refused — {label} delivers {feat}{under}, and an item under a feature takes the feature's epic.\n"
                  f"        Move the feature instead (epic-set {project_id} <feature> {epic_ref}),\n"
                  f"        or unlink {label} first (backlog-update {project_id} {label} --clear-feature).", file=sys.stderr)
        elif not feature and code == "epic_inherited_from_parent":
            parent = next((i for i in items if i.get("id") == item.get("parentId")), None)
            p = f"#{parent.get('number')}" if parent else "its parent"
            print(f"Signum: refused — {label} is a sub-item of {p}, and a sub-item takes its parent's epic.\n"
                  f"        Move {p} instead (epic-set {project_id} {p} {epic_ref}),\n"
                  f"        or detach {label} first (backlog-set-parent {project_id} {label} none).", file=sys.stderr)
        elif status_code == 404 and feature:
            # A JSON 404 is the service saying the feature is gone; anything
            # else (an HTML page) means the request reached no route at all.
            try:
                json.loads(body)
                print(f"Signum: feature '{feature['id']}' not found", file=sys.stderr)
            except (json.JSONDecodeError, TypeError, ValueError):
                print(f"Signum: setting the epic failed — HTTP 404 from {url}, which is not a Signum API route",
                      file=sys.stderr)
        else:
            _print_epic_refusal(status_code, body, what="setting the epic")
        sys.exit(1)

    # A service that predates the field would ignore it and answer 200.
    try:
        row = json.loads(body)
    except (json.JSONDecodeError, TypeError):
        row = None
    if isinstance(row, dict) and "epicId" not in row:
        print(f"Signum: {NO_EPICS_YET} — nothing was changed", file=sys.stderr)
        sys.exit(1)

    where = f"under {_epic_label(epic)}" if epic else "under no epic"
    if feature:
        following = [i for i in items if i.get("featureId") == feature["id"]
                     and i.get("status") not in ("completed", "archived")]
        tail = f" {_count(len(following), 'open item')} follow{'s' if len(following) == 1 else ''} it." if following else ""
        print(f"Signum: {label} is now {where}.{tail}")
    else:
        print(f"Signum: {label} is now {where}.")
        subs = [i for i in items if i.get("parentId") == item["id"]]
        if subs:
            print(f"        Its {_count(len(subs), 'sub-item')} follow{'s' if len(subs) == 1 else ''} it.")


def promote_epic(project_id, item_ref, confirmed=False):
    """`epic-promote`: turn an item with sub-items (the old kind of epic) into
    a real epic (spec 049). Shows the service's plan; acts only when confirmed.
    Internal users only — the service refuses anyone else.
    """
    headers, service_url = _epic_cli_context(project_id)
    items = _fetch_backlog_list(headers, service_url, project_id)
    item = _item_by_ref(items, item_ref)
    if not item:
        print(f"Signum: item '{item_ref}' not found in project '{project_id}'", file=sys.stderr)
        sys.exit(1)
    label = f"#{item.get('number')}"
    url = f"{service_url}/api/portal/backlog/{item['id']}/promote"

    def _post(data):
        try:
            sc, b = api_request(url, method="POST", headers={**headers, "Content-Type": "application/json"}, data=data)
        except ConnectionError as e:
            print(f"Signum: failed to promote {label} — {e}", file=sys.stderr)
            sys.exit(1)
        if _is_route_missing(sc, b):
            print(f"Signum: {NO_EPICS_YET} — nothing was changed", file=sys.stderr)
            sys.exit(1)
        if sc == 403:
            print(f"Signum: {_error_code(b)[0]}", file=sys.stderr)
            sys.exit(1)
        if sc not in (200, 201):
            _print_epic_refusal(sc, b, what=f"promoting {label}")
            sys.exit(1)
        return json.loads(b)

    plan = (_post({"dryRun": True}) or {}).get("plan") or {}
    epics, _err = _fetch_epics(headers, service_url, project_id)
    by_id = _epics_by_id(epics or [])
    feature_label = {i["featureId"]: _feature_group_label(i) for i in items if i.get("featureId")}

    subs = plan.get("subItems") or []
    direct = [s for s in subs if s.get("directEpic")]
    via_feature = len(subs) - len(direct)
    numbers = ", ".join(f"#{s.get('number')}" for s in subs[:10]) + (", …" if len(subs) > 10 else "")
    new_epic = plan.get("epic") or {}
    print(f"Signum: {label} {item.get('title', '')} has {_count(len(subs), 'sub-item')}. Promoting it would:")
    print(f"  create   a new epic '{new_epic.get('title', item.get('title'))}' [{new_epic.get('status', '?')}]")
    if subs:
        how = f"{len(direct)} directly" + (f", {via_feature} with their feature" if via_feature else "")
        print(f"  move     {_count(len(subs), 'sub-item')} under it ({how}): {numbers}")
    for f in plan.get("features") or []:
        name = feature_label.get(f.get("id")) or (f.get("id") or "").partition("/")[2] or f.get("id")
        if f.get("action") == "move":
            print(f"  move     feature {name} under it")
        else:
            cur = by_id.get(f.get("currentEpicId"))
            where = f"under E{cur.get('number')}" if cur else "under its current epic"
            print(f"  keep     feature {name} {where} (its items go with it)")
    print(f"  archive  {label} — it keeps its number, comments and history, and points on to the epic")

    if not confirmed:
        print()
        print(f"Nothing changed. Run again with --yes to do it: epic-promote {project_id} {label} --yes")
        return

    result = _post({})
    print()
    print(f"Signum: promoted {label} to {_epic_label(result)}; {label} is archived")
    if result.get("number"):
        print(f"  portal: {service_url}/portal/{project_id}/epics/E{result['number']}")


# ── Plan: phases and milestones (spec 052) ───────────────────────────────────
#
# A project's phases (named stretches of time with dates; may overlap; none by
# default) and milestones (a `deadline` that holds items, or a plain `date`).
# Reading needs project access; changing them is for internal users only, and
# the service says `timing_forbidden` to anyone else.

NO_PLAN_YET = "this Signum service has no phases or milestones yet (they arrive with spec 052)"

PLAN_ERROR_HINTS = {
    "timing_forbidden": "only internal users can change phases and milestones",
    "name_required": "a name is required",
    "invalid_date": "dates are YYYY-MM-DD",
    "end_before_start": "the end is before the start",
    "invalid_color": "the colour must be one of " + ", ".join(
        ["blue", "teal", "violet", "amber", "red", "green", "pink", "slate"]),
    "invalid_kind": "the kind must be deadline or date",
    "phase_not_found": "that phase does not exist (list them with `phase <project> --all`)",
    "milestone_not_found": "that milestone does not exist (list them with `milestones <project>`)",
    "milestone_is_date": "a date holds no items; make it a deadline first, or pick a deadline",
    "milestone_has_items": "this deadline still holds items; move them out before making it a date",
    "item_not_found": "some of those items are not in this project",
    "epic_not_found": "that epic is not in this project",
    "feature_not_found": "that feature is not in this project",
    "one_of_required": "give exactly one of --items, --epic or --feature",
}

PHASE_COLORS = ("blue", "teal", "violet", "amber", "red", "green", "pink", "slate")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _plan_call(headers, url, method="GET", payload=None, what="request"):
    """One plan API call: the parsed JSON, or exit with the reason."""
    try:
        status_code, body = api_request(url, method=method, data=payload,
                                        headers={**headers, "Content-Type": "application/json"} if payload is not None else headers)
    except ConnectionError as e:
        print(f"Signum: {what} failed — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        _plan_fail(status_code, body, what)
    return json.loads(body) if body else {}


def _plan_fail(status_code, body, what):
    """Exit with why a plan call was refused."""
    if _is_route_missing(status_code, body):
        print(f"Signum: {NO_PLAN_YET}", file=sys.stderr)
        sys.exit(1)
    code, _detail = _error_code(body)
    hint = PLAN_ERROR_HINTS.get(code) if isinstance(code, str) else None
    if hint:
        print(f"Signum: refused — {hint} ({code})", file=sys.stderr)
    else:
        print(f"Signum: {what} failed (HTTP {status_code}): {code}", file=sys.stderr)
    sys.exit(1)


def _check_date(flag, value):
    if value is not None and not DATE_RE.match(value):
        print(f"Signum: {flag} must be YYYY-MM-DD; got '{value}'", file=sys.stderr)
        sys.exit(1)


def _project_url(service_url, project_id, tail):
    return f"{service_url}/api/portal/projects/{urllib.parse.quote(project_id, safe='')}/{tail}"


def _fetch_phases(headers, service_url, project_id):
    return _plan_call(headers, _project_url(service_url, project_id, "phases"), what="reading phases")


def _fetch_milestones(headers, service_url, project_id):
    return _plan_call(headers, _project_url(service_url, project_id, "milestones"), what="reading milestones")


def _find_by_name_or_id(rows, ref, what, project_id):
    """A phase or milestone by id or name (case-insensitive); exits when none or several match."""
    s = str(ref or "").strip()
    exact = [r for r in rows if r.get("id") == s]
    if exact:
        return exact[0]
    named = [r for r in rows if (r.get("name") or "").lower() == s.lower()]
    if len(named) == 1:
        return named[0]
    if len(named) > 1:
        print(f"Signum: {len(named)} {what}s are called '{s}' in '{project_id}'; use the id:", file=sys.stderr)
        for r in named:
            print(f"  {r['id']}  {_phase_dates(r) if 'startDate' in r else r.get('date')}", file=sys.stderr)
        sys.exit(1)
    print(f"Signum: no {what} '{s}' in '{project_id}'", file=sys.stderr)
    sys.exit(1)


def _phase_dates(p):
    return f"{p['startDate']} – {p.get('endDate') or 'open-ended'}"


def _print_phase_row(p, current_ids=()):
    mark = "*" if p["id"] in current_ids else " "
    color = f"  [{p['color']}]" if p.get("color") else ""
    print(f"  {mark} {p['name']:<24} {_phase_dates(p):<27} {p.get('state', ''):<12}{color}")


def show_phase(project_id, show_all=False, as_json=False):
    """`phase <project>`: the current phases and their dates; --all lists every phase."""
    headers, service_url = _epic_cli_context(project_id)
    current = _plan_call(headers, _project_url(service_url, project_id, "phase"), what="reading the phase")
    phases = _fetch_phases(headers, service_url, project_id) if show_all else None
    if as_json:
        print(json.dumps({"current": current.get("phases", []), **({"phases": phases} if phases is not None else {})}, indent=2, ensure_ascii=False))
        return
    now = current.get("phases") or []
    if not now:
        print(f"Signum: no current phase in '{project_id}'")
    else:
        names = ", ".join(f"{p['name']} ({_phase_dates(p)})" for p in now)
        print(f"Signum: current phase{'s' if len(now) > 1 else ''} in '{project_id}': {names}")
    if phases is not None:
        print()
        if not phases:
            print("  (no phases)")
        ids = {p["id"] for p in now}
        for p in phases:
            _print_phase_row(p, ids)


def add_phase(project_id, name, start, end=None, color=None):
    """`phase-add`: a new phase. Phases may overlap; no other phase changes."""
    _check_date("--start", start)
    _check_date("--end", end)
    if color and color not in PHASE_COLORS:
        print(f"Signum: --color must be one of {', '.join(PHASE_COLORS)}; got '{color}'", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    payload = {"name": name, "startDate": start, "endDate": end, **({"color": color} if color else {})}
    out = _plan_call(headers, _project_url(service_url, project_id, "phases"), "POST", payload, what="adding the phase")
    p = out.get("phase", {})
    print(f"Signum: added phase '{p.get('name', name)}' ({_phase_dates(p)}) in '{project_id}'")
    print(f"  portal: {service_url}/portal/{project_id}/plan")


def update_phase(project_id, phase_ref, fields):
    """`phase-update`: change a phase's name, dates or colour."""
    if not fields:
        print("Signum: nothing to update — pass --name, --start, --end, --open-ended, --color or --auto-color", file=sys.stderr)
        sys.exit(1)
    _check_date("--start", fields.get("startDate"))
    _check_date("--end", fields.get("endDate"))
    if fields.get("color") and fields["color"] not in PHASE_COLORS:
        print(f"Signum: --color must be one of {', '.join(PHASE_COLORS)}; got '{fields['color']}'", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    phase = _find_by_name_or_id(_fetch_phases(headers, service_url, project_id), phase_ref, "phase", project_id)
    out = _plan_call(headers, f"{service_url}/api/portal/phases/{phase['id']}", "PATCH", fields, what="updating the phase")
    p = out.get("phase", {})
    print(f"Signum: updated phase '{p.get('name')}' ({_phase_dates(p)})")


def delete_phase(project_id, phase_ref):
    """`phase-delete`: remove a phase. The others stay as they are."""
    headers, service_url = _epic_cli_context(project_id)
    phase = _find_by_name_or_id(_fetch_phases(headers, service_url, project_id), phase_ref, "phase", project_id)
    _plan_call(headers, f"{service_url}/api/portal/phases/{phase['id']}", "DELETE", what="deleting the phase")
    print(f"Signum: deleted phase '{phase['name']}' ({_phase_dates(phase)})")


def _milestone_status(m):
    if m.get("overdue"):
        return "overdue"
    if m.get("kind") == "date":
        return "passed" if m.get("state") == "completed" else "upcoming"
    progress = m.get("progress") or {}
    if not progress.get("total"):
        return "nothing planned yet" if progress.get("level") else "no items yet"
    # Newer services count the lowest level a deadline holds: items, features or epics.
    level = progress.get("level")
    noun = {"features": " features", "epics": " epics", "mixed": " pieces of work", "items": " items"}.get(level, "")
    return f"{progress.get('done', 0)}/{progress['total']}{noun} done"


def list_milestones(project_id, as_json=False):
    """`milestones <project>`: deadlines and dates together, by date."""
    headers, service_url = _epic_cli_context(project_id)
    rows = _fetch_milestones(headers, service_url, project_id)
    if as_json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    print(f"Signum: {len(rows)} milestone(s) in '{project_id}'")
    print()
    if not rows:
        print("  (none)")
    for m in rows:
        print(f"  {m['date']}  {m['kind']:<8}  {m['name']:<32} {_milestone_status(m)}")


def create_milestone(project_id, name, date, kind, description=None):
    """`milestone-create`: a deadline (holds items) or a date (holds none)."""
    _check_date("--date", date)
    if kind not in ("deadline", "date"):
        print(f"Signum: --kind must be deadline or date; got '{kind}'", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    payload = {"name": name, "date": date, "kind": kind, **({"description": description} if description else {})}
    m = _plan_call(headers, _project_url(service_url, project_id, "milestones"), "POST", payload, what="creating the milestone")
    print(f"Signum: created {m.get('kind', kind)} '{m.get('name', name)}' on {m.get('date', date)} in '{project_id}'")
    if m.get("id"):
        print(f"  portal: {service_url}/portal/{project_id}/plan/milestones/{m['id']}")


def update_milestone(project_id, milestone_ref, fields):
    """`milestone-update`: change a milestone's name, date, kind or description."""
    if not fields:
        print("Signum: nothing to update — pass --name, --date, --kind or --description", file=sys.stderr)
        sys.exit(1)
    _check_date("--date", fields.get("date"))
    if fields.get("kind") and fields["kind"] not in ("deadline", "date"):
        print(f"Signum: --kind must be deadline or date; got '{fields['kind']}'", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    m = _find_by_name_or_id(_fetch_milestones(headers, service_url, project_id), milestone_ref, "milestone", project_id)
    out = _plan_call(headers, f"{service_url}/api/portal/milestones/{m['id']}", "PATCH", fields, what="updating the milestone")
    print(f"Signum: updated {out.get('kind')} '{out.get('name')}' ({out.get('date')})")


def delete_milestone(project_id, milestone_ref):
    """`milestone-delete`: remove a milestone; a deadline's items go back to Unplanned."""
    headers, service_url = _epic_cli_context(project_id)
    m = _find_by_name_or_id(_fetch_milestones(headers, service_url, project_id), milestone_ref, "milestone", project_id)
    out = _plan_call(headers, f"{service_url}/api/portal/milestones/{m['id']}", "DELETE", what="deleting the milestone")
    moved = out.get("unplanned", 0)
    tail = f"; {moved} item(s) back to Unplanned" if moved else ""
    print(f"Signum: deleted {m['kind']} '{m['name']}'{tail}")


def add_to_milestone(project_id, milestone_ref, items=None, epic=None, feature=None, epic_items=None, feature_items=None):
    """`milestone-add`: plan an epic or a feature itself into a deadline (its
    items follow it), or put items in one — single items, or an epic's or a
    feature's open items one by one (--epic-items / --feature-items)."""
    given = [x for x in (items, epic, feature, epic_items, feature_items) if x]
    if len(given) != 1:
        print("Signum: give exactly one of --items, --epic, --feature, --epic-items or --feature-items", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    m = _find_by_name_or_id(_fetch_milestones(headers, service_url, project_id), milestone_ref, "milestone", project_id)
    if epic or feature:
        payload = {"epicIds": [epic]} if epic else {"featureIds": [feature]}
        url = f"{service_url}/api/portal/milestones/{m['id']}/items"
        try:
            status_code, body = api_request(url, method="POST", data=payload, headers={**headers, "Content-Type": "application/json"})
        except ConnectionError as e:
            print(f"Signum: planning failed — {e}", file=sys.stderr)
            sys.exit(1)
        # A service from before planning at any level answers one_of_required.
        if status_code == 400 and _error_code(body)[0] == "one_of_required":
            flag = "--epic-items" if epic else "--feature-items"
            print(f"Signum: this service can't plan an epic or a feature itself yet; use {flag} to add its open items one by one", file=sys.stderr)
            sys.exit(1)
        if status_code not in (200, 201):
            _plan_fail(status_code, body, "planning")
        out = json.loads(body) if body else {}
        what = f"epic {epic}" if epic else f"feature '{feature}'"
        if out.get("unchanged") and not out.get("added"):
            print(f"Signum: {what} is already planned into '{m['name']}'")
            return
        was = " (moved from another deadline)" if out.get("moved") else ""
        n = out.get("following") or 0
        tail = f" (its {n} item{'' if n == 1 else 's'} follow it)" if n else ""
        print(f"Signum: planned {what} into '{m['name']}'{was}{tail}")
        return
    if items:
        refs = []
        for raw in str(items).split(","):
            s = raw.strip().lstrip("#")
            if s:
                refs.append(int(s) if s.isdigit() else s)
        payload = {"itemIds": refs}
    elif epic_items:
        payload = {"epicId": epic_items}
    else:
        payload = {"featureId": feature_items}
    out = _plan_call(headers, f"{service_url}/api/portal/milestones/{m['id']}/items", "POST", payload, what="adding items")
    moved = f" ({out['moved']} moved from another deadline)" if out.get("moved") else ""
    same = f"; {out['unchanged']} already in it" if out.get("unchanged") else ""
    print(f"Signum: added {out.get('added', 0)} item(s) to '{m['name']}'{moved}{same}")


def _parse_plan_args(cmd, args, value_flags, bare_flags=None):
    """(positional, fields) for a plan command. `value_flags` maps a flag to the
    field its value sets; `bare_flags` maps a valueless flag to (field, value),
    such as --open-ended to (endDate, None). Unknown flags exit."""
    bare_flags = bare_flags or {}
    positional, fields = [], {}
    skip_next = False
    for i, a in enumerate(args[1:], 1):
        if skip_next:
            skip_next = False
            continue
        if a in bare_flags:
            key, value = bare_flags[a]
            fields[key] = value
            continue
        if a in value_flags:
            if i + 1 >= len(args):
                print(f"Signum: {a} requires a value", file=sys.stderr)
                sys.exit(1)
            fields[value_flags[a]] = args[i + 1]
            skip_next = True
            continue
        if a.startswith("--"):
            print(f"Signum: unknown flag '{a}' for {cmd}", file=sys.stderr)
            sys.exit(1)
        positional.append(a)
    return positional, fields


# ── Programmes (at Awolve: Signum spec 055) ────────────────────────────────
# A programme is a project of kind `programme` that also holds member
# projects, with deadlines linked to the member deadlines that deliver them.
# Phases, milestones and items on a programme use the ordinary commands with
# the programme's project id. Programmes are internal-only.

PROGRAMME_ERROR_HINTS = {
    "not_a_programme": "that project is not a programme (make it one with `project-kind <project> programme`)",
    "member_is_programme": "a programme can't be a member of another programme",
    "programme_has_members": "the programme still has members; remove them before making it a project",
    "programme_has_external_access": "programmes are internal-only; remove the external users' access first",
    "project_is_member": "this project is a member of a programme; remove it there first",
    "programme_external_forbidden": "programmes are internal-only",
    "not_a_programme_deadline": "only a programme's deadline can be linked to member deadlines",
    "not_a_member_deadline": "that deadline is not in one of the programme's member projects",
    "not_a_member": "that project is not a member of the programme",
    "project_not_found": "no such project, or it is not visible to you",
}
PLAN_ERROR_HINTS.update(PROGRAMME_ERROR_HINTS)


def list_projects(as_json=False):
    """`projects`: every project you can reach, with the id the other commands take."""
    headers, service_url = _epic_cli_context(None)
    rows = _plan_call(headers, f"{service_url}/api/portal/projects", what="reading projects")
    if as_json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    print(f"Signum: {len(rows)} project(s) you can reach")
    print()
    if not rows:
        print("  (none — ask the person who invited you to add you to a project)")
        return
    width = min(max(len(p["id"]) for p in rows), 40)
    for p in sorted(rows, key=lambda p: p["id"]):
        client = f"  ({p['clientName']})" if p.get("clientName") else ""
        role = f" — {p['role']}" if p.get("role") else ""
        print(f"  {p['id']:<{width}}  {p.get('name') or ''}{client}{role}")
    print()
    print("Use the id in the first column as <project-id>, e.g. `bugs <project-id>`.")


def list_programmes(as_json=False):
    """`programmes`: every programme you can see, with its member count."""
    headers, service_url = _epic_cli_context(None)
    rows = _plan_call(headers, f"{service_url}/api/portal/projects?kind=programme", what="reading programmes")
    if as_json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    print(f"Signum: {len(rows)} programme(s)")
    print()
    if not rows:
        print("  (none)")
    for p in rows:
        n = p.get("memberCount", 0)
        client = f"  ({p['clientName']})" if p.get("clientName") else ""
        print(f"  {p['id']:<36} {p['name']}{client} — {n} member{'s' if n != 1 else ''}")


def _programme_milestone_status(m):
    """A programme deadline's status: progress counts its linked member deadlines too."""
    if m.get("kind") == "deadline" and not (m.get("progress") or {}).get("total") and not m.get("linkCount"):
        return "not broken down yet"
    return _milestone_status(m)


def show_programme(programme_id, as_json=False):
    """`programme <id>`: members, current phases, and milestones with progress and linked overdue."""
    headers, service_url = _epic_cli_context(programme_id)
    plan = _plan_call(headers, _project_url(service_url, programme_id, "plan?members=1"), what="reading the programme")
    if as_json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return
    if plan.get("kind") != "programme":
        print(f"Signum: '{programme_id}' is a project, not a programme (see `milestones {programme_id}`)", file=sys.stderr)
        sys.exit(1)
    now = plan.get("currentPhases") or []
    print(f"Signum: programme '{programme_id}' — now: {', '.join(p['name'] for p in now) or 'no current phase'}")
    print()
    print("  Milestones")
    if not plan.get("milestones"):
        print("    (none)")
    for m in plan.get("milestones") or []:
        links = f"  · {m['linkCount']} linked" if m.get("linkCount") else ""
        print(f"    {m['date']}  {m['kind']:<8}  {m['name']:<32} {_programme_milestone_status(m)}{links}")
        for o in m.get("linkedOverdue") or []:
            print(f"      ! {o['projectName']}: a linked deadline is overdue")
        for late in m.get("linkedLate") or []:
            print(f"      ! {late['projectName']}: a linked deadline is {late['days']} day(s) later ({late['date']})")
    print()
    members = plan.get("members") or []
    print(f"  Members ({len(members)})")
    if not members:
        print("    (none yet — add one with `programme-add`)")
    for mem in members:
        p = mem.get("plan")
        if not p:
            print(f"    {mem['project']['name']:<36} could not load its plan")
            continue
        phases = ", ".join(x["name"] for x in p.get("currentPhases") or []) or "no current phase"
        upcoming = [x for x in p.get("milestones") or [] if x.get("date", "") >= plan.get("today", "")]
        nxt = f"; next: {upcoming[0]['name']} {upcoming[0]['date']}" if upcoming else ""
        overdue = sum(1 for x in p.get("milestones") or [] if x.get("overdue"))
        late = f"; {overdue} overdue" if overdue else ""
        print(f"    {mem['project']['name']:<36} now: {phases}{nxt}{late}")
    print()
    print(f"  portal: {service_url}/portal/{programme_id}/plan")


def set_project_kind(project_id, kind):
    """`project-kind`: make a project a programme, or a programme a project."""
    if kind not in ("project", "programme"):
        print(f"Signum: the kind must be project or programme; got '{kind}'", file=sys.stderr)
        sys.exit(1)
    headers, service_url = _epic_cli_context(project_id)
    _plan_call(headers, f"{service_url}/api/projects/{urllib.parse.quote(project_id, safe='')}", "PATCH", {"kind": kind}, what="changing the kind")
    print(f"Signum: '{project_id}' is now a {kind}")


def add_programme_member(programme_id, project_id):
    """`programme-add`: put a project in a programme. Only the membership changes."""
    headers, service_url = _epic_cli_context(programme_id)
    out = _plan_call(headers, _project_url(service_url, programme_id, "members"), "POST", {"projectId": project_id}, what="adding the member")
    if out.get("added"):
        print(f"Signum: added '{project_id}' to programme '{programme_id}'")
    else:
        print(f"Signum: '{project_id}' was already a member of '{programme_id}'")
    print(f"  members: {', '.join(m['id'] for m in out.get('members') or [])}")


def remove_programme_member(programme_id, project_id, confirmed=False):
    """`programme-remove`: take a project out. Says first how many deadline links go with it; --yes removes."""
    headers, service_url = _epic_cli_context(programme_id)
    url = _project_url(service_url, programme_id, f"members/{urllib.parse.quote(project_id, safe='')}")
    if not confirmed:
        dry = _plan_call(headers, url + "?dryRun=1", "DELETE", what="checking the member")
        n = dry.get("linksRemoved", 0)
        print(f"Signum: removing '{project_id}' from '{programme_id}' also removes {n} link(s) from programme deadlines to its deadlines.")
        print("  Its own plan is not changed. Run again with --yes to remove it.")
        return
    out = _plan_call(headers, url, "DELETE", what="removing the member")
    if not out.get("removed"):
        print(f"Signum: '{project_id}' was not a member of '{programme_id}'")
        return
    n = out.get("linksRemoved", 0)
    print(f"Signum: removed '{project_id}' from '{programme_id}'" + (f"; {n} deadline link(s) removed" if n else ""))


def _member_deadline_ref(ref):
    """`<project>:<milestone>` → (project, milestone)."""
    project, sep, milestone = str(ref).partition(":")
    if not sep or not project or not milestone:
        print("Signum: name the member deadline as <project-id>:<milestone-name-or-id>", file=sys.stderr)
        sys.exit(1)
    return project, milestone


def link_milestones(programme_id, programme_ref, member_ref, unlink=False):
    """`milestone-link` / `milestone-unlink`: a programme deadline and a member deadline that delivers it."""
    member_project, member_milestone = _member_deadline_ref(member_ref)
    headers, service_url = _epic_cli_context(programme_id)
    pm = _find_by_name_or_id(_fetch_milestones(headers, service_url, programme_id), programme_ref, "milestone", programme_id)
    mm = _find_by_name_or_id(_fetch_milestones(headers, service_url, member_project), member_milestone, "milestone", member_project)
    base = f"{service_url}/api/portal/milestones/{pm['id']}/links"
    if unlink:
        out = _plan_call(headers, f"{base}/{mm['id']}", "DELETE", what="unlinking")
        verb = "unlinked" if out.get("unlinked") else "was not linked to"
        print(f"Signum: '{pm['name']}' {verb} {member_project} '{mm['name']}'")
        return
    out = _plan_call(headers, base, "POST", {"milestoneId": mm["id"]}, what="linking")
    verb = "is now delivered by" if out.get("linked") else "was already linked to"
    print(f"Signum: '{pm['name']}' {verb} {member_project} '{mm['name']}' ({mm.get('date')})")
    if mm.get("date", "") > pm.get("date", ""):
        print(f"  note: {member_project}'s deadline is after the programme deadline ({pm.get('date')}); neither date was changed")


def _resolve_milestone_for_item(project_id, ref):
    """`--milestone <id|name>` on backlog-update: the deadline's id, or exit."""
    headers, service_url = _epic_cli_context(project_id)
    m = _find_by_name_or_id(_fetch_milestones(headers, service_url, project_id), ref, "milestone", project_id)
    if m.get("kind") != "deadline":
        print(f"Signum: '{m['name']}' is a date; only a deadline holds items", file=sys.stderr)
        sys.exit(1)
    return m["id"]


def delete_backlog_item(project_id, item_ref):
    """Soft-delete a backlog item. The server cascades to active children."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, item_ref)
    if not item_id:
        print(f"Signum: item '{item_ref}' not found in project '{project_id}'", file=sys.stderr)
        sys.exit(1)

    url = f"{service_url}/api/portal/backlog/{item_id}"
    try:
        status_code, body = api_request(
            url, method="DELETE",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to delete item — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 204):
        try:
            err = json.loads(body).get("error", body)
        except (json.JSONDecodeError, AttributeError):
            err = body
        print(f"Signum: failed to delete item (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    cascaded = 0
    try:
        cascaded = int(json.loads(body).get("cascadedChildren", 0))
    except (json.JSONDecodeError, AttributeError, TypeError, ValueError):
        pass
    suffix = f" (cascaded {cascaded} child item(s))" if cascaded else ""
    print(f"Signum: deleted '#{item.get('number')}: {item.get('title')}'{suffix}")


def _embed_images(description, image_paths):
    """Append base64-encoded images to the description markdown."""
    import base64
    import mimetypes
    for path in image_paths:
        abs_path = os.path.abspath(path)
        if not os.path.isfile(abs_path):
            print(f"Signum: image not found: {path}", file=sys.stderr)
            continue
        mime = mimetypes.guess_type(abs_path)[0] or "image/png"
        with open(abs_path, "rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
        name = os.path.basename(abs_path)
        description += f"\n\n![{name}](data:{mime};base64,{data})"
    return description


def create_bug(project_id, title, description, severity="medium", image_paths=None, tags=None):
    """Create a bug report, optionally with attached images and tags (spec 027)."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    if severity not in BUG_SEVERITIES:
        print(f"Signum: invalid severity '{severity}'. Must be one of: {', '.join(BUG_SEVERITIES)}", file=sys.stderr)
        sys.exit(1)

    # Embed images into description
    if image_paths:
        description = _embed_images(description, image_paths)

    service_url = cfg["service_url"]

    url = f"{service_url}/api/portal/projects/{project_id}/bugs"
    payload = {"title": title, "description": description, "severity": severity}
    if tags:
        payload["tags"] = tags
    try:
        status_code, body = api_request(
            url, method="POST", headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to create bug — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 404:
        try:
            err_body = json.loads(body)
        except (json.JSONDecodeError, TypeError):
            err_body = {}
        if err_body.get("error") == "project_not_found":
            print(
                f"Signum: project '{project_id}' is not registered with Signum.\n"
                f"        Your local config lists it, but the server doesn't know about it.\n"
                f"        Run `python3 scripts/bootstrap-specs.py {project_id} <specs-path>` from ops-cortex-core,\n"
                f"        or check the canonical list via the portal at /api/portal/projects.",
                file=sys.stderr,
            )
            sys.exit(1)
    if status_code not in (200, 201):
        if _print_tag_error(status_code, body):
            sys.exit(1)
        print(f"Signum: failed to create bug (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    bug = json.loads(body)
    tag_note = f"  tags: {' '.join('#' + n for n in _tag_names(bug))}" if _tag_names(bug) else ""
    print(f"Signum: bug #{bug.get('number', '?')} created — {title}")
    if tag_note:
        print(tag_note)
    print(f"  view: {service_url}/portal/{project_id}/bugs/{bug['id']}")


# ---------------------------------------------------------------------------
# Items — every kind in one number series (at Awolve: Signum spec 050)
# ---------------------------------------------------------------------------
#
# The `/items` endpoints serve implementation items, bugs and activities with
# the project's single number series, the kind and the shared status. The
# backlog and bug commands keep their old shapes. A bug moved into the series
# keeps its old number in every bug command; here it is shown by its item
# number, with the bug number beside it.

def _item_api(method, url, headers, data=None):
    """Call an /items endpoint. Returns (status, body); exits when the server
    has no such route or cannot be reached."""
    try:
        status_code, body = api_request(url, method=method, headers=headers, data=data)
    except ConnectionError as e:
        print(f"Signum: request failed — {e}", file=sys.stderr)
        sys.exit(1)
    if _route_missing(status_code, body):
        print(f"Signum: {NEWER_SIGNUM}", file=sys.stderr)
        sys.exit(1)
    return status_code, body


def _item_ref(item):
    """`#74`, or `#74 (Bug #1)` for a bug that had a bug number."""
    ref = f"#{item.get('number')}"
    if item.get("kind") == "bug" and item.get("legacyBugNumber") is not None:
        ref += f" (Bug #{item['legacyBugNumber']})"
    return ref


def _item_number(ref):
    try:
        return int(str(ref).lstrip("#"))
    except ValueError:
        print(f"Signum: item number must be an integer, got '{ref}'", file=sys.stderr)
        sys.exit(1)


def _fetch_item(headers, service_url, project_id, ref, legacy_bug=False):
    """One item by its number, or by its old bug number with `legacy_bug`. Exits when missing."""
    number = _item_number(ref)
    url = f"{service_url}/api/portal/projects/{project_id}/items/by-number/{number}"
    if legacy_bug:
        url += "?legacy=bug"
    status_code, body = _item_api("GET", url, headers)
    if status_code == 404:
        what = f"bug #{number}" if legacy_bug else f"item #{number}"
        print(f"Signum: {what} not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: failed to fetch item #{number} (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)
    return json.loads(body)


def list_items(project_id=None, kinds=None, state=None, source=None, include_all=False, as_json=False):
    """List a project's items of every kind (or of `kinds`), newest first.

    Done items (completed, archived) are left out unless `include_all` or a
    `state` is given. `state` takes a shared status or an old one.
    """
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]
    for k in kinds or []:
        if k not in ITEM_KINDS:
            print(f"Signum: --kind must be one of {', '.join(ITEM_KINDS)}; got '{k}'", file=sys.stderr)
            sys.exit(1)

    projects = cfg["projects"]
    if not project_id and cfg.get("implicit"):
        print("Signum: give a project id — there is no local config to take a list of projects from", file=sys.stderr)
        sys.exit(1)
    if project_id:
        projects = config.api_projects(cfg, project_id)
        if not projects:
            print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
            sys.exit(1)

    query = {}
    if kinds:
        query["kind"] = ",".join(kinds)
    if state:
        query["state"] = state
    if source:
        query["source"] = source
    qs = ("?" + urllib.parse.urlencode(query)) if query else ""

    json_out = {}
    for proj in projects:
        status_code, body = _item_api("GET", f"{service_url}/api/portal/projects/{proj['id']}/items{qs}", headers)
        if status_code != 200:
            print(f"Signum: failed to fetch items for '{proj['id']}' (HTTP {status_code}): {body}", file=sys.stderr)
            sys.exit(1)
        items = json.loads(body)
        if not include_all and not state:
            items = [i for i in items if i.get("state") not in ("completed", "archived")]
        if as_json:
            json_out[proj["id"]] = items
            continue
        scope = state or ("" if include_all else "open")
        print(f"Signum: {len(items)} {scope + ' ' if scope else ''}item(s) in '{proj['id']}'")
        if not items:
            print("  (no items)")
        for item in items:
            who = _assignee_label(item)
            line = f"  {_item_ref(item)} [{item.get('kind', '?')}] {item.get('label') or item.get('state', '?')} — {item.get('title', 'untitled')}"
            if who:
                line += f"  → {who}"
            print(line)

    if as_json:
        print(json.dumps(json_out[project_id] if project_id else json_out, indent=2, ensure_ascii=False))


def view_item(project_id, ref, legacy_bug=False, as_json=False):
    """Show one item of any kind by its number (or old bug number with `legacy_bug`)."""
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]
    item = _fetch_item(headers, service_url, project_id, ref, legacy_bug)

    if as_json:
        print(json.dumps(item, indent=2, ensure_ascii=False))
        return

    kind = item.get("kind", "?")
    state = item.get("state", "?")
    print(f"#{item.get('number')} [{kind}] {item.get('title', 'untitled')}")
    if kind == "bug" and item.get("legacyBugNumber") is not None:
        print(f"  bug:       #{item['legacyBugNumber']} (its number in the bug commands)")
    label = item.get("label")
    print(f"  state:     {state}" + (f" ({label})" if label and label.lower().replace(" ", "_") != state else ""))
    print(f"  priority:  {item.get('priority', '?')}")
    if kind == "bug":
        print(f"  severity:  {item.get('severity', '?')}")
        reporter = _reporter_label(item)
        if reporter:
            print(f"  reporter:  {reporter}")
    print(f"  assignee:  {_assignee_label(item) or '(unassigned)'}")
    waits_for = item.get("waitsForUserName") or item.get("waitsForUserEmail") or item.get("waitsForName")
    if waits_for:
        print(f"  waits for: {waits_for}")
    tag_names = _tag_names(item)
    if tag_names:
        print(f"  tags:      {' '.join('#' + n for n in tag_names)}")
    deployed = _deployed_line(item)
    if deployed:
        print(f"  deployed:  {deployed}")
    print(f"  created:   {item.get('createdAt', '?')}")
    print(f"  portal:    {service_url}/portal/{project_id}/items/{item.get('number')}")

    description, images = _strip_inline_images(item.get("description") or "")
    print()
    print("Description:")
    print(description or "(no description)")
    for heading, key in (("Steps to reproduce", "steps"), ("Expected", "expected"), ("Actual", "actual"), ("Outcome", "outcome")):
        text, _ = _strip_inline_images(item.get(key))
        if text:
            print(f"\n{heading}:")
            print(text)
    if images and kind == "bug" and item.get("legacyBugNumber") is not None:
        print(f"\n{images} inline image(s) — save them with: specs-cli.py view-bug {project_id} {item['legacyBugNumber']} --images")


# The service's refusals for a change of kind, said plainly.
ITEM_KIND_ERRORS = {
    "kind_change_forbidden": "only internal users may change an item's kind",
    "description_required": "a bug needs a description — add one first (backlog-update --description)",
}


def set_item_kind(project_id, ref, kind, legacy_bug=False):
    """Change an item's kind. It keeps its number; its status moves to the
    nearest one the new kind allows, and fields the new kind does not use are
    kept, hidden."""
    if kind not in ITEM_KINDS:
        print(f"Signum: kind must be one of {', '.join(ITEM_KINDS)}; got '{kind}'", file=sys.stderr)
        sys.exit(1)
    cfg, headers = _require_config_and_auth()
    service_url = cfg["service_url"]
    item = _fetch_item(headers, service_url, project_id, ref, legacy_bug)
    if item.get("kind") == kind:
        print(f"Signum: {_item_ref(item)} is already {kind}")
        return

    status_code, body = _item_api("PATCH", f"{service_url}/api/portal/items/{item['id']}", headers, data={"kind": kind})
    if status_code != 200:
        try:
            code = json.loads(body).get("error")
        except (TypeError, ValueError, AttributeError):
            code = None
        reason = ITEM_KIND_ERRORS.get(code) or body
        print(f"Signum: could not change {_item_ref(item)} to {kind} (HTTP {status_code}): {reason}", file=sys.stderr)
        sys.exit(1)

    updated = json.loads(body)
    moved = f" (state {item.get('state')} → {updated.get('state')})" if updated.get("state") != item.get("state") else ""
    print(f"Signum: {_item_ref(item)} {item.get('kind')} → {updated.get('kind', kind)}{moved} — {item.get('title', '')}")


# ---------------------------------------------------------------------------
# Feature management
# ---------------------------------------------------------------------------

def _next_spec_number(specs_path):
    """Determine the next spec number by scanning existing folders."""
    if not os.path.isdir(specs_path):
        return 1
    max_num = 0
    for entry in os.listdir(specs_path):
        m = re.match(r"^(\d+)-", entry)
        if m:
            max_num = max(max_num, int(m.group(1)))
    return max_num + 1


def _find_project(cfg, project_id):
    """Find a project in config by ID. Returns project dict or exits."""
    for proj in cfg["projects"]:
        if proj["id"] == project_id:
            return proj
    if cfg.get("implicit"):
        print(config.NO_CONFIG_HELP, file=sys.stderr)
    else:
        print(f"Signum: project '{project_id}' not in config", file=sys.stderr)
    sys.exit(1)


def set_description(feature_id, description):
    """Set or clear a feature's shortDescription. Pass "" to clear."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    if "/" not in feature_id:
        print(f"Signum: feature id must be 'project/name' (got '{feature_id}')", file=sys.stderr)
        sys.exit(1)

    import urllib.parse
    service_url = cfg["service_url"]
    encoded_id = urllib.parse.quote(feature_id, safe="")
    status_code, resp_body = api_request(
        f"{service_url}/api/features/lookup?id={encoded_id}",
        method="PATCH",
        headers={**headers, "Content-Type": "application/json"},
        data={"short_description": description},
    )
    if status_code not in (200, 201):
        print(f"Signum: failed to update description (HTTP {status_code}): {resp_body}", file=sys.stderr)
        sys.exit(1)

    if description == "":
        print(f"Signum: feature {feature_id} description cleared")
    else:
        print(f"Signum: feature {feature_id} description updated")


def set_title(feature_id, title):
    """Update a feature's display title without renaming the slug.

    The portal's feature list and detail headers read from `title`, not from
    the slug — so this is the right command when the slug is fine but the
    human-readable name needs a touch-up (e.g. fixing the every-word-capitalized
    output of the auto-derivation during rename).
    """
    if not title or not title.strip():
        print("Signum: title must be non-empty (use rename-feature to change the slug)", file=sys.stderr)
        sys.exit(1)

    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    if "/" not in feature_id:
        print(f"Signum: feature id must be 'project/name' (got '{feature_id}')", file=sys.stderr)
        sys.exit(1)

    import urllib.parse
    service_url = cfg["service_url"]
    encoded_id = urllib.parse.quote(feature_id, safe="")
    try:
        status_code, resp_body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"title": title},
        )
    except ConnectionError as e:
        print(f"Signum: failed to update title — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 404:
        print(f"Signum: feature '{feature_id}' not found", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        try:
            err = json.loads(resp_body).get("error", resp_body)
        except (json.JSONDecodeError, AttributeError):
            err = resp_body
        print(f"Signum: failed to update title (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    print(f"Signum: feature {feature_id} title → {title!r}")


def set_feature_tags(feature_id, replace=None, add=None, remove=None, clear=False):
    """Apply tags to a feature, from the same vocabulary as items and bugs.

    Same flags as backlog-update: --tags replaces the set, --add-tag and
    --remove-tag change it, --clear-tags empties it. The service takes the
    resulting set, so deltas are applied to what the feature wears now.
    """
    if "/" not in feature_id:
        print(f"Signum: feature id must be 'project/name' (got '{feature_id}')", file=sys.stderr)
        sys.exit(1)
    cfg, headers = _require_config_and_auth()
    import urllib.parse
    service_url = cfg["service_url"]
    url = f"{service_url}/api/features/lookup?id={urllib.parse.quote(feature_id, safe='')}"

    current = []
    if add or remove:
        try:
            status_code, body = api_request(url, headers=headers)
        except ConnectionError as e:
            print(f"Signum: failed to read feature — {e}", file=sys.stderr)
            sys.exit(1)
        if status_code == 404:
            print(f"Signum: feature '{feature_id}' not found", file=sys.stderr)
            sys.exit(1)
        if status_code != 200:
            print(f"Signum: failed to read feature (HTTP {status_code})", file=sys.stderr)
            sys.exit(1)
        data = json.loads(body)
        if "tags" not in data:
            print("Signum: this Signum service can't tag features yet", file=sys.stderr)
            sys.exit(1)
        current = data.get("tags") or []

    tags = _resolve_tag_edit(current, replace=replace, add=add, remove=remove, clear=clear)
    if tags is None:
        print("Signum: nothing to change — pass --tags, --add-tag, --remove-tag or --clear-tags", file=sys.stderr)
        sys.exit(1)

    try:
        status_code, body = api_request(
            url, method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"tags": tags},
        )
    except ConnectionError as e:
        print(f"Signum: failed to update tags — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: feature '{feature_id}' not found", file=sys.stderr)
        sys.exit(1)
    if _print_tag_error(status_code, body):
        sys.exit(1)
    if status_code not in (200, 201):
        try:
            err = json.loads(body).get("error", body)
        except (json.JSONDecodeError, AttributeError):
            err = body
        print(f"Signum: failed to update tags (HTTP {status_code}): {err}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(body)
    if "tags" not in data:
        # An older service ignores the field and answers 200.
        print("Signum: this Signum service can't tag features yet — nothing was changed", file=sys.stderr)
        sys.exit(1)
    names = _tag_suffix(data).strip() or "(no tags)"
    print(f"Signum: feature {feature_id} tags → {names}")


# Spec 048: the service reuses spec 022's assignee codes for the responsible
# person, plus two of its own. Translated, never echoed — a bare code tells the
# user nothing about what to do next.
def _responsible_error(body, who=None):
    """The plain-language message for a responsible-person error, or None."""
    try:
        err = (json.loads(body) or {}).get("error")
    except (json.JSONDecodeError, TypeError, AttributeError):
        return None
    who_s = f"'{who}'" if who else "that person"
    if err == "assignee_not_found":
        return f"no Signum user found for {who_s} — they need to sign in to Signum at least once"
    if err == "assignee_no_access":
        return f"{who_s} cannot open this project — grant them access to this project first"
    if err == "responsible_forbidden":
        return "you cannot set who is responsible — you need the developer or admin role on this project"
    if err == "invalid_responsible":
        return "the responsible person must be an email or a user id (use --unassign to clear it)"
    return None


def _responsible_label(f):
    """Who is responsible for a feature row, for a listing column.

    Email first (what `--responsible` takes), then the name, else '-'. The
    two flags are compared with `is False` on purpose: an older service leaves
    them out, and a missing flag must not mark everyone inactive.
    """
    if not f.get("responsibleId"):
        return "-"
    label = f.get("responsibleEmail") or f.get("responsibleName") or f.get("responsibleId")
    if f.get("responsibleActive") is False:
        label += " (inactive)"
    elif f.get("responsibleHasAccess") is False:
        label += " (no access)"
    return label


def _filter_by_responsible(features, kind, value=None):
    """Keep features matching a responsible filter, client-side.

    `kind` is 'unassigned' or 'email'; an email filter matches the email
    case-insensitively or a fragment of the display name, like `--assignee`.
    """
    if kind == "unassigned":
        return [f for f in features if not f.get("responsibleId")]
    needle = (value or "").strip().lower()
    out = []
    for f in features:
        email = (f.get("responsibleEmail") or "").lower()
        name = (f.get("responsibleName") or "").lower()
        if f.get("responsibleId") and ((email and needle in email) or (name and needle in name)):
            out.append(f)
    return out


def set_responsible(feature_id, email):
    """Set (email) or clear (None) the person responsible for a feature."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    if "/" not in feature_id:
        print(f"Signum: feature id must be 'project/name' (got '{feature_id}')", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    encoded_id = urllib.parse.quote(feature_id, safe="")
    try:
        status_code, resp_body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            # An explicit null clears; leaving the key out would change nothing.
            data={"responsible": email},
        )
    except ConnectionError as e:
        print(f"Signum: failed to set responsible — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 404:
        print(f"Signum: feature '{feature_id}' not found", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        message = _responsible_error(resp_body, email)
        if message:
            print(f"Signum: {message}", file=sys.stderr)
        else:
            print(f"Signum: failed to set responsible (HTTP {status_code}): {resp_body}", file=sys.stderr)
        sys.exit(1)

    # An older service ignores the unknown key and answers 200 — say so rather
    # than report a change that never happened.
    try:
        row = json.loads(resp_body)
    except (json.JSONDecodeError, TypeError):
        row = None
    if isinstance(row, dict) and "responsibleId" not in row:
        print("Signum: this Signum service does not support a responsible person on features yet — nothing was changed", file=sys.stderr)
        sys.exit(1)

    if email is None:
        print(f"Signum: feature {feature_id} has no responsible person now")
    else:
        who = _responsible_label(row) if isinstance(row, dict) else email
        print(f"Signum: feature {feature_id} responsible → {who}")


# Letters a plain accent-strip would mangle or drop. ø and æ are not accented
# forms of anything, so NFKD leaves them alone and a naive slugifier then
# deletes them — which is how an older version of this path produced
# `beskrivningsf-lt-f-r-sektioner` from "Beskrivningsfält för sektioner".
_TRANSLITERATE = {"å": "a", "ä": "a", "ö": "o", "ø": "o", "æ": "ae", "ü": "u", "ß": "ss"}


def _slugify_title(title, max_len=50):
    """A folder-safe slug from a human title, keeping every letter it can.

    Transliterates the Nordic letters above explicitly, strips remaining
    accents (é → e), and collapses everything else to single hyphens. Cut at a
    word boundary so the folder name never ends mid-word.
    """
    s = str(title or "").lower()
    s = "".join(_TRANSLITERATE.get(ch, ch) for ch in s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > max_len:
        s = s[:max_len].rsplit("-", 1)[0] or s[:max_len]
    return s


def _next_feature_number(service_url, headers, project_id, specs_path):
    """The next feature number: past both the local folders and the service.

    Local folders alone miss features created on another machine, and would
    reuse a number whose folder was deleted locally. The service's active list
    covers the first; soft-deleted features are not visible to the CLI, so a
    number freed by a soft delete can still come back — a known limit.
    """
    local_next = _next_spec_number(specs_path)
    try:
        status_code, body = api_request(f"{service_url}/api/features?project={project_id}", headers=headers)
        numbers = [f.get("number") for f in json.loads(body)] if status_code == 200 else []
        server_next = max((n for n in numbers if isinstance(n, int)), default=0) + 1
    except (ConnectionError, json.JSONDecodeError, TypeError):
        server_next = 0
    return max(local_next, server_next)


def create_feature_from_item(project_id, item_ref, name=None, initial_status="specifying", responsible=None):
    """Create a feature from an existing backlog item, and link the item to it.

    The reverse of a plan creating the items that deliver a feature. What it
    must not do is what the old promote button did: it leaves the item's own
    status alone (promote forced it to `planned`), refuses an item that already
    delivers a feature rather than making a second one, and refuses an epic —
    an epic is backlog structure and ships nothing itself.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]
    proj = _find_project(cfg, project_id)

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, item_ref)
    if not item_id:
        print(f"Signum: item '{item_ref}' not found in project '{project_id}'", file=sys.stderr)
        sys.exit(1)
    number = item.get("number")
    if item.get("isEpic"):
        print(f"Signum: #{number} is an epic — an epic ships nothing itself. Create the feature from one of its children instead.", file=sys.stderr)
        sys.exit(1)
    if item.get("featureId"):
        print(f"Signum: #{number} already delivers {item['featureId']}. To move it, use "
              f"`backlog-update {project_id} {number} --feature <other>`.", file=sys.stderr)
        sys.exit(1)

    title = item.get("title") or ""
    slug = name or _slugify_title(title)
    if not slug:
        print(f"Signum: could not derive a folder name from #{number}'s title — pass --name <slug>", file=sys.stderr)
        sys.exit(1)
    num = _next_feature_number(service_url, headers, project_id, proj["path"])
    folder_name = f"{num:03d}-{slug}"

    create_feature(project_id, folder_name, initial_status=initial_status, responsible=responsible)
    # create_feature titles the feature from its slug, which would drop every
    # letter the slug transliterated. The item's own words are the title.
    if title:
        set_title(f"{project_id}/{folder_name}", title)
    update_backlog_item(project_id, str(number if number is not None else item_id), {"feature": folder_name})
    print(f"Signum: created from #{number} — the item keeps its own status ({item.get('status', '?')})")


def create_feature(project_id, name, initial_status="specifying", description=None, responsible=None):
    """Create a new feature in a project.

    `responsible` (spec 048) is an email sent in the POST body, so the feature
    is created with its owner in one call rather than POST then PATCH.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    proj = _find_project(cfg, project_id)
    specs_path = proj["path"]
    service_url = cfg["service_url"]

    # Determine folder name
    if re.match(r"^\d+-", name):
        folder_name = name
    else:
        num = _next_spec_number(specs_path)
        folder_name = f"{num:03d}-{name}"

    feature_id = f"{project_id}/{folder_name}"

    # Extract number from the folder name prefix (always present — we either
    # matched one in `name` above, or computed `num` and formatted it in).
    number_match = re.match(r"^(\d+)-", folder_name)
    feature_number = int(number_match.group(1)) if number_match else None

    # Create local folder
    local_dir = os.path.join(specs_path, folder_name)
    os.makedirs(local_dir, exist_ok=True)
    context_path = os.path.relpath(local_dir, os.getcwd())

    # Humanize folder name for title: "003-user-notifications" -> "User Notifications"
    title = re.sub(r"^\d+-", "", folder_name).replace("-", " ").title()

    # Register in service
    payload = {
        "project": project_id,
        "name": folder_name,
        "title": title,
        "contextPath": context_path,
    }
    if feature_number is not None:
        payload["number"] = feature_number
    if responsible is not None:
        payload["responsible"] = responsible

    try:
        status_code, body = api_request(
            f"{service_url}/api/features",
            method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to create feature — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        print(f"Signum: feature '{feature_id}' already exists", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        message = _responsible_error(body, responsible) if responsible is not None else None
        if message:
            print(f"Signum: feature not created — {message}", file=sys.stderr)
        else:
            print(f"Signum: failed to create feature (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    responsible_shown = None
    if responsible is not None:
        try:
            created = json.loads(body)
        except (json.JSONDecodeError, TypeError):
            created = None
        if isinstance(created, dict) and "responsibleId" not in created:
            # An older service drops the unknown key: the feature exists, the
            # owner does not. Warn, since failing now would hide the creation.
            print("Signum: warning — this Signum service ignored --responsible; the feature has no responsible person", file=sys.stderr)
        elif isinstance(created, dict):
            responsible_shown = _responsible_label(created)
        else:
            responsible_shown = responsible

    # Set status if not the API default ("draft")
    if initial_status != "draft":
        import urllib.parse
        encoded_id = urllib.parse.quote(feature_id, safe="")
        api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"status": initial_status},
        )

    # Set shortDescription if provided (POST /api/features doesn't accept it yet)
    if description is not None:
        import urllib.parse
        encoded_id = urllib.parse.quote(feature_id, safe="")
        status_code, resp_body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"short_description": description},
        )
        if status_code not in (200, 201):
            print(f"Signum: warning — feature created but description PATCH failed (HTTP {status_code}): {resp_body}", file=sys.stderr)

    print(f"Signum: created feature '{feature_id}'")
    print(f"  path: {local_dir}")
    print(f"  status: {initial_status}")
    if responsible_shown:
        print(f"  responsible: {responsible_shown}")
    print(f"  portal: {service_url}/portal/{project_id}/specs/{folder_name}")


def _normalise_doc_filename(filename):
    """The filename create-doc registers: `<name>.md`, or a Visual
    `visuals/<name>.html` (spec 067; spec 062's `mockups/<name>.html` is
    taken as the same Visual). Exits on a malformed Visual name, so a typo
    never quietly becomes a markdown file."""
    if filename.startswith(("visuals/", "mockups/")) or filename.endswith(".html"):
        if not filename.endswith(".html"):
            filename = f"{filename}.html"
        if filename.startswith("mockups/"):
            filename = "visuals/" + filename[len("mockups/"):]
            print(f"Signum: mockups are now Visuals — registering {filename}", file=sys.stderr)
        if not VISUAL_FILENAME.match(filename):
            print(
                f"Signum: '{filename}' is not a valid Visual name — use "
                "visuals/<name>.html (lower case letters, digits, '.', '_', '-'; no subfolders)",
                file=sys.stderr,
            )
            sys.exit(1)
        return filename
    if not filename.endswith(".md"):
        filename = f"{filename}.md"
    return filename


def _mockup_placeholder(title):
    """First version of a new mockup: a valid, empty page at the default width."""
    return (
        "<!doctype html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"signum:design-width\" content=\"1280\">\n"
        f"<title>{title}</title>\n"
        "</head>\n"
        "<body>\n"
        f"<h1>{title}</h1>\n"
        "</body>\n"
        "</html>"
    )


def create_document(project_id, feature_name, filename):
    """Add a document to an existing feature (`<name>.md` or a Visual `visuals/<name>.html`)."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    proj = _find_project(cfg, project_id)
    specs_path = proj["path"]
    service_url = cfg["service_url"]

    feature_id = f"{project_id}/{feature_name}"

    requested = filename
    filename = _normalise_doc_filename(filename)

    local_dir = os.path.join(specs_path, feature_name)
    if not os.path.isdir(local_dir):
        print(f"Signum: feature folder not found: {local_dir}", file=sys.stderr)
        print(f"  run: specs-cli.py create-feature {project_id} {feature_name}", file=sys.stderr)
        sys.exit(1)

    local_path = os.path.join(local_dir, filename)
    # Spec 067: a page written under `mockups/` is registered as a Visual and
    # moves to `visuals/` with it.
    if requested.startswith("mockups/"):
        old_path = os.path.join(local_dir, "mockups", os.path.basename(filename))
        if os.path.isfile(old_path) and not os.path.exists(local_path):
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            os.replace(old_path, local_path)
            if not os.listdir(os.path.dirname(old_path)):
                os.rmdir(os.path.dirname(old_path))
    if is_html_doc(filename):
        title = os.path.basename(filename)[: -len(".html")].replace("-", " ").title()
        placeholder = _mockup_placeholder(title)
    else:
        placeholder = f"# {filename.replace('.md', '').replace('-', ' ').title()}"
    if os.path.isfile(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            content = f.read()
        meta, _ = parse_frontmatter(content)
        if meta.get("spec_doc_id"):
            print(f"Signum: {filename} already tracked (doc_id: {meta['spec_doc_id']})", file=sys.stderr)
            return

    # Read existing content or create placeholder
    if os.path.isfile(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            existing = f.read()
        _, initial_content = parse_frontmatter(existing)
        initial_content = initial_content.strip() or placeholder
    else:
        initial_content = placeholder

    # Register document in service
    import urllib.parse
    encoded_feature = urllib.parse.quote(feature_id, safe="")

    payload = {"filename": filename, "content": initial_content}
    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup/documents?id={encoded_feature}",
            method="POST",
            headers={**headers, "Content-Type": "application/json"},
            data=payload,
        )
    except ConnectionError as e:
        print(f"Signum: failed to create document — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 201):
        print(f"Signum: failed to create document (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    resp = json.loads(body)
    doc_id = resp.get("id")

    meta = {
        "spec_doc_id": doc_id,
        "spec_version": 1,
    }

    if os.path.isfile(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            existing_body = f.read()
        with open(local_path, "w", encoding="utf-8") as f:
            f.write(render_frontmatter(meta, existing_body, local_path))
    else:
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        with open(local_path, "w", encoding="utf-8") as f:
            f.write(render_frontmatter(meta, f"\n{placeholder}\n", local_path))

    print(f"Signum: created document '{filename}' in '{feature_id}'")
    print(f"  path: {local_path}")
    print(f"  doc_id: {doc_id}")


def _derive_title(slug):
    """Derive a human-readable title from a feature slug.

    '003-agentic-context-service' → 'Agentic Context Service'
    'my-feature' → 'My Feature'
    """
    name = re.sub(r"^\d+-", "", slug)
    return name.replace("-", " ").replace("_", " ").strip().title()


def rename_feature(project_id, old_name, new_name, title_override=None):
    """Rename a feature folder and update the service (name + title)."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    proj = _find_project(cfg, project_id)
    specs_path = proj["path"]
    service_url = cfg["service_url"]

    # Preserve number prefix
    old_match = re.match(r"^(\d+)-", old_name)
    new_match = re.match(r"^(\d+)-", new_name)
    if old_match and not new_match:
        new_name = f"{old_match.group(1)}-{new_name}"

    old_feature_id = f"{project_id}/{old_name}"
    new_feature_id = f"{project_id}/{new_name}"
    new_title = title_override or _derive_title(new_name)

    old_dir = os.path.join(specs_path, old_name)
    new_dir = os.path.join(specs_path, new_name)

    if not os.path.isdir(old_dir):
        print(f"Signum: feature folder not found: {old_dir}", file=sys.stderr)
        sys.exit(1)

    if os.path.exists(new_dir):
        print(f"Signum: target folder already exists: {new_dir}", file=sys.stderr)
        sys.exit(1)

    # Update service — send both name and title (bug #6 fix).
    import urllib.parse
    encoded_id = urllib.parse.quote(old_feature_id, safe="")

    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"name": new_name, "title": new_title},
        )
    except ConnectionError as e:
        print(f"Signum: failed to rename feature — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        print(f"Signum: feature '{new_feature_id}' already exists in service", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        print(f"Signum: failed to rename feature (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    os.rename(old_dir, new_dir)

    print(f"Signum: renamed '{old_feature_id}' → '{new_feature_id}'")
    print(f"  title: {new_title}")
    print(f"  path: {new_dir}")


def _doc_id_siblings(abs_path, doc_id):
    """Other files in the same folder carrying the same spec_doc_id.

    OneDrive conflict copies (`design-<Machine>.md`) are byte-for-byte clones
    of the original, frontmatter included, so two files can claim one document
    id. Any command that resolves its target by id — delete, rename — must
    refuse in that case, or it acts on the original while the caller is
    looking at the copy.
    """
    folder = os.path.dirname(abs_path)
    twins = []
    try:
        names = os.listdir(folder)
    except OSError:
        return twins
    for fname in sorted(names):
        fpath = os.path.join(folder, fname)
        if not is_spec_file(fpath):
            continue
        if not os.path.isfile(fpath):
            continue
        # Compare by inode, not string: macOS/OneDrive can hand back the
        # same name in a different Unicode form (NFC vs NFD apostrophes).
        try:
            if os.path.samefile(fpath, abs_path):
                continue
        except OSError:
            pass
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                head = f.read(4096)
        except (IOError, OSError):
            continue
        meta, _ = parse_frontmatter(head)
        if meta.get("spec_doc_id") == doc_id:
            twins.append(fpath)
    return twins


def _refuse_if_ambiguous_doc_id(file_path, abs_path, doc_id, verb):
    """Exit 1 when more than one local file claims `doc_id`."""
    twins = _doc_id_siblings(abs_path, doc_id)
    if not twins:
        return
    print(
        f"Signum: refusing to {verb} — {len(twins) + 1} files in this folder carry "
        f"spec_doc_id {doc_id}:",
        file=sys.stderr,
    )
    print(f"  {abs_path}  (given)", file=sys.stderr)
    for t in twins:
        print(f"  {t}", file=sys.stderr)
    print(
        "  These are sync conflict copies of one document. Acting on the id would "
        "hit the original, not the copy.\n"
        "  Remove the stray file itself instead (rm <path>), keeping the one whose "
        "filename matches the service, then retry.",
        file=sys.stderr,
    )
    sys.exit(1)


def rename_document(file_path, new_filename):
    """Rename a document file and update the service."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    abs_path = os.path.abspath(file_path)

    if not os.path.isfile(abs_path):
        print(f"Signum: file not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    if is_visual_path(abs_path):
        # A Visual stays a Visual: the service name keeps `visuals/` (spec 067).
        if not new_filename.startswith(("visuals/", "mockups/")):
            new_filename = f"visuals/{os.path.basename(new_filename)}"
        new_filename = _normalise_doc_filename(new_filename)
    elif not new_filename.endswith(".md"):
        new_filename = f"{new_filename}.md"

    with open(abs_path, "r", encoding="utf-8") as f:
        content = f.read()
    meta, body = parse_frontmatter(content)
    doc_id = meta.get("spec_doc_id")

    if not doc_id:
        print(f"Signum: {file_path} has no spec_doc_id — not tracked by service", file=sys.stderr)
        sys.exit(1)

    _refuse_if_ambiguous_doc_id(file_path, abs_path, doc_id, "rename")

    try:
        status_code, resp_body = api_request(
            f"{service_url}/api/documents/{doc_id}",
            method="PATCH",
            headers={**headers, "Content-Type": "application/json"},
            data={"filename": new_filename},
        )
    except ConnectionError as e:
        print(f"Signum: failed to rename document — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code == 409:
        print(f"Signum: document '{new_filename}' already exists in this feature", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        print(f"Signum: failed to rename document (HTTP {status_code}): {resp_body}", file=sys.stderr)
        sys.exit(1)

    if is_visual_path(abs_path):
        # Into `visuals/` beside the old folder (a not yet moved `mockups/` file moves with the rename).
        new_dir = os.path.join(os.path.dirname(os.path.dirname(abs_path)), "visuals")
        os.makedirs(new_dir, exist_ok=True)
        new_path = os.path.join(new_dir, os.path.basename(new_filename))
    else:
        new_path = os.path.join(os.path.dirname(abs_path), new_filename)
    os.rename(abs_path, new_path)

    print(f"Signum: renamed '{os.path.basename(abs_path)}' → '{new_filename}'")
    print(f"  path: {new_path}")


def delete_document(file_path):
    """Delete a document from filesystem and service."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    abs_path = os.path.abspath(file_path)

    if not os.path.isfile(abs_path):
        print(f"Signum: file not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    with open(abs_path, "r", encoding="utf-8") as f:
        content = f.read()
    meta, _ = parse_frontmatter(content)
    doc_id = meta.get("spec_doc_id")

    if not doc_id:
        print(f"Signum: {file_path} has no spec_doc_id — not tracked by service", file=sys.stderr)
        os.remove(abs_path)
        print(f"Signum: deleted local file: {file_path}")
        return

    _refuse_if_ambiguous_doc_id(file_path, abs_path, doc_id, "delete")

    try:
        status_code, body = api_request(
            f"{service_url}/api/documents/{doc_id}",
            method="DELETE",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to delete from service — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 204, 404):
        print(f"Signum: failed to delete document (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    os.remove(abs_path)
    print(f"Signum: deleted '{os.path.basename(abs_path)}' (doc_id: {doc_id})")


def delete_feature(project_id, feature_name):
    """Delete a feature and all its documents."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    proj = _find_project(cfg, project_id)
    specs_path = proj["path"]
    service_url = cfg["service_url"]

    feature_id = f"{project_id}/{feature_name}"
    local_dir = os.path.join(specs_path, feature_name)

    import urllib.parse
    encoded_id = urllib.parse.quote(feature_id, safe="")

    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            method="DELETE",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to delete from service — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code not in (200, 204, 404):
        print(f"Signum: failed to delete feature (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    if os.path.isdir(local_dir):
        import shutil
        shutil.rmtree(local_dir)

    print(f"Signum: deleted feature '{feature_id}'")


def list_docs(project_id, feature_name):
    """List all documents in a feature."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    feature_id = f"{project_id}/{feature_name}"

    import urllib.parse
    encoded_id = urllib.parse.quote(feature_id, safe="")

    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to look up feature — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: feature '{feature_id}' not found (HTTP {status_code})", file=sys.stderr)
        sys.exit(1)

    feature_data = json.loads(body)
    documents = feature_data.get("documents", [])

    if not documents:
        print(f"Signum: no documents in '{feature_id}'")
        return

    print(f"Signum: {len(documents)} document(s) in '{feature_id}'")
    print()
    for doc in documents:
        filename = doc.get("filename", "?")
        doc_status = doc.get("status", "?")
        version = doc.get("versionCount", "?")
        print(f"  {filename:40s}  v{version}  {doc_status}")


def _feature_shared_state(headers, service_url, encoded_id):
    """The feature's shared `state` from the lookup route, or None.

    The snapshot route sends only the old status, where `blocked`, `planned`
    and `ready_for_testing` all read as `in_progress`, so the printed
    snapshot named a status the portal did not show. None on an older
    service or any failure: the caller falls back to the old status.
    """
    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup?id={encoded_id}",
            headers=headers,
        )
        if status_code != 200:
            return None
        state = json.loads(body).get("state")
        return state if isinstance(state, str) and state else None
    except (ConnectionError, json.JSONDecodeError, AttributeError, TypeError):
        return None


def feature_snapshot(project_id, feature_name, as_json=False):
    """One-call feature snapshot: feature status, per-doc status, unresolved comment counts.

    Thin wrapper over /api/features/lookup/snapshot. Built for pollers
    (e.g. a watcher deriving gate state from doc statuses), so exit
    behavior is strict: auth failure, unknown feature, and transport
    errors are all distinguishable on stderr with non-zero exit.

    `--json` prints the snapshot as the service sent it, old status values
    included, for those pollers. The printed form shows the feature's shared
    state, as the portal and `list-features` do.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]
    feature_id = f"{project_id}/{feature_name}"

    import urllib.parse
    encoded_id = urllib.parse.quote(feature_id, safe="")

    try:
        status_code, body = api_request(
            f"{service_url}/api/features/lookup/snapshot?id={encoded_id}",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to fetch snapshot — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code in (401, 403):
        print("Signum: authentication failed — run /awolve-signum:login", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print(f"Signum: feature '{feature_id}' not found", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        print(f"Signum: snapshot failed (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    snapshot = json.loads(body)

    if as_json:
        print(json.dumps(snapshot, indent=2))
        return

    shown = _feature_shared_state(headers, service_url, encoded_id) or snapshot.get("featureStatus")
    print(f"Signum: {snapshot.get('project')}/{snapshot.get('feature')} — {shown}")
    docs = snapshot.get("docs", [])
    if not docs:
        print("  (no documents)")
        return
    print()
    for doc in docs:
        name = doc.get("name", "?")
        doc_status = doc.get("status", "?")
        unresolved = doc.get("unresolvedComments", 0)
        suffix = f"  {unresolved} unresolved" if unresolved else ""
        print(f"  {name:40s}  {doc_status}{suffix}")


def list_features(project_id, responsible=None, include_all=False):
    """List the features in a project.

    `responsible` (spec 048) filters by who is responsible: ('me', None),
    ('email', <email or name fragment>) or ('unassigned', None). A filtered
    list leaves completed features out unless `include_all`; the unfiltered
    list shows every feature, as it always has.
    """
    if responsible is not None and responsible[0] == "me":
        # Who "me" is, is the service's call — the email stored at login can
        # be missing or typed by hand. Ask the cross-project list and keep
        # this project.
        return _list_mine_in_project(project_id, include_all)
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    try:
        status_code, body = api_request(
            f"{service_url}/api/features?project={project_id}",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to list features — {e}", file=sys.stderr)
        sys.exit(1)

    if status_code != 200:
        print(f"Signum: failed to list features (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)

    features = json.loads(body)
    if not features:
        print(f"Signum: no features in '{project_id}'")
        return

    if responsible is not None:
        if not any("responsibleId" in f for f in features):
            print("Signum: this Signum service does not report who is responsible for features yet", file=sys.stderr)
            sys.exit(1)
        features = _filter_by_responsible(features, *responsible)
        if not include_all:
            features = [f for f in features if (f.get("state") or f.get("status")) != "completed"]
        if not features:
            print(f"Signum: no {_responsible_phrase(responsible, include_all)} in '{project_id}'")
            return

    items_by_feature = _feature_items(service_url, headers, project_id)

    what = f"{_responsible_phrase(responsible, include_all)}" if responsible is not None else "feature(s)"
    print(f"Signum: {len(features)} {what} in '{project_id}'")
    print()
    for f in features:
        print(_feature_row(f, items_by_feature))


_FEATURE_STATUS_MARKERS = {
    "idea": ".",
    "new": ".",
    "specifying": "*",
    "planned": "-",
    "in_progress": ">",
    "blocked": "!",
    "ready_for_testing": "t",
    "completed": "+",
    "archived": "x",
}


def _feature_row(f, items_by_feature=None):
    """One line of `list-features`: marker, name, status, docs, responsible, items."""
    name = f.get("name", "?")
    # A service with shared statuses sends the real one in `state`; its `status`
    # keeps the old vocabulary, where blocked, planned and ready_for_testing all
    # read as in_progress.
    feat_status = f.get("state") or f.get("status", "?")
    status_marker = _FEATURE_STATUS_MARKERS.get(feat_status, "?")
    docs = f"{f['documentCount']} doc(s)" if "documentCount" in f else ""
    items = f.get("items")
    if items is None and items_by_feature:
        items = items_by_feature.get(f.get("id"), [])
    summary = _stage_summary(items or [])
    tail = f"  · {summary}" if summary else ""
    return f"  [{status_marker}] {name:40s}  {feat_status:17s}  {docs:10s}  {_responsible_label(f)}{tail}{_tag_suffix(f)}".rstrip()


def _responsible_phrase(responsible, include_all):
    """'feature(s) you are responsible for' and friends, for the summary line."""
    kind, value = responsible
    if kind == "me":
        base = "feature(s) you are responsible for"
    elif kind == "unassigned":
        base = "feature(s) with nobody responsible"
    else:
        base = f"feature(s) with '{value}' responsible"
    return base if include_all else f"open {base}"


def _parse_list_features_args(args):
    """(project_id or None, responsible filter or None, include_all).

    The filter is ('me', None), ('email', <text>) or ('unassigned', None).
    `--mine`, `--responsible` and `--unassigned` are mutually exclusive; a
    usage problem prints and exits 1.
    """
    project_id = None
    filters = []
    include_all = False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--mine":
            filters.append(("me", None))
        elif a == "--unassigned":
            filters.append(("unassigned", None))
        elif a == "--responsible":
            if i + 1 >= len(args) or args[i + 1].startswith("--"):
                print("Signum: --responsible needs an email (or a name fragment with a project id)", file=sys.stderr)
                sys.exit(1)
            filters.append(("email", args[i + 1]))
            i += 1
        elif a == "--all":
            include_all = True
        elif a.startswith("--"):
            print(f"Signum: unknown flag {a}", file=sys.stderr)
            sys.exit(1)
        elif project_id is None:
            project_id = a
        else:
            print(f"Signum: unexpected argument '{a}'", file=sys.stderr)
            sys.exit(1)
        i += 1
    if len(filters) > 1:
        print("Signum: --mine, --responsible and --unassigned are mutually exclusive", file=sys.stderr)
        sys.exit(1)
    responsible = filters[0] if filters else None
    if project_id is None and responsible is None:
        print("Usage: specs-cli.py list-features <project-id> [--mine | --responsible EMAIL | --unassigned] [--all]\n"
              "       specs-cli.py list-features --mine | --responsible EMAIL | --unassigned [--all]", file=sys.stderr)
        sys.exit(1)
    return project_id, responsible, include_all


def _portal_features(service_url, headers, responsible, include_all):
    """GET /api/portal/features — features across every project the caller can open."""
    kind, value = responsible
    params = {"responsible": "me" if kind == "me" else "unassigned" if kind == "unassigned" else value}
    if include_all:
        params["includeCompleted"] = "1"
    try:
        status_code, body = api_request(
            f"{service_url}/api/portal/features?{urllib.parse.urlencode(params)}",
            headers=headers,
        )
    except ConnectionError as e:
        print(f"Signum: failed to list features — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code == 404:
        print("Signum: this Signum service has no cross-project feature list yet — pass a project id", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        message = _responsible_error(body, value)
        print(f"Signum: {message}" if message else f"Signum: failed to list features (HTTP {status_code}): {body}", file=sys.stderr)
        sys.exit(1)
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        print("Signum: failed to list features — the service sent something that is not JSON", file=sys.stderr)
        sys.exit(1)
    rows = data.get("features") if isinstance(data, dict) else data
    return [f for f in (rows or []) if isinstance(f, dict)]


def _list_mine_in_project(project_id, include_all=False):
    """`list-features <project> --mine`: the cross-project list, this project only."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]
    responsible = ("me", None)
    features = [f for f in _portal_features(service_url, headers, responsible, include_all)
                if f.get("projectId") == project_id]
    phrase = _responsible_phrase(responsible, include_all)
    if not features:
        print(f"Signum: no {phrase} in '{project_id}'")
        return
    items_by_feature = _feature_items(service_url, headers, project_id)
    print(f"Signum: {len(features)} {phrase} in '{project_id}'")
    print()
    for f in features:
        print(_feature_row(f, items_by_feature))


def list_features_across(responsible, include_all=False):
    """Features by responsible person across the projects configured here.

    One call to the service's cross-project list, then only the projects in
    this machine's config are kept — the same sweep `backlog` and `bugs` do
    with no project id, without one request per project.
    """
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)

    rows = _portal_features(cfg["service_url"], headers, responsible, include_all)
    configured = {p["id"] for p in cfg["projects"]}
    # Without a local config there is no list to keep to: show them all.
    features = [f for f in rows if cfg.get("implicit") or f.get("projectId") in configured]
    elsewhere = len(rows) - len(features)

    phrase = _responsible_phrase(responsible, include_all)
    note = f" ({elsewhere} more in projects not configured here)" if elsewhere else ""
    print(f"Signum: {len(features)} {phrase} across configured projects{note}")
    project = None
    for f in sorted(features, key=lambda r: (r.get("projectName") or r.get("projectId") or "", r.get("name") or "")):
        if f.get("projectId") != project:
            project = f.get("projectId")
            label = f.get("projectName") or project
            print(f"\n{label}" + (f" ({project})" if label != project else ""))
        print(_feature_row(f))


def _feature_items(service_url, headers, project_id):
    """{feature id: [item, ...]} — the backlog items delivering each feature.

    Read from the portal's per-project features list, which carries each
    feature's items; the CLI's own feature listing does not. An older service,
    or any failure here, yields {} and the listing simply omits the summary —
    a count is a nicety, not a reason to fail the command.

    The list is a bare array on older services and `{features, viewer}` from
    spec 048 on; both are read.
    """
    try:
        status_code, body = api_request(
            f"{service_url}/api/portal/projects/{urllib.parse.quote(project_id, safe='')}/features",
            headers=headers,
        )
        if status_code != 200:
            return {}
        data = json.loads(body)
        rows = data.get("features") if isinstance(data, dict) else data
        if not isinstance(rows, list):
            return {}
        return {f["id"]: f.get("items") or [] for f in rows if isinstance(f, dict) and "id" in f}
    except (ConnectionError, json.JSONDecodeError, TypeError, KeyError, AttributeError):
        return {}


def _stage_summary(items):
    """`3 items · 2 staging, 1 production`, or None for a feature with no items.

    A count of the items' stages, never a single stage for the feature: its
    parts land at different times, so no one stage describes it. Mirrors the
    portal's summary on the Features tab.
    """
    if not items:
        return None
    by_stage = {}
    for item in items:
        stage = item.get("deployedStage")
        if stage:
            by_stage[stage] = by_stage.get(stage, 0) + 1
    label = f"{len(items)} item{'' if len(items) == 1 else 's'}"
    if not by_stage:
        return label
    stages = sorted(by_stage.items(), key=lambda kv: (-kv[1], kv[0]))
    return f"{label} · " + ", ".join(f"{n} {s}" for s, n in stages)


# ---------------------------------------------------------------------------
# Attachments
# ---------------------------------------------------------------------------

def _build_multipart(entity_type, entity_id, file_path):
    """Build a multipart/form-data body for attachment upload.

    Returns (content_type, body_bytes).
    """
    import mimetypes
    import uuid
    filename = os.path.basename(file_path)
    with open(file_path, "rb") as f:
        file_bytes = f.read()
    mime, _ = mimetypes.guess_type(filename)
    if not mime:
        mime = "application/octet-stream"

    boundary = f"----awolve-spec-{uuid.uuid4().hex}"
    crlf = b"\r\n"
    parts = []

    def add_field(name, value):
        parts.append(f"--{boundary}".encode())
        parts.append(f'Content-Disposition: form-data; name="{name}"'.encode())
        parts.append(b"")
        parts.append(value.encode() if isinstance(value, str) else value)

    add_field("entityType", entity_type)
    add_field("entityId", entity_id)

    parts.append(f"--{boundary}".encode())
    parts.append(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"'.encode()
    )
    parts.append(f"Content-Type: {mime}".encode())
    parts.append(b"")
    parts.append(file_bytes)

    parts.append(f"--{boundary}--".encode())
    parts.append(b"")

    body = crlf.join(parts)
    content_type = f"multipart/form-data; boundary={boundary}"
    return content_type, body


def attach_file(file_path, feature_identifier=None):
    """Upload a local file as a binary attachment to a feature.

    If feature_identifier is None, infer the feature from the file path
    (file must live inside a configured specs directory).
    """
    if not os.path.isfile(file_path):
        print(f"Signum: file not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found — run /awolve-signum:login", file=sys.stderr)
        sys.exit(1)

    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login", file=sys.stderr)
        sys.exit(1)

    service_url = cfg["service_url"]

    # Resolve the target feature
    if feature_identifier:
        # Expect "project-id/feature-name"
        if "/" not in feature_identifier:
            print(
                f"Signum: feature identifier must be 'project-id/feature-name', got: {feature_identifier}",
                file=sys.stderr,
            )
            sys.exit(1)
        project_id, feature_name = feature_identifier.split("/", 1)
    else:
        # Infer from file path — find matching project and feature folder
        abs_file = os.path.abspath(file_path)
        proj = config.find_project_for_file(cfg, abs_file)
        if not proj:
            print(
                f"Signum: {file_path} is not inside any configured specs directory — pass <project-id>/<feature-name> explicitly",
                file=sys.stderr,
            )
            sys.exit(1)
        project_id = proj["id"]
        # Feature is the first path component under the specs path
        specs_path = os.path.abspath(proj["path"])
        rel = os.path.relpath(abs_file, specs_path)
        parts = rel.split(os.sep)
        if len(parts) < 2:
            print(
                f"Signum: {file_path} must be inside a feature folder (e.g. 001-my-feature/)",
                file=sys.stderr,
            )
            sys.exit(1)
        feature_name = parts[0]

    # Look up feature id from the service
    list_url = f"{service_url}/api/portal/projects/{project_id}/features"
    try:
        status, body = api_request(list_url, headers=headers)
    except ConnectionError as e:
        print(f"Signum: {e}", file=sys.stderr)
        sys.exit(1)
    if status != 200:
        print(f"Signum: failed to list features (HTTP {status})", file=sys.stderr)
        sys.exit(1)

    # A bare array on older services, `{features, viewer}` from spec 048 on.
    data = json.loads(body)
    features_list = data.get("features") if isinstance(data, dict) else data
    feature = None
    for f in features_list or []:
        if f.get("name") == feature_name or f.get("id", "").endswith(f"/{feature_name}"):
            feature = f
            break
    if not feature:
        print(f"Signum: feature '{feature_name}' not found in project '{project_id}'", file=sys.stderr)
        sys.exit(1)

    feature_id = feature["id"]
    upload_filename = os.path.basename(file_path)

    # Check for existing attachment with the same filename and delete it first
    # (bug #8: re-uploading the same filename previously created duplicates).
    try:
        att_status, att_body = api_request(
            f"{service_url}/api/portal/attachments?entityType=feature&entityId={urllib.parse.quote(feature_id, safe='')}",
            headers=headers,
        )
        if att_status == 200:
            existing_atts = json.loads(att_body) if isinstance(att_body, str) else att_body
            for att in existing_atts:
                if att.get("filename") == upload_filename:
                    del_status, _ = api_request(
                        f"{service_url}/api/portal/attachments/{att['id']}",
                        method="DELETE",
                        headers=headers,
                    )
                    if del_status in (200, 204):
                        print(f"Signum: replaced existing attachment '{upload_filename}'")
                    break
    except Exception:
        pass  # best-effort — upload will still succeed, just may duplicate

    content_type, body_bytes = _build_multipart("feature", feature_id, file_path)

    upload_url = f"{service_url}/api/portal/attachments"
    upload_headers = with_client_header(headers)
    upload_headers["Content-Type"] = content_type
    upload_headers["Content-Length"] = str(len(body_bytes))

    req = urllib.request.Request(upload_url, data=body_bytes, headers=upload_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            resp_body = resp.read().decode("utf-8")
            status = resp.status
    except urllib.error.HTTPError as e:
        msg = ""
        try:
            msg = e.read().decode("utf-8")[:200]
        except Exception:
            pass
        print(f"Signum: upload failed (HTTP {e.code}): {msg}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Signum: upload failed — {e.reason}", file=sys.stderr)
        sys.exit(1)

    if status not in (200, 201):
        print(f"Signum: upload failed (HTTP {status}): {resp_body[:200]}", file=sys.stderr)
        sys.exit(1)

    try:
        att = json.loads(resp_body)
    except json.JSONDecodeError:
        att = {}

    print(f"Signum: uploaded '{os.path.basename(file_path)}' to {project_id}/{feature_name}")
    if att.get("id"):
        print(f"  id: {att['id']}")
        print(f"  size: {att.get('sizeBytes', '?')} bytes")


# ---------------------------------------------------------------------------
# Attachments (generic — features, bugs, backlog items)
# ---------------------------------------------------------------------------

def _upload_attachment(headers, service_url, entity_type, entity_id, file_path, replace_dup=True):
    """Shared multipart POST to /api/portal/attachments. Replaces a same-named
    attachment on the entity first so we don't accumulate duplicates (bug #8)."""
    if not os.path.isfile(file_path):
        print(f"Signum: file not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    upload_filename = os.path.basename(file_path)
    if replace_dup:
        try:
            list_url = (
                f"{service_url}/api/portal/attachments"
                f"?entityType={urllib.parse.quote(entity_type)}"
                f"&entityId={urllib.parse.quote(entity_id, safe='')}"
            )
            sc, body = api_request(list_url, headers=headers)
            if sc == 200:
                existing = json.loads(body) if isinstance(body, str) else body
                for att in existing:
                    if att.get("filename") == upload_filename:
                        del_sc, _ = api_request(
                            f"{service_url}/api/portal/attachments/{att['id']}",
                            method="DELETE", headers=headers,
                        )
                        if del_sc in (200, 204):
                            print(f"Signum: replaced existing attachment '{upload_filename}'")
                        break
        except Exception:
            pass

    content_type, body_bytes = _build_multipart(entity_type, entity_id, file_path)
    upload_url = f"{service_url}/api/portal/attachments"
    upload_headers = with_client_header(headers)
    upload_headers["Content-Type"] = content_type
    upload_headers["Content-Length"] = str(len(body_bytes))

    req = urllib.request.Request(upload_url, data=body_bytes, headers=upload_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            resp_body = resp.read().decode("utf-8")
            status = resp.status
    except urllib.error.HTTPError as e:
        msg = ""
        try:
            msg = e.read().decode("utf-8")[:200]
        except Exception:
            pass
        print(f"Signum: upload failed (HTTP {e.code}): {msg}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Signum: upload failed — {e.reason}", file=sys.stderr)
        sys.exit(1)

    if status not in (200, 201):
        print(f"Signum: upload failed (HTTP {status}): {resp_body[:200]}", file=sys.stderr)
        sys.exit(1)
    try:
        return json.loads(resp_body)
    except json.JSONDecodeError:
        return {}


def _resolve_bug_id(headers, service_url, project_id, ref):
    """Resolve a bug ref (#N or numeric) to its uuid id, returning (id, item)."""
    s = str(ref).lstrip("#").strip()
    if "-" in s and len(s) >= 32:
        # uuid path — fetch detail directly
        sc, body = api_request(f"{service_url}/api/portal/bugs/{s}", headers=headers)
        if sc != 200:
            return (None, None)
        return (s, json.loads(body))
    try:
        n = int(s)
    except ValueError:
        return (None, None)
    _, bug, _ = _find_bug(headers, service_url, project_id, n)
    return (bug.get("id"), bug) if bug else (None, None)


def attach_to_bug(project_id, bug_ref, file_path):
    """Upload a file as an attachment on a bug. Mirrors attach_file but
    targets an existing bug — bug-creation already supports --attach for
    initial screenshots; this command lets you add more after the fact."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    bug_id, bug = _resolve_bug_id(headers, service_url, project_id, bug_ref)
    if not bug_id:
        print(f"Signum: bug '{bug_ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)
    att = _upload_attachment(headers, service_url, "bug", bug_id, file_path)
    print(f"Signum: uploaded '{os.path.basename(file_path)}' to bug #{bug.get('number')}")
    if att.get("id"):
        print(f"  id: {att['id']}")
        print(f"  size: {att.get('sizeBytes', '?')} bytes")


def attach_to_backlog(project_id, backlog_ref, file_path):
    """Upload a file as an attachment on a backlog item."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    item_id, item = _resolve_backlog_id(headers, service_url, project_id, backlog_ref)
    if not item_id:
        print(f"Signum: backlog '{backlog_ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)
    att = _upload_attachment(headers, service_url, "backlog", item_id, file_path)
    print(f"Signum: uploaded '{os.path.basename(file_path)}' to backlog #{item.get('number')}")
    if att.get("id"):
        print(f"  id: {att['id']}")
        print(f"  size: {att.get('sizeBytes', '?')} bytes")


def list_attachments(entity_type, entity_id, as_json=False):
    """List attachments on a feature/bug/backlog entity (by uuid)."""
    if entity_type not in ("feature", "bug", "backlog"):
        print(f"Signum: invalid entity-type '{entity_type}' (use feature|bug|backlog)", file=sys.stderr)
        sys.exit(1)
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    url = (
        f"{service_url}/api/portal/attachments"
        f"?entityType={urllib.parse.quote(entity_type)}"
        f"&entityId={urllib.parse.quote(entity_id, safe='')}"
    )
    sc, body = api_request(url, headers=headers)
    if sc != 200:
        print(f"Signum: list failed (HTTP {sc}): {body[:200] if body else ''}", file=sys.stderr)
        sys.exit(1)
    atts = json.loads(body)
    if as_json:
        print(json.dumps(atts, indent=2, ensure_ascii=False))
        return
    if not atts:
        print(f"Signum: no attachments on {entity_type} {entity_id}")
        return
    print(f"Signum: {len(atts)} attachment(s) on {entity_type} {entity_id}")
    for a in atts:
        size = a.get("sizeBytes", "?")
        print(f"  · {a.get('filename', '?')}  ({size} bytes, {a.get('contentType', '?')})")
        print(f"      id: {a.get('id', '?')}  uploaded: {a.get('uploadedAt', '?')} by {a.get('uploadedBy', '?')}")


def _fetch_attachment(attachment_id):
    """Fetch an attachment's binary content by id. Returns (data, server_name).
    Shared by download_attachment and the test-results evidence saver."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    url = f"{service_url}/api/portal/attachments/{attachment_id}"
    req = urllib.request.Request(url, headers=with_client_header(headers), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
            # Pull filename from Content-Disposition if present
            disp = resp.headers.get("Content-Disposition", "")
            server_name = None
            if "filename=" in disp:
                server_name = disp.split("filename=", 1)[1].strip().strip('"').split(";")[0]
    except urllib.error.HTTPError as e:
        msg = ""
        try:
            msg = e.read().decode("utf-8")[:200]
        except Exception:
            pass
        print(f"Signum: download failed (HTTP {e.code}): {msg}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Signum: download failed — {e.reason}", file=sys.stderr)
        sys.exit(1)
    return data, server_name


def download_attachment(attachment_id, out_path):
    """Download an attachment's binary content by id. Writes to out_path
    (a directory uses the server-provided filename; a file path is taken
    literally)."""
    data, server_name = _fetch_attachment(attachment_id)
    target = out_path
    if os.path.isdir(out_path):
        if not server_name:
            print(f"Signum: out_path '{out_path}' is a directory but server didn't return a filename — pass a full file path", file=sys.stderr)
            sys.exit(1)
        target = os.path.join(out_path, server_name)
    with open(target, "wb") as f:
        f.write(data)
    print(f"Signum: wrote {len(data)} bytes → {target}")


def delete_attachment(attachment_id):
    """Delete an attachment by id."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    url = f"{service_url}/api/portal/attachments/{attachment_id}"
    sc, body = api_request(url, method="DELETE", headers=headers)
    if sc not in (200, 204):
        print(f"Signum: delete failed (HTTP {sc}): {body[:200] if body else ''}", file=sys.stderr)
        sys.exit(1)
    print(f"Signum: deleted attachment {attachment_id}")


def delete_bug(project_id, bug_ref):
    """Soft-delete a bug (internal users only). Mirrors backlog-delete."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    service_url = cfg["service_url"]

    bug_id, bug = _resolve_bug_id(headers, service_url, project_id, bug_ref)
    if not bug_id:
        print(f"Signum: bug '{bug_ref}' not found in '{project_id}'", file=sys.stderr)
        sys.exit(1)

    url = f"{service_url}/api/portal/bugs/{bug_id}"
    sc, body = api_request(url, method="DELETE", headers=headers)
    if sc not in (200, 204):
        print(f"Signum: delete failed (HTTP {sc}): {body[:200] if body else ''}", file=sys.stderr)
        sys.exit(1)
    print(f"Signum: deleted bug #{bug.get('number')} — {bug.get('title', '')}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Manual Test Runs (spec 015) — author runs/sections/cases, import matrices,
# manage testers, read coverage, sign off. Mirrors the portal admin.
# ---------------------------------------------------------------------------

TEST_RUN_TYPES = ["uat", "regression", "smoke", "exploratory", "other"]
TEST_SIGNOFF_DECISIONS = ["accepted", "accepted_with_conditions", "rejected"]


def _test_request(path, method="GET", data=None):
    _, headers, service_url = _init_and_auth()
    h = dict(headers)
    if data is not None:
        h["Content-Type"] = "application/json"
    try:
        status, body = api_request(f"{service_url}{path}", method=method, headers=h, data=data)
    except ConnectionError as e:
        print(f"Signum: request failed — {e}", file=sys.stderr)
        sys.exit(1)
    if status not in (200, 201):
        print(f"Signum: HTTP {status}: {body}", file=sys.stderr)
        sys.exit(1)
    return json.loads(body) if body else {}


def test_run_create(project, name, run_type, description, start, end):
    if run_type not in TEST_RUN_TYPES:
        print(f"Signum: type must be one of {', '.join(TEST_RUN_TYPES)}", file=sys.stderr)
        sys.exit(1)
    run = _test_request(f"/api/portal/projects/{project}/test-runs", "POST", {
        "name": name, "type": run_type, "description": description, "targetStart": start, "targetEnd": end,
    })
    print(f"Signum: test run #{run.get('number','?')} created — {name} [{run_type}]")
    print(f"  id: {run.get('id')}")


def test_run_update(run_id, name, description, status, start, end):
    body = {}
    if name is not None: body["name"] = name
    if description is not None: body["description"] = description
    if status is not None: body["status"] = status
    if start is not None: body["targetStart"] = start
    if end is not None: body["targetEnd"] = end
    if not body:
        print("Signum: nothing to update (provide --name/--description/--status/--start/--end)", file=sys.stderr); sys.exit(1)
    run = _test_request(f"/api/portal/test-runs/{run_id}", "PATCH", body)
    print(f"Signum: test run #{run.get('number','?')} updated — {run.get('name')} [{run.get('status')}]")
    s, e = run.get("targetStart"), run.get("targetEnd")
    if s or e:
        print(f"  window: {(s or '—')[:10]} → {(e or '—')[:10]}")


def test_run_list(project, run_type):
    q = f"?type={run_type}" if run_type else ""
    runs = _test_request(f"/api/portal/projects/{project}/test-runs{q}")
    if not runs:
        print("Signum: no test runs")
        return
    for r in runs:
        print(f"  #{r['number']:<3} [{r['type']:<11}] {r['status']:<8} {r['name']}  "
              f"({r.get('caseCount',0)} cases, {r.get('testerCount',0)} testers)  id={r['id']}")


def test_run_show(run_id, as_json=False):
    run = _test_request(f"/api/portal/test-runs/{run_id}")
    if as_json:
        # Full round-trip dump as a re-importable matrix: section name + title +
        # prerequisite text + derived prerequisiteKeys (the dep edges), so a run
        # can be exported, its case text edited, and re-imported without loss.
        names = {s["id"]: s["name"] for s in run.get("sections", [])}
        cases = [{
            "section": names.get(c["sectionId"], c["sectionId"]),
            "caseKey": c["caseKey"],
            "title": c.get("title"),
            "whatYouDo": c["whatYouDo"],
            "expected": c["expected"],
            "prerequisite": c.get("prerequisite"),
            "prerequisiteKeys": c.get("prerequisiteKeys"),
        } for c in run.get("cases", [])]
        print(json.dumps({"cases": cases}, ensure_ascii=False, indent=2))
        return
    print(f"#{run['number']} {run['name']} [{run['type']}] — {run['status']}")
    by_section = {}
    for c in run.get("cases", []):
        by_section.setdefault(c["sectionId"], []).append(c)
    for s in run.get("sections", []):
        print(f"\n  {s['name']}  (id={s['id']})")
        for c in by_section.get(s["id"], []):
            print(f"    {c['caseKey']:<10} {(c.get('title') or c['whatYouDo'])[:60]}")
            if c.get("prerequisite") or c.get("prerequisiteKeys"):
                bits = []
                if c.get("prerequisiteKeys"): bits.append(f"do first: {c['prerequisiteKeys']}")
                if c.get("prerequisite"): bits.append(c["prerequisite"][:60])
                print(f"               ↳ prereq: {' — '.join(bits)}")
    print(f"\n  testers: {len(run.get('testers', []))}")


def test_section_add(run_id, name, position):
    data = {"name": name}
    if position is not None:
        data["position"] = position
    s = _test_request(f"/api/portal/test-runs/{run_id}/sections", "POST", data)
    print(f"Signum: section '{name}' added — id={s.get('id')}")


def test_case_add(run_id, section_id, key, what, expected, feature_id, prerequisite=None, prereq_cases=None, title=None):
    data = {"sectionId": section_id, "caseKey": key, "whatYouDo": what, "expected": expected}
    if title:
        data["title"] = title
    if feature_id:
        data["featureId"] = feature_id
    if prerequisite:
        data["prerequisite"] = prerequisite
    if prereq_cases:
        data["prerequisiteKeys"] = prereq_cases
    c = _test_request(f"/api/portal/test-runs/{run_id}/cases", "POST", data)
    print(f"Signum: case {key} added — id={c.get('id')}")


def _parse_matrix(path):
    """Parse a TSV/CSV/JSON test matrix into import rows (section/caseKey/whatYouDo/expected)."""
    if path.endswith(".json"):
        with open(path) as f:
            doc = json.load(f)
        rows = doc.get("cases", doc) if isinstance(doc, dict) else doc
        out = []
        for r in rows:
            out.append({
                "section": r.get("section"),
                "caseKey": r.get("caseKey") or r.get("case_id") or r.get("case"),
                "whatYouDo": r.get("whatYouDo") or r.get("what_you_do") or r.get("what"),
                "expected": r.get("expected"),
                "title": r.get("title") or r.get("name"),
                "prerequisite": r.get("prerequisite"),
                "prerequisiteKeys": r.get("prerequisiteKeys") or r.get("prereqCases") or r.get("prereq_cases"),
                "roles": r.get("roles"),  # list of role names (spec 018), optional
            })
        return [r for r in out if all(r.get(k) for k in ("section", "caseKey", "whatYouDo", "expected"))]
    with open(path) as f:
        lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    if not lines:
        return []
    delim = "\t" if "\t" in lines[0] else ","
    header = [h.strip() for h in lines[0].split(delim)]
    idx = {h: i for i, h in enumerate(header)}

    def col(parts, *names):
        for n in names:
            if n in idx and idx[n] < len(parts):
                return parts[idx[n]].strip()
        return ""

    out = []
    for ln in lines[1:]:
        parts = ln.split(delim)
        row = {
            "section": col(parts, "section"),
            "caseKey": col(parts, "case_id", "caseKey", "case"),
            "whatYouDo": col(parts, "what_you_do", "whatYouDo", "what"),
            "expected": col(parts, "expected"),
        }
        if all(row.values()):
            ti = col(parts, "title", "name")
            if ti: row["title"] = ti
            pq = col(parts, "prerequisite")
            pk = col(parts, "prerequisite_keys", "prereq_cases")
            if pq: row["prerequisite"] = pq
            if pk: row["prerequisiteKeys"] = pk
            rl = col(parts, "roles")  # role names separated by ';' (spec 018)
            if rl: row["roles"] = [x.strip() for x in rl.split(";") if x.strip()]
            out.append(row)
    return out


def test_import_cases(run_id, path):
    rows = _parse_matrix(path)
    if not rows:
        print("Signum: no rows parsed from the matrix (need columns: section, case_id, what_you_do, expected)", file=sys.stderr)
        sys.exit(1)
    res = _test_request(f"/api/portal/test-runs/{run_id}/import", "POST", {"cases": rows})
    extra = f", {res['rolesCreated']} new roles" if res.get("rolesCreated") else ""
    print(f"Signum: imported — {res.get('casesNew',0)} new, {res.get('casesUpdated',0)} updated, "
          f"{res.get('sectionsCreated',0)} new sections{extra}")


def test_tester_add(run_id, name, user_email, as_token, email=None):
    if user_email and not as_token:
        data = {"kind": "user", "email": user_email}
    else:
        if not name:
            print("Signum: token tester needs --name", file=sys.stderr)
            sys.exit(1)
        data = {"kind": "token", "displayName": name}
        if email:
            data["email"] = email
    t = _test_request(f"/api/portal/test-runs/{run_id}/testers", "POST", data)
    if t.get("link"):
        cfg = config.read_api_config()
        base = cfg["service_url"] if cfg else ""
        print(f"Signum: token tester '{t.get('displayName')}' added")
        print(f"  link: {base}{t['link']}")
    else:
        print(f"Signum: tester '{t.get('displayName')}' added — id={t.get('id')}")


def _tally_str(tally):
    """Compact 'ok=3, fail=1' — omits zero buckets. '' when nothing recorded."""
    return ", ".join(f"{k}={v}" for k, v in (tally or {}).items() if v)


def test_coverage(run_id, execution=None, as_json=False):
    q = f"?execution={execution}" if execution else ""
    cov = _test_request(f"/api/portal/test-runs/{run_id}/coverage{q}")
    if as_json:
        print(json.dumps(cov, ensure_ascii=False, indent=2)); return
    o = cov["overall"]
    e = cov.get("execution")
    run_lbl = f"#{cov['run']['number']} {cov['run']['name']}"
    if e:
        run_lbl += f" — run #{e['number']}{(' ' + e['label']) if e.get('label') else ''} ({e['status']})"
    print(f"{run_lbl} — {o['covered']}/{o['totalCases']} covered, {o['withFail']} with a fail")
    for s in cov.get("sections", []):
        print(f"  {s['name'][:40]:<40} {s['covered']}/{s['totalCases']} covered, {s['withFail']} fail, {s['pending']} pending")
    if cov.get("byRole"):
        print("  by role:")
        for r in cov["byRole"]:
            print(f"    {r['name'][:38]:<38} {r['covered']}/{r['totalCases']} covered, {r['withFail']} fail, {r['pending']} pending")
    # Overall verdict distribution (the raw tally coverage counts but never showed).
    overall_tally = _tally_str(o.get("tally"))
    if overall_tally:
        print(f"  verdicts: {overall_tally}")
    # Per-tester breakdown — who recorded what.
    if cov.get("testers"):
        print("  per tester:")
        for t in cov["testers"]:
            tl = _tally_str(t.get("tally"))
            print(f"    {t.get('displayName', '?')[:28]:<28} recorded={t.get('recorded', 0)}" + (f"  {tl}" if tl else ""))
    if cov.get("signoff"):
        print(f"  sign-off: {cov['signoff']['decision']} by {cov['signoff']['signedBy']}")


def test_results(run_id, execution=None, non_ok=False, as_json=False, download_dir=None):
    """Per-case result detail (status/comment/bug/tester/recordedAt + evidence
    screenshots) for a run instance — the read-back that coverage's aggregate
    tallies don't surface. Joins the /results rows (keyed by case id) with
    run-show case identity so each row shows its caseKey + section. --non-ok
    filters to non-ok verdicts; --download <dir> saves every result's photos."""
    run = _test_request(f"/api/portal/test-runs/{run_id}")
    q = f"?execution={execution}" if execution else ""
    payload = _test_request(f"/api/portal/test-runs/{run_id}/results{q}")
    rows = payload.get("results", [])
    if non_ok:
        rows = [r for r in rows if r.get("status") != "ok"]

    section_name = {s["id"]: s["name"] for s in run.get("sections", [])}
    section_pos = {s["id"]: s.get("position", 0) for s in run.get("sections", [])}
    case_by_id = {c["id"]: c for c in run.get("cases", [])}
    by_case = {}
    for r in rows:
        by_case.setdefault(r["caseId"], []).append(r)

    if as_json:
        out = []
        for cid, rs in by_case.items():
            c = case_by_id.get(cid, {})
            out.append({
                "caseId": cid,
                "caseKey": c.get("caseKey"),
                "title": c.get("title") or c.get("whatYouDo"),
                "section": section_name.get(c.get("sectionId"), c.get("sectionId")),
                "results": [{
                    "status": r.get("status"), "comment": r.get("comment"), "bugNumber": r.get("bugNumber"),
                    "tester": r.get("testerName"), "recordedAt": r.get("recordedAt"),
                    "stale": r.get("stale"),
                    "photos": [{
                        "id": p.get("id"), "filename": p.get("filename"), "caption": p.get("caption"),
                        "target": p.get("target"), "contentType": p.get("contentType"),
                    } for p in r.get("photos", [])],
                } for r in rs],
            })
        print(json.dumps({"run": run.get("number"), "results": out}, ensure_ascii=False, indent=2))
        return

    if download_dir:
        os.makedirs(download_dir, exist_ok=True)

    print(f"#{run['number']} {run['name']} [{run['type']}] — {run['status']}")
    if not rows:
        print("  (no results recorded)" + (" for non-ok verdicts" if non_ok else ""))
        return

    # Group cases by section, ordered as in the run.
    cids_by_section = {}
    for cid in by_case:
        sid = case_by_id.get(cid, {}).get("sectionId")
        cids_by_section.setdefault(sid, []).append(cid)
    for sid in sorted(cids_by_section, key=lambda s: (section_pos.get(s, 9999), section_name.get(s, ""))):
        print(f"\n  {section_name.get(sid, sid)}")
        cids = sorted(cids_by_section[sid], key=lambda cid: (case_by_id.get(cid, {}).get("position", 0), cid))
        for cid in cids:
            c = case_by_id.get(cid, {})
            key = c.get("caseKey") or cid
            for r in by_case[cid]:
                bits = [f"by {r.get('testerName', '?')}"]
                if r.get("bugNumber"): bits.append(f"bug #{r['bugNumber']}")
                if r.get("stale"): bits.append("STALE")
                print(f"    {key:<10} {(r.get('status') or 'pending'):<12} {'  '.join(bits)}")
                if r.get("comment"):
                    print(f"               ↳ {r['comment']}")
                if r.get("recordedAt"):
                    print(f"               · {r['recordedAt']}" + (f"  ({len(r['photos'])} photo(s))" if r.get("photos") else ""))
                for p in r.get("photos", []):
                    side = p.get("target") or "evidence"
                    label = p.get("caption") or p.get("filename") or "photo"
                    line = f"               📷 [{side}] {label}  id={p.get('id')}"
                    if download_dir:
                        safe = f"{key}_{r.get('status') or 'result'}_{p.get('filename') or p.get('id')}"
                        dest = os.path.join(download_dir, safe)
                        data, _ = _fetch_attachment(p["id"])
                        with open(dest, "wb") as fh:
                            fh.write(data)
                        line += f"  → {dest}"
                    print(line)


def test_signoff(run_id, decision, note):
    if decision not in TEST_SIGNOFF_DECISIONS:
        print(f"Signum: decision must be one of {', '.join(TEST_SIGNOFF_DECISIONS)}", file=sys.stderr)
        sys.exit(1)
    s = _test_request(f"/api/portal/test-runs/{run_id}/signoff", "PUT", {"decision": decision, "note": note})
    print(f"Signum: signed off test run — {s.get('decision')}")


def test_reset(run_id, tester_id=None, execution=None):
    """Reset recorded results for a run instance — whole run (no tester) or one tester. Destructive."""
    data = {}
    if tester_id: data["testerId"] = tester_id
    if execution: data["executionId"] = execution
    r = _test_request(f"/api/portal/test-runs/{run_id}/reset", "POST", data)
    scope = f"tester {tester_id}" if tester_id else "whole run"
    extra = ", sign-off cleared" if r.get("signoffCleared") else ""
    print(f"Signum: reset {scope} — cleared {r.get('results',0)} result(s), {r.get('photos',0)} photo(s); "
          f"{r.get('testersReset',0)} tester(s) re-started{extra}")


# ── run instances (spec 019) ──
def test_exec_list(run_id):
    rows = _test_request(f"/api/portal/test-runs/{run_id}/executions")
    if not rows:
        print("Signum: no runs"); return
    for e in rows:
        started = (e.get("startedAt") or "")[:10]
        print(f"  run #{e.get('number')}  {e.get('status'):<8} {started}  {e.get('label') or ''}  id={e.get('id')}")


def test_exec_start(run_id, label=None):
    data = {}
    if label: data["label"] = label
    e = _test_request(f"/api/portal/test-runs/{run_id}/executions", "POST", data)
    print(f"Signum: started run #{e.get('number')}{(' ' + e['label']) if e.get('label') else ''} — id={e.get('id')}")


def test_exec_close(exec_id):
    e = _test_request(f"/api/portal/executions/{exec_id}", "PATCH", {"status": "closed"})
    print(f"Signum: closed run #{e.get('number')}")


# ── runs / sections / cases — full CRUD parity with the API ──
def test_run_delete(run_id):
    _test_request(f"/api/portal/test-runs/{run_id}", "DELETE")
    print("Signum: test run deleted")


def test_section_update(section_id, name, position):
    body = {}
    if name is not None: body["name"] = name
    if position is not None: body["position"] = position
    if not body:
        print("Signum: nothing to update (--name / --position)", file=sys.stderr); sys.exit(1)
    s = _test_request(f"/api/portal/sections/{section_id}", "PATCH", body)
    print(f"Signum: section updated — {s.get('name')}")


def test_section_delete(section_id):
    _test_request(f"/api/portal/sections/{section_id}", "DELETE")
    print("Signum: section deleted")


def test_section_reorder(run_id, ids_csv):
    order = [x.strip() for x in ids_csv.split(",") if x.strip()]
    _test_request(f"/api/portal/test-runs/{run_id}/sections", "PATCH", {"order": order})
    print(f"Signum: {len(order)} sections reordered")


def test_case_update(case_id, vals):
    body = {}
    if vals.get("--key"): body["caseKey"] = vals["--key"]
    if vals.get("--title") is not None: body["title"] = vals["--title"]
    if vals.get("--what") is not None: body["whatYouDo"] = vals["--what"]
    if vals.get("--expected") is not None: body["expected"] = vals["--expected"]
    if vals.get("--section"): body["sectionId"] = vals["--section"]
    if vals.get("--feature") is not None: body["featureId"] = vals["--feature"]
    if vals.get("--prerequisite") is not None: body["prerequisite"] = vals["--prerequisite"]
    if vals.get("--prereq-cases") is not None: body["prerequisiteKeys"] = vals["--prereq-cases"]
    if vals.get("--position"): body["position"] = int(vals["--position"])
    if not body:
        print("Signum: nothing to update", file=sys.stderr); sys.exit(1)
    c = _test_request(f"/api/portal/cases/{case_id}", "PATCH", body)
    print(f"Signum: case {c.get('caseKey')} updated")


def test_case_delete(case_id):
    _test_request(f"/api/portal/cases/{case_id}", "DELETE")
    print("Signum: case deleted")


# ── roles (spec 018) ──
def test_role_add(run_id, name, description=None, key=None):
    data = {"name": name}
    if description: data["description"] = description
    if key: data["key"] = key
    r = _test_request(f"/api/portal/test-runs/{run_id}/roles", "POST", data)
    print(f"Signum: role '{r.get('name')}' added — id={r.get('id')} key={r.get('key')}")


def test_role_seed(run_id):
    r = _test_request(f"/api/portal/test-runs/{run_id}/roles", "POST", {"seed": True})
    print(f"Signum: seeded {r.get('created', 0)} role(s) from project templates")


def test_role_list(run_id):
    roles = _test_request(f"/api/portal/test-runs/{run_id}/roles")
    if not roles:
        print("Signum: no roles"); return
    for r in roles:
        desc = f" — {r['description']}" if r.get("description") else ""
        print(f"  {str(r.get('key')):<20} {r.get('name')}{desc}  id={r.get('id')}")


def test_role_rename(role_id, name=None, description=None, key=None):
    body = {}
    if name is not None: body["name"] = name
    if description is not None: body["description"] = description
    if key: body["key"] = key
    if not body:
        print("Signum: nothing to update (--name / --description / --key)", file=sys.stderr); sys.exit(1)
    r = _test_request(f"/api/portal/roles/{role_id}", "PATCH", body)
    print(f"Signum: role updated — {r.get('name')}")


def test_role_remove(role_id):
    _test_request(f"/api/portal/roles/{role_id}", "DELETE")
    print("Signum: role removed")


def test_case_roles(case_id, role_ids_csv):
    ids = [x.strip() for x in role_ids_csv.split(",") if x.strip()]
    _test_request(f"/api/portal/cases/{case_id}/roles", "PUT", {"roleIds": ids})
    print(f"Signum: set {len(ids)} role(s) on case")


def test_role_identity_set(run_id, role_id, scope, kind, scope_ref=None, environment=None, account_ref=None, template=None):
    data = {"roleId": role_id, "scope": scope, "kind": kind}
    if scope_ref: data["scopeRef"] = scope_ref
    if environment: data["environment"] = environment
    if account_ref: data["accountRef"] = account_ref
    if template: data["generateTemplate"] = template
    b = _test_request(f"/api/portal/test-runs/{run_id}/role-identities", "POST", data)
    print(f"Signum: identity binding added — id={b.get('id')} ({scope}/{kind})")


def test_role_template_add(project, name, description=None, key=None):
    data = {"name": name}
    if description: data["description"] = description
    if key: data["key"] = key
    r = _test_request(f"/api/portal/projects/{project}/test-roles", "POST", data)
    print(f"Signum: project role template '{r.get('name')}' added — key={r.get('key')}")


def test_role_template_list(project):
    roles = _test_request(f"/api/portal/projects/{project}/test-roles")
    if not roles:
        print("Signum: no project role templates"); return
    for r in roles:
        print(f"  {str(r.get('key')):<20} {r.get('name')}")


# ── re-test (spec 015 follow-up) ──
def test_retest(case_id, note=None):
    r = _test_request(f"/api/portal/cases/{case_id}/retest", "POST", {"note": note})
    extra = f", {len(r.get('skipped', []))} without an email" if r.get("skipped") else ""
    print(f"Signum: re-test requested — {r.get('notified', 0)} tester(s) emailed{extra}")


def test_retest_clear(case_id):
    _test_request(f"/api/portal/cases/{case_id}/retest", "DELETE")
    print("Signum: re-test request cleared")


def test_result_record(case_id, status, comment, bug, execution=None):
    body = {"status": status}
    if comment is not None: body["comment"] = comment
    if bug is not None: body["bugNumber"] = bug
    if execution: body["executionId"] = execution
    _test_request(f"/api/portal/cases/{case_id}/results", "POST", body)
    print(f"Signum: result recorded — {status}")


# ── testers ──
def test_tester_list(run_id):
    testers = _test_request(f"/api/portal/test-runs/{run_id}/testers")
    if not testers:
        print("Signum: no testers"); return
    for t in testers:
        extra = " (revoked)" if t.get("revokedAt") else ""
        print(f"  {t.get('displayName',''):<24} [{t.get('kind','?'):<5}] recorded={t.get('recorded',0)}  id={t.get('id')}{extra}")


def test_tester_update(tester_id, revoke, reissue):
    body = {}
    if revoke: body["revoke"] = True
    if reissue: body["reissue"] = True
    if not body:
        print("Signum: pass --revoke or --reissue", file=sys.stderr); sys.exit(1)
    t = _test_request(f"/api/portal/testers/{tester_id}", "PATCH", body)
    print(f"Signum: tester '{t.get('displayName')}' updated")
    if t.get("link"):
        print(f"  link: {t['link']}")


def test_tester_delete(tester_id):
    _test_request(f"/api/portal/testers/{tester_id}", "DELETE")
    print("Signum: tester removed")


# ── case reference images ──
def test_image_list(case_id):
    imgs = _test_request(f"/api/portal/cases/{case_id}/attachments")
    if not imgs:
        print("Signum: no reference images"); return
    for im in imgs:
        side = im.get("target") or "expect"
        print(f"  [{side:<6}] {im.get('caption') or im.get('filename')}  id={im.get('id')}")


def test_image_update(case_id, att_id, caption, target):
    body = {}
    if caption is not None: body["caption"] = caption
    if target is not None: body["target"] = target
    if not body:
        print("Signum: pass --caption or --target", file=sys.stderr); sys.exit(1)
    _test_request(f"/api/portal/cases/{case_id}/attachments/{att_id}", "PATCH", body)
    print("Signum: image updated")


def test_image_delete(case_id, att_id):
    _test_request(f"/api/portal/cases/{case_id}/attachments/{att_id}", "DELETE")
    print("Signum: image deleted")


def test_image_add(case_id, file_path, caption, target):
    import uuid as _uuid, mimetypes as _mt
    if not os.path.isfile(file_path):
        print(f"Signum: file not found: {file_path}", file=sys.stderr); sys.exit(1)
    _, headers, service_url = _init_and_auth()
    boundary = f"----awolve-spec-{_uuid.uuid4().hex}"
    fname = os.path.basename(file_path)
    ctype = _mt.guess_type(file_path)[0] or "application/octet-stream"
    with open(file_path, "rb") as f:
        filedata = f.read()
    parts = []
    def field(name, value):
        parts.extend([f"--{boundary}".encode(), f'Content-Disposition: form-data; name="{name}"'.encode(), b"", str(value).encode()])
    if caption: field("caption", caption)
    if target: field("target", target)
    parts.extend([
        f"--{boundary}".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{fname}"'.encode(),
        f"Content-Type: {ctype}".encode(), b"", filedata,
        f"--{boundary}--".encode(), b"",
    ])
    body = b"\r\n".join(parts)
    h = with_client_header(headers)
    h["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    h["Content-Length"] = str(len(body))
    req = urllib.request.Request(f"{service_url}/api/portal/cases/{case_id}/attachments", data=body, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            status, rb = resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        print(f"Signum: upload failed (HTTP {e.code}): {e.read().decode('utf-8')[:200]}", file=sys.stderr); sys.exit(1)
    if status not in (200, 201):
        print(f"Signum: upload failed (HTTP {status})", file=sys.stderr); sys.exit(1)
    im = json.loads(rb) if rb else {}
    print(f"Signum: image added — id={im.get('id')} [{im.get('target') or 'expect'}]")


def _parse_flags(rest, value_flags, bool_flags=()):
    """Split a token list into positionals, --flag values, and present --bools."""
    vals, bools, pos, i = {}, set(), [], 0
    while i < len(rest):
        a = rest[i]
        if a in value_flags and i + 1 < len(rest):
            vals[a] = rest[i + 1]; i += 2
        elif a in bool_flags:
            bools.add(a); i += 1
        elif a.startswith("--"):
            i += 1
        else:
            pos.append(a); i += 1
    return pos, vals, bools


def handle_test(args):
    sub = args[0] if args else None
    pos, vals, bools = _parse_flags(
        args[1:],
        value_flags={"--name", "--type", "--description", "--start", "--end", "--section", "--key",
                     "--what", "--expected", "--feature", "--user", "--position", "--decision", "--note", "--status",
                     "--comment", "--bug", "--caption", "--target", "--prerequisite", "--prereq-cases", "--title",
                     "--scope", "--kind", "--scope-ref", "--environment", "--account-ref", "--template", "--email",
                     "--execution", "--label", "--download"},
        bool_flags={"--token", "--json", "--revoke", "--reissue", "--yes", "--non-ok"},
    )
    if sub == "run-create":
        if not pos or not vals.get("--name"):
            print("Usage: specs-cli.py test run-create <project> --name <name> [--type uat] [--description ..] [--start YYYY-MM-DD] [--end YYYY-MM-DD]", file=sys.stderr); sys.exit(1)
        test_run_create(pos[0], vals["--name"], vals.get("--type", "uat"), vals.get("--description"), vals.get("--start"), vals.get("--end"))
    elif sub == "run-list":
        if not pos:
            print("Usage: specs-cli.py test run-list <project> [--type T]", file=sys.stderr); sys.exit(1)
        test_run_list(pos[0], vals.get("--type"))
    elif sub == "run-update":
        if not pos:
            print("Usage: specs-cli.py test run-update <run-id> [--name ..] [--description ..] "
                  "[--status draft|active|closed|archived] [--start YYYY-MM-DD] [--end YYYY-MM-DD]", file=sys.stderr); sys.exit(1)
        test_run_update(pos[0], vals.get("--name"), vals.get("--description"),
                        vals.get("--status"), vals.get("--start"), vals.get("--end"))
    elif sub == "run-show":
        if not pos:
            print("Usage: specs-cli.py test run-show <run-id> [--json]", file=sys.stderr); sys.exit(1)
        test_run_show(pos[0], as_json="--json" in bools)
    elif sub == "section-add":
        if not pos or not vals.get("--name"):
            print("Usage: specs-cli.py test section-add <run-id> --name <name> [--position N]", file=sys.stderr); sys.exit(1)
        test_section_add(pos[0], vals["--name"], int(vals["--position"]) if vals.get("--position") else None)
    elif sub == "case-add":
        if not pos or not all(vals.get(k) for k in ("--section", "--key", "--what", "--expected")):
            print("Usage: specs-cli.py test case-add <run-id> --section <section-id> --key NAV-01 --what '..' --expected '..' [--feature <feature-id>]", file=sys.stderr); sys.exit(1)
        test_case_add(pos[0], vals["--section"], vals["--key"], vals["--what"], vals["--expected"], vals.get("--feature"), vals.get("--prerequisite"), vals.get("--prereq-cases"), vals.get("--title"))
    elif sub == "import-cases":
        if len(pos) < 2:
            print("Usage: specs-cli.py test import-cases <run-id> <matrix.tsv|.csv|.json>", file=sys.stderr); sys.exit(1)
        test_import_cases(pos[0], pos[1])
    elif sub == "tester-add":
        if not pos:
            print("Usage: specs-cli.py test tester-add <run-id> (--user <email> | --name '<Name>' --token [--email <addr>])", file=sys.stderr); sys.exit(1)
        test_tester_add(pos[0], vals.get("--name"), vals.get("--user"), "--token" in bools, vals.get("--email"))
    elif sub == "coverage":
        if not pos:
            print("Usage: specs-cli.py test coverage <run-id> [--execution <id>] [--json]", file=sys.stderr); sys.exit(1)
        test_coverage(pos[0], vals.get("--execution"), as_json="--json" in bools)
    elif sub == "results":
        if not pos:
            print("Usage: specs-cli.py test results <run-id> [--non-ok] [--execution <id>] [--download <dir>] [--json]   (per-case status/comment/bug/tester + evidence screenshots)", file=sys.stderr); sys.exit(1)
        test_results(pos[0], vals.get("--execution"), non_ok="--non-ok" in bools, as_json="--json" in bools, download_dir=vals.get("--download"))
    elif sub == "exec-list":
        if not pos: print("Usage: specs-cli.py test exec-list <test-id>", file=sys.stderr); sys.exit(1)
        test_exec_list(pos[0])
    elif sub == "exec-start":
        if not pos: print("Usage: specs-cli.py test exec-start <test-id> [--label '..']", file=sys.stderr); sys.exit(1)
        test_exec_start(pos[0], vals.get("--label"))
    elif sub == "exec-close":
        if not pos: print("Usage: specs-cli.py test exec-close <execution-id>", file=sys.stderr); sys.exit(1)
        test_exec_close(pos[0])
    elif sub == "signoff":
        if not pos or not vals.get("--decision"):
            print("Usage: specs-cli.py test signoff <run-id> --decision accepted|accepted_with_conditions|rejected [--note ..]", file=sys.stderr); sys.exit(1)
        test_signoff(pos[0], vals["--decision"], vals.get("--note"))
    elif sub == "run-delete":
        if not pos: print("Usage: specs-cli.py test run-delete <run-id>", file=sys.stderr); sys.exit(1)
        test_run_delete(pos[0])
    elif sub == "section-update":
        if not pos: print("Usage: specs-cli.py test section-update <section-id> [--name ..] [--position N]", file=sys.stderr); sys.exit(1)
        test_section_update(pos[0], vals.get("--name"), int(vals["--position"]) if vals.get("--position") else None)
    elif sub == "section-delete":
        if not pos: print("Usage: specs-cli.py test section-delete <section-id>", file=sys.stderr); sys.exit(1)
        test_section_delete(pos[0])
    elif sub == "section-reorder":
        if len(pos) < 2: print("Usage: specs-cli.py test section-reorder <run-id> <section-id1,section-id2,...>", file=sys.stderr); sys.exit(1)
        test_section_reorder(pos[0], pos[1])
    elif sub == "case-update":
        if not pos: print("Usage: specs-cli.py test case-update <case-id> [--key ..] [--what ..] [--expected ..] [--prerequisite ..] [--prereq-cases ..] [--section ..] [--feature ..] [--position N]", file=sys.stderr); sys.exit(1)
        test_case_update(pos[0], vals)
    elif sub == "case-delete":
        if not pos: print("Usage: specs-cli.py test case-delete <case-id>", file=sys.stderr); sys.exit(1)
        test_case_delete(pos[0])
    elif sub == "result-record":
        if not pos or not vals.get("--status"): print("Usage: specs-cli.py test result-record <case-id> --status ok|ok_with_bug|fail|blocked|na [--comment ..] [--bug ..]  (you must be a tester on the run)", file=sys.stderr); sys.exit(1)
        test_result_record(pos[0], vals["--status"], vals.get("--comment"), vals.get("--bug"), vals.get("--execution"))
    elif sub == "reset-run":
        if not pos: print("Usage: specs-cli.py test reset-run <run-id> --yes [--execution <id>]   (deletes ALL results + photos for the run instance, re-starts every tester, clears sign-off)", file=sys.stderr); sys.exit(1)
        if "--yes" not in bools: print("Signum: reset-run is destructive (deletes ALL results + photos, clears sign-off) — re-run with --yes to confirm", file=sys.stderr); sys.exit(1)
        test_reset(pos[0], None, vals.get("--execution"))
    elif sub == "reset-tester":
        if len(pos) < 2: print("Usage: specs-cli.py test reset-tester <run-id> <tester-id> --yes [--execution <id>]   (deletes that tester's results + photos in the run instance, re-starts them)", file=sys.stderr); sys.exit(1)
        if "--yes" not in bools: print("Signum: reset-tester is destructive (deletes that tester's results + photos) — re-run with --yes to confirm", file=sys.stderr); sys.exit(1)
        test_reset(pos[0], pos[1], vals.get("--execution"))
    elif sub == "tester-list":
        if not pos: print("Usage: specs-cli.py test tester-list <run-id>", file=sys.stderr); sys.exit(1)
        test_tester_list(pos[0])
    elif sub == "tester-update":
        if not pos: print("Usage: specs-cli.py test tester-update <tester-id> (--revoke | --reissue)", file=sys.stderr); sys.exit(1)
        test_tester_update(pos[0], "--revoke" in bools, "--reissue" in bools)
    elif sub == "tester-delete":
        if not pos: print("Usage: specs-cli.py test tester-delete <tester-id>", file=sys.stderr); sys.exit(1)
        test_tester_delete(pos[0])
    elif sub == "image-list":
        if not pos: print("Usage: specs-cli.py test image-list <case-id>", file=sys.stderr); sys.exit(1)
        test_image_list(pos[0])
    elif sub == "image-add":
        if len(pos) < 2: print("Usage: specs-cli.py test image-add <case-id> <file> [--caption ..] [--target do|expect]", file=sys.stderr); sys.exit(1)
        test_image_add(pos[0], pos[1], vals.get("--caption"), vals.get("--target"))
    elif sub == "image-update":
        if len(pos) < 2: print("Usage: specs-cli.py test image-update <case-id> <attachment-id> [--caption ..] [--target do|expect]", file=sys.stderr); sys.exit(1)
        test_image_update(pos[0], pos[1], vals.get("--caption"), vals.get("--target"))
    elif sub == "image-delete":
        if len(pos) < 2: print("Usage: specs-cli.py test image-delete <case-id> <attachment-id>", file=sys.stderr); sys.exit(1)
        test_image_delete(pos[0], pos[1])
    elif sub == "role-add":
        if not pos or not vals.get("--name"):
            print("Usage: specs-cli.py test role-add <run-id> --name <name> [--description ..] [--key ..]", file=sys.stderr); sys.exit(1)
        test_role_add(pos[0], vals["--name"], vals.get("--description"), vals.get("--key"))
    elif sub == "role-seed":
        if not pos: print("Usage: specs-cli.py test role-seed <run-id>  (copy project role templates into the run)", file=sys.stderr); sys.exit(1)
        test_role_seed(pos[0])
    elif sub == "role-list":
        if not pos: print("Usage: specs-cli.py test role-list <run-id>", file=sys.stderr); sys.exit(1)
        test_role_list(pos[0])
    elif sub == "role-rename":
        if not pos: print("Usage: specs-cli.py test role-rename <role-id> [--name ..] [--description ..] [--key ..]", file=sys.stderr); sys.exit(1)
        test_role_rename(pos[0], vals.get("--name"), vals.get("--description"), vals.get("--key"))
    elif sub == "role-remove":
        if not pos: print("Usage: specs-cli.py test role-remove <role-id>", file=sys.stderr); sys.exit(1)
        test_role_remove(pos[0])
    elif sub == "case-roles":
        if len(pos) < 2: print("Usage: specs-cli.py test case-roles <case-id> <role-id1,role-id2,...>", file=sys.stderr); sys.exit(1)
        test_case_roles(pos[0], pos[1])
    elif sub == "role-identity-set":
        if len(pos) < 2 or not vals.get("--scope") or not vals.get("--kind"):
            print("Usage: specs-cli.py test role-identity-set <run-id> <role-id> --scope environment|tester|case --kind account|generated "
                  "[--scope-ref ID] [--environment staging] [--account-ref <kv-label>] [--template 'cand+{run}-{n}@x']", file=sys.stderr); sys.exit(1)
        test_role_identity_set(pos[0], pos[1], vals["--scope"], vals["--kind"], vals.get("--scope-ref"), vals.get("--environment"), vals.get("--account-ref"), vals.get("--template"))
    elif sub == "role-template-add":
        if not pos or not vals.get("--name"):
            print("Usage: specs-cli.py test role-template-add <project> --name <name> [--description ..] [--key ..]", file=sys.stderr); sys.exit(1)
        test_role_template_add(pos[0], vals["--name"], vals.get("--description"), vals.get("--key"))
    elif sub == "role-template-list":
        if not pos: print("Usage: specs-cli.py test role-template-list <project>", file=sys.stderr); sys.exit(1)
        test_role_template_list(pos[0])
    elif sub == "retest":
        if not pos: print("Usage: specs-cli.py test retest <case-id> [--note '..']  (flags the whole case + emails testers)", file=sys.stderr); sys.exit(1)
        test_retest(pos[0], vals.get("--note"))
    elif sub == "retest-clear":
        if not pos: print("Usage: specs-cli.py test retest-clear <case-id>", file=sys.stderr); sys.exit(1)
        test_retest_clear(pos[0])
    else:
        print("Usage: specs-cli.py test <subcommand> ...\n"
              "  runs:     run-create | run-list | run-update | run-delete | run-show | coverage | results | signoff\n"
              "  instances: exec-list <test-id> | exec-start <test-id> [--label ..] | exec-close <exec-id>  (--execution <id> on coverage/result-record/reset)\n"
              "  sections: section-add | section-update | section-delete | section-reorder\n"
              "  cases:    case-add | case-update | case-delete | import-cases\n"
              "  images:   image-list | image-add | image-update | image-delete\n"
              "  testers:  tester-add | tester-list | tester-update | tester-delete\n"
              "  roles:    role-add | role-list | role-rename | role-remove | role-seed | case-roles |\n"
              "            role-identity-set | role-template-add | role-template-list\n"
              "  re-test:  retest <case-id> [--note ..] | retest-clear <case-id>\n"
              "  results:  results <run-id> [--non-ok] (read per-case detail) | result-record (write a verdict)\n"
              "  reset:    reset-run <run-id> --yes | reset-tester <run-id> <tester-id> --yes", file=sys.stderr)
        sys.exit(1)


# ─── Feedback users (spec 039) ────────────────────────────────────────────────
#
# A feedback user is the credential an application's backend holds so the
# app's own users can file bugs and ideas into the project from an in-app
# widget. Its key can only create reports in that project — no reads. These
# commands need project admin access.

def _feedback_url(service_url, project_id, *parts):
    url = f"{service_url}/api/portal/projects/{project_id}/feedback-users"
    for p in parts:
        url += "/" + urllib.parse.quote(str(p), safe="")
    return url


def _feedback_fail(status_code, body, what):
    if status_code == 403:
        print(f"Signum: project admin access is required to {what}", file=sys.stderr)
    elif status_code == 404:
        print(f"Signum: not found — could not {what}: {body[:200]}", file=sys.stderr)
    else:
        try:
            data = json.loads(body)
            msg = data.get("message") or data.get("error") or body[:300]
        except Exception:
            msg = body[:300]
        print(f"Signum: could not {what} (HTTP {status_code}): {msg}", file=sys.stderr)
    sys.exit(1)


def _fetch_feedback_users(headers, service_url, project_id):
    try:
        status_code, body = api_request(_feedback_url(service_url, project_id), headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to fetch feedback users — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        _feedback_fail(status_code, body, "list feedback users")
    return json.loads(body)


def _resolve_feedback_user(headers, service_url, project_id, ref):
    """A feedback user by id, email, exact name, or unique name/id prefix."""
    users = _fetch_feedback_users(headers, service_url, project_id)
    exact = [u for u in users if ref in (u["id"], u["email"], u["name"])]
    if len(exact) == 1:
        return exact[0]
    low = ref.lower()
    prefix = [u for u in users if u["name"].lower().startswith(low) or u["id"].lower().startswith(low)]
    if len(prefix) == 1:
        return prefix[0]
    matches = exact or prefix
    if not matches:
        print(f"Signum: no feedback user matches '{ref}' in '{project_id}'", file=sys.stderr)
        if users:
            print("  existing: " + ", ".join(f"{u['name']} ({u['id'][:8]})" for u in users), file=sys.stderr)
    else:
        print(f"Signum: '{ref}' is ambiguous — " + ", ".join(f"{u['name']} ({u['id'][:8]})" for u in matches), file=sys.stderr)
    sys.exit(1)


def _print_feedback_user(u):
    d = u.get("defaults") or {}
    per_min = u.get("ratePerMinute") or d.get("ratePerMinute")
    per_hour = u.get("ratePerHour") or d.get("ratePerHour")
    origins = u.get("originAllowlist") or []
    print(f"  {u['name']}")
    print(f"    id:       {u['id']}")
    print(f"    email:    {u['email']}")
    print(f"    limits:   {per_min}/min · {per_hour}/hour" + ("" if u.get("ratePerMinute") or u.get("ratePerHour") else "  (defaults)"))
    print(f"    origins:  {', '.join(origins) if origins else 'any'}")
    keys = u.get("keys") or []
    if not keys:
        print("    keys:     none active — create one with feedback-key-create")
    for k in keys:
        used = (k.get("lastUsedAt") or "never")[:16].replace("T", " ")
        label = f" ({k['label']})" if k.get("label") else ""
        print(f"    key:      {k['keyPrefix']}{label}  id {k['id'][:8]}…  last used {used}")


def list_feedback_users(project_id, as_json=False):
    cfg, headers = _require_config_and_auth()
    users = _fetch_feedback_users(headers, cfg["service_url"], project_id)
    if as_json:
        print(json.dumps(users, indent=2))
        return
    if not users:
        print(f"Signum: no feedback users in '{project_id}' — create one with feedback-user-create")
        return
    print(f"Signum: {len(users)} feedback user(s) in '{project_id}'\n")
    for u in users:
        _print_feedback_user(u)
        print()


def create_feedback_user(project_id, name):
    cfg, headers = _require_config_and_auth()
    try:
        status_code, body = api_request(_feedback_url(cfg["service_url"], project_id), method="POST", headers=headers, data={"name": name})
    except ConnectionError as e:
        print(f"Signum: failed to create feedback user — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        _feedback_fail(status_code, body, "create the feedback user")
    u = json.loads(body)
    print(f"Signum: created feedback user '{u['name']}' in '{project_id}' (id {u['id']})")
    print(f"  next: specs-cli.py feedback-key-create {project_id} {u['id'][:8]} --label \"<app and environment>\"")


def update_feedback_user(project_id, ref, name=None, origins=None, per_minute=None, per_hour=None):
    cfg, headers = _require_config_and_auth()
    u = _resolve_feedback_user(headers, cfg["service_url"], project_id, ref)
    patch = {}
    if name is not None:
        patch["name"] = name
    if origins is not None:
        patch["originAllowlist"] = [] if origins.strip().lower() in ("none", "any", "") else [o.strip() for o in origins.split(",") if o.strip()]
    for key, raw in (("ratePerMinute", per_minute), ("ratePerHour", per_hour)):
        if raw is None:
            continue
        if raw.strip().lower() in ("default", "none", ""):
            patch[key] = None
        elif raw.isdigit() and int(raw) > 0:
            patch[key] = int(raw)
        else:
            print(f"Signum: {key} must be a positive integer or 'default'", file=sys.stderr)
            sys.exit(1)
    if not patch:
        print("Signum: nothing to update — pass --name, --origins, --per-minute or --per-hour", file=sys.stderr)
        sys.exit(1)
    try:
        status_code, body = api_request(_feedback_url(cfg["service_url"], project_id, u["id"]), method="PATCH", headers=headers, data=patch)
    except ConnectionError as e:
        print(f"Signum: failed to update feedback user — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        _feedback_fail(status_code, body, "update the feedback user")
    print(f"Signum: updated feedback user '{u['name']}'")
    _print_feedback_user(json.loads(body))


def delete_feedback_user(project_id, ref):
    cfg, headers = _require_config_and_auth()
    u = _resolve_feedback_user(headers, cfg["service_url"], project_id, ref)
    try:
        status_code, body = api_request(_feedback_url(cfg["service_url"], project_id, u["id"]), method="DELETE", headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to delete feedback user — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        _feedback_fail(status_code, body, "delete the feedback user")
    n = json.loads(body).get("revokedKeys", 0)
    print(f"Signum: deleted feedback user '{u['name']}' — {n} key(s) revoked; its reports stay as they are")


def create_feedback_key(project_id, ref, label=None):
    cfg, headers = _require_config_and_auth()
    u = _resolve_feedback_user(headers, cfg["service_url"], project_id, ref)
    try:
        status_code, body = api_request(_feedback_url(cfg["service_url"], project_id, u["id"], "keys"), method="POST", headers=headers, data={"label": label} if label else {})
    except ConnectionError as e:
        print(f"Signum: failed to create key — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code not in (200, 201):
        _feedback_fail(status_code, body, "create the key")
    k = json.loads(body)
    print(f"Signum: new key for feedback user '{u['name']}'" + (f" ({k['label']})" if k.get("label") else ""))
    print()
    print(f"  {k['key']}")
    print()
    print("  This is the only time the key is shown. Put it in the app's backend secret store")
    print("  (Key Vault or environment) — never in page JavaScript. Revoke with feedback-key-revoke.")


def revoke_feedback_key(project_id, ref, key_ref):
    cfg, headers = _require_config_and_auth()
    u = _resolve_feedback_user(headers, cfg["service_url"], project_id, ref)
    keys = u.get("keys") or []
    match = [k for k in keys if k["id"] == key_ref or k["id"].startswith(key_ref) or k["keyPrefix"].startswith(key_ref.rstrip("."))]
    if len(match) != 1:
        if not match:
            print(f"Signum: no active key of '{u['name']}' matches '{key_ref}'", file=sys.stderr)
        else:
            print(f"Signum: '{key_ref}' matches several keys — use the id", file=sys.stderr)
        for k in keys:
            print(f"  {k['keyPrefix']}  id {k['id']}", file=sys.stderr)
        sys.exit(1)
    k = match[0]
    try:
        status_code, body = api_request(_feedback_url(cfg["service_url"], project_id, u["id"], "keys", k["id"]), method="DELETE", headers=headers)
    except ConnectionError as e:
        print(f"Signum: failed to revoke key — {e}", file=sys.stderr)
        sys.exit(1)
    if status_code != 200:
        _feedback_fail(status_code, body, "revoke the key")
    print(f"Signum: revoked key {k['keyPrefix']} of feedback user '{u['name']}' — the app's requests with it fail from now on")


def _split_flags(args, value_flags):
    """(positional, {flag: value}, {bare flags}) for a simple `--x V` grammar."""
    positional, vals, bare = [], {}, set()
    i = 0
    while i < len(args):
        a = args[i]
        if a in value_flags:
            if i + 1 >= len(args):
                print(f"Signum: {a} requires a value", file=sys.stderr)
                sys.exit(1)
            vals[a] = args[i + 1]
            i += 2
            continue
        if a.startswith("--"):
            bare.add(a)
        else:
            positional.append(a)
        i += 1
    return positional, vals, bare


# ---------------------------------------------------------------------------
# Prototypes (Signum spec 066)
#
# A prototype is a small working app with fake data, built in a code repo
# (by convention under prototypes/<name>/) and pushed to Signum as immutable
# versions. Reviewers open it in Signum and comment on a screen and a spot;
# these commands push versions, read the open comments with their screenshots,
# and reply to them.
# ---------------------------------------------------------------------------

PROTOTYPE_USAGE = """Usage:
  specs-cli.py prototype push <project>/<name> <folder> [--title "..."] [--description "..."] [--source <folder>] [--force]
      (--source: the folder is build output; keep this source folder with the version.
       --force: push even though the folder holds an older version than the latest)
  specs-cli.py prototype pull <project>/<name> <folder> [--version <n>] [--built] [--force]
      (unpacks a version into the folder: its source when it has one, else the
       pushed files. Without a folder nothing is written: it suggests one and stops.
       --built: the pushed files anyway. --force: empty the folder first)
  specs-cli.py prototype list <project> [--json]
  specs-cli.py prototype comments <project>/<name> [--open] [--json] [--no-screenshots]
      (screenshots are saved under ~/.claude-specs/proto/<project>/<name>/, outside any repo)
  specs-cli.py prototype reply <project>/<name> <n> "<text>"
  specs-cli.py prototype describe <project>/<name> ["<description>"] [--title "..."] [--status draft|in_review|done|archived]
      (an empty "" clears the description; no new version is pushed.
       Only the owner sets --status; done and archived lock the prototype)"""

PROTOTYPE_STATUSES = ("draft", "in_review", "done", "archived")

PROTOTYPE_MAX_BYTES = 10 * 1024 * 1024
PROTOTYPE_MAX_FILES = 200
PROTOTYPE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
# The note pull and push leave in a folder: which version it holds. Hidden, so
# it is never part of the pushed files; the source zip leaves it out by name.
PROTOTYPE_NOTE = ".signum-prototype.json"
PROTOTYPE_SOURCE_MAX_BYTES = 10 * 1024 * 1024  # as a zip
PROTOTYPE_PULL_MAX_ENTRIES = 2000
PROTOTYPE_PULL_MAX_BYTES = 100 * 1024 * 1024  # unpacked
_PROTO_NPMRC_SECRET = re.compile(r"(_authToken|_auth|_password)\s*=", re.IGNORECASE)
_PROTO_HTML_IMAGE = re.compile(
    r"""<(?:img|source|image|video|input)\b[^>]*?\s(?:src|srcset|href|xlink:href|poster)\s*=\s*["']?\s*((?:https?:)?//[^"'\s>,]+)""",
    re.IGNORECASE,
)
_PROTO_CSS_URL = re.compile(r"""url\(\s*["']?\s*((?:https?:)?//[^"')\s]+)""", re.IGNORECASE)


def _proto_ref(ref):
    """`<project>/<name>` → (project, name), or exit."""
    if not ref or "/" not in ref:
        print(f"Signum: expected <project>/<name>, got {ref!r}", file=sys.stderr)
        sys.exit(1)
    project, name = ref.split("/", 1)
    if not project or not PROTOTYPE_NAME_RE.match(name):
        print(f"Signum: the prototype name must be a slug (lowercase letters, digits, dashes): {name!r}", file=sys.stderr)
        sys.exit(1)
    return project, name


def _proto_base(project, name=None):
    q = urllib.parse.quote
    return f"/api/prototypes/{q(project, safe='')}" + (f"/{q(name, safe='')}" if name else "")


def prototype_walk(folder):
    """The files of a prototype folder as sorted relative paths. Hidden files and folders are left out."""
    out = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "node_modules")
        for f in sorted(files):
            if f.startswith("."):
                continue
            full = os.path.join(root, f)
            if os.path.isfile(full):
                out.append(os.path.relpath(full, folder).replace(os.sep, "/"))
    return sorted(out)


def prototype_check(folder, paths):
    """(errors, warnings) for a folder before upload — the same rules the service applies."""
    errors, warnings = [], []
    sizes = {p: os.path.getsize(os.path.join(folder, p)) for p in paths}
    if "index.html" not in sizes:
        errors.append("The folder has no index.html at its top level")
    if len(paths) > PROTOTYPE_MAX_FILES:
        errors.append(f"The folder holds {len(paths)} files; the limit is {PROTOTYPE_MAX_FILES}")
    total = sum(sizes.values())
    if total > PROTOTYPE_MAX_BYTES:
        errors.append(f"The folder is {total / 1048576:.1f} MB; the limit is {PROTOTYPE_MAX_BYTES / 1048576:.1f} MB")
    for p in paths:
        if p.startswith("_signum/"):
            errors.append(f"{p}: the folder _signum/ is reserved for Signum")
    hits = []
    for p in paths:
        low = p.lower()
        if not re.search(r"\.(html?|css|svg)$", low):
            continue
        try:
            with open(os.path.join(folder, p), "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        found = []
        if re.search(r"\.(html?|svg)$", low):
            found += _PROTO_HTML_IMAGE.findall(text)
        if re.search(r"\.(html?|css)$", low):
            found += _PROTO_CSS_URL.findall(text)
        for url in dict.fromkeys(found):
            hits.append(f"{p}: {url}")
    if hits:
        more = f"\n  … and {len(hits) - 10} more" if len(hits) > 10 else ""
        warnings.append("Images on another site may not appear in screenshots:\n  " + "\n  ".join(hits[:10]) + more)
    return errors, warnings


def prototype_note_read(folder, project, name):
    """The version the folder holds, from its note, or None.

    None when there is no note, it cannot be read, or it names another
    prototype: that folder is a copy starting a new prototype, so nothing is
    known about where it stands.
    """
    try:
        with open(os.path.join(folder, PROTOTYPE_NOTE), "r", encoding="utf-8") as f:
            note = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(note, dict) or note.get("project") != project or note.get("name") != name:
        return None
    version = note.get("version")
    return version if isinstance(version, int) and not isinstance(version, bool) and version >= 0 else None


def prototype_note_write(folder, project, name, version):
    """Record which version the folder now holds."""
    with open(os.path.join(folder, PROTOTYPE_NOTE), "w", encoding="utf-8") as f:
        json.dump({"project": project, "name": name, "version": int(version)}, f, indent=2)
        f.write("\n")


def _proto_source_skip(full, fname):
    """Why a hidden file stays out of the source zip, or None when it goes in."""
    if fname == ".DS_Store":
        return "not part of the project"
    low = fname.lower()
    if low == ".env" or (low.startswith(".env.") and low != ".env.example"):
        return "usually holds secrets"
    if low == ".npmrc":
        try:
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                lines = [l for l in f.read().splitlines() if not l.lstrip().startswith(("#", ";"))]
        except OSError:
            return "could not be read"
        if any(_PROTO_NPMRC_SECRET.search(l) for l in lines):
            return "holds a login token"
    return None


def prototype_source_walk(source, exclude=None):
    """(paths, left_out) for a source folder.

    Unlike the pushed files, hidden files are kept: a build often needs them
    (.npmrc, .babelrc, .gitignore). Left out: hidden folders, node_modules/,
    links, the note, files that usually hold secrets, and `exclude`, the pushed
    folder when it sits inside the source. `left_out` lists (path, reason) for
    every hidden file and link that was dropped, so a missing one is never a
    surprise when the source is built again.
    """
    exclude = os.path.realpath(exclude) if exclude else None
    paths, left_out = [], []
    for root, dirs, files in os.walk(source):
        dirs[:] = sorted(
            d for d in dirs
            if not d.startswith(".") and d != "node_modules"
            and not os.path.islink(os.path.join(root, d))
            and os.path.realpath(os.path.join(root, d)) != exclude
        )
        for f in sorted(files):
            full = os.path.join(root, f)
            rel = os.path.relpath(full, source).replace(os.sep, "/")
            if f == PROTOTYPE_NOTE:
                continue
            if os.path.islink(full):
                left_out.append((rel, "a link"))
                continue
            if not os.path.isfile(full):
                continue
            if f.startswith("."):
                reason = _proto_source_skip(full, f)
                if reason:
                    left_out.append((rel, reason))
                    continue
            paths.append(rel)
    return sorted(paths), sorted(left_out)


def prototype_source_zip(source, paths):
    """The source folder's files as zip bytes."""
    import zipfile
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in paths:
            zf.write(os.path.join(source, p), p)
    return out.getvalue()


def prototype_unpack_check(data):
    """The entries of a pulled zip that are safe to write, or ValueError naming what is wrong.

    Nothing is written here, so a refused zip leaves the folder as it was.
    """
    import zipfile
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise ValueError("the download is not a zip file")
    infos = zf.infolist()
    if len(infos) > PROTOTYPE_PULL_MAX_ENTRIES:
        raise ValueError(f"the zip holds {len(infos)} entries; the limit is {PROTOTYPE_PULL_MAX_ENTRIES}")
    total = 0
    for info in infos:
        name = info.filename
        parts = name.replace("\\", "/").split("/")
        if name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name) or ".." in parts or "\x00" in name:
            raise ValueError(f"the zip holds a path that leaves the folder: {name!r}")
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ValueError(f"the zip holds a link: {name!r}")
        total += info.file_size
        if total > PROTOTYPE_PULL_MAX_BYTES:
            raise ValueError(f"the zip unpacks to more than {PROTOTYPE_PULL_MAX_BYTES // 1048576} MB")
    return zf, infos


def prototype_unpack(zf, infos, folder):
    """Write checked zip entries into the folder; returns how many files were written."""
    count = 0
    for info in infos:
        rel = info.filename.replace("\\", "/")
        if rel == PROTOTYPE_NOTE:
            continue  # the service's copy of the note; pull writes its own, last
        target = os.path.join(folder, *[p for p in rel.split("/") if p not in ("", ".")])
        if rel.endswith("/"):
            os.makedirs(target, exist_ok=True)
            continue
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        with open(target, "wb") as f:
            f.write(zf.read(info))
        mode = (info.external_attr >> 16) & 0o777
        if mode & 0o111:
            os.chmod(target, 0o755)
        count += 1
    return count


def _proto_folder_entries(folder):
    """What counts as content of a folder for pull: everything but hidden entries and node_modules/."""
    if not os.path.isdir(folder):
        return []
    return sorted(e for e in os.listdir(folder) if not e.startswith(".") and e != "node_modules")


def _proto_get_binary(url, headers):
    """(status, response headers, bytes) for a GET. Exits on a network error."""
    req = urllib.request.Request(url, headers=with_client_header(headers), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, (e.read() if e.fp else b"")
    except urllib.error.URLError as e:
        print(f"Signum: pull failed — {e.reason}", file=sys.stderr)
        sys.exit(1)


def _git_root(path):
    """The top folder of the git work tree `path` is in, or None."""
    d = os.path.abspath(path)
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def prototype_shots_dir(project, name):
    """Where review screenshots are saved: with the login, outside any project folder or repo."""
    return os.path.join(auth.AUTH_DIR, "proto", project, name)


def prototype_pull(ref, folder=None, version=None, built=False, force=False):
    """Unpack a version into a folder: its source when it has one, else the pushed files."""
    project, name = _proto_ref(ref)
    if not folder:
        # Never choose where files land: the current folder is often a code repo,
        # or a subfolder of one, and the person has not said the prototype belongs there.
        repo = _git_root(os.getcwd())
        suggested = os.path.join(repo or os.path.abspath(os.getcwd()), "prototypes", name)
        where = (f"That is inside the git repo {repo}: the files would show up there as untracked."
                 if repo else "That is not inside a git repo.")
        print(f"Signum: no folder given, so nothing was pulled.\n"
              f"  Suggested: {suggested}\n"
              f"  {where}\n"
              f"  Ask the person where the prototype should go, then run again with the folder:\n"
              f"    prototype pull {project}/{name} <folder>", file=sys.stderr)
        sys.exit(1)
    n = "latest"
    if version is not None:
        m = re.match(r"^v?(\d+)$", str(version))
        if not m or int(m.group(1)) < 1:
            print(f"Signum: --version expects a version number, got {version!r}", file=sys.stderr)
            sys.exit(1)
        n = m.group(1)
    if os.path.exists(folder) and not os.path.isdir(folder):
        print(f"Signum: not a folder: {folder}", file=sys.stderr)
        sys.exit(1)
    entries = _proto_folder_entries(folder)
    if entries and not force:
        shown = ", ".join(entries[:5]) + (f" and {len(entries) - 5} more" if len(entries) > 5 else "")
        print(f"Signum: pull refused — {folder} already holds files ({shown}).\n"
              "  Pull into an empty folder, or pass --force to empty this one first "
              "(hidden files and node_modules/ stay).", file=sys.stderr)
        sys.exit(1)

    headers, service_url, _ = _suggestion_service()
    url = f"{service_url}{_proto_base(project, name)}/versions/{n}/download" + ("?what=files" if built else "")
    status, resp_headers, data = _proto_get_binary(url, headers)
    if status != 200:
        try:
            error = (json.loads(data.decode("utf-8")) or {}).get("error")
        except (ValueError, UnicodeDecodeError, AttributeError):
            error = None
        if status == 401:
            print("Signum: authentication expired — run /awolve-signum:login", file=sys.stderr)
        elif status == 403:
            print(f"Signum: pull refused — {error or 'no access'}", file=sys.stderr)
        elif status == 404 and error == "prototype_not_found":
            print(f"Signum: no prototype {project}/{name}", file=sys.stderr)
        elif status == 404 and error == "version_not_found":
            print(f"Signum: {project}/{name} has no version {n}", file=sys.stderr)
        elif status == 404:
            print("Signum: this Signum service is too old to hand a version back (no download route).", file=sys.stderr)
        else:
            print(f"Signum: pull failed (HTTP {status}): {error or data[:300].decode('utf-8', errors='replace')}", file=sys.stderr)
        sys.exit(1)

    what = (resp_headers.get("X-Signum-Prototype-Content") or "files").strip().lower()
    try:
        pulled = int(resp_headers.get("X-Signum-Prototype-Version") or n)
    except ValueError:
        print("Signum: pull failed — the service did not say which version it sent", file=sys.stderr)
        sys.exit(1)
    try:
        zf, infos = prototype_unpack_check(data)
    except ValueError as e:
        print(f"Signum: pull refused — {e}. Nothing was written.", file=sys.stderr)
        sys.exit(1)

    if entries:  # --force
        for e in entries:
            full = os.path.join(folder, e)
            if os.path.isdir(full) and not os.path.islink(full):
                shutil.rmtree(full)
            else:
                os.remove(full)
        print(f"Signum: emptied {folder} ({len(entries)} entries removed; hidden files and node_modules/ kept)")
    os.makedirs(folder, exist_ok=True)
    try:
        os.remove(os.path.join(folder, PROTOTYPE_NOTE))
    except OSError:
        pass
    count = prototype_unpack(zf, infos, folder)
    # Written last: a pull that failed half way leaves no note, so a push will not take the folder for a tracked one.
    prototype_note_write(folder, project, name, pulled)
    kind = "the source" if what == "source" else "the pushed files"
    print(f"Signum: pulled {project}/{name} v{pulled} into {folder} — {kind}, {count} files")
    repo = _git_root(folder)
    print(f"    Folder: {os.path.abspath(folder)}" + (f" (inside the git repo {repo})" if repo else ""))
    if what == "source":
        print("    This version was pushed with its source. Build it, push the build output, "
              f"and pass --source {folder} so the next version keeps its source too.")
    else:
        print(f"    Change the files, then: prototype push {project}/{name} {folder}")


def _proto_multipart(folder, paths, title=None, description=None, source=None, base=None, force=False):
    """(content_type, body) for a push: manifest, then one part f<i> per file in manifest order.

    `source` is the source zip's bytes, `base` the version the folder holds.
    """
    import mimetypes
    import uuid
    boundary = f"----signum-proto-{uuid.uuid4().hex}"
    out = io.BytesIO()

    def part(name, value, filename=None, ctype=None):
        out.write(f"--{boundary}\r\n".encode())
        disp = f'Content-Disposition: form-data; name="{name}"'
        if filename is not None:
            disp += f'; filename="{filename}"'
        out.write(disp.encode() + b"\r\n")
        if ctype:
            out.write(f"Content-Type: {ctype}\r\n".encode())
        out.write(b"\r\n")
        out.write(value if isinstance(value, bytes) else value.encode("utf-8"))
        out.write(b"\r\n")

    part("manifest", json.dumps(paths))
    if title:
        part("title", title)
    if description:
        part("description", description)
    if base is not None:
        part("base", str(base))
    if force:
        part("force", "1")
    if source is not None:
        part("source", source, filename="source.zip", ctype="application/zip")
    for i, p in enumerate(paths):
        with open(os.path.join(folder, p), "rb") as f:
            data = f.read()
        ctype = mimetypes.guess_type(p)[0] or "application/octet-stream"
        part(f"f{i}", data, filename=os.path.basename(p).replace('"', "_"), ctype=ctype)
    out.write(f"--{boundary}--\r\n".encode())
    return f"multipart/form-data; boundary={boundary}", out.getvalue()


def _proto_post_multipart(url, headers, content_type, body):
    """(status, text) for a multipart POST. Exits on a network error."""
    h = with_client_header(headers)
    h["Content-Type"] = content_type
    h["Content-Length"] = str(len(body))
    req = urllib.request.Request(url, data=body, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, (e.read().decode("utf-8", errors="replace") if e.fp else "")
    except urllib.error.URLError as e:
        print(f"Signum: push failed — {e.reason}", file=sys.stderr)
        sys.exit(1)


def prototype_push(ref, folder, title=None, description=None, source=None, force=False):
    """Push a folder as the next version of a prototype (created on first push).

    `source` is the folder the pushed files were built from; it is kept with
    the version. The note (which version the folder holds) lives in the source
    folder when there is one, else in the pushed folder.
    """
    project, name = _proto_ref(ref)
    if not os.path.isdir(folder):
        print(f"Signum: not a folder: {folder}", file=sys.stderr)
        sys.exit(1)
    if source is not None and not os.path.isdir(source):
        print(f"Signum: --source is not a folder: {source}", file=sys.stderr)
        sys.exit(1)
    paths = prototype_walk(folder)
    errors, warnings = prototype_check(folder, paths)
    if errors:
        print("Signum: push refused:\n  " + "\n  ".join(errors), file=sys.stderr)
        sys.exit(1)
    for w in warnings:
        print(f"Signum: warning — {w}", file=sys.stderr)

    source_zip = None
    if source is not None:
        same = os.path.realpath(source) == os.path.realpath(folder)
        source_paths, left_out = prototype_source_walk(source, exclude=None if same else folder)
        if not source_paths:
            print(f"Signum: push refused: the source folder {source} holds no files", file=sys.stderr)
            sys.exit(1)
        source_zip = prototype_source_zip(source, source_paths)
        if len(source_zip) > PROTOTYPE_SOURCE_MAX_BYTES:
            print(f"Signum: push refused: the source is {len(source_zip) / 1048576:.1f} MB as a zip; "
                  f"the limit is {PROTOTYPE_SOURCE_MAX_BYTES / 1048576:.0f} MB", file=sys.stderr)
            sys.exit(1)
        for path, reason in left_out:
            print(f"Signum: left out of the source — {path} ({reason})", file=sys.stderr)

    note_folder = source if source is not None else folder
    base = prototype_note_read(note_folder, project, name)
    headers, service_url, _ = _suggestion_service()
    content_type, body = _proto_multipart(folder, paths, title, description, source=source_zip, base=base, force=force)
    status, text = _proto_post_multipart(f"{service_url}{_proto_base(project, name)}/versions", headers, content_type, body)
    try:
        payload = json.loads(text) if text.strip() else {}
    except json.JSONDecodeError:
        payload = {}
    if status == 401:
        print("Signum: authentication expired — run /awolve-signum:login", file=sys.stderr)
        sys.exit(1)
    if status == 409 and payload.get("error") == "stale_base":
        latest = payload.get("latest")
        newer = ", ".join(f"v{v.get('number')} by {v.get('pushedBy')}" for v in payload.get("newer") or [])
        nxt = f"v{latest + 1}" if isinstance(latest, int) else "the next version"
        print(f"Signum: push refused — this folder holds v{base}. The latest is v{latest}: {newer}.\n"
              f"  Pull the latest (prototype pull {project}/{name}), or push with --force to make {nxt} "
              "from this folder alone. Nothing is merged: what the newer versions changed is not in it.",
              file=sys.stderr)
        sys.exit(1)
    if status != 201:
        detail = payload.get("errors") or [payload.get("error") or text[:300]]
        print(f"Signum: push failed (HTTP {status}):\n  " + "\n  ".join(str(d) for d in detail), file=sys.stderr)
        sys.exit(1)
    for w in payload.get("warnings") or []:
        if w not in warnings:
            print(f"Signum: warning — {w}", file=sys.stderr)
    v = payload.get("version") or {}
    verb = "created" if payload.get("created") else "pushed"
    kept_source = f", with its source ({len(source_zip) / 1024:.0f} KB)" if source_zip is not None and v.get("hasSource") else ""
    print(f"Signum: {verb} {project}/{name} v{v.get('number')} ({v.get('fileCount')} files, {v.get('sizeBytes', 0) / 1024:.0f} KB{kept_source})")
    if source_zip is not None and not v.get("hasSource"):
        print("Signum: warning — this Signum service is too old to keep a source. The version was pushed without it.", file=sys.stderr)
    if isinstance(v.get("number"), int):
        try:
            prototype_note_write(note_folder, project, name, v["number"])
        except OSError as e:
            print(f"Signum: warning — could not write {PROTOTYPE_NOTE} in {note_folder}: {e}", file=sys.stderr)
    if payload.get("reviewPath"):
        print(f"Review: {service_url}{payload['reviewPath']}")


def prototype_list(project, as_json=False):
    headers, service_url, _ = _suggestion_service()
    status, payload, body = _suggestion_call(f"{service_url}{_proto_base(project)}", headers, "prototype list")
    if status != 200:
        _suggestion_fail("prototype list", status, payload, body)
    rows = payload.get("prototypes") or []
    if as_json:
        print(json.dumps(rows, indent=2))
        return
    if not rows:
        print(f"No prototypes in {project}.")
        return
    for p in rows:
        links = ", ".join(l.get("label") or l.get("entityId") for l in p.get("links") or [])
        print(f"{p['name']}  v{p.get('latestVersion')}  {p.get('status')}  {p.get('openComments', 0)} open  owner {p.get('owner')}  — {p.get('title')}")
        if p.get("description"):
            print(f"    {p['description']}")
        if links:
            print(f"    links: {links}")


def _proto_comments(headers, service_url, project, name):
    status, payload, body = _suggestion_call(f"{service_url}{_proto_base(project, name)}/comments", headers, "prototype comments")
    if status != 200:
        _suggestion_fail("prototype comments", status, payload, body)
    return payload.get("comments") or []


def _proto_download(headers, url, target):
    """Save a screenshot; True when written."""
    req = urllib.request.Request(url, headers=with_client_header(headers), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
    except (urllib.error.HTTPError, urllib.error.URLError):
        return False
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "wb") as f:
        f.write(data)
    return True


def _spot(c):
    if c.get("spotX") is None or c.get("spotY") is None:
        return "whole screen"
    return f"{round(c['spotX'] * 100)}%, {round(c['spotY'] * 100)}%"


def _proto_author(c):
    """Who wrote a comment. A guest with an external login has no email: their name and who the login is for."""
    ext = c.get("external")
    if ext:
        return f"{_proto_plain(ext.get('name')) or 'Guest'} [external: {_proto_label(ext)}]"
    return c.get("author")


def _proto_plain(s):
    """A typed name on one line, without control characters or the brackets the external mark is made of."""
    s = re.sub(r"\s+", " ", s or "")
    return "".join(ch for ch in s if ch.isprintable() and ch not in "[]").strip()


def _proto_label(ext):
    return _proto_plain(ext.get("label")) or "outside the project"


def _proto_body_lines(c):
    """A comment's text as lines to print indented. Each line a guest wrote carries the mark, so none can pass for ours."""
    mark = "[external] " if c.get("external") else ""
    return [mark + "".join(ch for ch in line if ch.isprintable() or ch == "\t")
            for line in (c.get("body") or "").strip().splitlines() or [""]]


def prototype_comments(ref, open_only=False, as_json=False, screenshots=True):
    """Comments with screen, version, spot, author and text; screenshots saved under ~/.claude-specs/proto/<project>/<name>/."""
    project, name = _proto_ref(ref)
    headers, service_url, _ = _suggestion_service()
    comments = [c for c in _proto_comments(headers, service_url, project, name) if not c.get("parentId")]
    if open_only:
        comments = [c for c in comments if not c.get("resolved")]
    comments.sort(key=lambda c: c.get("number") or 0)
    out_dir = prototype_shots_dir(project, name)
    for c in comments:
        c["screenshotFile"] = None
        if screenshots and c.get("hasScreenshot"):
            target = os.path.join(out_dir, f"c{c['number']}.png")
            url = f"{service_url}{_proto_base(project, name)}/comments/{urllib.parse.quote(c['id'], safe='')}/screenshot"
            if _proto_download(headers, url, target):
                c["screenshotFile"] = target
    if as_json:
        print(json.dumps(comments, indent=2))
        return
    if not comments:
        print(f"No {'open ' if open_only else ''}comments on {project}/{name}.")
        return
    for c in comments:
        screen = _proto_plain(c.get("screenLabel") or c.get("screen")) or "main"
        state = "resolved" if c.get("resolved") else "open"
        print(f"#{c['number']}  [{state}]  screen {screen}  v{c.get('version')}  spot {_spot(c)}  — {_proto_author(c)}")
        for line in _proto_body_lines(c):
            print(f"    {line}")
        for r in c.get("replies") or []:
            first, *rest = _proto_body_lines(r)
            print(f"    ↳ {_proto_author(r)}: {first}")
            for line in rest:
                print(f"        {line}")
        if c.get("external"):
            print(f"    note: from outside the project ({_proto_label(c['external'])}), who can read every reply to this comment.")
        if c.get("screenshotFile"):
            print(f"    screenshot: {c['screenshotFile']}")
        elif c.get("hasScreenshot"):
            print("    screenshot: could not be downloaded")
        else:
            print("    screenshot: none")


def prototype_reply(ref, number, text):
    """Reply to comment #n as the person running the session."""
    project, name = _proto_ref(ref)
    try:
        n = int(str(number).lstrip("#"))
    except ValueError:
        print(f"Signum: comment number expected, got {number!r}", file=sys.stderr)
        sys.exit(1)
    if not text or not text.strip():
        print("Signum: the reply is empty", file=sys.stderr)
        sys.exit(1)
    headers, service_url, _ = _suggestion_service()
    target = next((c for c in _proto_comments(headers, service_url, project, name) if c.get("number") == n and not c.get("parentId")), None)
    if not target:
        print(f"Signum: no comment #{n} on {project}/{name}", file=sys.stderr)
        sys.exit(1)
    status, payload, body = _suggestion_call(
        f"{service_url}{_proto_base(project, name)}/comments", headers, "reply", method="POST",
        data={"parentId": target["id"], "body": text})
    if status not in (200, 201):
        _suggestion_fail("reply", status, payload, body)
    print(f"Signum: replied to #{n} on {project}/{name}")
    if target.get("external"):
        print(f"  Its writer ({_proto_label(target['external'])}), outside the project, can read this reply.")


def prototype_describe(ref, description=None, title=None, status=None):
    """Set the description (empty clears it), the title and/or the status, without a new version."""
    project, name = _proto_ref(ref)
    data = {}
    if status is not None:
        if status not in PROTOTYPE_STATUSES:
            print(f"Signum: --status must be one of {', '.join(PROTOTYPE_STATUSES)}", file=sys.stderr)
            sys.exit(1)
        data["status"] = status
    if description is not None:
        data["description"] = description.strip() or None
    if title is not None:
        if not title.strip():
            print("Signum: the title is empty", file=sys.stderr)
            sys.exit(1)
        data["title"] = title.strip()
    if not data:
        print(PROTOTYPE_USAGE, file=sys.stderr)
        sys.exit(1)
    headers, service_url, _ = _suggestion_service()
    status, payload, body = _suggestion_call(
        f"{service_url}{_proto_base(project, name)}", headers, "prototype describe", method="PATCH", data=data)
    if status != 200:
        _suggestion_fail("prototype describe", status, payload, body)
    what = " and ".join(k for k in ("title", "description", "status") if k in data)
    print(f"Signum: updated the {what} of {project}/{name}")
    if "status" in data:
        locked = " (locked: no new versions or comments)" if data["status"] in ("done", "archived") else ""
        print(f"    status: {payload.get('status')}{locked}")
    if "description" in data:
        print(f"    {payload.get('description') or '(no description)'}")


# ---------------------------------------------------------------------------
# Visuals (spec 067) — a static HTML page reviewed with boxes and arrows, in a
# feature (`<feature>/visuals/<name>.html`) or in the project with no feature
# (`<specs>/visuals/<name>.html`). Versions, comments, reviews and
# suggestions go through the document commands; these are the rest.
# ---------------------------------------------------------------------------

VISUAL_USAGE = """Usage:
  specs-cli.py visual create <project> [<feature>] <name>     — a new Visual, Draft, owned by you (no feature: the project only)
  specs-cli.py visual status <path> <draft|in_review|done|archived>   — the owner only; done and archived lock it
  specs-cli.py visual describe <path> ["<description>"] [--title "..."]   — the name and text people see; no new version
  specs-cli.py visual move <path> <feature>|--no-feature        — into a feature, to another, or out of all
  specs-cli.py visual link <path> '#N'|E<n>                     — link an item or an epic
  specs-cli.py visual unlink <path> '#N'|E<n>
  specs-cli.py visual list <project>                            — every Visual, with feature, status and open comments"""


def _visual_context(path):
    """(cfg, headers, project, doc_id, abs_path) for a local Visual file, or exits."""
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    abs_path = os.path.abspath(path)
    if not is_visual_path(abs_path) or not os.path.isfile(abs_path):
        print(f"Signum: {path} is not a Visual (visuals/<name>.html)", file=sys.stderr)
        sys.exit(1)
    proj = config.find_project_for_file(cfg, abs_path)
    if not proj:
        print(f"Signum: {path} is not inside any configured specs path", file=sys.stderr)
        sys.exit(1)
    with open(abs_path, "r", encoding="utf-8") as f:
        meta, _ = parse_frontmatter(f.read(4096))
    doc_id = meta.get("spec_doc_id")
    if not doc_id:
        print(f"Signum: {path} is not registered yet — run: specs-cli.py visual create", file=sys.stderr)
        sys.exit(1)
    return cfg, headers, proj, doc_id, abs_path


def _visual_ref(ref):
    """`#7` or `7` → ("item", "#7"); `E3` → ("epic", "E3"); else exits."""
    r = str(ref).strip()
    if re.match(r"^[Ee]\d+$", r):
        return "epic", r.upper()
    if re.match(r"^#?\d+$", r):
        return "item", r if r.startswith("#") else f"#{r}"
    print(f"Signum: '{ref}' is not an item (#N) or an epic (E<n>)", file=sys.stderr)
    sys.exit(1)


def _visual_call(url, method, headers, data=None):
    try:
        status, body = api_request(url, method=method, headers={**headers, "Content-Type": "application/json"}, data=data)
    except ConnectionError as e:
        print(f"Signum: request failed — {e}", file=sys.stderr)
        sys.exit(1)
    parsed = _json_or_none(body)
    if status >= 400:
        msg = parsed.get("message") or parsed.get("error") if isinstance(parsed, dict) else body
        print(f"Signum: {msg} (HTTP {status})", file=sys.stderr)
        sys.exit(1)
    return parsed


def visual_create(project_id, feature_name, name):
    """A new Visual. In a feature it is create-doc's `visuals/<name>.html`;
    with no feature it lives at `<specs>/visuals/<name>.html`."""
    if feature_name:
        return create_document(project_id, feature_name, f"visuals/{name}")
    cfg = config.read_api_config()
    if not cfg:
        print("Signum: no config found", file=sys.stderr)
        sys.exit(1)
    headers = auth.get_headers()
    if not headers:
        print("Signum: not authenticated — run /awolve-signum:login first", file=sys.stderr)
        sys.exit(1)
    proj = _find_project(cfg, project_id)
    filename = _normalise_doc_filename(f"visuals/{name}" if not name.startswith(("visuals/", "mockups/")) else name)
    local_path = os.path.join(proj["path"], filename)
    content = None
    if os.path.isfile(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        if meta.get("spec_doc_id"):
            print(f"Signum: {filename} already tracked (doc_id: {meta['spec_doc_id']})", file=sys.stderr)
            return
        content = body.strip() or None
    if content is None:
        content = _mockup_placeholder(os.path.basename(filename)[: -len(".html")].replace("-", " ").title())
    import urllib.parse
    resp = _visual_call(f"{cfg['service_url']}/api/projects/{urllib.parse.quote(project_id, safe='')}/visuals",
                        "POST", headers, {"name": os.path.basename(filename), "content": content})
    doc_id = resp.get("id")
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    with open(local_path, "w", encoding="utf-8") as f:
        f.write(render_frontmatter({"spec_doc_id": doc_id, "spec_version": 1}, f"\n{content}\n", local_path))
    print(f"Signum: created Visual '{filename}' in '{project_id}' (no feature; Draft, owned by you)")
    print(f"  path: {local_path}")
    print(f"  doc_id: {doc_id}")


def visual_status(path, status):
    cfg, headers, _, doc_id, _ = _visual_context(path)
    resp = _visual_call(f"{cfg['service_url']}/api/visuals/{doc_id}", "PATCH", headers, {"status": status})
    print(f"Signum: {os.path.basename(path)} is now {resp.get('status', status)}")


def visual_describe(path, description=None, title=None):
    """Set the title and/or the description (empty clears it), without a new version."""
    data = {}
    if title is not None:
        if not title.strip():
            print("Signum: the title is empty", file=sys.stderr)
            sys.exit(1)
        data["title"] = title.strip()
    if description is not None:
        data["description"] = description.strip() or None
    if not data:
        print(VISUAL_USAGE, file=sys.stderr)
        sys.exit(1)
    cfg, headers, _, doc_id, _ = _visual_context(path)
    resp = _visual_call(f"{cfg['service_url']}/api/visuals/{doc_id}", "PATCH", headers, data)
    print(f"Signum: updated the {' and '.join(data)} of {os.path.basename(path)}")
    print(f"  {_proto_plain(resp.get('title') or '(no title)')}")
    for line in (resp.get("description") or "(no description)").splitlines():
        print(f"  {_proto_plain(line)}")


def visual_move(path, feature_name):
    """Move on the service, then move the local file to its new home."""
    cfg, headers, proj, doc_id, abs_path = _visual_context(path)
    _visual_call(f"{cfg['service_url']}/api/visuals/{doc_id}", "PATCH", headers, {"feature": feature_name})
    home = os.path.join(proj["path"], feature_name) if feature_name else proj["path"]
    new_path = os.path.join(home, "visuals", os.path.basename(abs_path))
    if os.path.abspath(new_path) != abs_path:
        os.makedirs(os.path.dirname(new_path), exist_ok=True)
        os.replace(abs_path, new_path)
        old_dir = os.path.dirname(abs_path)
        if os.path.isdir(old_dir) and not os.listdir(old_dir):
            os.rmdir(old_dir)
    print(f"Signum: moved {os.path.basename(abs_path)} {'into ' + feature_name if feature_name else 'out of its feature'}")
    print(f"  path: {new_path}")


def visual_link(path, ref, remove=False):
    cfg, headers, _, doc_id, _ = _visual_context(path)
    entity_type, entity_id = _visual_ref(ref)
    import urllib.parse
    url = f"{cfg['service_url']}/api/visuals/{doc_id}/links"
    if remove:
        resp = _visual_call(f"{url}?entityType={entity_type}&entityId={urllib.parse.quote(entity_id, safe='')}", "DELETE", headers)
    else:
        resp = _visual_call(url, "POST", headers, {"entityType": entity_type, "entityId": entity_id})
    links = resp.get("links", []) if isinstance(resp, dict) else []
    shown = ", ".join(f"{'E' if l['entityType'] == 'epic' else '#'}{l.get('number')} {l.get('title', '')}" for l in links) or "none"
    print(f"Signum: {os.path.basename(path)} links: {shown}")


def visual_list(project_id):
    cfg = config.read_api_config()
    headers = auth.get_headers() if cfg else None
    if not cfg or not headers:
        print("Signum: not configured or not authenticated", file=sys.stderr)
        sys.exit(1)
    import urllib.parse
    resp = _visual_call(f"{cfg['service_url']}/api/projects/{urllib.parse.quote(project_id, safe='')}/visuals", "GET", headers)
    visuals = resp.get("visuals", []) if isinstance(resp, dict) else []
    if not visuals:
        print(f"Signum: no Visuals in '{project_id}'")
        return
    for v in visuals:
        home = v.get("featureName") or "(no feature)"
        opened = f" · {v['openComments']} open" if v.get("openComments") else ""
        title = f"  {_proto_plain(v['title'])}" if v.get("title") else ""
        print(f"  {home}/visuals/{v['name']}  {v['status']}{opened}{title}")


def visual_main(args):
    """`specs-cli.py visual <sub> ...` — args start after 'visual'."""
    if not args or args[0] in ("-h", "--help"):
        print(VISUAL_USAGE)
        return
    sub, rest = args[0], args[1:]
    if sub == "create" and len(rest) in (2, 3):
        visual_create(rest[0], rest[1] if len(rest) == 3 else None, rest[-1])
    elif sub == "status" and len(rest) == 2:
        visual_status(rest[0], rest[1])
    elif sub == "describe" and rest:
        title = None
        if "--title" in rest:
            i = rest.index("--title")
            if i + 1 >= len(rest):
                print(VISUAL_USAGE, file=sys.stderr)
                sys.exit(1)
            title = rest[i + 1]
            rest = rest[:i] + rest[i + 2:]
        if len(rest) not in (1, 2):
            print(VISUAL_USAGE, file=sys.stderr)
            sys.exit(1)
        visual_describe(rest[0], rest[1] if len(rest) == 2 else None, title)
    elif sub == "move" and len(rest) == 2:
        visual_move(rest[0], None if rest[1] == "--no-feature" else rest[1])
    elif sub in ("link", "unlink") and len(rest) == 2:
        visual_link(rest[0], rest[1], remove=(sub == "unlink"))
    elif sub == "list" and len(rest) == 1:
        visual_list(rest[0])
    else:
        print(VISUAL_USAGE, file=sys.stderr)
        sys.exit(1)


def prototype_main(args):
    """`specs-cli.py prototype <sub> ...` — args start after 'prototype'."""
    if not args or args[0] in ("-h", "--help"):
        print(PROTOTYPE_USAGE)
        return
    sub, rest = args[0], list(args[1:])

    def opt(flag_name):
        if flag_name in rest:
            i = rest.index(flag_name)
            if i + 1 < len(rest):
                val = rest[i + 1]
                del rest[i:i + 2]
                return val
        return None

    def flag(flag_name):
        if flag_name in rest:
            rest.remove(flag_name)
            return True
        return False

    def need(n):
        if len(rest) < n:
            print(PROTOTYPE_USAGE, file=sys.stderr)
            sys.exit(1)

    if sub == "push":
        title = opt("--title")
        description = opt("--description")
        source = opt("--source")
        force = flag("--force")
        need(2)
        prototype_push(rest[0], rest[1], title, description, source=source, force=force)
    elif sub == "pull":
        version = opt("--version")
        built = flag("--built")
        force = flag("--force")
        need(1)
        prototype_pull(rest[0], rest[1] if len(rest) > 1 else None, version=version, built=built, force=force)
    elif sub == "list":
        as_json = flag("--json")
        need(1)
        prototype_list(rest[0], as_json=as_json)
    elif sub == "comments":
        open_only = flag("--open")
        as_json = flag("--json")
        no_shots = flag("--no-screenshots")
        need(1)
        prototype_comments(rest[0], open_only=open_only, as_json=as_json, screenshots=not no_shots)
    elif sub == "reply":
        need(3)
        prototype_reply(rest[0], rest[1], " ".join(rest[2:]))
    elif sub == "describe":
        title = opt("--title")
        status = opt("--status")
        need(1)
        prototype_describe(rest[0], " ".join(rest[1:]) if len(rest) > 1 else None, title, status)
    else:
        print(PROTOTYPE_USAGE, file=sys.stderr)
        sys.exit(1)


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("--help", "-h"):
        print(__doc__.strip())
        sys.exit(0)

    if args[0] in ("--version", "-V", "version"):
        print(_plugin_version())
        sys.exit(0)

    cmd = args[0]
    quiet = "--quiet" in args

    if cmd == "pull":
        project_filter = None
        delete_mode = "trash"
        force_full = False
        for a in args[1:]:
            if a == "--prune":
                delete_mode = "prune"
            elif a == "--keep":
                delete_mode = "keep"
            elif a == "--force-full":
                force_full = True
            elif a == "--quiet":
                pass
            elif not a.startswith("-") and project_filter is None:
                project_filter = a
        pull(project_filter=project_filter, quiet=quiet, delete_mode=delete_mode, force_full=force_full)
    elif cmd == "log":
        project_id = None
        since_arg = None
        author_arg = None
        entity_arg = None
        limit_arg = 50
        json_out = False
        since_last_visit = False
        mark_read = False
        all_projects = False
        i = 1
        while i < len(args):
            a = args[i]
            if a == "--all":
                all_projects = True; i += 1
            elif a == "--since" and i + 1 < len(args):
                since_arg = args[i + 1]; i += 2
            elif a == "--author" and i + 1 < len(args):
                author_arg = args[i + 1]; i += 2
            elif a == "--entity" and i + 1 < len(args):
                entity_arg = args[i + 1]; i += 2
            elif a == "--limit" and i + 1 < len(args):
                try:
                    limit_arg = int(args[i + 1])
                except ValueError:
                    print(f"Signum: invalid --limit '{args[i + 1]}'", file=sys.stderr)
                    sys.exit(1)
                i += 2
            elif a == "--json":
                json_out = True; i += 1
            elif a == "--since-last-visit":
                since_last_visit = True; i += 1
            elif a == "--mark-read":
                mark_read = True; i += 1
            elif not a.startswith("-") and project_id is None:
                project_id = a; i += 1
            else:
                i += 1

        if not all_projects and project_id is None:
            print("Usage: specs-cli.py log <project-id|--all> [--since DUR] [--author EMAIL] [--entity TYPE] [--limit N] [--json] [--since-last-visit] [--mark-read]", file=sys.stderr)
            sys.exit(1)
        if all_projects and project_id is not None:
            print("Signum: cannot combine --all with a project id", file=sys.stderr)
            sys.exit(1)

        specs_log(
            project_id,  # None when --all is passed
            since=since_arg,
            author=author_arg,
            entity_type=entity_arg,
            limit=limit_arg,
            as_json=json_out,
            since_last_visit=since_last_visit,
            mark_read=mark_read,
        )
    elif cmd == "push":
        if len(args) < 2:
            print("Usage: specs-cli.py push <file_path>", file=sys.stderr)
            sys.exit(1)
        push(args[1])
    elif cmd == "conflicts":
        as_json = "--json" in args
        project_filter = None
        i = 1
        while i < len(args):
            a = args[i]
            if a == "--project" and i + 1 < len(args):
                project_filter = args[i + 1]; i += 2
            elif not a.startswith("-") and project_filter is None:
                project_filter = a; i += 1
            else:
                i += 1
        list_conflicts_cmd(project_filter=project_filter, as_json=as_json)
    elif cmd == "conflict":
        sub = args[1] if len(args) > 1 else None
        if sub == "show" and len(args) >= 3:
            conflict_show(args[2])
        elif sub == "diff" and len(args) >= 3:
            conflict_diff(args[2])
        elif sub == "resolve" and len(args) >= 3:
            ref = args[2]
            if "--theirs" in args:
                conflict_resolve(ref, "theirs")
            elif "--mine" in args:
                conflict_resolve(ref, "mine")
            elif "--merged" in args:
                i = args.index("--merged")
                if i + 1 >= len(args):
                    print("Signum: --merged requires a file path", file=sys.stderr)
                    sys.exit(1)
                conflict_resolve(ref, "merged", merged_file=args[i + 1])
            else:
                print("Usage: specs-cli.py conflict resolve <doc> --theirs|--mine|--merged <file>", file=sys.stderr)
                sys.exit(1)
        else:
            print(
                "Usage:\n"
                "  specs-cli.py conflict show <doc>\n"
                "  specs-cli.py conflict diff <doc>\n"
                "  specs-cli.py conflict resolve <doc> --theirs|--mine|--merged <file>",
                file=sys.stderr,
            )
            sys.exit(1)
    elif cmd == "cleanup-synced-tree":
        dry_run = "--dry-run" in args
        include_venv = "--include-venv" in args
        cleanup_synced_tree(dry_run=dry_run, include_venv=include_venv)
    elif cmd == "test":
        handle_test(args[1:])
    elif cmd == "status":
        show_status()
    elif cmd == "set-status":
        if len(args) < 3:
            print("Usage: specs-cli.py set-status <feature-or-doc-id> <status>", file=sys.stderr)
            print(f"  Feature statuses: {', '.join(accepted_statuses('feature'))}", file=sys.stderr)
            print(f"  Document statuses: {', '.join(accepted_statuses('document'))}", file=sys.stderr)
            sys.exit(1)
        set_status(args[1], args[2])
    elif cmd == "my-daily":
        since = None
        kind = None
        for i, a in enumerate(args):
            if a == "--since" and i + 1 < len(args): since = args[i + 1]
            if a == "--kind" and i + 1 < len(args): kind = args[i + 1]
        if kind is not None and kind not in ("bug", "backlog"):
            print("Signum: --kind must be bug or backlog", file=sys.stderr)
            sys.exit(1)
        my_daily(since=since, kind=kind, as_json="--json" in args)
    elif cmd == "my-weekly":
        my_weekly(as_json="--json" in args)
    elif cmd == "my-work":
        person = None
        for i, a in enumerate(args):
            if a == "--person" and i + 1 < len(args): person = args[i + 1]
        my_work(person=person, as_json="--json" in args)
    elif cmd == "order-move":
        if len(args) < 3:
            print("Usage: specs-cli.py order-move <project-id> '#N' (--now | --top | --after <project>/#M) [--person EMAIL]", file=sys.stderr)
            sys.exit(1)
        after = person = None
        for i, a in enumerate(args):
            if a == "--after" and i + 1 < len(args): after = args[i + 1]
            if a == "--person" and i + 1 < len(args): person = args[i + 1]
        top = "--top" in args
        now = "--now" in args
        if sum([after is not None, top, now]) != 1:
            print("Signum: give exactly one of --now, --top or --after <project>/#M", file=sys.stderr)
            sys.exit(1)
        order_move(args[1], args[2], after=after, top=top, now=now, person=person)
    elif cmd == "bugs":
        proj = args[1] if len(args) > 1 and not args[1].startswith("-") else None
        VALUE_FLAGS_BUGS = {"--assignee", "--tag", "--status", "--source"}
        if proj is None:
            for i, a in enumerate(args[1:], 1):
                if a.startswith("-"): continue
                if args[i - 1] in VALUE_FLAGS_BUGS: continue
                proj = a
                break
        assignee_filter = None
        tag_filters = []
        for i, a in enumerate(args):
            if a == "--assignee" and i + 1 < len(args): assignee_filter = args[i + 1]
            # Spec 027: repeatable, OR-ed — `--tag billing --tag auth`.
            if a == "--tag" and i + 1 < len(args): tag_filters.append(args[i + 1])
        if "--unassigned" in args: assignee_filter = "none"
        status_filter = None
        source_filter = None
        for i, a in enumerate(args):
            if a == "--status" and i + 1 < len(args): status_filter = args[i + 1]
            if a == "--source" and i + 1 < len(args): source_filter = args[i + 1]
        list_bugs(proj, assignee_filter=assignee_filter, tag_filters=tag_filters,
                  untagged="--untagged" in args, status_filter=status_filter,
                  include_all="--all" in args, as_json="--json" in args, source_filter=source_filter)
    elif cmd == "bug-report":
        values = {}
        positional = []
        rest = args[1:]
        i = 0
        while i < len(rest):
            if rest[i] in ("--from", "--to") and i + 1 < len(rest):
                values[rest[i]] = rest[i + 1]
                i += 2
                continue
            if not rest[i].startswith("-"):
                positional.append(rest[i])
            i += 1
        if not positional or "--from" not in values or "--to" not in values:
            print("Usage: specs-cli.py bug-report <project-id> --from YYYY-MM-DD --to YYYY-MM-DD [--json]", file=sys.stderr)
            sys.exit(1)
        bug_report(positional[0], values["--from"], values["--to"], as_json="--json" in args)
    elif cmd == "view-bug":
        as_json = "--json" in args
        save_images = "--images" in args
        # --images may be followed by a directory; anything else after it is
        # positional as usual.
        images_dir = None
        rest = args[1:]
        positional = []
        i = 0
        while i < len(rest):
            token = rest[i]
            if token == "--json":
                i += 1
                continue
            if token == "--images":
                if i + 1 < len(rest) and not rest[i + 1].startswith("--"):
                    images_dir = rest[i + 1]
                    i += 2
                else:
                    i += 1
                continue
            positional.append(token)
            i += 1
        if len(positional) < 2:
            print("Usage: specs-cli.py view-bug <project-id> <bug-number> [--json] [--images [dir]]", file=sys.stderr)
            sys.exit(1)
        view_bug(positional[0], positional[1], as_json=as_json,
                 save_images=save_images, images_dir=images_dir)
    elif cmd == "set-bug-status":
        if len(args) < 4:
            print("Usage: specs-cli.py set-bug-status <project-id> <bug-number> <status>", file=sys.stderr)
            print(f"  Statuses: {', '.join(accepted_statuses('bug'))}", file=sys.stderr)
            sys.exit(1)
        set_bug_status(args[1], args[2], args[3])
    elif cmd == "update-bug":
        # Bug #15: edit affordance on the CLI to match the portal. Mirrors
        # `backlog-update` so the two flows feel consistent.
        positional = []
        flag_map = {"--title": "title", "--description": "description", "--severity": "severity", "--assignee": "assignedTo",
                    "--start": "startDate", "--due": "dueDate", "--estimate": "estimateHours", **DEPLOY_FLAGS}
        fields = {}
        tag_edit = {"replace": None, "add": [], "remove": [], "clear": False}
        epic_ref = None
        skip_next = False
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            # Spec 049: --epic E<n> | none — resolved against the project's
            # epics once the bug is found.
            if a == "--epic":
                if i + 1 >= len(args):
                    print("Signum: --epic requires a value (E<n> or none)", file=sys.stderr)
                    sys.exit(1)
                epic_ref = args[i + 1]
                skip_next = True
                continue
            # Valueless twin of --assignee — an explicit null is the only way to
            # say "clear" (spec 022).
            if a == "--unassign":
                fields["assignedTo"] = None
                continue
            # Spec 023: same trick per timing field.
            if a in CLEAR_TIMING_FLAGS:
                fields[CLEAR_TIMING_FLAGS[a]] = None
                continue
            # Spec 033: clear the whole deployment fact — the three fields
            # only mean anything together.
            if a == "--clear-deployment":
                fields["deployedStage"] = None
                fields["deployedUrl"] = None
                fields["deployedAt"] = None
                continue
            # Spec 027: tag flags. --tags replaces the set; --add-tag and
            # --remove-tag are repeatable deltas folded against the bug's
            # current tags once it has been resolved.
            if a == "--clear-tags":
                tag_edit["clear"] = True
                continue
            if a in ("--tags", "--add-tag", "--remove-tag"):
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                if a == "--tags":
                    tag_edit["replace"] = args[i + 1]
                elif a == "--add-tag":
                    tag_edit["add"].append(args[i + 1])
                else:
                    tag_edit["remove"].append(args[i + 1])
                skip_next = True
                continue
            if a in flag_map:
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                fields[flag_map[a]] = args[i + 1]
                skip_next = True
                continue
            if a.startswith("--"):
                print(f"Signum: unknown flag '{a}' for update-bug", file=sys.stderr)
                sys.exit(1)
            positional.append(a)
        if len(positional) < 2:
            print("Usage: specs-cli.py update-bug <project-id> <bug-number> [--title T] [--description T] [--severity S] [--assignee EMAIL | --unassign] [--start YYYY-MM-DD] [--due YYYY-MM-DD] [--estimate HOURS] [--clear-start|--clear-due|--clear-estimate] [--tags a,b | --add-tag T | --remove-tag T | --clear-tags] [--deployed-stage S --deployed-url U | --clear-deployment] [--epic E<n> | none]", file=sys.stderr)
            print(f"  Severities: {', '.join(BUG_SEVERITIES)}", file=sys.stderr)
            print(f"  Deployment stages: {', '.join(DEPLOY_STAGES)}", file=sys.stderr)
            sys.exit(1)
        if "--assignee" in args and "--unassign" in args:
            print("Signum: --assignee and --unassign are mutually exclusive", file=sys.stderr)
            sys.exit(1)
        if "--clear-deployment" in args and ("--deployed-stage" in args or "--deployed-url" in args):
            print("Signum: --clear-deployment and --deployed-stage/--deployed-url are mutually exclusive", file=sys.stderr)
            sys.exit(1)
        if tag_edit["replace"] is not None and (tag_edit["add"] or tag_edit["remove"]):
            print("Signum: --tags replaces the whole set; combine --add-tag/--remove-tag instead", file=sys.stderr)
            sys.exit(1)
        validate_timing_fields(fields)
        validate_deployment_fields(fields)
        has_tag_edit = tag_edit["clear"] or tag_edit["replace"] is not None or tag_edit["add"] or tag_edit["remove"]
        update_bug(positional[0], positional[1], fields, tag_edit=tag_edit if has_tag_edit else None,
                   epic_ref=epic_ref)
    elif cmd == "bug-comments":
        as_json = "--json" in args
        positional = [a for a in args[1:] if a != "--json"]
        if len(positional) < 2:
            print("Usage: specs-cli.py bug-comments <project-id> <bug-number> [--json]", file=sys.stderr)
            sys.exit(1)
        list_bug_comments(positional[0], positional[1], as_json=as_json)
    elif cmd == "bug-comment":
        pos, files = _split_attach(args[1:])
        if len(pos) < (2 if files else 3):
            print("Usage: specs-cli.py bug-comment <project-id> <bug-number> <body> [--attach image ...]", file=sys.stderr)
            sys.exit(1)
        add_bug_comment(pos[0], pos[1], pos[2] if len(pos) > 2 else "", images=files or None)
    elif cmd == "edit-bug-comment":
        pos, files = _split_attach(args[1:])
        if len(pos) < 4:
            print("Usage: specs-cli.py edit-bug-comment <project-id> <bug-number> <comment-id> <body> [--attach image ...]", file=sys.stderr)
            sys.exit(1)
        edit_bug_comment(pos[0], pos[1], pos[2], pos[3], images=files or None)
    elif cmd == "delete-bug-comment":
        if len(args) < 4:
            print("Usage: specs-cli.py delete-bug-comment <project-id> <bug-number> <comment-id>", file=sys.stderr)
            sys.exit(1)
        delete_bug_comment(args[1], args[2], args[3])
    elif cmd == "bug":
        # Parse --attach flags
        images = []
        filtered = []
        tags_val = None
        i = 1
        while i < len(args):
            if args[i] == "--attach" and i + 1 < len(args):
                images.append(args[i + 1])
                i += 2
            elif args[i] == "--tags" and i + 1 < len(args):
                tags_val = args[i + 1]
                i += 2
            else:
                filtered.append(args[i])
                i += 1
        if len(filtered) < 3:
            print("Usage: specs-cli.py bug <project-id> <title> <description> [severity] [--attach file ...] [--tags a,b]", file=sys.stderr)
            sys.exit(1)
        sev = filtered[3] if len(filtered) > 3 else "medium"
        tag_list = [t for t in (v.strip() for v in (tags_val or "").split(",")) if t] or None
        create_bug(filtered[0], filtered[1], filtered[2], sev, images or None, tags=tag_list)
    elif cmd == "items":
        VALUE_FLAGS_ITEMS = {"--kind", "--state", "--status", "--source"}
        proj = None
        kinds, state, source = [], None, None
        for i, a in enumerate(args[1:], 1):
            if a in VALUE_FLAGS_ITEMS:
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                value = args[i + 1]
                if a == "--kind": kinds.extend(k.strip() for k in value.split(",") if k.strip())
                elif a == "--source": source = value
                else: state = value
                continue
            if a.startswith("-") or args[i - 1] in VALUE_FLAGS_ITEMS:
                continue
            if proj is None:
                proj = a
        list_items(proj, kinds=kinds or None, state=state, source=source,
                   include_all="--all" in args, as_json="--json" in args)
    elif cmd in ("item", "item-kind"):
        positional = [a for a in args[1:] if a not in ("--json", "--bug")]
        need = 3 if cmd == "item-kind" else 2
        if len(positional) < need:
            if cmd == "item":
                print("Usage: specs-cli.py item <project-id> <#N> [--bug] [--json]", file=sys.stderr)
            else:
                print(f"Usage: specs-cli.py item-kind <project-id> <#N> <{'|'.join(ITEM_KINDS)}> [--bug]", file=sys.stderr)
            print("  --bug reads the number as a bug number (the one the bug commands use)", file=sys.stderr)
            sys.exit(1)
        if cmd == "item":
            view_item(positional[0], positional[1], legacy_bug="--bug" in args, as_json="--json" in args)
        else:
            set_item_kind(positional[0], positional[1], positional[2], legacy_bug="--bug" in args)
    elif cmd == "view-backlog":
        as_json = "--json" in args
        positional = [a for a in args[1:] if a != "--json"]
        if len(positional) < 2:
            print("Usage: specs-cli.py view-backlog <project-id> <item-id-or-#N> [--json]", file=sys.stderr)
            sys.exit(1)
        view_backlog(positional[0], positional[1], as_json=as_json)
    elif cmd == "tags":
        as_json = "--json" in args
        positional = [a for a in args[1:] if not a.startswith("-")]
        if not positional:
            print("Usage: specs-cli.py tags <project-id> [--json]", file=sys.stderr)
            sys.exit(1)
        list_tags(positional[0], as_json=as_json)
    elif cmd == "feedback-users":
        positional, vals, bare = _split_flags(args[1:], set())
        if len(positional) < 1:
            print("Usage: specs-cli.py feedback-users <project-id> [--json]", file=sys.stderr)
            sys.exit(1)
        list_feedback_users(positional[0], as_json="--json" in bare)
    elif cmd == "feedback-user-create":
        positional, vals, bare = _split_flags(args[1:], set())
        if len(positional) < 2:
            print("Usage: specs-cli.py feedback-user-create <project-id> <name>", file=sys.stderr)
            sys.exit(1)
        create_feedback_user(positional[0], " ".join(positional[1:]))
    elif cmd == "feedback-user-update":
        positional, vals, bare = _split_flags(args[1:], {"--name", "--origins", "--per-minute", "--per-hour"})
        if len(positional) < 2:
            print("Usage: specs-cli.py feedback-user-update <project-id> <user-ref> [--name N] [--origins a.com,b.com|none] [--per-minute N|default] [--per-hour N|default]", file=sys.stderr)
            sys.exit(1)
        update_feedback_user(positional[0], positional[1], name=vals.get("--name"), origins=vals.get("--origins"),
                             per_minute=vals.get("--per-minute"), per_hour=vals.get("--per-hour"))
    elif cmd == "feedback-user-delete":
        positional, vals, bare = _split_flags(args[1:], set())
        if len(positional) < 2:
            print("Usage: specs-cli.py feedback-user-delete <project-id> <user-ref>", file=sys.stderr)
            sys.exit(1)
        delete_feedback_user(positional[0], positional[1])
    elif cmd == "feedback-key-create":
        positional, vals, bare = _split_flags(args[1:], {"--label"})
        if len(positional) < 2:
            print("Usage: specs-cli.py feedback-key-create <project-id> <user-ref> [--label L]", file=sys.stderr)
            sys.exit(1)
        create_feedback_key(positional[0], positional[1], label=vals.get("--label"))
    elif cmd == "feedback-key-revoke":
        positional, vals, bare = _split_flags(args[1:], set())
        if len(positional) < 3:
            print("Usage: specs-cli.py feedback-key-revoke <project-id> <user-ref> <key-id-or-prefix>", file=sys.stderr)
            sys.exit(1)
        revoke_feedback_key(positional[0], positional[1], positional[2])
    elif cmd == "tag-create":
        VALUE_FLAGS = {"--color", "--description"}
        positional = []
        color_val = None
        desc_val = None
        skip_next = False
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            if a.startswith("--"):
                if a in VALUE_FLAGS:
                    if i + 1 >= len(args):
                        print(f"Signum: {a} requires a value", file=sys.stderr)
                        sys.exit(1)
                    if a == "--color":
                        color_val = args[i + 1]
                    else:
                        desc_val = args[i + 1]
                    skip_next = True
                continue
            positional.append(a)
        if len(positional) < 2:
            print("Usage: specs-cli.py tag-create <project-id> <name> [--color C] [--description D] [--force]", file=sys.stderr)
            print(f"  Colours: {', '.join(TAG_COLORS)}", file=sys.stderr)
            sys.exit(1)
        create_tag(positional[0], positional[1], color=color_val, description=desc_val, force="--force" in args)
    elif cmd == "tag-update":
        VALUE_FLAGS = {"--name", "--color", "--description"}
        positional = []
        name_val = None
        color_val = None
        desc_val = None
        skip_next = False
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            if a.startswith("--"):
                if a in VALUE_FLAGS:
                    if i + 1 >= len(args):
                        print(f"Signum: {a} requires a value", file=sys.stderr)
                        sys.exit(1)
                    if a == "--name":
                        name_val = args[i + 1]
                    elif a == "--color":
                        color_val = args[i + 1]
                    else:
                        desc_val = args[i + 1]
                    skip_next = True
                continue
            positional.append(a)
        if len(positional) < 2:
            print("Usage: specs-cli.py tag-update <project-id> <tag-slug-or-name> [--name N] [--color C] [--description D] [--force]", file=sys.stderr)
            sys.exit(1)
        update_tag(positional[0], positional[1], name=name_val, color=color_val,
                   description=desc_val, force="--force" in args)
    elif cmd == "tag-delete":
        positional = [a for a in args[1:] if not a.startswith("-")]
        if len(positional) < 2:
            print("Usage: specs-cli.py tag-delete <project-id> <tag-slug-or-name> [--force]", file=sys.stderr)
            sys.exit(1)
        delete_tag(positional[0], positional[1], force="--force" in args)
    elif cmd == "backlog":
        # Spec 013: --epics / --flat / --status / --priority. Spec 022: --assignee.
        #
        # Value-taking flags must be skipped when collecting positionals — the
        # old comprehension treated the *value* of a leading flag as the project
        # id, so `backlog --status idea` (no project) looked for a project called
        # "idea". That bites much harder now that `backlog --assignee <email>`
        # across all projects is a thing people will type.
        VALUE_FLAGS = {"--status", "--priority", "--assignee", "--tag", "--source"}
        positional = []
        skip_next = False
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            if a.startswith("--"):
                if a in VALUE_FLAGS:
                    skip_next = True
                continue
            positional.append(a)
        proj = positional[0] if positional else None
        view = "tree"
        if "--epics" in args: view = "epics"
        elif "--flat" in args: view = "flat"
        status_filter = None
        priority_filter = None
        assignee_filter = None
        tag_filters = []
        source_filter = None
        for i, a in enumerate(args):
            if a == "--status" and i + 1 < len(args): status_filter = args[i + 1]
            if a == "--priority" and i + 1 < len(args): priority_filter = args[i + 1]
            if a == "--assignee" and i + 1 < len(args): assignee_filter = args[i + 1]
            if a == "--source" and i + 1 < len(args): source_filter = args[i + 1]
            # Spec 027: repeatable, OR-ed.
            if a == "--tag" and i + 1 < len(args): tag_filters.append(args[i + 1])
        if "--unassigned" in args: assignee_filter = "none"
        # Spec 023: derived locally from the returned dates.
        overdue_filter = "--overdue" in args
        late_filter = "--late-to-start" in args
        list_backlog(proj, view=view, status_filter=status_filter, priority_filter=priority_filter,
                     assignee_filter=assignee_filter, overdue=overdue_filter, late_to_start=late_filter,
                     tag_filters=tag_filters, untagged="--untagged" in args, include_all="--all" in args,
                     as_json="--json" in args, source_filter=source_filter)
    elif cmd == "backlog-add":
        # Spec 013: --parent <id-or-#N>. Spec 049: --epic E<n> files the item
        # under a real epic. The old valueless `--epic` (create the item as
        # an epic) is refused: it is told apart by what follows it — only an
        # E<n> is a value, anything else (a title, another flag, nothing) is
        # the old form.
        skip_next = False
        positional = []
        epic_val = None
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            if a == "--epic":
                nxt = args[i + 1] if i + 1 < len(args) else None
                if _epic_number(nxt) is None:
                    print("Signum: `backlog-add --epic` no longer creates an epic. Epics are their own thing now:\n"
                          "         specs-cli.py epic-create <project-id> \"<title>\"      — create one\n"
                          "         specs-cli.py backlog-add <project-id> \"<title>\" --epic E<n>  — file an item under it\n"
                          "        (A service from before real epics: mark the item as an epic in the portal.)", file=sys.stderr)
                    sys.exit(1)
                epic_val = nxt
                skip_next = True
                continue
            if a.startswith("--"):
                if a in ("--parent", "--assignee", "--tags") and i + 1 < len(args):
                    skip_next = True
                continue
            positional.append(a)
        if len(positional) < 2:
            print("Usage: specs-cli.py backlog-add <project-id> <title> [description] [priority] [--parent <id-or-#N> | --epic E<n>] [--assignee <email>] [--tags a,b]", file=sys.stderr)
            sys.exit(1)
        desc = positional[2] if len(positional) > 2 else None
        pri = positional[3] if len(positional) > 3 else "medium"
        parent_val = None
        assignee_val = None
        tags_val = None
        for i, a in enumerate(args):
            if a == "--parent" and i + 1 < len(args): parent_val = args[i + 1]
            if a == "--assignee" and i + 1 < len(args): assignee_val = args[i + 1]
            if a == "--tags" and i + 1 < len(args): tags_val = args[i + 1]
        tag_list = [t for t in (v.strip() for v in (tags_val or "").split(",")) if t] or None
        create_backlog_item(positional[0], positional[1], desc, pri, parent=parent_val, epic=epic_val,
                            assignee=assignee_val, tags=tag_list)
    # Spec 052: phases and milestones.
    elif cmd == "phase":
        positional = [a for a in args[1:] if not a.startswith("--")]
        if not positional:
            print("Usage: specs-cli.py phase <project-id> [--all] [--json]", file=sys.stderr)
            sys.exit(1)
        show_phase(positional[0], show_all="--all" in args, as_json="--json" in args)
    elif cmd == "phase-add":
        positional, f = _parse_plan_args(cmd, args, {"--start": "start", "--end": "end", "--color": "color"})
        if len(positional) < 2 or "start" not in f:
            print("Usage: specs-cli.py phase-add <project-id> \"<name>\" --start YYYY-MM-DD [--end YYYY-MM-DD] [--color blue|teal|violet|amber|red|green|pink|slate]", file=sys.stderr)
            sys.exit(1)
        add_phase(positional[0], positional[1], f["start"], f.get("end"), f.get("color"))
    elif cmd == "phase-update":
        positional, f = _parse_plan_args(cmd, args,
                                         {"--name": "name", "--start": "startDate", "--end": "endDate", "--color": "color"},
                                         {"--open-ended": ("endDate", None), "--auto-color": ("color", None)})
        if len(positional) < 2:
            print("Usage: specs-cli.py phase-update <project-id> <phase-name-or-id> [--name N] [--start YYYY-MM-DD] [--end YYYY-MM-DD | --open-ended] [--color C | --auto-color]", file=sys.stderr)
            sys.exit(1)
        update_phase(positional[0], positional[1], f)
    elif cmd == "phase-delete":
        positional, _ = _parse_plan_args(cmd, args, {})
        if len(positional) < 2:
            print("Usage: specs-cli.py phase-delete <project-id> <phase-name-or-id>", file=sys.stderr)
            sys.exit(1)
        delete_phase(positional[0], positional[1])
    elif cmd == "milestones":
        positional = [a for a in args[1:] if not a.startswith("--")]
        if not positional:
            print("Usage: specs-cli.py milestones <project-id> [--json]", file=sys.stderr)
            sys.exit(1)
        list_milestones(positional[0], as_json="--json" in args)
    elif cmd == "milestone-create":
        positional, f = _parse_plan_args(cmd, args, {"--date": "date", "--kind": "kind", "--description": "description"})
        if len(positional) < 2 or "date" not in f or "kind" not in f:
            print("Usage: specs-cli.py milestone-create <project-id> \"<name>\" --date YYYY-MM-DD --kind deadline|date [--description T]", file=sys.stderr)
            sys.exit(1)
        create_milestone(positional[0], positional[1], f["date"], f["kind"], f.get("description"))
    elif cmd == "milestone-update":
        positional, f = _parse_plan_args(cmd, args, {"--name": "name", "--date": "date", "--kind": "kind", "--description": "description"},
                                         {"--clear-description": ("description", None)})
        if len(positional) < 2:
            print("Usage: specs-cli.py milestone-update <project-id> <milestone-name-or-id> [--name N] [--date YYYY-MM-DD] [--kind deadline|date] [--description T | --clear-description]", file=sys.stderr)
            sys.exit(1)
        update_milestone(positional[0], positional[1], f)
    elif cmd == "milestone-delete":
        positional, _ = _parse_plan_args(cmd, args, {})
        if len(positional) < 2:
            print("Usage: specs-cli.py milestone-delete <project-id> <milestone-name-or-id>", file=sys.stderr)
            sys.exit(1)
        delete_milestone(positional[0], positional[1])
    elif cmd == "milestone-add":
        positional, f = _parse_plan_args(cmd, args, {"--items": "items", "--epic": "epic", "--feature": "feature",
                                                     "--epic-items": "epic_items", "--feature-items": "feature_items"})
        if len(positional) < 2:
            print("Usage: specs-cli.py milestone-add <project-id> <deadline-name-or-id> (--epic E3 | --feature <name> | --items 12,15 | --epic-items E3 | --feature-items <name>)", file=sys.stderr)
            sys.exit(1)
        add_to_milestone(positional[0], positional[1], items=f.get("items"), epic=f.get("epic"), feature=f.get("feature"),
                         epic_items=f.get("epic_items"), feature_items=f.get("feature_items"))
    elif cmd == "projects":
        list_projects(as_json="--json" in args)
    elif cmd == "programmes":
        list_programmes(as_json="--json" in args)
    elif cmd == "programme":
        positional = [a for a in args[1:] if not a.startswith("--")]
        if not positional:
            print("Usage: specs-cli.py programme <programme-id> [--json]", file=sys.stderr)
            sys.exit(1)
        show_programme(positional[0], as_json="--json" in args)
    elif cmd == "project-kind":
        positional, _ = _parse_plan_args(cmd, args, {})
        if len(positional) < 2:
            print("Usage: specs-cli.py project-kind <project-id> programme|project", file=sys.stderr)
            sys.exit(1)
        set_project_kind(positional[0], positional[1])
    elif cmd == "programme-add":
        positional, _ = _parse_plan_args(cmd, args, {})
        if len(positional) < 2:
            print("Usage: specs-cli.py programme-add <programme-id> <project-id>", file=sys.stderr)
            sys.exit(1)
        add_programme_member(positional[0], positional[1])
    elif cmd == "programme-remove":
        positional, f = _parse_plan_args(cmd, args, {}, {"--yes": ("yes", True)})
        if len(positional) < 2:
            print("Usage: specs-cli.py programme-remove <programme-id> <project-id> [--yes]", file=sys.stderr)
            sys.exit(1)
        remove_programme_member(positional[0], positional[1], confirmed=bool(f.get("yes")))
    elif cmd in ("milestone-link", "milestone-unlink"):
        positional, _ = _parse_plan_args(cmd, args, {})
        if len(positional) < 3:
            print(f"Usage: specs-cli.py {cmd} <programme-id> <programme-deadline> <project-id>:<deadline>", file=sys.stderr)
            sys.exit(1)
        link_milestones(positional[0], positional[1], positional[2], unlink=cmd == "milestone-unlink")
    elif cmd == "epics":
        positional = [a for a in args[1:] if not a.startswith("--")]
        if not positional:
            print("Usage: specs-cli.py epics <project-id> [--all] [--json]", file=sys.stderr)
            sys.exit(1)
        list_epics(positional[0], include_all="--all" in args, as_json="--json" in args)
    elif cmd == "epic-create":
        positional = []
        opts = {}
        epic_flags = {"--description": "description", "--status": "status", "--due": "due", "--owner": "owner"}
        skip_next = False
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            if a in epic_flags:
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                opts[epic_flags[a]] = args[i + 1]
                skip_next = True
                continue
            if a.startswith("--"):
                print(f"Signum: unknown flag '{a}' for epic-create", file=sys.stderr)
                sys.exit(1)
            positional.append(a)
        if len(positional) < 2:
            print("Usage: specs-cli.py epic-create <project-id> \"<title>\" [--description T] [--status idea|planned|in_progress|completed|archived] [--due YYYY-MM-DD] [--owner EMAIL]", file=sys.stderr)
            sys.exit(1)
        create_epic(positional[0], positional[1], **opts)
    elif cmd == "epic-set":
        if len(args) < 4:
            print("Usage: specs-cli.py epic-set <project-id> <#item | feature-name-or-number> <E<n> | none>", file=sys.stderr)
            sys.exit(1)
        set_epic(args[1], args[2], args[3])
    elif cmd == "epic-promote":
        positional = [a for a in args[1:] if not a.startswith("--")]
        if len(positional) < 2:
            print("Usage: specs-cli.py epic-promote <project-id> <#item> [--yes]", file=sys.stderr)
            sys.exit(1)
        promote_epic(positional[0], positional[1], confirmed="--yes" in args)
    elif cmd == "backlog-set-parent":
        if len(args) < 4:
            print("Usage: specs-cli.py backlog-set-parent <project-id> <item-id-or-#N> <parent-id-or-#N|none>", file=sys.stderr)
            sys.exit(1)
        set_backlog_parent(args[1], args[2], args[3])
    elif cmd == "backlog-update":
        # Bug #14: edit/delete affordance on the CLI to match the portal.
        # Positional: <project-id> <item-id-or-#N>. Then one or more --title/--description/--priority/--status flags.
        positional = []
        # Spec 049: `--epic true|false` (the item's old epic flag) is gone.
        if "--epic" in args:
            print("Signum: `backlog-update --epic` was removed — items are no longer marked as epics.\n"
                  "         specs-cli.py epic-set <project-id> '#N' E<n>     — put the item under a real epic (or 'none')\n"
                  "         specs-cli.py epic-promote <project-id> '#N'       — turn an item with sub-items into an epic\n"
                  "         specs-cli.py epic-create <project-id> \"<title>\"  — create a new epic", file=sys.stderr)
            sys.exit(1)
        flag_map = {"--title": "title", "--description": "description", "--priority": "priority", "--status": "status", "--assignee": "assignedTo",
                    "--start": "startDate", "--due": "dueDate", "--estimate": "estimateHours", "--feature": "feature", **DEPLOY_FLAGS}
        fields = {}
        tag_edit = {"replace": None, "add": [], "remove": [], "clear": False}
        skip_next = False
        for i, a in enumerate(args[1:], 1):
            if skip_next:
                skip_next = False
                continue
            # --unassign is the valueless twin of --assignee; the API reads an
            # explicit null as "clear", which no flag value could express.
            if a == "--unassign":
                fields["assignedTo"] = None
                continue
            # Spec 023: the same valueless-twin trick for each timing field.
            if a in CLEAR_TIMING_FLAGS:
                fields[CLEAR_TIMING_FLAGS[a]] = None
                continue
            # Spec 033: clear the whole deployment fact — the three fields
            # only mean anything together.
            if a == "--clear-deployment":
                fields["deployedStage"] = None
                fields["deployedUrl"] = None
                fields["deployedAt"] = None
                continue
            # Item → feature link: the valueless twin of --feature. The API
            # reads an explicit null as "this item no longer delivers a feature".
            if a == "--clear-feature":
                fields["feature"] = None
                continue
            # Spec 052: the deadline the item is due by. --milestone takes a
            # name or id and is resolved below; --unmilestone moves it back to
            # Unplanned, the valueless twin as with --unassign.
            if a == "--unmilestone":
                fields["milestoneId"] = None
                continue
            if a == "--milestone":
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                fields["milestoneId"] = args[i + 1]
                skip_next = True
                continue
            # Spec 027: tag flags. --tags replaces the set; --add-tag and
            # --remove-tag are repeatable deltas folded against the item's
            # current tags once it has been resolved.
            if a == "--clear-tags":
                tag_edit["clear"] = True
                continue
            if a in ("--tags", "--add-tag", "--remove-tag"):
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                if a == "--tags":
                    tag_edit["replace"] = args[i + 1]
                elif a == "--add-tag":
                    tag_edit["add"].append(args[i + 1])
                else:
                    tag_edit["remove"].append(args[i + 1])
                skip_next = True
                continue
            if a in flag_map:
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                fields[flag_map[a]] = args[i + 1]
                skip_next = True
                continue
            if a.startswith("--"):
                print(f"Signum: unknown flag '{a}' for backlog-update", file=sys.stderr)
                sys.exit(1)
            positional.append(a)
        if len(positional) < 2:
            print("Usage: specs-cli.py backlog-update <project-id> <item-id-or-#N> [--title T] [--description T] [--priority P] [--status S] [--assignee EMAIL | --unassign] [--start YYYY-MM-DD] [--due YYYY-MM-DD] [--estimate HOURS] [--clear-start|--clear-due|--clear-estimate] [--tags a,b | --add-tag T | --remove-tag T | --clear-tags] [--deployed-stage S --deployed-url U | --clear-deployment] [--feature NAME|PROJECT/NAME | --clear-feature] [--milestone NAME|ID | --unmilestone]", file=sys.stderr)
            sys.exit(1)
        if "--assignee" in args and "--unassign" in args:
            print("Signum: --assignee and --unassign are mutually exclusive", file=sys.stderr)
            sys.exit(1)
        if "--feature" in args and "--clear-feature" in args:
            print("Signum: --feature and --clear-feature are mutually exclusive", file=sys.stderr)
            sys.exit(1)
        if "--milestone" in args and "--unmilestone" in args:
            print("Signum: --milestone and --unmilestone are mutually exclusive", file=sys.stderr)
            sys.exit(1)
        if fields.get("milestoneId"):
            fields["milestoneId"] = _resolve_milestone_for_item(positional[0], fields["milestoneId"])
        if "--clear-deployment" in args and ("--deployed-stage" in args or "--deployed-url" in args):
            print("Signum: --clear-deployment and --deployed-stage/--deployed-url are mutually exclusive", file=sys.stderr)
            sys.exit(1)
        # Guard the status enum client-side (the API also rejects it) so a bad
        # value fails fast with the valid set, instead of a round-trip 400.
        if "status" in fields and fields["status"] not in accepted_statuses("backlog"):
            print(f"Signum: --status must be one of {', '.join(accepted_statuses('backlog'))}; got '{fields['status']}'", file=sys.stderr)
            sys.exit(1)
        if "status" in fields:
            fields["status"] = status_to_send("backlog", fields["status"])
        if tag_edit["replace"] is not None and (tag_edit["add"] or tag_edit["remove"]):
            print("Signum: --tags replaces the whole set; combine --add-tag/--remove-tag instead", file=sys.stderr)
            sys.exit(1)
        validate_timing_fields(fields)
        validate_deployment_fields(fields)
        has_tag_edit = tag_edit["clear"] or tag_edit["replace"] is not None or tag_edit["add"] or tag_edit["remove"]
        update_backlog_item(positional[0], positional[1], fields, tag_edit=tag_edit if has_tag_edit else None)
    elif cmd == "backlog-delete":
        if len(args) < 3:
            print("Usage: specs-cli.py backlog-delete <project-id> <item-id-or-#N>", file=sys.stderr)
            sys.exit(1)
        delete_backlog_item(args[1], args[2])
    elif cmd == "backlog-depend":
        if len(args) < 4:
            print("Usage: specs-cli.py backlog-depend <project-id> <item-id-or-#N> <blocker-id-or-#N>", file=sys.stderr)
            sys.exit(1)
        depend_backlog(args[1], args[2], args[3])
    elif cmd == "backlog-undepend":
        if len(args) < 4:
            print("Usage: specs-cli.py backlog-undepend <project-id> <item-id-or-#N> <blocker-id-or-#N>", file=sys.stderr)
            sys.exit(1)
        depend_backlog(args[1], args[2], args[3], remove=True)
    elif cmd == "backlog-comment":
        pos, files = _split_attach(args[1:])
        if len(pos) < (2 if files else 3):
            print("Usage: specs-cli.py backlog-comment <project-id> <item-id-or-#N> <body> [--attach image ...]", file=sys.stderr)
            sys.exit(1)
        add_backlog_comment(pos[0], pos[1], pos[2] if len(pos) > 2 else "", images=files or None)
    elif cmd == "backlog-comments":
        as_json = "--json" in args
        positional = [a for a in args[1:] if a != "--json"]
        if len(positional) < 2:
            print("Usage: specs-cli.py backlog-comments <project-id> <item-id-or-#N> [--json]", file=sys.stderr)
            sys.exit(1)
        list_backlog_comments(positional[0], positional[1], as_json=as_json)
    elif cmd == "edit-backlog-comment":
        pos, files = _split_attach(args[1:])
        if len(pos) < 4:
            print("Usage: specs-cli.py edit-backlog-comment <project-id> <item-id-or-#N> <comment-id> <body> [--attach image ...]", file=sys.stderr)
            sys.exit(1)
        edit_backlog_comment(pos[0], pos[1], pos[2], pos[3], images=files or None)
    elif cmd == "delete-backlog-comment":
        if len(args) < 4:
            print("Usage: specs-cli.py delete-backlog-comment <project-id> <item-id-or-#N> <comment-id>", file=sys.stderr)
            sys.exit(1)
        delete_backlog_comment(args[1], args[2], args[3])
    elif cmd == "promote-backlog":
        # Spec 023: removed. Fail with directions rather than "unknown command",
        # since this was the documented way to turn an item into a spec.
        print("Signum: 'promote-backlog' was removed in spec 023 — there is no hard link", file=sys.stderr)
        print("        between a backlog item and a feature any more. Instead:", file=sys.stderr)
        print("         specs-cli.py create-feature <project> <NNN-name>", file=sys.stderr)
        print("         specs-cli.py create-doc     <project> <NNN-name> spec.md", file=sys.stderr)
        print("         specs-cli.py backlog-comment <project> #N \"Specced as <NNN-name>\"", file=sys.stderr)
        sys.exit(1)
    elif cmd == "restore-backlog":
        if len(args) < 3:
            print("Usage: specs-cli.py restore-backlog <project-id> <item-id-or-uuid>", file=sys.stderr)
            sys.exit(1)
        restore_backlog(args[1], args[2])
    elif cmd == "delete-bug":
        if len(args) < 3:
            print("Usage: specs-cli.py delete-bug <project-id> <bug-id-or-#N>", file=sys.stderr)
            sys.exit(1)
        delete_bug(args[1], args[2])
    elif cmd == "list-attachments":
        as_json = "--json" in args
        positional = [a for a in args[1:] if a != "--json"]
        if len(positional) < 2:
            print("Usage: specs-cli.py list-attachments <feature|bug|backlog> <entity-uuid> [--json]", file=sys.stderr)
            sys.exit(1)
        list_attachments(positional[0], positional[1], as_json=as_json)
    elif cmd == "download-attachment":
        if len(args) < 3:
            print("Usage: specs-cli.py download-attachment <attachment-id> <out-path>", file=sys.stderr)
            sys.exit(1)
        download_attachment(args[1], args[2])
    elif cmd == "delete-attachment":
        if len(args) < 2:
            print("Usage: specs-cli.py delete-attachment <attachment-id>", file=sys.stderr)
            sys.exit(1)
        delete_attachment(args[1])
    elif cmd == "create-feature":
        status_val = "specifying"
        description_val = None
        from_item = None
        name_val = None
        responsible_val = None
        for i, a in enumerate(args):
            if a == "--status" and i + 1 < len(args):
                status_val = args[i + 1]
            elif a == "--description" and i + 1 < len(args):
                description_val = args[i + 1]
            elif a == "--from-item" and i + 1 < len(args):
                from_item = args[i + 1]
            elif a == "--name" and i + 1 < len(args):
                name_val = args[i + 1]
            elif a == "--responsible":
                if i + 1 >= len(args) or args[i + 1].startswith("--"):
                    print("Signum: --responsible needs an email", file=sys.stderr)
                    sys.exit(1)
                responsible_val = args[i + 1]
        if from_item is not None:
            # Feature from an existing item: the name comes from the item's
            # title unless --name overrides it.
            if len(args) < 2 or args[1].startswith("--"):
                print("Usage: specs-cli.py create-feature <project-id> --from-item <item-ref> [--name SLUG] [--status STATUS] [--responsible EMAIL]", file=sys.stderr)
                sys.exit(1)
            create_feature_from_item(args[1], from_item, name=name_val, initial_status=status_val,
                                     responsible=responsible_val)
        else:
            if len(args) < 3 or args[2].startswith("--"):
                print("Usage: specs-cli.py create-feature <project-id> <name> [--status STATUS] [--description TEXT] [--responsible EMAIL]\n"
                      "       specs-cli.py create-feature <project-id> --from-item <item-ref> [--name SLUG] [--status STATUS] [--responsible EMAIL]", file=sys.stderr)
                sys.exit(1)
            create_feature(args[1], args[2], initial_status=status_val, description=description_val,
                           responsible=responsible_val)
    elif cmd == "set-responsible":
        # `--unassign` is the valueless twin of an email, as in backlog-update:
        # it sends an explicit null.
        positional = [a for a in args[1:] if a != "--unassign"]
        unassign = "--unassign" in args
        if not positional or (unassign and len(positional) != 1) or (not unassign and len(positional) != 2):
            print("Usage: specs-cli.py set-responsible <feature-id> <email>\n"
                  "       specs-cli.py set-responsible <feature-id> --unassign", file=sys.stderr)
            sys.exit(1)
        set_responsible(positional[0], None if unassign else positional[1])
    elif cmd == "feature-tags":
        positional, replace, add, remove, clear = [], None, [], [], False
        i = 1
        while i < len(args):
            a = args[i]
            if a == "--clear-tags":
                clear = True
            elif a in ("--tags", "--add-tag", "--remove-tag"):
                if i + 1 >= len(args):
                    print(f"Signum: {a} requires a value", file=sys.stderr)
                    sys.exit(1)
                if a == "--tags":
                    replace = args[i + 1]
                elif a == "--add-tag":
                    add.append(args[i + 1])
                else:
                    remove.append(args[i + 1])
                i += 1
            elif a.startswith("--"):
                print(f"Signum: unknown flag '{a}' for feature-tags", file=sys.stderr)
                sys.exit(1)
            else:
                positional.append(a)
            i += 1
        if len(positional) != 1:
            print("Usage: specs-cli.py feature-tags <feature-id> [--tags a,b | --add-tag T | --remove-tag T | --clear-tags]", file=sys.stderr)
            sys.exit(1)
        if replace is not None and (add or remove):
            print("Signum: --tags replaces the whole set; combine --add-tag/--remove-tag instead", file=sys.stderr)
            sys.exit(1)
        set_feature_tags(positional[0], replace=replace, add=add, remove=remove, clear=clear)
    elif cmd == "set-description":
        if len(args) < 3:
            print("Usage: specs-cli.py set-description <feature-id> <text>", file=sys.stderr)
            sys.exit(1)
        set_description(args[1], args[2])
    elif cmd == "set-title":
        if len(args) < 3:
            print("Usage: specs-cli.py set-title <feature-id> <text>", file=sys.stderr)
            sys.exit(1)
        set_title(args[1], args[2])
    elif cmd == "create-doc":
        if len(args) < 4:
            print("Usage: specs-cli.py create-doc <project-id> <feature-name> <filename>", file=sys.stderr)
            sys.exit(1)
        create_document(args[1], args[2], args[3])
    elif cmd == "rename-feature":
        if len(args) < 4:
            print("Usage: specs-cli.py rename-feature <project-id> <old-name> <new-name> [--title TEXT]", file=sys.stderr)
            sys.exit(1)
        title_val = None
        for i, a in enumerate(args):
            if a == "--title" and i + 1 < len(args):
                title_val = args[i + 1]
        rename_feature(args[1], args[2], args[3], title_override=title_val)
    elif cmd == "rename-doc":
        if len(args) < 3:
            print("Usage: specs-cli.py rename-doc <file-path> <new-filename>", file=sys.stderr)
            sys.exit(1)
        rename_document(args[1], args[2])
    elif cmd == "delete-doc":
        if len(args) < 2:
            print("Usage: specs-cli.py delete-doc <file-path>", file=sys.stderr)
            sys.exit(1)
        delete_document(args[1])
    elif cmd == "delete-feature":
        if len(args) < 3:
            print("Usage: specs-cli.py delete-feature <project-id> <feature-name>", file=sys.stderr)
            sys.exit(1)
        delete_feature(args[1], args[2])
    elif cmd == "list-features":
        proj, responsible_filter, include_all = _parse_list_features_args(args[1:])
        if proj is None:
            list_features_across(responsible_filter, include_all=include_all)
        else:
            list_features(proj, responsible=responsible_filter, include_all=include_all)
    elif cmd == "list-docs":
        if len(args) < 3:
            print("Usage: specs-cli.py list-docs <project-id> <feature-name>", file=sys.stderr)
            sys.exit(1)
        list_docs(args[1], args[2])
    elif cmd == "feature-snapshot":
        if len(args) < 3:
            print("Usage: specs-cli.py feature-snapshot <project-id> <feature-name> [--json]", file=sys.stderr)
            sys.exit(1)
        feature_snapshot(args[1], args[2], as_json="--json" in args)
    elif cmd == "suggestion":
        suggestion_main(args[1:])
    elif cmd == "draft":
        draft_main(args[1:])
    elif cmd == "prototype":
        prototype_main(args[1:])
    elif cmd == "visual":
        visual_main(args[1:])
    elif cmd == "comments":
        if len(args) < 2:
            print("Usage: specs-cli.py comments <file-path> [--json]", file=sys.stderr)
            sys.exit(1)
        list_comments(args[1], as_json="--json" in args)
    elif cmd == "comment":
        args, files = _split_attach(args)
        if len(args) < 3:
            print("Usage: specs-cli.py comment <file-path> <body> [--inline --anchor <text>] [--attach image ...]", file=sys.stderr)
            sys.exit(1)
        inline = "--inline" in args
        anchor = None
        for i, a in enumerate(args):
            if a == "--anchor" and i + 1 < len(args):
                anchor = args[i + 1]
        add_comment(args[1], args[2], inline=inline, anchor_text=anchor, images=files or None)
    elif cmd == "resolve-comment":
        if len(args) < 2:
            print("Usage: specs-cli.py resolve-comment <comment-id>", file=sys.stderr)
            sys.exit(1)
        resolve_comment(args[1])
    elif cmd == "edit-comment":
        args, files = _split_attach(args)
        if len(args) < 3:
            print("Usage: specs-cli.py edit-comment <comment-id> <body> [--attach image ...]", file=sys.stderr)
            sys.exit(1)
        edit_comment(args[1], args[2], images=files or None)
    elif cmd == "delete-comment":
        if len(args) < 2:
            print("Usage: specs-cli.py delete-comment <comment-id>", file=sys.stderr)
            sys.exit(1)
        delete_comment(args[1])
    elif cmd == "reviews":
        if len(args) < 2:
            print("Usage: specs-cli.py reviews <file-path> [--json]", file=sys.stderr)
            sys.exit(1)
        list_reviews(args[1], as_json="--json" in args)
    elif cmd == "review":
        if len(args) < 3:
            print("Usage: specs-cli.py review <file-path> <approved|changes_requested> [body]", file=sys.stderr)
            sys.exit(1)
        review_body = args[3] if len(args) > 3 and not args[3].startswith("-") else None
        submit_review(args[1], args[2], body=review_body)
    elif cmd == "versions":
        if len(args) < 2:
            print("Usage: specs-cli.py versions <file-path> [--json]", file=sys.stderr)
            sys.exit(1)
        list_versions(args[1], as_json="--json" in args)
    elif cmd == "save":
        if len(args) < 3:
            print("Usage: specs-cli.py save <file-path> <summary> [--source <source>]", file=sys.stderr)
            sys.exit(1)
        source = "manual"
        for i, a in enumerate(args):
            if a == "--source" and i + 1 < len(args):
                source = args[i + 1]
        save_version(args[1], args[2], source=source)
    elif cmd == "service-status":
        service_status()
    elif cmd == "hook":
        # Entry point for hooks.json. The older plugin name runs nothing when
        # the newer one is enabled; that copy owns sync for the session.
        event = args[1] if len(args) > 1 else ""
        if event == "session-start-run" and len(args) > 2:
            # Started by `hook session-start`, in its own process.
            run_session_start_pull(args[2])
            sys.exit(0)
        if event not in ("session-start", "post-tool-use", "stop"):
            print("Usage: specs-cli.py hook <session-start|post-tool-use|stop>", file=sys.stderr)
            sys.exit(1)
        project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        if not _hooks_belong_to_successor(project_dir):
            if event == "session-start":
                sys.exit(handle_session_start(project_dir))
            elif event == "stop":
                handle_stop()
            else:
                handle_post_tool_use()
    elif cmd == "post-tool-use":
        handle_post_tool_use()
    elif cmd == "attach":
        # Three forms:
        #   attach <file> [<project-id>/<feature-name>]      — feature (legacy, infers from path)
        #   attach <file> --bug <project-id> <#N>            — attach to a bug
        #   attach <file> --backlog <project-id> <#N>        — attach to a backlog item
        if len(args) < 2:
            print(
                "Usage:\n"
                "  specs-cli.py attach <file-path> [<project-id>/<feature-name>]\n"
                "  specs-cli.py attach <file-path> --bug <project-id> <bug-#N>\n"
                "  specs-cli.py attach <file-path> --backlog <project-id> <backlog-#N>",
                file=sys.stderr,
            )
            sys.exit(1)
        file_path = args[1]
        if "--bug" in args:
            i = args.index("--bug")
            if i + 2 >= len(args):
                print("Signum: --bug requires <project-id> <bug-#N>", file=sys.stderr)
                sys.exit(1)
            attach_to_bug(args[i + 1], args[i + 2], file_path)
        elif "--backlog" in args:
            i = args.index("--backlog")
            if i + 2 >= len(args):
                print("Signum: --backlog requires <project-id> <backlog-#N>", file=sys.stderr)
                sys.exit(1)
            attach_to_backlog(args[i + 1], args[i + 2], file_path)
        else:
            feature_id = args[2] if len(args) >= 3 else None
            attach_file(file_path, feature_id)
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
