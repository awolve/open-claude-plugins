---
name: awolve-signum:spec
description: Spec-driven development — create, sync, and manage spec documents. Use when the user mentions specs, wants to create a spec, work on specs, read specs, edit specs, plan a feature, or discuss feature specifications.
---

# Specs in Awolve Signum

Spec-driven development workflow and sync with Awolve Signum (signum.awolve.ai).

## Spec-driven development

If you're going to spec it, spec it properly. There is one spec format with three canonical files — use the ones that make sense for the feature.

### Canonical files

| File | Purpose | When to use |
|------|---------|-------------|
| `requirements.md` | What to build and why | When stakeholders need to approve the what |
| `design.md` | How to build it | Always — minimum viable spec |
| `plan.md` | Implementation breakdown | When the build needs a task breakdown |

These are the only spec document names. Other files in the folder are supporting material (diagrams, schemas) — only valid if referenced by one of the three.

Visuals (mockups, wireframes, flows, diagrams) are documents too: static HTML pages under `visuals/` (`visuals/login.html`), with versions, an owner, a status and box-and-arrow comments of their own. A Visual belongs to a feature (`<feature>/visuals/`) or to no feature (`<specs>/visuals/`). The `visual` skill covers how to write and register them; they were called mockups, under `mockups/`, before.

A Visual of the feature can be shown inside its spec documents: `![What it shows](visuals/<name>.html)` on a line of its own. Use one where a picture explains faster than text: how parts connect, a flow with branches, the screens a user meets. Do not draw boxes and arrows as text in a code block. The `visual` skill (§ Show it in a spec document) has the rules.

### Commands — spec creation

| Command | What it does |
|---------|-------------|
| `/awolve-signum:req` | Write `requirements.md` — push to service — stop for review |
| `/awolve-signum:design` | Write `design.md` — push — stop for review |
| `/awolve-signum:infra` | Enrich `design.md` with infrastructure details (SIGL-inspired) |
| `/awolve-signum:plan` | Write `plan.md` — push — ready to implement |
| `/awolve-signum:retro` | Document work after the fact (`design.md` + optional `plan.md`) |

Each phase is a separate command invocation. Do not write multiple spec files in one session unless the user explicitly asks.

### Flows

**Stakeholder-driven:** requirements → review → design → review → (infra) → plan → review → implement
**Self-directed:** design → (infra) → plan → implement
**Small feature:** design → implement
**No spec:** build it → optionally `/awolve-signum:retro`

### Closing a feature — run this checklist proactively

Implementation finished ≠ feature done. When the build wraps, close the loop without waiting for the user to ask "is it closed?":

