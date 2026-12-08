---
description: Update a backlog item's title, description, priority, status, assignee, tags, dates, feature link, or deployment info (stage + URL)
---

# /awolve-signum:backlog-update

Edit fields on an existing backlog item. Use this when the framing of an item has shifted, the priority has changed, or the status needs to advance, without going through the portal. To put an item under an epic, use `/awolve-signum:epic-set`; to turn an item with sub-items into an epic, `/awolve-signum:epic-promote`.

## Instructions

Parse the user's argument. Expected forms:

- `<project> <item> <fields>` — explicit project + item ref + one or more fields
- `<item> <fields>` — use the configured project (only when one is configured)

Item references accept UUIDs or `#N` numeric form (with or without `#`).

At least one field flag is required: `--title`, `--description`, `--priority` (low|medium|high), `--status` (idea|acknowledged|planned|in_progress|ready_for_testing|completed|archived; `acknowledged` is for internal users only), `--assignee <email>`, `--unassign`, or one of the tag flags below.

**Tags:** `--tags a,b` replaces the whole set; `--add-tag T` and `--remove-tag T` are repeatable deltas applied against whatever the item wears right now; `--clear-tags` removes them all. `--tags` cannot be combined with `--add-tag`/`--remove-tag` — one replaces, the others adjust. Tags must already exist on the project: an unknown name fails with `tag_not_found` and a list of close matches, because coining a tag is a separate, permission-gated act (`/awolve-signum:tag-create`).

**Timing (spec 023, internal users only):** `--start YYYY-MM-DD`, `--due YYYY-MM-DD`, `--estimate HOURS` (0–9999.99, at most two decimals), and their valueless twins `--clear-start`, `--clear-due`, `--clear-estimate`. A start date after a due date is rejected — checked against the item's resulting state, so moving *either* date across the other fails. External users get `timing_forbidden`.

**Deployment info (spec 033):** `--deployed-stage preview|staging|production` and `--deployed-url <url>` record where the implementation currently runs — set together (a stage flip that kept the old URL would point at a torn-down preview host); the CLI stamps the deploy time automatically. `--clear-deployment` removes the fact. The stage is not a status: it says where the code runs, not who acts next.

**The deadline it is due by:** `--milestone <name or id>` puts the item in a deadline (see `/awolve-signum:milestones`); an item is in at most one, so naming another moves it. `--unmilestone` takes it out again ("Unplanned", where most items are). Only the deadline changes. A plain date milestone holds no items, and moving items is for internal users only.

**The feature it delivers:** `--feature <feature-name>` links the item to a spec feature, so the feature's page lists it with its status and deployment stage. An item delivers at most one feature; naming another one moves it, and `--clear-feature` unlinks it. A bare name is looked up in the item's own project — for a feature in another project, write `<project>/<feature-name>` (an item belongs in the project whose pipeline deploys it, which is not always where the spec lives). Linking never changes the item's status. It needs permission to edit the feature as well as the item. A service too old to know the field would silently ignore it, so the CLI reads the stored value back and says so if it did not take.

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update <project-id> <item-id-or-#N> [--title T] [--description T] [--priority P] [--status S] [--assignee EMAIL | --unassign] [--tags a,b | --add-tag T | --remove-tag T | --clear-tags] [--deployed-stage S --deployed-url U | --clear-deployment] [--feature NAME | --clear-feature] [--milestone <deadline> | --unmilestone]
```

Examples:

```bash
# Reframe a stale item
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --title "Edit/delete affordance for backlog items"

# Bump priority and mark in-progress
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --priority high --status in_progress

# Replace the description
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --description "Add backlog-update and backlog-delete to the CLI."

# Put it on someone's plate — or take it off
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --assignee michael.dovland@awolve.ai
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --unassign

# Label it, un-label it, or set the labels outright
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --add-tag billing --add-tag "Needs UX"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --remove-tag "Needs UX"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update spec-service 14 --tags billing,regression
```

## Notes

- To make an item a sub-item of another, use `/awolve-signum:backlog-set-parent`; to put it under an epic, `/awolve-signum:epic-set`.
- **`--epic true|false` was removed.** Items are no longer marked as epics; the CLI refuses the flag and points to `epic-set`, `epic-promote` and `epic-create`.
- Linking a feature (`--feature`) also decides the item's epic: an item under a feature takes the feature's epic, and an epic the item had on its own is dropped.
- **Assignment is optional and validated.** The assignee must be a portal user who can see the project: internal Awolve users always qualify; external users need project access first. `assignee_not_found` means they've never signed in to the portal; `assignee_no_access` means grant them access, then assign.
- `--assignee` and `--unassign` are mutually exclusive. Omitting both leaves the current assignee untouched.
- **Applying a tag needs only the right to edit the item** — it is the tag *vocabulary* that is permission-gated, not its use. See `/awolve-signum:tags` for the project's list.
- To remove an item entirely, use `/awolve-signum:backlog-delete` (soft-delete).
- The server records each change in the audit log.