1. **Docs match reality** — `design.md` and `plan.md` reflect what was actually built (update them, or `/awolve-signum:retro` if the work outran the spec). All plan tasks checked off.
2. **Shipped per the repo's documented ship cycle** — version bumped where the repo versions, branches synced, deployed and verified (at Awolve: the repo's `CLAUDE.md` ship & deploy section). A local-only "done" is not done.
3. **Statuses flipped** — feature → `completed` via `/awolve-signum:set-status`; related bugs → `resolved` with a closing `bug-comment` (commit SHA, version, rollout notes); doc review comments addressed and resolved via `resolve-comment`.
4. **Living docs updated** — if the feature changed infrastructure or shared project knowledge, update whatever living records the project keeps (at Awolve: the project's SIGL files and `shared/` docs; other orgs: your architecture/infra docs of record).

### Keep specs current mid-build

Specs track reality, not intentions. The moment a decision lands — in chat, in a meeting, in code — update the affected spec doc in the same session. Check off plan tasks as they complete. Never leave "is the spec updated?" as a question the user has to ask.

### Portal visibility

Everything under the synced specs tree — including `specs/shared/` — is visible to **every portal user with access to the project**, which can include external stakeholders, clients, and testers. Never place non-shareable material there (infrastructure inventories, credentials, internal strategy, cost notes), and never rely on file extensions to keep something unexposed.

### Suggestions

A suggestion is a proposed next version of a document. It changes nothing until the feature's reviewer (its responsible person) accepts it, merges it, or rejects it.

- **A push can become a suggestion.** When the service keeps a push as a suggestion, it answers with a notice ("Your edit was saved as a suggestion to …"); the CLI prints it. Tell the person: their edit did not change the document, and who decides. (At Awolve: people outside the company suggest unless they are the feature's responsible person.)
- **To suggest instead of changing a document,** copy it outside the synced specs folder, edit the copy, and run `suggestion create <spec-file> <copy> --note "why"`. Never edit the synced file for this: every edit there is pushed as it is. `create` refuses a copy inside the synced folder.
- **To merge a suggestion with Claude** (the reviewer asked for it, or the portal handed over a prompt): `suggestion show <id>` for its text and the version it was made on, `suggestion diff <id>` for what it changed. Edit the synced file so both the newer changes and the suggestion's survive, let the hook push it, then `suggestion link <id> <new version>` so the suggestion shows as accepted.
- Accepting, rejecting and linking are the reviewer's calls. Confirm with the person before running them: the author is told.

### Drafts

A draft is text beside a document that only its author sees in Signum, shown there as "Draft (personal)". Use it when the person wants to watch a rewrite in Signum while working on it with you, but not yet send it to anyone. Use a suggestion when it is ready for the reviewer, and edit the synced file when the change should be a version now.

- **Make one** by copying the document outside the synced specs folder and running `draft create <spec-file> <copy> --note "why"`. The command writes `signum_draft` and `signum_base` into the copy's header, so read the copy again before your first edit. From then on every Write or Edit of the copy updates the draft; a change made by a Bash command is pushed when the turn ends.
- **Never copy a draft copy over the synced file**, and never edit the synced file for this. The synced folder is shared; the draft is not.
- **The document moved on** (the draft says "made on vN, latest is vM"): merge the latest version into the copy, then `draft update <id> <copy> --base <M>`. It stays a draft. A portal "Update with Claude" prompt asks for exactly this; `draft show <id>` says where the copy is on this machine.
- **Finishing it** is the person's call. Confirm before running `draft send <id>` (it becomes a suggestion the reviewer sees), `draft publish <id>` (the next version, for those who may write versions; `--merge` or `--force` when the document moved on) or `draft discard <id>`. Each one unlinks the copy, so later saves change nothing.

### Prototypes

A prototype is a small working app with fake data that people click through and comment on before a feature is built. Use it instead of a Visual when the review is about flow and state across several screens, not about one static page.

- **It lives in the project's code repo**, by convention under `prototypes/<name>/` with `index.html` at the top, never in the synced specs folder. Signum stores each push as a numbered version that never changes.
- **Report the screen.** Call `Signum.screen("<id>", "<label>")` on every screen change and register `Signum.onGoto(...)`, so comments land on the right screen and a click on a comment jumps there.
- **No copy on this computer?** `prototype pull <project>/<name>` unpacks a version into a folder: its source when it was pushed with one (`push --source`, for a framework prototype), else the pushed files. A push from a folder that holds an older version than the latest is refused; `--force` overrides it and merges nothing, so use it only when the person asks.
- **The loop:** `prototype comments <project>/<name> --open`, read each screenshot, fix the folder, `prototype push`, then `prototype reply` to each comment you handled with what changed and in which version. Leave resolving to the reviewer.
- The `prototype` skill covers building one: relative paths, saved state keyed by version, screen ids, what breaks screenshots, and checking it before the first push. `/awolve-signum:prototype` has the full command forms, the push limits (10 MB, 200 files, `index.html` required) and the image warning.

### Commands — sync and management

- `/awolve-signum:pull` — Pull latest spec files from the service
- `/awolve-signum:login` — Authenticate with Signum
- `/awolve-signum:status` — Show sync status of local spec files
- `/awolve-signum:set-status` — Change feature or document status
- `/awolve-signum:create-feature` — Create a new feature in a project
- `/awolve-signum:create-doc` — Add a document to an existing feature
- `/awolve-signum:rename-feature` — Rename a feature
- `/awolve-signum:rename-doc` — Rename a document
- `/awolve-signum:delete-doc` — Delete a document
- `/awolve-signum:delete-feature` — Delete a feature and all its documents
- `/awolve-signum:list-features` — List features in a project with who is responsible; `--mine`/`--responsible <email>`/`--unassigned` (no project id = every configured project), `--all` includes completed
- `/awolve-signum:set-responsible` — Set (`<email>`) or clear (`--unassign`) the person responsible for a feature
- `/awolve-signum:backlog` — List backlog items (tree grouped by epic → feature → item by default; `--epics`, `--flat`, `--status`, `--priority`, `--assignee`/`--unassigned`, `--tag`/`--untagged` flags)
- `/awolve-signum:backlog-add` — Add a backlog item (`--epic E<n>` files it under an epic, `--parent <id-or-#N>` makes it a sub-item of a top-level item, `--assignee <email>` gives it an owner)
- `/awolve-signum:backlog-set-parent` — Make an item a sub-item of a top-level item (or pass `none` to clear)
- `/awolve-signum:backlog-update` — Update title/description/priority/status/assignee/tags on an existing item, or link it to the feature it delivers
- `/awolve-signum:backlog-delete` — Soft-delete an item (cascades to its sub-items)
- `/awolve-signum:epics` — List a project's epics (`E<n>`, status, owner, counts, due date)
- `/awolve-signum:epic-create` — Create an epic
- `/awolve-signum:epic-set` — Put a feature or an item under an epic, or `none`
- `/awolve-signum:epic-promote` — Turn an item with sub-items into an epic (plan first, `--yes` to do it)
- `/awolve-signum:bugs` — List open bugs for a project (`--assignee`/`--unassigned` by owner, `--tag`/`--untagged` by label)
- `/awolve-signum:view-bug` — Show full details of a single bug (description, severity, repro)
- `/awolve-signum:bug` — Report a new bug
- `/awolve-signum:update-bug` — Edit a bug's title, description, severity, assignee, tags, or epic
- `/awolve-signum:set-bug-status` — Change a bug's status (open/triaged/in_progress/ready_for_retest/resolved/closed)
- `/awolve-signum:bug-comments` — List comments on a bug
- `/awolve-signum:bug-comment` — Add a comment to a bug (attach commit SHA, version, rollout notes)
- `/awolve-signum:edit-bug-comment` — Edit a bug comment. Author or any internal user; audited (`bug_comment.update`).
- `/awolve-signum:delete-bug-comment` — Delete a bug comment. Author or any internal user; hard delete with audit excerpt.
- `/awolve-signum:tags` — List a project's tags with usage counts
- `/awolve-signum:tag-create` — Create a tag; refuses when a similar one exists, `--force` overrides
- `/awolve-signum:tag-update` — Rename, recolour, or re-describe a tag (assignments are kept)
- `/awolve-signum:tag-delete` — Delete a tag; `--force` detaches it from everything first
- `/awolve-signum:edit-comment` — Edit a spec-doc comment. Author only; audited (`comment.update`).
- `/awolve-signum:delete-comment` — Delete a spec-doc comment. Author only; hard delete with audit excerpt.

## specs-cli.py reference

Most slash commands wrap `"${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py"` (keep the quotes: the path can hold a space). When a slash command does not exist for what you need, call the CLI directly — don't grep the script source and don't reach for the raw HTTP API. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" --help` to confirm.

Full subcommand surface:

| Subcommand | Purpose |
|------------|---------|
| `pull [project-id] [--prune\|--keep] [--force-full]` | Pull latest specs |
| `push <file-path>` | Push a single spec file |
| `conflicts [project-id] [--json]` | List sync conflicts staged out-of-tree (per-machine cache) |
| `conflict show\|diff <doc>` | Inspect a staged conflict (`<doc>` = doc_id or local path) |
| `conflict resolve <doc> --theirs\|--mine\|--merged <file>` | Resolve a conflict: take remote, push local, or push a merged file |
| `cleanup-synced-tree [--dry-run] [--include-venv]` | Purge legacy in-tree sync/build artifacts (`.remote`, conflict copies, `.specs-trash/`, `_gen/.venv/`) |
| `status` | Show sync status of local spec files |
| `log <project-id\|--all> [--since DUR] [--json] [--since-last-visit] [--mark-read]` | Audit log stream |
| `set-status <id> <status>` | Change feature or document status |
| `set-description <feature-id> <text>` | Set or clear feature shortDescription |
| `set-title <feature-id> <text>` | Update a feature's display title without renaming the slug (separate from `rename-feature` which changes both name + title in one call) |
| `set-responsible <feature-id> <email>\|--unassign` | Set or clear the person responsible for a feature. Needs the developer or admin role on the project; the person must be able to open it and have signed in once |
| `create-feature <project-id> <name> [--status] [--description] [--responsible EMAIL]` | Create feature (service auto-assigns the number — do NOT include a numeric prefix in `<name>`) |
| `create-feature <project-id> --from-item <N> [--name SLUG]` | Create a feature from backlog item #N: folder name from the item's title (Nordic letters transliterated, not dropped), the item's title kept as the feature's, and the item linked as what delivers it. Refuses an epic and an already-linked item; never changes the item's status |
| `create-doc <project-id> <feature-name> <filename>` | Add a document to a feature |
| `rename-feature <project-id> <old> <new>` | Rename feature folder + service |
| `rename-doc <file-path> <new-filename>` | Rename a document. Refuses (exit 1) when another file in the folder carries the same `spec_doc_id` — a sync conflict copy; `rm` the stray file instead. |
| `delete-doc <file-path>` | Delete a document. Same duplicate-id refusal as `rename-doc`: acting on the id would delete the original, not the copy. |
| `delete-feature <project-id> <feature-name>` | Delete a feature and its docs |
| `list-features [project-id] [--mine\|--responsible EMAIL\|--unassigned] [--all]` | List features with a responsible column. A filter with no project id sweeps every configured project in one call — that's how to answer "which features am I responsible for". Filtered lists hide completed features unless `--all`; the three filters are mutually exclusive |
| `list-docs <project-id> <feature-name>` | List all docs in a feature |
| `bugs [project-id] [--assignee EMAIL\|--unassigned] [--tag TAG ...] [--untagged]` | List open bugs (tabular summary only). Rows show the assignee as `· @Name`. Omit the project id to sweep every configured project — that's how to answer "what's assigned to me". |
| `view-bug <project-id> <bug-number> [--json]` | Full bug details |
| `bug <project-id> <title> <description> [severity] [--attach file ...] [--tags a,b]` | Report a bug |
| `update-bug <project-id> <bug-number> [--title T] [--description T] [--severity S] [--assignee EMAIL\|--unassign] [--tags a,b \| --add-tag T \| --remove-tag T \| --clear-tags] [--epic E<n>\|none]` | Edit a bug's title, description, severity, or assignee. `--epic E<n>` puts the bug under an epic, `--epic none` takes it out (bugs use this, not `epic-set`, since `#N` there means an item). For status changes use `set-bug-status`; to attach resolution notes prefer `bug-comment` so the original report stays intact. Assigning needs `bug:write:any` — a reporter can edit their own bug's wording but not hand it to someone. |
| `set-bug-status <project-id> <bug-number> <status>` | Change bug status (open/triaged/in_progress/ready_for_retest/resolved/closed) |
| `bug-comments <project-id> <bug-number> [--json]` | List the comment thread on a bug (oldest-first). Comment UUIDs shown in brackets so they can be passed to edit/delete commands. |
| `bug-comment <project-id> <bug-number> <body> [--attach image ...]` | Add a comment to a bug, with images when given |
| `edit-bug-comment <project-id> <bug-number> <comment-id> <body> [--attach image ...]` | Edit a bug comment, adding images when given (author only). Audited. |
| `delete-bug-comment <project-id> <bug-number> <comment-id>` | Delete a bug comment (author or internal user). Hard delete, audited. Confirm with user before calling — visible. |
| `edit-comment <comment-id> <body> [--attach image ...]` | Edit a spec-doc comment, adding images when given (author only). Audited (`comment.update`). |
| `delete-comment <comment-id>` | Delete a spec-doc comment (author only). Hard delete, audited. Confirm with user before calling — visible. |
| `comments <file-path>` / `comment <file-path> <body> [--inline --anchor <text>] [--attach image ...]` | Read / add comments. `--attach`, once per image (PNG, JPEG, GIF or WebP, at most ten), puts images on the comment. A comment's images are listed as `image: <filename>  [attachment: <id>]`; save one with `download-attachment <id> <out-path>` and read the file to see it. |
| `resolve-comment <comment-id>` | Resolve a comment |
| `prototype push <project>/<name> <folder> [--title T] [--description T] [--source <folder>] [--force]` / `prototype list <project>` | Push a prototype folder as its next version (`--source` keeps a framework prototype's source with it; `--force` pushes from a folder that holds an older version) / list a project's prototypes |
| `prototype pull <project>/<name> <folder> [--version <n>] [--built] [--force]` | Unpack a version into a folder (`prototypes/<name>` by default): the source when it has one, else the pushed files. `--built` gives the pushed files anyway; `--force` empties the folder first |
| `prototype describe <project>/<name> "<text>" [--title T]` | Set a prototype's description (`""` clears it) or title without a new version |
| `prototype comments <project>/<name> [--open]` / `prototype reply <project>/<name> <n> "<text>"` | Review comments with screenshots saved locally / reply to one |
| `suggestion create <spec-file> <copy> [--note "..."]` | Suggest the copy's text as the next version, without changing the document. The copy must be outside the synced folder. |
| `suggestion list <spec-file> [--all]` / `suggestion list --to-me\|--mine` | Open suggestions on a document (`--all` adds decided ones), the ones waiting for you to review, or your own |
| `suggestion show <id> [--out <file>]` / `suggestion diff <id> [--against base\|latest]` | A suggestion's text and the version it was made on / what it changed |
| `suggestion update <id> <copy>` / `suggestion withdraw <id>` | The author's: replace the text, or take it back |
| `suggestion accept <id> [--merge\|--force]` / `suggestion reject <id> [reason]` | The reviewer's. A suggestion made on an older version is refused unless `--merge` (keep the newer changes too; refused when both changed the same paragraph) or `--force` (replace them). Confirm first: the author is told. |
| `suggestion link <id> <version>` | After merging with Claude: record that this version contains the suggestion, so it shows as accepted |
| `draft create <spec-file> <copy> [--note "..."]` | A personal draft only you see in Signum, linked to the copy: every save of the copy updates it. The copy must be outside the synced folder. |
| `draft list [<spec-file>]` / `draft show <id> [--out <file>]` / `draft diff <id> [--against base\|latest]` | Your open drafts / one draft's text, base, link and copy on this machine / what it changes |
| `draft update <id> <copy> [--base <version>]` | Push the copy by hand, link a moved or new copy, or move the base after merging the latest version in |
| `draft send <id> [--note "..."]` / `draft publish <id> [--merge\|--force]` / `draft discard <id>` | Finish it: as a suggestion, as the next version, or not at all. Each unlinks the copy. Confirm first. |
| `reviews <file-path>` / `review <file-path> <verdict> [body]` | Read / submit reviews |
| `versions <file-path>` / `save <file-path> <summary>` | Version history / snapshot |
| `backlog [project-id] [--epics\|--flat] [--status STATUS] [--priority PRIORITY] [--assignee EMAIL\|--unassigned] [--tag TAG ...] [--untagged]` | List backlog items. Default = tree view: `E<n>` epic headers, their features with the items delivering them, the epic's direct items, sub-items indented under their item, then `no epic`. `--epics` lists the epics; `--flat` ignores hierarchy. `--assignee` and `--tag` force flat view, otherwise a matching sub-item would vanish whenever its parent didn't match too. `--tag` is repeatable and OR-ed. On a service from before real epics, groups by items marked as epics instead. |
| `backlog-add <project-id> <title> [description] [priority] [--parent <id-or-#N> \| --epic E<n>] [--assignee EMAIL] [--tags a,b]` | Add a backlog item. `--epic E<n>` files it directly under an epic; `--parent` makes it a sub-item of any top-level item (it then takes the parent's epic, so the two don't combine). The old valueless `--epic` is refused — use `epic-create`. `--assignee` is optional — unassigned is a normal state for an idea. |
| `backlog-set-parent <project-id> <item-id-or-#N> <parent-id-or-#N\|none>` | Make an item a sub-item of a top-level item (or pass `none` to detach). Errors include `parent_must_be_top_level`, `has_sub_items`, `feature_differs_from_parent`; a service from before real epics also refuses `parent_not_an_epic`. |
| `backlog-update <project-id> <item-id-or-#N> [--title T] [--description T] [--priority P] [--status S] [--assignee EMAIL\|--unassign] [--tags a,b \| --add-tag T \| --remove-tag T \| --clear-tags] [--feature NAME \| --clear-feature]` | Update fields on an existing item. At least one flag required. For parent changes use `backlog-set-parent`, for epics `epic-set` (`--epic true\|false` was removed). Assignee errors: `assignee_not_found` (never signed in to the portal), `assignee_no_access` (needs project access first). `--feature` links the item to the feature it delivers (one per item; `project/name` for another project); it never changes the item's status, and the item then takes the feature's epic. |
| `backlog-delete <project-id> <item-id-or-#N>` | Soft-delete an item. If it has sub-items, the server cascades to all active ones in one transaction. Confirm with the user before calling — destructive and visible in the portal. |
| `epics <project-id> [--all] [--json]` | List the project's epics: `E<n>`, title, status, owner, feature and item counts, due date. `--all` includes archived. A service from before real epics: says so and lists items marked as epics. |
| `epic-create <project-id> <title> [--description T] [--status S] [--due YYYY-MM-DD] [--owner EMAIL]` | Create an epic (status idea\|planned\|in_progress\|completed\|archived, default idea). Prints its `E<n>` and portal link. |
| `epic-set <project-id> <#item \| feature> <E<n>\|none>` | Put an item (`'#N'`) or a feature (name, `project/name` or number) under an epic. An item under a feature or a parent takes theirs; the service refuses (`epic_inherited_from_feature`, `epic_inherited_from_parent`) and the CLI says what to move instead. For a bug use `update-bug … --epic E<n>`. |
| `epic-promote <project-id> <#item> [--yes]` | Turn an item with sub-items into an epic. Without `--yes` prints the plan and changes nothing — show it to the user and confirm before `--yes`. Internal users only. |
| `tags <project-id> [--json]` | List a project's tags with usage counts (backlog / bugs). Read this before coining a new one. |
| `tag-create <project-id> <name> [--color C] [--description D] [--force]` | Create a tag. Exits 2 and lists close matches when a similar tag already exists — reuse one of those unless the user confirms otherwise; `--force` creates anyway. An exact match is a no-op, not an error. |
| `tag-update <project-id> <tag> [--name N] [--color C] [--description D] [--force]` | Rename/recolour/re-describe. Everything already tagged keeps it. `tag_slug_taken` when the new name exists; there is no merge. |
| `tag-delete <project-id> <tag> [--force]` | Delete a tag. In use ⇒ refuses with the count; `--force` detaches from every item. Confirm with the user first — no undo. |
| `service-status` | Health check |
| `attach <file-path> [<project-id>/<feature-name>]` | Upload binary attachment |

Service base URL lives in `~/.claude-specs/config.yaml` (`service_url`). The portal UI is `<service_url>/portal/<project>/...` — useful for linking a user to a resource.

### Conventions when calling the CLI directly

- Pass `--json` where available (`comments`, `reviews`, `versions`, `log`, `view-bug`, `bug-comments`) when you need to parse output.
- **What you create is the session's person's by default.** Every `create-feature` gets `--responsible <their email>` and every `backlog-add` gets `--assignee <their email>`, the email `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/auth.py" status` prints as `authenticated as …`. Use another email only when the user names that person; leave the flag off only when they ask for it unassigned, or the login is an API key with no person behind it. Otherwise new work lands with no owner and shows up in nobody's My work. **Say it when you report the creation**: "Created Item #42, assigned to you" (or to whoever it went to), so the person knows it is in their My work and can ask for it to go elsewhere.
- **Starting work on a feature or item? Making it their Now is the default, confirmed first.** When the session begins working on one that is assigned to (or the responsibility of) the person running it, and it isn't their Now already (`my-work` shows `NOW`), propose it as the plan, not an open question: "I'll make Item #42 your Now. OK?" On a yes or a plain go-ahead, run `order-move <project-id> '#N' --now` (a feature by its folder name, `order-move <project-id> 038-pocket-recorder --now`, since `#N` only finds items) and say it is done. Skip it only if they say no. Never move it before they answer: the order is theirs.
- Never pass a numeric prefix to `create-feature <name>` — the service rejects it with HTTP 500 and auto-numbers the feature anyway.
- Feature identifiers in URLs and subcommand arguments are the folder name (e.g. `030-terminal-resume-session`), not the UUID.

### Backlog hierarchy (epics)

The hierarchy is **project → epic → feature → item → sub-item**. An **epic** (`E<n>`) is its own object, created with `epic-create`. A feature sits under at most one epic. An item sits under a feature (by linking it with `--feature`), directly under an epic (`--epic E<n>` / `epic-set`), or at the top, and any top-level item can hold one level of **sub-items** (`--parent`). An item's epic follows where it sits: under a feature it takes the feature's epic, as a sub-item its parent's. To move such an item, move the feature or the parent.

When the user asks you to add **multiple related items** in one go (e.g. "add tasks for the onboarding flow"), offer an epic for them: an existing one (`epics <project>`) or a new one (`epic-create`), then `--epic E<n>` on each item — or, for something smaller, one item with the rest as its sub-items via `--parent`. For one-off items, leave them top-level.

Older Signum services have no real epics: there, an epic was an item marked as one (`isEpic`) with the other items as its children. The CLI detects such a service (its `/epics` routes answer 404) and falls back: `backlog` groups by those items, `epics` lists them, and the epic commands say the service has no real epics yet instead of changing anything. Don't create an item marked as an epic on any service.

### Tags

Tags are free-form labels on backlog items and bugs. **One vocabulary per project**, shared by both — a `regression` tag means the same thing wherever it appears in that project, and no other project sees it.

Two rules govern them, and they pull in opposite directions on purpose:

- **Applying a tag is cheap.** It needs only whatever lets you edit the item, so a bug reporter can label their own report.
- **Coining one is not.** Creating, renaming, and deleting tags needs the developer or admin role, and `tag-create` refuses (exit code 2) when something close already exists, listing the near-matches instead.

When you hit that refusal, **stop and show the user the suggestions** rather than re-running with `--force`. Reusing the existing tag is nearly always right; a vocabulary that has both `frontend` and `front-end` filters worse than one that has neither. `--force` is for the case where the near-match genuinely means something else.

Tag identity is the slug — lowercase, punctuation and spaces folded to hyphens — so `Needs UX`, `needs-ux` and `needs_ux` are one tag. Names accept slugs or display forms interchangeably everywhere: `--tag "Needs UX"` and `--tag needs-ux` are the same filter.

Applying a tag that does not exist fails with `tag_not_found` and close matches, rather than silently creating it. Run `tags <project-id>` first when you are unsure what the project already uses.

## Important: Always pull before reading specs

**Before reading or working with spec files, always run `/awolve-signum:pull` first** to ensure you have the latest versions. The SessionStart hook handles this for new sessions, but mid-session you must pull manually.

Do not assume local spec files are current — pull first, then read.

## How it works

Spec files are synced from Signum. Each synced file has YAML frontmatter with `spec_version`, `spec_doc_id`, and `last_synced_hash`. On session start, latest specs are pulled. When you edit a spec file, it is automatically pushed.

## Configuration

**IMPORTANT:** There are two config files with different purposes:

| File | Purpose | Committed to git? |
|------|---------|-------------------|
| `.claude/specs.md` | Shared project config — same for all team members | Yes |
| `.claude/specs.local.md` | Personal override — machine-specific paths | No (.gitignore) |

**Resolution order:** `specs.local.md` takes priority over `specs.md`. If `specs.local.md` exists, `specs.md` is ignored entirely.

### When to use which

**Use `.claude/specs.md` (committed) when:**
- Setting up a project repo — all devs share the same config
- The paths are the same for everyone (e.g. `./specs`)
- You want new team members to have config automatically after cloning

**Use `.claude/specs.local.md` (personal) when:**
- Paths are machine-specific (e.g. pointing to shared file storage)
- You need to override the committed config for your setup
- Testing or temporary config changes

### Config format

```yaml
---
service_url: https://signum.awolve.ai
projects:
  - id: project-name
    path: ./specs
---
```

Multi-project example:

```yaml
---
service_url: https://signum.awolve.ai
projects:
  - id: my-service
    path: path/to/my-service/specs
  - id: client-project
    path: path/to/client-project/specs
---
```

### Helping users set up config

When a user needs to set up specs config:

1. **Check if `.claude/specs.md` already exists** — if so, it may already work
2. **For single-project repos:** Create `.claude/specs.md` (committed) with `path: ./specs`
3. **For multi-project repos:** Create `.claude/specs.md` (committed) with appropriate paths
4. **Only create `.claude/specs.local.md`** if the user has a machine-specific path override
5. **Never create both** unless the user explicitly needs a personal override

Authentication is stored in `~/.claude-specs/auth.json` (per-machine, created by `/awolve-signum:login`). A session started with `CLAUDE_CONFIG_DIR` set to another folder than `~/.claude` (a second Claude account on the same machine) keeps its own login in `$CLAUDE_CONFIG_DIR/signum/auth.json`, so logging in there never changes who the other account's sessions are. `auth.py status` asks the service who you are and prints the login file it read.

## Updating the plugin

```
/plugin marketplace update awolve-open-claude-plugins
```
