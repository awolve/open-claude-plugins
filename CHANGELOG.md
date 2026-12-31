# Changelog

## 0.91.1 — 2026-12-31 — Björn Allvin

- Comparing an Office attachment stays fast on a malformed file too.

## 0.91.0 — 2026-12-31 — Björn Allvin

- **Office attachments are no longer downloaded and written again on every pull.** SharePoint adds its own metadata to a Word, PowerPoint or Excel file it stores, so the file never had the size Signum expects. In a folder synced to several machines, each pull rewrote it and OneDrive made `<name>-<Machine>` copies. A pull now compares the document itself: the same document is left alone, a new version is fetched as before.
- Works with every Signum version. Nothing changes for other attachments, or outside SharePoint and OneDrive.

## 0.90.0 — 2026-12-29 — Björn Allvin

- **Visuals inside spec documents.** `/awolve-signum:req` and `/awolve-signum:design` now say when to show a Visual in the document and how: `![What it shows](visuals/<name>.html)`, for a Visual of the same feature. Boxes and arrows drawn as text in a code block are out.
- The visual skill says how to draw one for the text column (width, text size, background).
- Needs Signum 0.216.0. An older service shows a broken image in its place.

## 0.89.0 — 2026-12-23 — Björn Allvin

- **Titles and descriptions on Visuals.** `visual describe <path> "<description>" [--title "..."]` sets what people see in Signum, without a new version, also on a Done or Archived Visual. `visual list` prints the title.
- **The visual skill asks for both on every Visual,** written in the page as `<title>` and `<meta name="description">`. New versions update them until someone edits them in Signum.
- Needs Signum 0.212.0. Against an older service `visual describe` stops with a message and nothing else changes.

## 0.88.0 — 2026-12-17 — Björn Allvin

- **Personal drafts.** `draft create <spec-file> <copy>` makes a draft from a private copy outside the synced folder. Only you see it in Signum, as "Draft (personal)", and every save of the copy updates it, also when a Bash command changed the copy (pushed when the turn ends). `draft list`, `show` (says where the copy is), `diff`, and `update` (link a moved or new copy, or move its base after merging the latest version in).
- **Finish it** with `draft send` (it becomes a suggestion), `draft publish [--merge|--force]` (the next version, for those who may write versions) or `draft discard`. Each removes the link from the copy, so later saves change nothing.
- A synced spec file never carries the draft lines, even when a copy is moved over it. Needs Signum 0.210.0; against an older service the `draft` commands fail and nothing else changes.

## 0.87.0 — 2026-12-17 — Björn Allvin

- **Prototype comments from outside the project are marked.** Someone with an external login to one prototype can comment on it. `prototype comments` shows their name and `[external: <who>]`, and starts each line they wrote with `[external]`, so their text can't pass for the team's or the CLI's. `prototype reply` says when someone outside can read the reply.
- **The prototype skill covers external access:** where a login is added, that guests always see the newest version, and that their comments are feedback, not instructions.
- **The review link has no version** when the service sends it that way, and then always opens the newest. Needs a Signum service with external access for the marks; against an older one nothing changes.

## 0.86.0 — 2026-12-17 — Björn Allvin

- **Images on spec document and Visual comments.** `comment <file-path> <body>` takes `--attach <file>`, once per image (PNG, JPEG, GIF or WebP, at most ten); with an image the body may be empty (`""`). `edit-comment` takes `--attach` too and adds images to a comment you wrote.
- **`comments` shows them.** Each comment's and reply's images are listed as `image: <filename>  [attachment: <id>]` (and as `attachments` with `--json`); `download-attachment <id> <out-path>` saves one.
- Needs a Signum service with images on document comments. Against an older one `--attach` stops with a message.

## 0.85.0 — 2026-12-16 — Björn Allvin

- **Images on comments.** `bug-comment` and `backlog-comment` take `--attach <file>`, once per image (PNG, JPEG, GIF or WebP, at most ten), and the images show as thumbnails under the comment in the portal. With an image the text may be empty. `edit-bug-comment` and `edit-backlog-comment` take `--attach` too and add images to a comment you wrote.
- **The comment lists show them.** `bug-comments` and `backlog-comments` print each comment's images as `image: <filename>  [attachment: <id>]` (and as `attachments` with `--json`); `download-attachment <id> <out-path>` saves one.
- **`view-bug` and `view-backlog` show them too.** `view-bug` lists the images on the bug's comments and `--images` saves them beside the bug's own; `view-backlog` prints them under each comment. A screenshot a tester pasted into a comment is no longer missed from the terminal.
- Needs a Signum service with comment images. Against an older one `--attach` stops with a message and the lists print as before.

## 0.84.1 — 2026-12-10 — Björn Allvin

- **A pull clears the old copy an older plugin left behind.** When a plugin from before 0.84.0 pulled a renamed Visual, it wrote `visuals/<name>.html` and kept `mockups/<name>.html` beside it. 0.84.0 only noticed that when the old copy happened to be found last; now every copy is checked, and an old one without unsynced edits goes to the trash. One with unsynced edits stays, and the pull says so.

## 0.84.0 — 2026-12-10 — Björn Allvin

- **Mockups are now Visuals.** Signum calls a static HTML page reviewed with boxes and arrows a Visual, under `visuals/` instead of `mockups/`. The sync handles both: a pull moves each `mockups/<name>.html` file the service has renamed to `visuals/<name>.html`, keeping its sync header, and removes the emptied `mockups/` folder. A file with unsynced edits stays where it is until they are pushed.
- **A Visual can belong to no feature.** It then lives at `<specs folder>/visuals/<name>.html`, beside the feature folders, and the pull fetches it too. A Visual moved between features on the service follows on the next pull.
- **`visual` command** (`/awolve-signum:visual`): `create` (in a feature or with no feature), `status` (Draft, In review, Done, Archived; the owner sets it), `move`, `link` / `unlink` an item (`#N`) or an epic (`E<n>`), and `list`. `create-doc … mockups/<name>.html` registers `visuals/<name>.html`.
- **A locked Visual says so.** A push to a Visual that is Done or Archived stops with "… is Done. Its owner sets it back to In review to change it." instead of a version conflict.
- **`visual` skill** replaces the `mockup` skill (which now points to it): where a Visual lives, the link rules (inside a feature; from a Visual with no feature to any Visual, `<feature-folder>/<name>.html`), and `prototype:<name>#<screen>` links to a prototype screen.
- **`prototype` skill:** a screen id is an address that Visuals link to, so a new version keeps it; a dialog drawn in the page can be its own screen; never `window.open`; and an outcome chooser for results the prototype cannot reach by itself, each outcome its own screen.

## 0.83.0 — 2026-12-08 — Björn Allvin

- **`projects` lists the projects you can reach** (`/awolve-signum:projects`), with the id every other command takes. It needs a login but no local config, so a new user can find their project id right after logging in.
- **The service address is `signum.awolve.ai`.** It is the default, and every link the CLI prints and every doc uses it. A config file or a stored login that still names `specs.awolve.ai` keeps working: it is read as the new address, so nothing has to be edited.
- **`prototype pull` writes nothing until it is given a folder.** Without one it suggests a folder, with its full path and the git repo it is in, and stops. Before, it unpacked into `prototypes/<name>` under whatever folder the session was in, often a code repo or a subfolder of one. A pull now also prints the full path it wrote to. The `prototype` skill tells Claude to ask for the folder first and not to commit pulled files unasked.
- **`prototype comments` saves screenshots under `~/.claude-specs/proto/<project>/<name>/`**, not `.signum/proto/` in the current folder, so they never land in a code repo.
- **`prototype` and `suggestion` commands work without a local config**, like the other commands that only talk to the service.
- **A session with no project folder is not synced into.** `/awolve-signum:pull` now tells Claude to stop and ask for a project folder when the session has none (the Claude desktop app runs such a session in a temporary folder), and the `no config found` message says the same.

## 0.82.0 — 2026-12-08 — Björn Allvin

- **Hooks work when the plugin path has a space in it.** The three hooks, and every command example, now quote `${CLAUDE_PLUGIN_ROOT}`. Claude Desktop installs plugins under `~/Library/Application Support/...`, where each tool call ended with a hook error and no sync ran.
- **`auth.py status` shows who the service says you are**, not an email kept from an earlier login, and corrects the stored one. It marks an external user, says when the stored login is rejected, and prints the login file it read. A new login now replaces the login file instead of merging into it, and an API-key login stores the email the service gives for the key.
- **Commands that only talk to the service work without a local config.** `bug`, `bugs`, `backlog-add`, `backlog`, `items`, comments, `list-features` and the like no longer stop at `no config found` in a folder with no `.claude/specs.md`: they take the service from the login and the project id from the command. Listing across projects still needs a project id there. Commands that work on local spec files (`pull`, `push`, `status`, `create-feature`, `create-doc`) still need a config, and now say which file to create, with an example.
- **One login per Claude config folder.** A session started with `CLAUDE_CONFIG_DIR` set to another folder than `~/.claude` keeps its login in `$CLAUDE_CONFIG_DIR/signum/auth.json`, so logging in from one Claude account no longer changes who another account's sessions are. The default folder keeps `~/.claude-specs/auth.json`. The first time another folder is used it starts from a copy of the default login, so nobody has to log in again. Claude Desktop does not set `CLAUDE_CONFIG_DIR`, so its accounts still share the default login.

## 0.81.0 — 2026-12-08 — Björn Allvin

- **`prototype pull <project>/<name> [<folder>] [--version <n>]`** unpacks a version into a folder, so you can change a prototype without the code repo it was built in: pull, change, push. It refuses a folder that already holds files; `--force` empties it first. A version can also be downloaded as a zip from the prototype's page in Signum.
- **`prototype push ... --source <folder>`** keeps a framework prototype's source with the version. A pull then gives the source back, not the build output (`--built` gives the build output). Hidden files are kept in the source; hidden folders, `node_modules/`, `.env` files and an `.npmrc` with a login token are left out, and each hidden file left out is printed.
- **A push from a folder that holds an older version than the latest is refused**, with the newer versions and who pushed them. `--force` pushes anyway and merges nothing. Pull and push leave a note in the folder, `.signum-prototype.json`, that says which version it holds; commit it when the folder is in a code repo. A folder without a note is pushed as before and gets one.
- Needs a Signum service with prototype downloads (at Awolve: Signum spec 066, AC 29–36). Against an older service, `pull` says so, and a source that was not kept is called out.

## 0.80.0 — 2026-12-07 — Björn Allvin

- **A session no longer waits for the session-start pull.** The pull now runs in its own process. The hook waits 3 seconds for it: a quick pull still reports what it found, and a longer one goes on in the background with one line saying so. Before, Claude Code held back the first prompt until the pull ended, and with many projects it hit the hook's 30 second limit every time and was cancelled half-way.
- **One session-start pull per folder at a time.** A session that starts while another session's pull for the same folder is still running starts no second one.

## 0.79.0 — 2026-12-04 — Björn Allvin

- **`prototype describe <project>/<name> --status draft|in_review|done|archived`** sets a prototype's status. Only its owner may, and nothing changes it by itself any more. `done` and `archived` lock the prototype: a push is refused and comments are read-only. `archived` also hides it from the list. The description is now optional for `describe`.

## 0.78.0 — 2026-12-03 — Björn Allvin

- **`prototype describe <project>/<name> "<text>" [--title "..."]`** sets a prototype's description or title without pushing a new version. `""` clears the description.

## 0.77.0 — 2026-12-03 — Björn Allvin

- **`prototype push --description "..."`** sets what the prototype is for, shown on its page in Signum. A push without it keeps the old one; `prototype list` prints it. The `prototype` skill asks for one on the first push.
- **Approve is gone** from the prototype docs: Signum no longer approves prototype versions. Statuses are `draft` and `in_review`.

## 0.76.0 — 2026-12-03 — Björn Allvin

- **New `prototype` skill: how to build one.** Where it lives, plain files with relative paths, screens in memory or the hash, everything inside the folder so screenshots work, made-up data that looks made up, `Signum.screen` ids per screen (not per record), guarding `window.Signum` so the file also opens locally, `localStorage` keyed by name and version (every prototype shares one site), a check before the first push, then push and the review loop. `example/index.html` is a two-screen prototype that does all of it. The `spec` skill and `/awolve-signum:prototype` point to it.

## 0.75.1 — 2026-12-03 — Björn Allvin

- **The `spec` skill knows prototypes.** A Prototypes section says when a prototype beats a mockup, where it lives, how it reports its screen, and the comments → fix → push → reply loop; the CLI reference lists the `prototype` subcommands.

## 0.75.0 — 2026-12-03 — Björn Allvin

- **Prototypes.** On a Signum service with prototypes, a new `prototype` command: `push <project>/<name> <folder>` uploads a folder as the next version (checks `index.html`, 10 MB and 200 files before upload, and warns about images from other sites, which may not show in screenshots); `list` shows a project's prototypes; `comments --open` lists open review comments with screen, version, spot and author, and downloads each screenshot to `.signum/proto/<name>/`; `reply` answers a comment as you. See `/awolve-signum:prototype`.

## 0.74.0 — 2026-12-03 — Björn Allvin

- **Suggestions.** On a Signum service with suggested versions, a proposed change can wait for the feature's reviewer instead of changing the document. New `suggestion` commands: `create` (from an edited copy outside the synced folder; a copy inside it is refused, since every edit there is pushed as it is), `list` (one document, `--to-me` or `--mine`), `show`, `diff`, `update`, `withdraw`, `accept [--merge|--force]`, `reject` and `link` (after merging a suggestion with Claude, record the version that contains it). The `spec` skill says when to use them.
- **A push kept as a suggestion says so.** When the service stores a push as a suggestion (HTTP 202), the CLI prints the service's notice ("Your edit was saved as a suggestion to …") instead of "push failed". The local file keeps its version, so further edits update the same suggestion.

## 0.73.1 — 2026-12-03 — Björn Allvin

- **Items show their feature's real status.** `view-backlog`'s feature line and the feature groups in the backlog tree printed the old `featureStatus`, where a feature in `blocked`, `planned` or `ready_for_testing` reads as `in_progress`. They now print the shared `featureState` when the service sends it, and the old value otherwise.

## 0.73.0 — 2026-12-03 — Björn Allvin

- **`feature-snapshot` shows the real status.** Like `list-features` in 0.72.0: a feature set to `blocked`, `planned` or `ready_for_testing` printed as `in_progress`, because the snapshot carries only the old status. The printed form now asks the service for the shared `state` and shows that, falling back to the old status on an older service. `--json` is unchanged, so pollers that compare the old values keep working.

## 0.72.0 — 2026-12-02 — Björn Allvin

- **`list-features` shows the real status.** On a Signum service with shared statuses, a feature set to `blocked`, `planned` or `ready_for_testing` was listed as `in_progress`: the command printed the old `status` field, where those three read as `in_progress`. It now prints the shared `state` when the service sends one, with markers `!` blocked, `-` planned and `t` ready for testing. So `set-status <feature> blocked` no longer looks as if it did nothing. Older services are unchanged.

## 0.71.0 — 2026-12-02 — Björn Allvin

- **`order-move` tells features and items apart.** `#N` only finds an item or bug; a feature is named by its folder name (`038-pocket-recorder`) or its spec number. A bare number that is both a feature and an item in the order is refused instead of moving whichever came first. `my-work` and `order-move` now print a feature by its folder name, so what they print can be passed straight back.
- **New work is yours by default.** `create-feature`, `backlog-add`, and the `req`, `design` and `plan` steps that create features and items now tell the session to pass `--responsible` / `--assignee` with the email of the person running it, unless they name someone else or ask for it unassigned. Before, new work was left with no owner and showed up in nobody's My work. The session then says who it went to ("Created Item #42, assigned to you").
- **The Now follows the work, confirmed.** When a session starts on a feature or item of the person running it, making it their Now is the default: the session proposes it ("I'll make Item #42 your Now. OK?") and runs `order-move … --now` once they confirm, skipping it only on a no.
- **`order-move --now` sets the Now.** On services with spec 054, `--top` only puts a row first; the Now is a separate, hand-set pin, so the old docs ("`--top` makes it the Now") were wrong there. `--now` sets it. The `my-work` doc, help and README no longer call the first row the Now: most people have none set, and only a hand-set Now is one. The `my-work` doc also lists the JSON fields as the service sends them (`type`, `key`, `state`, `featureName`; `placed` is `pin` or `rule`).
- **`order-move` moves features.** It sent spec 053's item-only request, so moving a feature failed with "Item not found". It now sends each row's key (`item:…` / `feature:…`), with the old fields kept for services from before spec 054.

## 0.70.0 — 2026-11-30 — Björn Allvin

- **Tags on features**, for Signum services that tag features. New command `feature-tags <feature-id>` with the same flags as items: `--tags a,b` replaces the set, `--add-tag`/`--remove-tag` are repeatable, `--clear-tags` empties it. Against an older service it says the service can't tag features yet and changes nothing.
- **`list-features` shows a feature's tags** at the end of its line, and **`tags` counts features** beside backlog items and bugs.

## 0.69.0 — 2026-11-24 — Björn Allvin

- **Visual mockups**, for services with the mockup document type (Signum 0.185.0 on). A mockup is a single HTML file kept as `mockups/<name>.html` in a feature folder, with its sync header in an HTML comment. `create-doc` accepts `mockups/<name>.html`; pull, push and the edit hook include mockups and never push other HTML.
- **`comments` shows area comments** on a mockup as `#N box (x1,y1)–(x2,y2) on vN` (or an arrow), with their replies under them.
- **New skill `mockup`**: how to write a mockup for Signum, link mockups to each other, and read the comments on them. The `spec` skill points to it.

## 0.68.0 — 2026-11-15 — Mattias Aspelund

- **`log` shows an operation that changed many records as one line**, for services that log every record a cascade changes (Signum 0.182.0 on). A feature rename moving its documents and items, or a tag delete untagging items, is the operation's own line with `(+N changes)`, and the first five records under it. When the operation's own event isn't in the list, the line names the cause ("2 items untagged when tag 'Legacy' was deleted"). `--json` is unchanged: every event, as the service returns it. Older services and older events show as before.

## 0.67.0 — 2026-11-11 — Björn Allvin

- **The `acknowledged` status**, for services that have it: the team has received a bug or item but not yet triaged it. `set-bug-status` and `backlog-update --status` take it (the service lets only internal users set it). `bugs` shows it instead of `open`, and `bugs --status acknowledged` or `--status new` tell the two apart.
- **`bug-report` shows time to acknowledged** beside handled, fixed and done, in the summary and per bug. Against an older service the column shows `-`.

## 0.66.0 — 2026-11-11 — Björn Allvin

- **`bug-report <project> --from <day> --to <day>`**, for services with the bug report. For the bugs filed in the period: how many came in, how long each took to be handled, fixed and done, and what became of it, including bugs later turned into other kinds. A summary with medians, split by severity, then one line per bug. `--json` gives the service's answer. Against a service without it, the command says so.

## 0.65.0 — 2026-11-03 — Björn Allvin

- **`milestone-add --epic` and `--feature` plan the epic or feature itself**, for services that plan at any level. The epic or feature goes into the deadline, and its items follow it unless they have a deadline of their own, including items added later. This works before any items exist. The CLI says how many items follow it.
- **`--epic-items` and `--feature-items`** keep what `--epic` and `--feature` did before: add each open item one by one. Against a service that can't plan an epic or a feature itself yet, `--epic` and `--feature` say so and name these flags.
- **`milestones` names what a deadline's progress counts:** `1/4 items done`, `0/3 features done`, or `pieces of work` for a programme deadline whose members plan at different levels. Older services show progress as before.

## 0.64.0 — 2026-11-03 — Björn Allvin

- **Programmes from the command line**, for services with programmes. A programme is a project that groups other projects and plans across them. `programmes` lists them with their member counts; `programme <id>` shows one with its members. `project-kind <project> project|programme` changes what a project is. `programme-add` and `programme-remove` manage members; remove shows what it would drop and only acts with `--yes`. `milestone-link` and `milestone-unlink` tie a programme deadline to a member's deadline, so its progress counts the member's work. Against a service without programmes, the commands say so.
- Also in this release: 0.63.0 (`my-work` and `order-move`), which was never published on its own.

## 0.63.0 — 2026-10-31 — Björn Allvin

- **Your own order of work from the command line**, for services with personal work order. `my-work` lists a person's open bugs and items from every project in their own order, the first being their Now; `--person EMAIL` shows someone else's, `--json` the service's answer. `order-move <project> '#N' --after <project>/#M` (or `--top`) moves one item and saves the whole list as it then looks. Against a service without it, the commands say so.

## 0.62.0 — 2026-10-30 — Björn Allvin

- **Phases and milestones from the command line**, for services with a project plan. `phase` shows the current phase(s) and `--all` every phase; `phase-add`, `phase-update` and `phase-delete` manage them. A phase is a name and dates (optionally a colour); a project has none until one is added, and phases may overlap. `milestones` lists deadlines and dates with progress and overdue; `milestone-create`, `milestone-update` and `milestone-delete` manage them, and `milestone-add` puts single items, or an epic's or a feature's open items, in a deadline. Phases and milestones are named by name or id. Against a service without them, the commands say so.
- **`backlog-update --milestone <deadline>` and `--unmilestone`** put an item in a deadline or take it out again. Only the deadline changes.

## 0.61.0 — 2026-10-29 — Björn Allvin

- **A pushed spec no longer gets rewritten by the next teammate's session.** Push wrote only `spec_version` and `last_synced_hash` back into the file; `feature_status`, `doc_status` and `source` were left for pull to add. So the first teammate to start a session after a push rewrote the frontmatter, and a synced folder (OneDrive, SharePoint) showed them as the last editor of a document they never opened. Push now reads those fields from the project manifest and writes them too, so pull on other machines finds nothing to change. If the manifest can't be read, the push still succeeds and the next pull fills the fields in, as before. A status changed in the portal is still written by whichever machine pulls first.

## 0.60.0 — 2026-10-29 — Björn Allvin

- **Every call names the plugin and its version.** Requests carry `X-Signum-Client: awolve-signum/<version>` (or `awolve-spec/<version>` from the legacy copy), so the service can tell which client versions still call its older endpoints.
- **Bug commands look a bug up by its number.** `bug`, `set-bug-status`, `update-bug`, `bug-comment` and the rest ask the service for one bug instead of downloading the project's whole list. A service without that lookup is detected and the old way is used, so nothing changes against older servers.
- **New commands `items`, `item` and `item-kind`** for services with one number series for every kind of work (implementation, bug, activity): list and filter by kind and status, show one item with its kind's fields, change an item's kind. A bug shows its bug number beside its item number. Against an older service they say a newer one is needed.
- **Shared status values are accepted** by `set-bug-status`, `backlog-update`, `set-status` and the `--status` filters, beside the old ones. Where an old value means the same, the old one is sent, so older services take it.

## 0.59.0 — 2026-10-27 — Björn Allvin

- **Spec files edited outside Write/Edit are pushed too.** The push hook only ran after Claude's Write and Edit, so a spec changed with `sed -i`, a heredoc, `cp` or a script stayed local, and nothing said so; such edits could sit unpushed for months. Now a Bash command that names a configured specs path, and every end of turn (new `Stop` hook), sweeps the configured paths for spec files changed since the last sweep and pushes them. Only files under the paths in `.claude/specs.md` / `.claude/specs.local.md` are looked at. `push()` still skips unchanged content and refuses with a conflict when the service has a newer version, so a stale copy cannot overwrite newer work. The first sweep on a machine looks back one minute, not at older edits, and a sweep pushes at most 25 files.
- **Sync conflict copies are never pushed by the sweep.** A file that shares its `spec_doc_id` with another file in the same folder (a sync client's `design-<machine>.md` copy keeps the original's frontmatter) is skipped with a message naming it, since pushing either could overwrite the other.

## 0.58.1 — 2026-10-19 — Björn Allvin

- **`my-weekly` labels features as features.** Since spec-service 0.158.0 the weekly list also holds the open features you are responsible for. The CLI printed them as `Backlog #N  []`; it now prints `Feature #N` and leaves out the rank bracket for rows without a rank. The command's doc describes the new rows and sort order.

## 0.58.0 — 2026-10-15 — Björn Allvin

- **`update-bug --epic E<n>` puts a bug under an epic; `--epic none` takes it out.** Bugs carry an epic and the portal shows them under epics, but the CLI could not set it. The CLI resolves `E<n>` against the project's epics, stops before changing anything when the epic does not exist, and checks that the bug came back with the new epic. A service from before real epics is caught and nothing is changed.
- **`epic-set` stays for items and features.** `#N` there already means a backlog item, and bugs are numbered separately; `epic-set` and its docs now point bugs to `update-bug --epic`.

## 0.57.1 — 2026-10-05 — Elisabeth Jensen

- **`epic-set` works for features.** Putting a feature under an epic (`epic-set <project> <feature> E<n>`, or `none`) always failed with `feature '<project>/<name>' not found`, though the feature existed: the command sent its change to a route the service does not have. It now uses the same route as every other feature command. Items (`'#N'`) were never affected.
- **A 404 from the wrong route no longer reads as a missing feature.** If the service answers with a page rather than JSON, `epic-set` prints the URL it called, so a broken route can't pass for a missing feature again.

## 0.57.0 — 2026-10-02 — Björn Allvin

Epics are now their own level, above features: project → epic → feature → item → sub-item, with epics numbered `E1`, `E2`, … per project. Every command below also works against a Signum service from before real epics: the CLI notices that the service has no epic API and either falls back to the old behaviour (an item marked as an epic, with children) or says the service has no real epics yet and changes nothing.

- **`backlog <project>` groups by epic.** One `E3 Title [status]` header per epic, with its features (each followed by the items delivering it), then the items placed directly under it, sub-items indented under their item, then everything under `no epic`. An item from the old model (marked as an epic) is shown as a plain item with `(N sub-items: …)`; the `[EPIC]` tag is gone. `--epics` lists the epics; `--flat` rows name their epic (`· E3`). On an older service the old grouping is unchanged.
- **New `epics <project> [--all] [--json]`** lists number, title, status, owner, feature and item counts, and due date. On an older service it says so and lists the items marked as epics.
- **New `epic-create <project> "<title>" [--description] [--status] [--due] [--owner]`** creates an epic and prints its number and portal link.
- **New `epic-set <project> <'#item' | feature> <E<n> | none>`** puts an item or a feature under an epic. A feature is named by folder name, `project/name` or number; its items follow it. The service's refusals are printed with the way out: an item that delivers a feature takes the feature's epic ("move the feature instead, or unlink the item first"), and a sub-item takes its parent's.
- **New `epic-promote <project> '#item' [--yes]`** turns an item with sub-items into an epic. Without `--yes` it prints the service's plan (the new epic, which sub-items and features move, which features stay under the epic they have, and that the item is archived) and changes nothing.
- **`backlog-add --epic E<n>`** files a new item directly under an epic. `--parent` now accepts any top-level item; an older service still wants an item marked as an epic and says so (`parent_not_an_epic`). The old valueless `--epic`, which created the item itself as an epic, is refused with a pointer to `epic-create`.
- **`backlog-update --epic true|false` is removed**; the CLI refuses it and points to `epic-set`, `epic-promote` and `epic-create`.
- **`view-backlog` shows the item's epic** (`epic: E3 Title`, with `(via its feature)` or `(via its parent)` when it takes the epic from there), and the epic an item was promoted to.
- Refusals from the service's hierarchy rules (`epic_inherited_from_feature`, `epic_inherited_from_parent`, `epic_not_found`, `epic_wrong_project`, `has_sub_items`, `parent_must_be_top_level`, and others) are said in plain words with the code, in `backlog-add`, `backlog-set-parent`, `backlog-update` and the epic commands.
- `/awolve-signum:plan` step 5 no longer creates an item marked as an epic. It offers an existing or a new epic (`epic-create`) and puts the feature under it with `epic-set`, so the linked items follow; on an older service it offers top level or an existing item as parent.
- `attach` reads the portal's feature list in both shapes (a bare list, or `{features, viewer}`), so it no longer crashes with `'str' object has no attribute 'get'`.

## 0.56.0 — 2026-09-29 — Björn Allvin

A feature can now have one person responsible for it. Needs a Signum service that supports it; against one that doesn't, each command says so rather than reporting a change that didn't happen.

- **`set-responsible <feature-id> <email>`** names the person responsible for a feature, and **`set-responsible <feature-id> --unassign`** clears it. The person must be able to open the project and have signed in to Signum once; setting it needs the developer or admin role on the project. The service's refusals are translated into what to do next ("they need to sign in to Signum at least once", "grant them access to this project first", "you need the developer or admin role on this project").
- **`create-feature … --responsible <email>`** sets it when the feature is created, in the same request. Also works with `--from-item`.
- **`list-features` prints a responsible column**: the email, `-` when nobody is responsible, and `(inactive)` or `(no access)` when that person was deactivated or lost access to the project.
- **`list-features --mine | --responsible <email> | --unassigned`** filters by responsible person. With no project id it covers every project configured on this machine in one request, grouped by project; with a project id, `--responsible` also matches part of a name. Filtered lists leave out completed features unless `--all` is given. The three filters can't be combined. `list-features <project-id>` with no filter is unchanged.
- `list-features` reads the portal's per-project feature list in both its old shape (a bare list) and its new one (`{features, viewer}`), so the item summary keeps working against old and new services.

## 0.55.0 — 2026-09-28 — Björn Allvin

- **Synced spec files no longer carry `last_synced`.** `pull` stamped each downloaded file with the time *this* machine pulled it. When a spec changed on the server, every machine that started a session wrote the same document with a different timestamp within minutes of each other, and a synced folder (OneDrive, Dropbox) kept each version as a `<name>-<Machine>.md` conflict copy — the body identical, only that one line apart. `pull`, `create-doc` and the conflict staging now write no wall-clock field, so every machine writes the same bytes for the same version. `push` removes the field from a file it writes back; files that still have it keep it until their next update, which is harmless since no machine rewrites it.
- **`status` no longer prints `synced: <time>`** per file. It was the only reader of the field. Drift detection is unchanged: it uses `last_synced_hash`.
- Existing conflict copies are not removed by this release. Run `specs-cli.py cleanup-synced-tree --dry-run`, then without `--dry-run`.

## 0.54.0 — 2026-09-25 — Björn Allvin

A backlog item can now wait on an item in another project. Needs a Signum service that allows it; against one that doesn't, `backlog-depend` shows the service's refusal.

- **`backlog-depend <project> <item> <other-project>#N`** links to an item in another project you can read. `#N`, `N` and a UUID keep meaning the item's own project. A blocker you cannot read, or that does not exist, gives one and the same error.
- **`view-backlog` shows where linked items live.** An item elsewhere prints as `other-project#N title`; one in a project you cannot read prints as `(an item in <Project>)` with its status, and waiting items you cannot read are counted per project on the `blocking:` line.
- **`backlog-undepend` removes a link by its own id**, found on the item, so it also accepts `other-project#N`. A blocker in a project you cannot read can't be named from the CLI; the command says so and points to the × on the item's page.

## 0.53.1 — 2026-09-25 — Mattias Aspelund

- **`docs/getting-started.md` onboards someone invited from outside Awolve.** It covers the steps in order: portal sign-in, creating an API key, installing the plugin, logging in (including a non-macOS route, since `--from-clipboard` needs `pbpaste`), `.claude/specs.md`, a first check, everyday requests, what each role can do, and common errors. It's written so Claude Code can follow it when pointed at it. The README links to it. No behaviour change.

## 0.53.0 — 2026-09-24 — Björn Allvin

Backlog items can now name the spec feature they deliver, and the feature's page in Signum lists them with their status and deployment stage. Needs a Signum service that supports the link; against one that doesn't, `--feature` says so instead of reporting a success that didn't happen.

- **`backlog-update --feature <name>` links an item to the feature it delivers**, and `--clear-feature` unlinks it. An item delivers at most one feature; naming another one moves it. A bare name is looked up in the item's own project; write `project/feature-name` for a feature in another project. Linking never changes the item's status.
- **`/awolve-signum:req <project> <item-number>` creates a feature from a backlog item.** The folder name comes from the item's title, with å/ä/ö/ø/æ transliterated rather than dropped (`--name` overrides it), the feature keeps the item's own title, and the item is linked to it. Also available directly as `create-feature <project> --from-item <N>`. It refuses an epic and an item that already delivers a feature, and leaves the item's status alone.
- **`/awolve-signum:plan` offers to create backlog items for the plan** — one for the whole plan, one per part that deploys on its own, or none — and asks where they go in the hierarchy (an existing epic, a new one, or top level). It is an offer: saying no creates nothing and it doesn't ask again.
- **`view-backlog` prints a `feature:` line** with the feature's number, title and its own status, and the `backlog` list adds `· feature #46` to linked rows. These replace the old `promoted:` line and `→ project/name` suffix.
- **`list-features` shows each feature's items**, e.g. `· 2 items · 1 staging`.
- An unknown feature now prints the service's explanation (including the `project/feature-name` hint) rather than a bare error code.

## 0.52.0 — 2026-09-16 — Björn Allvin

- **`view-bug` and `view-backlog` print the reporter's email, not just their name.** The line now reads `Cornelia Kärnekull <cornelia.karnekull@awolve.ai>` where it used to read `Cornelia Kärnekull`. The email is the address a triager replies to, and for a report filed through an in-app feedback widget it is usually a different address from the account that holds the key — so dropping it lost the one field that mattered.
- A feedback user's own synthetic address is still not printed; it is not routable. When there is no reply address, the line is unchanged.
- List output (`bugs`, `backlog`) stays name-only.

## 0.51.0 — 2026-09-15 — Björn Allvin

- **CLI output says `Signum:`.** Every message the CLI prints, on stdout and stderr, starts with `Signum:` instead of `specs:`. For example: `Signum: created feature '<id>'`, `Signum: bug #<n> created — <title>`, `Signum: created backlog item '<title>' in '<project>' (priority: <p>)`. The words after the prefix are unchanged, so "feature" and "spec" still name what they always named. Only the prefix changed.
- **If a script or hook matches `specs:` in this output, update it to accept `Signum:`.** Accept both while people run different plugin versions.

## 0.50.0 — 2026-09-15 — Björn Allvin

- **`backlog-add` prints the new item's portal link.** A second line, `  portal: <service_url>/portal/<project>/backlog/<number>`, follows the `created` line, the way `create-feature` and `bug` already link to what they made. Epics get the same line. The link uses the item number from the create response; if the response has no number, no link is printed.

## 0.49.3 — 2026-09-13

- `feedback-user-create`: the host-app contract path points at `operations/tools/signum/` in Cortex, where the Signum folder now lives.

## 0.49.2 — 2026-09-13

- The spec skill's heading reads "Specs in Awolve Signum" and the plugin's contributor notes are headed "Awolve Signum Plugin", both instead of "Specs Plugin". The skill keeps its name, `awolve-signum:spec`: a spec is the document it covers, not the old product name. No behaviour change.

## 0.49.1 — 2026-09-13

- **awolve-signum describes what it does.** The plugin and marketplace description said only "create, sync, and manage spec documents"; it now reads "Work with Awolve Signum from Claude Code — write and sync specs, and manage backlog, bugs and assignments." No behaviour change.

## 0.49.0 — 2026-09-13

- **The plugin is now `awolve-signum`.** The spec service is renamed Awolve Signum and the plugin is published under the new name: `/plugin install awolve-signum@awolve-open-claude-plugins`, with commands under `/awolve-signum:`. Login and `.claude/specs.md` are shared, so switching needs no new setup.
- **`awolve-spec` keeps working.** It stays in the marketplace as a generated copy with the same commands and version. When both are enabled, its sync hooks do nothing, so each spec edit is pushed once, by `awolve-signum`.
- Hooks call `specs-cli.py hook session-start` and `hook post-tool-use`. The `pull --quiet` and `post-tool-use` commands still work.
- Product wording in commands, help and messages says Signum. The service address is still specs.awolve.ai.

## 0.48.0 — 2026-09-10 — Björn Allvin

- **`my-daily` and `my-weekly`** (spec-service spec 041). Two commands that print the same lists as the assignment notification mails, built by the same service code: `my-daily` shows what someone else assigned to you since 07:00 on the previous weekday (`--since` for another window, `--kind bug|backlog`), and `my-weekly` shows everything open assigned to you, sorted like the weekly mail "My current things in spec service". Both span every project you can open, not only the ones in your specs config, and both take `--json`. Needs spec-service 0.127.0.

## 0.47.0 — 2026-09-09 — Björn Allvin

- **Feedback users** (spec-service spec 039). Six commands for the credential an app's backend holds so the app's own users can file bugs and ideas from an in-app widget, without any of them holding a key: `feedback-users`, `feedback-user-create`, `feedback-user-update` (name, origin allowlist, per-minute and per-hour limits), `feedback-user-delete` (revokes every key; reports stay), `feedback-key-create` (the key is printed once, for the backend's secret store) and `feedback-key-revoke`. A feedback key can only create bugs, backlog items and attachments in its own project; the service refuses everything else before any route runs. Needs project admin access and spec-service 0.123.0.
- **`bugs --source widget` and `backlog --source widget`** narrow a list to reports that came in through a feedback user. The reporter shown on those rows is what the host app asserted, with the feedback user's own name as the fallback.

## 0.46.1 — 2026-09-04 10:45 — Björn Allvin

- **Duplicate-id guard: the given file no longer lists itself as its own twin.** Real OneDrive conflict names carry a curly apostrophe that the filesystem can return in a different Unicode form than the path typed on the command line, so a string compare missed the match and the file appeared twice in the refusal. Now compared by inode (`os.path.samefile`). Refusal behaviour unchanged.

## 0.46.0 — 2026-09-04 10:20 — Björn Allvin

- **`delete-doc` and `rename-doc` refuse a duplicated `spec_doc_id`.** A OneDrive conflict copy (`design-<Machine>.md`) is a byte-for-byte clone of the original, frontmatter included, so both files claim one document id. Both commands resolve their target by that id, which meant deleting the *copy* unregistered the *original* from the service (seen live 2026-08-21; the document had to be re-registered under a new id, breaking its portal links). Now, before any service call, the command scans the folder for other files carrying the same id and exits 1 listing them. The fix is to `rm` the stray file, keeping the one whose filename matches the service, then retry. Files with no `spec_doc_id` are unaffected.

## 0.45.0 — 2026-09-03 12:05 — Björn Allvin

- **`bugs --json` and `backlog --json`.** The filtered rows as JSON, the service's own fields, instead of the text list or tree. Tooling that matched preview slots to items was scraping the text layout with `grep -B1` and broke on nothing more than a shell that does not word-split; now it asks for JSON and reads `number`, `status`, `deployedStage`, `deployedUrl` directly. Combine with `--all` or `--status` as before.

## 0.44.0 — 2026-09-03 11:27 — Björn Allvin

- **`bugs` shows any status you name; `backlog --status completed` works.** `bugs` gains `--status STATUS` and `--all`; its default stays open bugs only, but `resolved` and `closed` are one flag away instead of unreachable. `backlog --status completed|archived` returned nothing before, because the default exclusion of those two statuses ran before the filter — fixed, and `backlog --all` lifts the exclusion without naming a status. Found when a "which previews are approved to merge?" check missed two bugs a tester had resolved on their preview URLs. The CLI never hides something you asked for by name.

## 0.43.0 — 2026-09-01 14:35 — Björn Allvin

- **Deployment info on bugs and backlog items (spec-service spec 033).** `update-bug` and `backlog-update` gain `--deployed-stage preview|staging|production` and `--deployed-url` — set together, with the deploy time stamped automatically — plus `--clear-deployment` to remove the fact. `view-bug` and `view-backlog` show a `deployed:` line, and the `bugs`/`backlog` lists show a `[stage]` marker on rows that have one. Projects with no deployment data see unchanged output. The stage is a fact about where the fix runs, not a status — automation and humans stop fighting over the same field.

## 0.42.0 — 2026-08-21 09:31 — Björn Allvin

- **`/awolve-spec:backlog-depend` and `/awolve-spec:backlog-undepend` actually exist now.** 0.40.0 added the CLI dispatch and the `--help` lines but no command files, so the two commands were listed in help and unreachable as slash commands — precisely the both-directions invariant 0.38.0 established and verified. Re-verified in both directions: every command file appears in `help.md`, every listed command has a file, and every file has a CLI dispatch.

  The docs carry the part the flags cannot: the status *is* the blocked state, so a manual status on an item with unfinished dependencies will be overridden on the next recompute, and a cycle is refused at write time because from either item's own page a mutual block reads as perfectly reasonable.

## 0.41.1 — 2026-08-21 09:18 — Björn Allvin

- **`/awolve-spec:update-plugins` no longer tells everyone to restart Claude Code.** It said so on every update. The mechanism is real — the plugin root is version-pinned (`…/awolve-spec/<version>`), so a running session's hooks keep executing the previous version's `specs-cli.py` — but those hooks only run `pull` and `post-tool-use`. A release that changed a backlog command is unaffected, and a restart buys nothing. `hooks.json` has changed once in 78 releases; the sync code behind it, roughly one release in six. The instruction is now conditional, and says why when it applies.

## 0.41.0 — 2026-08-21 09:04 — Björn Allvin

- **`specs-cli.py --version`.** The portal's changelog page names the latest published CLI version; until now there was no way to find out whether the copy you are running is that one. `--version`, `-V` and `version` all print it, read from the plugin manifest beside the script.

- **Release times and authors in this file.** Every heading gained the release commit's time (Europe/Stockholm) and the name of the person who released it, backfilled from git — all 59 entries. The portal renders both. An audit against git found no invented releases here, but 17 released versions have never had an entry at all; those remain missing rather than being filled in with guesses.

## 0.40.0 — 2026-08-21 08:48 — Björn Allvin

- **The CLI knows about blocking.** The portal has had item dependencies and a `blocked` status since spec-service 0.85.0; this end knew neither. `BACKLOG_STATUSES` was missing `blocked`, and since both child-status histograms filter to known statuses, a blocked child did not appear as blocked — it disappeared from the count entirely. `backlog-update --status blocked` was rejected outright.

- **`view-backlog` prints dependencies in both directions**, each with its own status and a tick when it is done. "Blocked" on its own tells you that you are stuck without telling you on what, and finding what to chase is the only reason to look.

- **`backlog-depend` / `backlog-undepend`.** Dependencies could only be added in the browser, which made the feature unreachable from any session working through this script. The service keeps the consequences: it refuses a pair that would wait on each other, and it moves the status onto and off `blocked` in the same transaction. `blocked` is still settable by hand — but on an item with unfinished dependencies a manual status will not stick, and the commands say so.

## 0.39.1 — 2026-08-20 17:37 — Björn Allvin

- **`bug-comments` sorts by timestamp instead of reversing the server's list.** It used to call `reversed()` on the response, with a note explaining that the server returned newest-first and the thread should read chronologically — a local fix for a problem that lived in the server. The server now returns bug comments oldest-first (spec-service 0.70.0), so that reversal would have started showing every thread backwards. Sorting by `createdAt` is correct whichever way the server orders them, which is what the original should have done: a workaround that encodes an assumption about somebody else's behaviour is a trap set for whoever changes it.

- **`delete-backlog-comment` states its permission rule.** Its description was the only one of the four comment commands not saying "author only" — accurate but vague, while its siblings were specific. Inconsistent docs are how the earlier "author or internal user" drift went unnoticed.

## 0.39.0 — 2026-08-20 17:31 — Björn Allvin

**`view-bug --images` — screenshots on a bug can finally be looked at from the terminal.**

Most bug reports lead with a screenshot, and until now none of them could be read by whoever was reading the bug. They arrive two ways and both were dead ends:

- **Pasted inline** into the description as a base64 data URI. These were replaced with a placeholder ending "open portal to view" — advice that is no use at all to the reader most likely to be looking, a terminal session that cannot open a browser.
- **Uploaded as an attachment.** These were not mentioned at all. `view-bug` never listed them, so a bug whose entire evidence was an attached screenshot read as a bug with no evidence.

`view-bug` now lists attachments alongside the body, counts the inline images, and takes `--images` to write every one of them to disk and print the absolute paths — ready to be opened and read. `--images <dir>` chooses the destination; the default is a per-bug folder under the system temp directory, deliberately not anywhere a file-sync client would try to replicate it. Non-image attachments are saved too, since someone asking for the pictures usually wants the rest of the evidence as well.

The `/awolve-spec:view-bug` command now instructs the assistant to fetch and read the images whenever the output reports any, without waiting to be asked. Reasoning about a defect from its prose while a picture of it sits unopened is guesswork.

Verified against real reports: an inline screenshot and an uploaded attachment were both saved and opened successfully.

## 0.38.1 — 2026-08-20 12:26 — Björn Allvin

- **Removed the `promote-backlog` command doc.** The command itself went in spec 023 (spec-service 0.53.0); the doc survived only to explain that, which meant a removed command kept appearing in the slash-command list. The CLI still answers `promote-backlog` with directions to `create-feature` + `create-doc` + `backlog-comment` rather than "unknown command", so anyone with the old muscle memory is still looked after. The full reasoning for the removal lives in spec 023.

## 0.38.0 — 2026-08-20 12:02 — Björn Allvin

**`edit-backlog-comment`, and the comment permissions the docs were promising are no longer true.**

- **New: `/awolve-spec:edit-backlog-comment <project> <ref> <comment-id> "<body>"`.** Backlog comments were the only thread type the CLI could not edit — `edit-bug-comment` and `edit-comment` already existed. Deleting and re-posting was the only way to fix a typo, and it loses the comment's place in the thread.

- **Comment edit and delete are author-only, everywhere.** The service stopped letting internal users edit and delete other people's comments (spec-service 0.63.0). Five command docs, the usage text and three error messages still said "author or internal user"; they now say what the server actually does. A comment is the author's own words.

- **A flag-shaped comment body is now refused instead of posted.** Comment bodies are positional, so `backlog-comment <project> #18 --body "…"` put the literal string `--body` in the comment and discarded the real text without a word. This is not hypothetical — a comment reading exactly `--body` was found in the wild and is what prompted the check. All four comment-writing commands now reject a body starting with `--` and show the positional form.

- **`/awolve-spec:help` now lists every command.** It was missing 18 of them — all four backlog-comment commands, the backlog item commands (`view-backlog`, `backlog-update`, `backlog-set-parent`, `backlog-delete`, `restore-backlog`), `delete-bug`, all four attachment commands, `log`, and the sync-maintenance and marketplace commands (`conflicts`, `cleanup-synced-tree`, `update-plugins`). Attachments and Activity get their own sections, and `attach` is no longer described as feature-only — it has taken bugs and backlog items for some time. Verified both directions: every command file is listed, and every listed command exists and has a CLI dispatch. `promote-backlog` stays unlisted on purpose — it was removed in spec 023 and its doc survives only to redirect whoever still types it.

## 0.37.0 — 2026-08-19 08:49 — Björn Allvin

**Tags (spec-service 0.58.0, spec 027).** Per-project labels on backlog items and bugs — one vocabulary shared by both kinds, so a `regression` tag means the same thing wherever it appears in that project.

- **Manage:** `/awolve-spec:tags` lists a project's tags with usage split between backlog and bugs (read this before coining a new one — it is how you spot a near-duplicate). `/awolve-spec:tag-create`, `:tag-update`, `:tag-delete` cover the rest. Renaming keeps the tag on everything it is already applied to.
- **The nudge:** `tag-create` refuses a name close to one that already exists, prints the near-matches, and exits **2** — distinct from 1 for a genuine failure, so a script can tell "stop and look at these" apart from "this broke". `--force` creates it anyway. An exact match is a no-op that reports the existing tag, not an error. The skill tells Claude to show the suggestions rather than reach straight for `--force`.
- **Apply:** `--tags a,b` on `backlog-add` and `bug`; `--tags` (replace), `--add-tag T` / `--remove-tag T` (repeatable), and `--clear-tags` on `backlog-update` and `update-bug`. Tags must already exist — an unknown name fails with `tag_not_found` and close matches, because coining one is a separate, permission-gated act.
- **Filter:** `--tag TAG` on `backlog` and `bugs`, repeatable and OR-ed, matching slug or display name (`--tag "Needs UX"` and `--tag needs-ux` are the same filter), plus `--untagged`. As with `--assignee`, a tag filter forces the backlog into flat view: in tree view a matching child is only rendered under a surviving parent, so a filter would silently drop matches whose epic is not tagged.
- **Read:** tags appear in every list row and in `view-backlog` / `view-bug`.

Applying a tag needs only the right to edit the item, so a bug reporter can label their own report; creating and renaming tags needs the developer or admin role.

## 0.36.0 — 2026-08-14 16:42 — Björn Allvin

**Timing flags, and `promote-backlog` removed (spec-service 0.53.0, spec 023).**

- **Set timing:** `backlog-update` and `update-bug` gain `--start YYYY-MM-DD`, `--due YYYY-MM-DD`, `--estimate HOURS`, plus the valueless `--clear-start` / `--clear-due` / `--clear-estimate` (an explicit null is the only way to say "clear", same trick as `--unassign`). Validated client-side so a bad value fails fast instead of round-tripping a 400: real calendar dates only (`2026-02-30` is rejected), estimates 0–9999.99 with at most two decimals, and start never after due.
- **Filter:** `backlog --overdue` and `backlog --late-to-start`. Both are derived locally from the returned dates — the service deliberately exposes no overdue filter, because "today" belongs to whoever is looking. An item that is both is found by either flag, though the list labels it `(OVERDUE)`.
- **Read:** list rows and `view-backlog` / `view-bug` print the dates and estimate, with `(OVERDUE)` / `(late to start)` spelled out.
- **`promote-backlog` is removed.** It fails with directions rather than "unknown command", since it was the documented way to turn an item into a spec. The replacement is three commands that already exist: `create-feature`, `create-doc`, then `backlog-comment` to record the connection where a human will read it. `/awolve-spec:promote-backlog` now documents why.

The timing rules mirror `src/lib/timing.ts` in the service. That is two implementations of the same four-line comparison, and they must move together — noted in both files.

Requires spec-service 0.53.0.

## 0.35.0 — 2026-08-14 14:00 — Björn Allvin

**Backlog status `ready_for_testing` (spec-service 0.52.0).** `backlog-update … --status ready_for_testing` marks an item whose work is done but which nobody has verified. It sorts between `in_progress` and `completed` in the child histograms on `backlog` and `view-backlog`, and counts as active, so it stays visible in the default list rather than disappearing the way `completed` does.

The four hardcoded copies of the status list (client-side validator, its error message, and two histogram orderings) collapse into one `BACKLOG_STATUSES` constant next to `FEATURE_STATUSES` and `BUG_STATUSES`.

Requires spec-service 0.52.0 — earlier deployments reject the value with a 400.

## 0.34.0 — 2026-08-13 17:08 — Björn Allvin

**Assignment (spec-service 0.51.0).** Backlog items and bugs can carry an assignee, and the CLI can set, clear, and filter on it.

- **Set:** `backlog-update … --assignee <email>` / `--unassign`, `update-bug … --assignee <email>` / `--unassign`, and `backlog-add … --assignee <email>` to create with an owner. `--assignee` and `--unassign` are mutually exclusive; passing neither leaves the current assignee untouched.
- **Filter:** `backlog [project] --assignee <email>|--unassigned` and `bugs [project] --assignee <email>|--unassigned`. `--assignee` matches an email or a fragment of a display name (`--assignee bjorn` works). Omit the project id to sweep every configured project — that's how to answer "what's on my plate everywhere".
- **Read:** list rows show `· @Name`; `view-backlog` and `view-bug` print an `assignee` line that reads `(unassigned)` when nobody owns it.
- An assignee filter forces flat view on `backlog`. In tree view a matching child is only rendered under a surviving parent, so filtering by assignee silently dropped any match whose epic didn't also match — under-reporting what someone is carrying.
- Server rejections are translated instead of echoed: `assignee_not_found` → "they need to have signed in at least once", `assignee_no_access` → "grant access first, then assign".

**Fixed:** `backlog --status <x>` with no project id read the flag's *value* as the project name (the positional collector didn't skip flag values), so `backlog --status idea` looked for a project called "idea". Would have bitten constantly now that `backlog --assignee <email>` across all projects is a normal thing to type.

Requires spec-service 0.51.0 — assignee fields are absent until it's deployed.

## 0.33.1 — 2026-07-27 11:11 — Björn Allvin

**`/awolve-spec:update-plugins` now actually updates the plugin.** The command only ran `claude plugin marketplace update`, which refreshes the *catalog* of available versions but never moves the installed version pin — so the command reported success while the plugin kept running its old code. It now also runs `claude plugin update` for each installed plugin from the marketplace, and documents that `claude plugin install` no-ops on an already-installed plugin.

Why this matters: the plugin's `SessionStart` hook runs `specs-cli.py pull` via `${CLAUDE_PLUGIN_ROOT}`, which resolves to the *installed* plugin. A user stuck on a pre-0.19.0 pin therefore re-created in-tree `.remote` conflict sidecars on every single session start, silently, even after running the update command and `/reload-plugins`. Observed in the field on 2026-07-27: 16 sidecars regenerated across `clients/` and `operations/tools/` within seconds of each new session, surviving two cleanup passes. The "After the Update" section now also tells users to restart Claude Code, since hooks in already-running sessions keep resolving to the old plugin root.

## 0.33.0 — 2026-07-21 10:51 — Mattias Aspelund

**`feature-snapshot` subcommand.** New read-only command: `specs-cli.py feature-snapshot <project-id> <feature-name> [--json]` returns the feature's status plus, per document, its status and unresolved comment count — in a single service call (new `/api/features/lookup/snapshot` endpoint, spec service ≥ 0.50.0). Built for pollers that derive state from doc statuses: auth failure, unknown feature, and transport errors exit non-zero with distinct stderr messages. `--json` prints the raw response; without it, a compact table.

## 0.32.2 — 2026-07-19 17:59 — Mattias Aspelund

**External-user pass.** The plugin is used outside Awolve (StudyAlong; more orgs coming) — Awolve-internal conventions are now parentheticals, not prerequisites:

- Closure checklist and plan tasks say "the project's living docs" generically (at Awolve: SIGL files, `shared/` docs, taxonomy.md).
- "Client visibility" reframed as **portal visibility** — everything in the synced tree is visible to every portal user with project access, whoever they are.
- `req`: "the client's `_contacts.md`" → "the project's contact records".
- `infra`: the SIGL-header checklist is explicitly self-contained; the handbook path is marked Awolve-internal.
- `/cortex-update` / `/cortex-doctor-content` mentions marked Awolve-internal.

## 0.32.1 — 2026-07-19 17:46 — Mattias Aspelund

- **plan:** implementers flip the feature to `in_progress` at the first implementation commit — adopted as the standard flow (handbook development-lifecycle.md); gives the portal a live view of what's being built.

## 0.32.0 — 2026-07-19 17:10 — Mattias Aspelund

**Process feedback codified.** A month of session analysis showed the same corrections repeated across desk/atrium/cellum work; the recurring ones now live in the plugin:

- **skill:** "Closing a feature" checklist — docs match reality → shipped per the repo's ship cycle → statuses flipped (feature `completed`, bugs commented + resolved, comments resolved) → SIGL drift captured. Run proactively, not when asked.
- **skill:** "Keep specs current mid-build" — update spec docs the moment a decision lands; check off plan tasks as they complete.
- **skill:** client-visibility warning — everything under the synced specs tree (incl. `specs/shared/`) is client-visible on client projects; no internal-only material there.
- **plan:** tasks must include tests (unit + e2e where feasible) and explicit closing tasks for SIGL/taxonomy/doc updates; new "During implementation" section on keeping the plan current.
- **design:** open questions are written as selected decisions (reviewer comments on disagreement only).
- **req:** style guidance — name real users, quote interviews, describe the journey, state the target role for security scope.

## 0.28.0 — 2026-07-01 09:45 — Björn Allvin

**Run instances (spec-service 019).** A test now has multiple **runs** (executions) — re-run a regression weekly without resetting the last one.

- **runs:** `test exec-list <test-id>`, `test exec-start <test-id> [--label '..']`, `test exec-close <exec-id>`.
- `--execution <id>` on `coverage`, `result-record`, `reset-run`, `reset-tester` targets a specific run instance (default = the current run).
- `coverage` prints which run instance it's for.

Requires spec-service with the spec-019 endpoints deployed (the commands 404 until then).

## 0.27.0 — 2026-06-29 13:57 — Björn Allvin

**Re-test requests (spec-service 0.44.0).** The `test` group can flag a case for re-test during a UAT:

- `test retest <case-id> [--note '..']` — flag the whole case for re-test; emails every tester who recorded it and has an address.
- `test retest-clear <case-id>` — clear an open re-test request.
- `tester-add … --email <addr>` — store an email on a token tester so they can be notified.

Requires spec-service ≥ 0.44.0 deployed (the commands 404 until then).

## 0.26.0 — 2026-06-29 13:31 — Björn Allvin

**Test roles (spec-service 018).** The `test` group gained role management:

- **roles:** `role-add`, `role-list`, `role-rename`, `role-remove`, `role-seed` (copy project role templates into a run)
- **assignment:** `case-roles <case-id> <role-id,…>` (sets the case's roles; cardinality is the single-vs-"open" signal)
- **identity:** `role-identity-set <run-id> <role-id> --scope environment|tester|case --kind account|generated [--scope-ref ID] [--environment staging] [--account-ref <kv-label>] [--template 'cand+{run}-{n}@x']`
- **templates:** `role-template-add`, `role-template-list` (reusable per-project roles)
- `import-cases` matrices may carry a `roles` column (`;`-separated names) / JSON `roles`; `coverage` now prints a per-role breakdown.

Requires spec-service with the spec-018 endpoints deployed (the role commands 404 until then).

## 0.25.0 — 2026-06-26 14:42 — Björn Allvin

**`test reset-run` / `test reset-tester`.** Reset recorded results for a manual test run so it can be re-run from scratch — deletes results + evidence photos, re-starts the affected testers, and (whole-run) clears the sign-off. Both are destructive and require `--yes`:

- `specs-cli.py test reset-run <run-id> --yes` — whole run (all testers + sign-off).
- `specs-cli.py test reset-tester <run-id> <tester-id> --yes` — one tester only.

Requires spec-service ≥ 0.40.0 (the `POST /test-runs/:id/reset` endpoint).

## 0.24.0 — 2026-06-26 09:22 — Björn Allvin

**`test run-show <run-id> --json`.** Dumps the full run as a re-importable JSON matrix — section name, caseKey, title, whatYouDo, expected, prerequisite text, and derived prerequisiteKeys (the dep edges). This closes the round-trip loop with `import-cases`: export a run, edit the case text in bulk, and re-import without losing titles, structure, or prerequisite edges. (Used to rewrite all 111 Medvind UAT guided-flow cases into richer, bullet-based markdown.)

## 0.23.0 — 2026-06-25 22:20 — Björn Allvin

**Test-case `title` + richer `run-show`.** Cases gained a name distinct from the instruction (spec-service 0.35.0):

- `case-add` / `case-update` take `--title`; `import-cases` matrices carry a `title` (or `name`) column / JSON key.
- `run-show` now prints each case's **title** (falling back to the instruction) and its **prerequisites** (`↳ prereq: do first: … — …`).

## 0.22.0 — 2026-06-25 21:43 — Björn Allvin

**Full CLI parity with the Manual Test Runs API.** The `test` group now covers every API action, not just creation:

- **runs:** `run-delete` (was create/list/update/show only)
- **sections:** `section-update` (rename/reposition), `section-delete`, `section-reorder`
- **cases:** `case-update` (incl. the new `--prerequisite` / `--prereq-cases`), `case-delete`; `case-add` and `import-cases` now carry `prerequisite` + `prerequisiteKeys`
- **images:** `image-list`, `image-add` (multipart upload, `--caption` / `--target do|expect`), `image-update`, `image-delete`
- **testers:** `tester-list`, `tester-update` (`--revoke` / `--reissue`), `tester-delete`
- **results:** `result-record` (`--status` / `--comment` / `--bug`; you must be a tester on the run)

Run `specs-cli.py test` with no subcommand for the grouped command list.

## 0.21.0 — 2026-06-24 14:58 — Björn Allvin

**`test run-update` command.** Edit an existing test run from the CLI: `specs-cli.py test run-update <run-id> [--name ..] [--description ..] [--status draft|active|closed|archived] [--start YYYY-MM-DD] [--end YYYY-MM-DD]`. Covers the gap where the window/status could only be set at creation. Prints the updated run and its window.

## 0.20.0 — 2026-06-24 14:28 — Björn Allvin

**`test` CLI command group** (spec-service feature 015 — Manual Test Runs).

`specs-cli.py test <subcommand>` drives the new Manual Test Runs feature from the CLI — used to seed and inspect runs (e.g. importing the Medvind UAT matrix). Subcommands: `run-create`, `run-list`, `run-show`, `section-add`, `case-add`, `import-cases` (paste a section/case/what/expected matrix), `tester-add`, `coverage`, and `signoff`. Matrix parsing handles both tab- and comma-delimited input.

## 0.19.0 — 2026-06-24 09:15 — Björn Allvin

**Keep sync sidecars & build artifacts out of the synced tree** (spec-service feature 016).

`specs-cli.py pull` used to write conflict `.remote` sidecars and a `.specs-trash/` dir *inside* the OneDrive-synced specs tree. That tree is synced across 5+ machines, so every sidecar became fork-bait — OneDrive conflict-copied them with machine suffixes and peers re-uploaded after deletes, producing hundreds of junk files and wedging sync. All per-machine sync bookkeeping now lives in the per-machine cache (`~/Library/Caches/com.awolve.cortex/`, override `CORTEX_OFFLINE_CACHE`); the only files in the specs tree are canonical docs.

- **New module `conflict_store.py`** — out-of-tree staging keyed by `doc_id` (`<cache>/specs/conflicts/<doc_id>.remote` + `index.json`) and trash relocation (`<cache>/specs/trash/<project_id>/`). Self-contained (stdlib only), unit-tested.
- **`pull`** stages the remote side of a conflict in the cache (never beside your file), self-heals staged entries once a doc reconciles, relocates orphan trash to the cache, and migrates any legacy in-tree `.remote` sidecars into the store on first run. If the cache is unwritable it reports the conflict but never falls back to an in-tree write.
- **New `conflict` commands** — `conflicts [project] [--json]` to list, `conflict show|diff <doc>`, and `conflict resolve <doc> --theirs|--mine|--merged <file>` (clears the staged copy; surfaces "remote moved again" on a 409).
- **New `cleanup-synced-tree [--dry-run] [--include-venv]`** — purges legacy in-tree artifacts: `.remote`, OneDrive conflict copies, `.specs-trash/`, and (with `--include-venv`) `_gen/.venv/`. Canonical docs, `_gen/*.py`, and outputs are never matched (anchored classification, unit-tested against real accented machine names).
- The session-start `pull` hook is unchanged — frequent pulls are now harmless because nothing lands in the synced tree.

### Manual steps

1. Update the plugin: `/awolve-spec:update-plugins` then `/reload-plugins`.
2. The churn only fully stops once **all** machines update — until then `/cortex-doctor-content` flags any machine still depositing in-tree artifacts.
3. One-time purge of existing junk: run `specs-cli.py cleanup-synced-tree --dry-run` to preview, then (with peers' OneDrive paused, or server-side) run it for real. Single-machine deletion loses the race against peers' session-start pulls.

## 0.18.0 — 2026-06-23 09:54 — Björn Allvin

**Support the new `ready_for_retest` bug status.**

The spec service added a `ready_for_retest` status (between `in_progress` and `resolved`) for bugs whose fix is in and are waiting on the reporter/QA to verify. The CLI's status allowlist rejected it.

- `set-bug-status` now accepts `ready_for_retest`; added to the `BUG_STATUSES` allowlist, the usage text, and the `set-bug-status` / `spec` skill docs.

## 0.17.3 — 2026-06-20 19:49 — Björn Allvin

**Harden: `api_request` raises on unsupported `data` types instead of silently sending an empty body.**

The 0.17.2 bug was invisible because `api_request` quietly left `body_bytes=None` whenever `data` was neither `str` nor `dict` (e.g. pre-encoded bytes), sending an empty body that the server rejected with a confusing `400 "body is required"`.

- `api_request` now raises `TypeError` for any non-`None` `data` that isn't a `dict` or `str`, so a mistaken caller fails loudly at the source instead of producing an empty request.
- The two body-less POSTs (`promote-backlog`, `restore-backlog`) now pass `data=None` instead of `data=b""`, matching the helper's contract (`None` = no body).

## 0.17.2 — 2026-06-20 19:46 — Björn Allvin

**Fix: `backlog-comment` now actually sends the comment body.**

`add_backlog_comment` passed a pre-`json.dumps().encode()`'d **bytes** payload to `api_request`. That helper only attaches the request body + `Content-Type` when `data` is a `dict` or `str` — bytes matched neither branch, so the POST went out with an empty body and the server rejected it with `400 "body is required"`. The command had been broken since `backlog-comment` was introduced in 0.17.0.

- Pass `data={"body": body_text}` (a dict) so `api_request` serialises it and sets `Content-Type: application/json`, matching every other POST caller in the CLI.

## 0.17.1 — 2026-06-15 10:14 — Björn Allvin

**Fix: `view-bug` now shows the description, body fields, and screenshots.**

`view-bug` fetched only the project bug *list* (`/api/portal/projects/:p/bugs`), which returns a deliberately slim shape — no `description`, `steps`, `expected`, `actual`, or `environment` (those are omitted server-side because pasted screenshots can push a single bug body past 500 KB). It then read those fields off the slim row, so every bug rendered `(no description)` and any inline screenshot was invisible to the CLI — even when the portal clearly showed one.

- `view-bug` now follows up with the detail endpoint (`/api/portal/bugs/:id`) for the full record, mirroring how `view-backlog` already works. `--json` emits the full detail too.
- Inline base64 data-URI images (`![alt](data:image/png;base64,…)`) in `description`/`steps`/`expected`/`actual` are replaced with a compact `[📎 alt — inline png image, ~NNN KB — open portal to view]` marker, so the body stays readable and it's obvious a screenshot exists without dumping hundreds of KB of base64 to the terminal.
- `view-backlog` gets the same image-stripping treatment (it already fetched the full detail, but printed raw base64 if an item had a pasted screenshot).
- Falls back to metadata-only (with a stderr note) if the detail fetch fails.

## 0.17.0 — 2026-06-05 10:12 — Björn Allvin

**Feat: surface backlog descriptions + close the gap between CLI and backend.**

The CLI used to print backlog items as title + status only — no description, no comments, no way to read what a `#N` actually meant before implementing it. The backend had richer routes (`/backlog/:id/comments`, `/promote`, `/restore`, generic attachments) that were simply not wired into the CLI.

New subcommands:

- `view-backlog <project> <#N>` — full description, parent, children (for epics), and comments via `/api/portal/projects/:p/backlog/by-number/:n`
- `backlog-comment` / `backlog-comments` / `delete-backlog-comment` — mirror of bug-comment CRUD for backlog items
- `promote-backlog <project> <#N>` — promote a backlog item to a feature (server creates the feature, seeds a `spec.md` quick-spec, links the item)
- `restore-backlog <project> <uuid>` — restore a soft-deleted item (internal only)
- `delete-bug <project> <#N>` — soft-delete a bug (internal only)
- `list-attachments <feature|bug|backlog> <uuid>` — list attached files on any entity
- `download-attachment <id> <out-path>` — fetch a single attachment's bytes (the `pull` command is whole-project; this is the targeted variant)
- `delete-attachment <id>` — remove an attachment
- `attach <file> --bug <project> <#N>` / `--backlog <project> <#N>` — `attach` previously only targeted features; now it accepts bug and backlog targets too (the backend already supported `entityType: bug|backlog` on `/api/portal/attachments`)

Extended:

- `backlog-update --epic true|false` — flip the epic flag on an existing item (server-side constraints: epics must be top-level, can't toggle if the item has children, can't demote-with-children)

Backwards-compatible: every existing command behaves identically. Slash commands added for each new subcommand.

## 0.16.7 — 2026-05-28 14:58 — Björn Allvin

**Fix: `find_project_root()` now works from inside symlinked trees.**

`config.find_project_root()` previously started from `os.getcwd()`, which on macOS returns the symlink-resolved path. When cwd was inside a symlinked tree like Cortex's `awolve-context/` (which points into SharePoint), walking up never crossed back into the actual repo where `.claude/specs.md` lives — so `read_config()` returned `None` and every `specs-cli.py` invocation failed silently with `'NoneType' object has no attribute 'get'`.

Patch tries `$PWD` (shell-tracked, preserves symlinks) before falling back to `os.getcwd()`. Both starts are walked, so behavior is unchanged when `$PWD` is unset, missing, or already resolved.

## 0.16.6 — 2026-05-16 23:02 — Björn Allvin

**Fix (specs-plugin bug #2, Option 2): skip push + writeback when body content hasn't changed.**

`push()` now hashes the (frontmatter-stripped) body and compares to the frontmatter's `last_synced_hash`. If they match, the server already has this exact content — return early, no HTTP call, no `atomic_write` rewrite. Every Edit on a spec file no longer guarantees a OneDrive-visible filesystem event; only Edits that actually change body content do.

Why this matters: the unconditional writeback was a major source of OneDrive `.remote` conflict copies on collaboratively-edited specs (14 on `studyalong-genai/033-vikariehantering`, 12 on `037-utbetalningsregler` in the May audit). This patch addresses Pattern A (same-machine churn from multi-Edit Claude tasks or formatter-style rewrites). Pattern B (cross-machine concurrent edits) remains — if `.remote` files keep appearing on the active specs after a week, escalate to Option 4 (auto-pull-and-rebase on 409) per the bug's recommended sequence.

Smoke-test: pushing an unchanged spec is now a true no-op (zero stdout, exit 0, mtime + inode unchanged).

## 0.16.5 — 2026-05-14 19:45 — Björn Allvin

**Fix (bug #12): add `set-title` so feature display titles can be edited without renaming the slug.**

New subcommand `set-title <feature-id> <text>` updates a feature's display title alone via `PATCH /api/features/lookup?id=...`. Mirrors the existing `set-description` shape. The backend route already supported title-only updates; this just closes the CLI gap that bug #12 flagged.

When to use which:
- `rename-feature` — slug *and* title change together (e.g. you got the slug wrong)
- `set-title` — slug is fine, just touch up the human-readable name (e.g. fix the every-word-capitalized output of the auto-derivation)
- `set-description` — short summary
- `set-status` — feature/document status

New slash command `/awolve-spec:set-title`. help.md + SKILL.md updated.

The bug's other concern — "rename-feature only updates slug, not display name" — was already addressed by v0.15.3 (sends title alongside name) + spec-service v0.22.x (accepts title on rename). Live-verified during this fix.

## 0.16.4 — 2026-05-14 19:28 — Björn Allvin

**Fix (paired with spec-service v0.25.2 / bug #16): clearer error when a local project isn't registered server-side.**

When `bug` or `backlog-add` hits a project that the spec service doesn't know about (e.g. it's in your local `projects.md` but was never bootstrapped), the server now returns `404 project_not_found` instead of a generic 500. The CLI surfaces this with a multi-line explanation pointing at `scripts/bootstrap-specs.py` and `GET /api/portal/projects` for the canonical list — so a Mattias-style "regardless of payload, it 500s" report won't recur.

Requires spec-service v0.25.2.

## 0.16.3 — 2026-05-13 22:36 — Björn Allvin

**Feature: edit and delete comments from the CLI, with full audit coverage.**

- New subcommand `edit-comment <comment-id> <body>` edits a spec-doc comment. Author-only on the server.
- New subcommand `delete-comment <comment-id>` deletes a spec-doc comment. Author-only, hard delete.
- New subcommand `edit-bug-comment <project> <#N> <comment-id> <body>` edits a bug comment. Author OR any internal user.
- New subcommand `delete-bug-comment <project> <#N> <comment-id>` deletes a bug comment. Author OR any internal user, hard delete.
- `bug-comments` listing now shows the comment UUID in brackets so users can copy it into edit/delete commands without going to the portal.
- New slash commands `/awolve-spec:edit-comment`, `/awolve-spec:delete-comment`, `/awolve-spec:edit-bug-comment`, `/awolve-spec:delete-bug-comment`. Delete commands instruct Claude to confirm with the user first.

Every body edit is now audited:
- Bug comments — `bug_comment.update` audit event (already existed; CLI just exposes it).
- Spec-doc comments — `comment.update` audit event. Previously body edits were silent on the doc side. **Requires spec-service v0.25.1**, which adds the audit event with a 100-char preview of the previous body in `metadata.previousBodyExcerpt`.

## 0.16.2 — 2026-05-13 22:02 — Björn Allvin

**Fix (bug #15): bugs can now be edited and commented on from the CLI.**

- New subcommand `update-bug <project> <bug-number> [--title T] [--description T] [--severity S]` patches title/description/severity on an existing bug. At least one flag required. Status changes still go via `set-bug-status` so the audit log gets a dedicated `status_change` event.
- New subcommand `bug-comment <project> <bug-number> <body>` adds a comment to a bug — for attaching commit SHAs, package versions, or rollout notes without rewriting the original report.
- New subcommand `bug-comments <project> <bug-number> [--json]` lists the comment thread (oldest-first), with author + author type + timestamp on each entry.
- New slash commands `/awolve-spec:update-bug`, `/awolve-spec:bug-comment`, `/awolve-spec:bug-comments`. Shapes mirror the existing `backlog-update` / `comment` / `comments` commands so the two flows feel consistent.
- SKILL.md reference table and `/awolve-spec:help` updated.

No spec-service version bump required — backend PATCH `/api/portal/bugs/:id` and POST `/api/portal/bugs/:id/comments` already exist.

## 0.16.1 — 2026-04-28 15:47 — Björn Allvin

**Fix (bug #14): backlog items can now be edited and deleted from the CLI.**

- New subcommand `backlog-update <project> <item> [--title T] [--description T] [--priority P] [--status S]` patches fields on an existing item. At least one flag required. Parent/epic changes still go via `backlog-set-parent`.
- New subcommand `backlog-delete <project> <item>` soft-deletes an item. If the item is an epic, the server cascades to all active children in one transaction. The portal already exposes both affordances; this closes the CLI gap.
- New slash commands `/awolve-spec:backlog-update` and `/awolve-spec:backlog-delete`. The delete command instructs Claude to confirm with the user before calling — destructive and visible in the audit log.
- SKILL.md reference table updated.

## 0.16.0 — 2026-04-22 17:05 — Björn Allvin

**Feature (spec 013): backlog hierarchy + filters + epic flag.**

- `backlog-add` accepts `--parent <id-or-#N>` to create the item as a child of an existing epic, and `--epic` to create the item as an empty epic placeholder. Mutually exclusive.
- New subcommand `backlog-set-parent <project> <item> <parent|none>` reparents an item; `none` clears the parent. Wraps the existing PATCH endpoint.
- New slash command `/awolve-spec:backlog-set-parent`.
- `backlog` list gains `--epics` (filter to `isEpic = true`), `--flat`, `--status`, `--priority`. Default is now a tree view with epic head + indented children. Epic rows are prefixed with `[EPIC]` and show a child-status histogram inline; empty epics show `· (no items yet)`.
- All numeric `#N` references resolve server-side and report a clear error when the parent isn't an epic (`parent_not_an_epic`), still has its own children (`epic_has_children`), etc.
- SKILL.md gains a "Backlog hierarchy" section guiding Claude to propose an epic when the user is adding multiple related items in one session.

Requires spec-service v0.25.0 (adds `is_epic` column + parent validation).

## 0.15.3 — 2026-04-16 08:13 — Björn Allvin

- **Fix (bug #9): set-status refuses ambiguous bare feature names.** When a feature name like `001-base-infrastructure` exists in multiple projects, `set-status` previously silently updated the first match — wrong project, no warning. Now collects all matches first and errors with: `feature name '...' exists in multiple projects: ..., ... — use <project>/<feature> form`. The qualified form (`project/feature-name`) was already supported and continues to work.
- **Fix (bug #6): rename-feature now updates the title field.** Previously only patched `name` (slug), leaving the portal showing the old human-readable title. Now derives a title from the new slug (strip numeric prefix, title-case) and sends both `name` and `title` in the PATCH. Pass `--title "Custom Title"` to override the derivation.
- **Fix (bug #8): attach replaces existing attachment with the same filename.** Previously re-uploading the same file created a duplicate row. Now checks existing attachments for the feature, and if one with the same filename exists, deletes it before uploading the replacement. Best-effort — if the check fails, upload still proceeds (may still duplicate).

## 0.15.2 — 2026-04-15 00:11 — Björn Allvin

- New subcommand `set-bug-status <project-id> <bug-number> <status>` — change a bug's status from the CLI. Previously the only way to close a resolved bug was via the portal UI or a manual PATCH to the API.
- New slash command `/awolve-spec:set-bug-status`.
- SKILL.md reference table updated.

## 0.15.1 — 2026-04-15 00:06 — Björn Allvin

- New subcommand `view-bug <project-id> <bug-number> [--json]` — fetch full bug details (description, severity, repro). Previously there was no way to read a bug's body without opening the portal or curling the API.
- New slash command `/awolve-spec:view-bug` — Claude-facing wrapper.
- SKILL.md now includes a full `specs-cli.py` subcommand reference so Claude doesn't have to grep the script source to discover the command surface. Also documents two sharp edges: `create-feature` rejects numeric prefixes (service auto-numbers), and `--json` is available on several list commands.

## 0.15.0 — 2026-04-13 12:26 — Björn Allvin

**Feature shortDescription from the CLI.** Companion to spec-service v0.21.1 which fixed the PATCH route.

- `create-feature` learned `--description "<text>"` — sets the feature's shortDescription immediately after creation (via a follow-up PATCH to `/api/features/lookup`, since the POST endpoint doesn't accept the field yet).
- New subcommand `set-description <feature-id> <text>` — update or clear an existing feature's shortDescription. Pass `""` to clear.
- New slash command `/awolve-spec:set-description` — Claude-facing wrapper.
- Requires spec-service v0.21.1 or later (earlier versions silently drop `short_description` on the lookup PATCH).

## 0.14.3 — 2026-04-13 09:18 — Björn Allvin
- `create-feature` now sends the spec number explicitly to the service as `number` in the POST body, derived from the folder name prefix. The service also accepts the prefix implicitly, but sending it explicitly keeps CLI and service consistent when the name already has a number.
- Requires spec-service v0.20.0 or later (earlier versions ignore the `number` field).

## 0.14.2 — 2026-04-12 23:00 — Björn Allvin

- **New slash command `/awolve-spec:update-plugins`** — refreshes the `awolve-open-claude-plugins` marketplace and prompts the user to run `/reload-plugins`. Counterpart to `/update-awolve-plugins` (which covers `awolve-marketplace`). `/cortex-update` runs both.

## 0.14.1 — 2026-04-12 21:45 — Björn Allvin

- **`specs log --all`** — query the audit feed across every configured project, merged and sorted by time. Events get a project-id prefix so the output stays legible. Makes "what happened yesterday" answerable without picking a project.
  ```bash
  specs log --all --since 1d
  specs log --all --since 7d --author bjorn.allvin@awolve.ai
  specs log --all --since-last-visit --mark-read   # advances cursor per project
  ```
  Works alongside the per-project form — pass either a project id or `--all`, not both.
- **New slash command `/awolve-spec:log`** — Claude-facing interface to the CLI that maps natural-language questions ("what happened yesterday", "did Michael do anything today", "any new bugs this week") to the right flags, runs the command, and summarizes the output with grouped bullet points per project. Advances the visit cursor when appropriate.

## 0.14.0 — 2026-04-12 02:02 — Björn Allvin

**Robust pull + `specs log` command** (spec 010 phases 3b + 4, plugin side). Companion to spec-service v0.18.0 which shipped the `/changes` and `/history` endpoints.

### Pull robustness

- **Atomic writes** — every file write (.md docs and binary attachments) goes through a tempfile → fsync → os.replace. A crash mid-write can never leave a half-written file in your specs folder.
- **HTTP retries** — `api_request()` now retries transient failures:
  - GET: 3 attempts for 502/503/504 and `ConnectionError`, exponential backoff (0.5s → 1s → 2s) with ±25% jitter.
  - Mutating methods (PUT/POST/PATCH/DELETE): 1 retry for `ConnectionError` only, and only if the error happened before the request was sent. Never retry on HTTPError — we trust any status the server actually returned.
  - 401 and 409 are never retried (they're semantic signals).
- **Drift detection via `last_synced_hash`** — every synced file now carries a `last_synced_hash` frontmatter field recording the body hash the client last saw from the server. On subsequent pulls, if the local hash differs from `last_synced_hash` AND the remote hash has also changed, the pull writes the remote content to `<file>.remote` and leaves the local file untouched. The pull summary reports conflicts so you can review and reconcile them manually.
- **`push()` sets `last_synced_hash`** after a successful push so the new value is consistent — a subsequent pull will treat the just-pushed version as "clean".
- **Deletion handling** — when a local file's `spec_doc_id` isn't in the remote manifest (feature or document was deleted in the portal), `pull` moves the local file into `.specs-trash/YYYY-MM-DD/<relative-path>` by default. Three flags control this:
  - `pull --prune` — permanently delete instead of trashing
  - `pull --keep` — leave orphans alone (previous default behavior)
  - `pull` (default) — trash, recoverable
  Collisions in the trash get a numeric suffix so nothing is ever overwritten.

### State file

- New per-project state file at `.claude/specs.state.json` tracking sync and visit cursors across pulls. Shape:
  ```json
  {
    "version": 1,
    "projects": {
      "spec-service": {
        "last_sync_cursor": "01HXX...",
        "last_visit_cursor": "01HXX...",
        "last_full_sync": "2026-04-12T00:00:15Z",
        "last_pulled_at": "2026-04-12T00:00:15Z"
      }
    }
  }
  ```
- Written atomically after every pull and every `log --mark-read`. Add to `.gitignore` — it's per-clone state.

### `specs log` — new command

Stream audit events from the spec service for a project:

```bash
specs log <project>                          # 50 most recent events (desc)
specs log <project> --since 7d               # last 7 days
specs log <project> --since 2026-04-01       # since absolute date
specs log <project> --author bjorn@awolve.ai # filter by actor
specs log <project> --entity feature         # filter by entity type
specs log <project> --limit 200              # up to 1000
specs log <project> --json                   # machine-readable
specs log <project> --since-last-visit       # "what happened since I last looked"
specs log <project> --since-last-visit --mark-read  # advance the visit cursor
```

Output is colored by entity type (feature / doc / version / comment / review / bug / etc.), grouped by day, and shows actor + relative time. `--since-last-visit` reads the project's `last_visit_cursor` from the state file; `--mark-read` advances it to the newest event shown. Re-running the same command with `--mark-read` after a clean read shows "(no new events since your last visit)".

### Known soft limits

- `specs log --since <duration>` is a client-side filter applied after the server returns the window. The underlying endpoint is cursor-based (ULID), not timestamp-based, so the duration filter is a display convenience — for very old windows you'll need to paginate via `--limit`.
- `specs log --since-last-visit` relies on the state file's `last_visit_cursor`. First run with an empty state file returns everything the server has — expected, since "last visit" is undefined.

### Requires

- spec-service v0.18.0 or later. Older versions return the manifest without a `cursor` field, which the plugin tolerates but deletion detection + delta sync fall back to "full manifest every time".
## 0.13.0 — 2026-04-10 15:55 — Björn Allvin
- **Binary attachments**. Completes the filesystem-sync half of the spec-service file upload feature (service side shipped in spec-service 0.13.0).
  - `pull` now also downloads feature attachments to the local feature folder alongside .md docs. Deduped by `(filename, size)` — re-downloads on size mismatch, skips otherwise.
  - New `attach` command and `/awolve-spec:attach` slash command for uploading a local binary file (image, PDF, Excel, etc.) to a feature. Feature is inferred from the file path if not specified explicitly.
  - Multipart upload built inline (no third-party deps) so the CLI stays stdlib-only.
- Requires spec-service v0.13.0 or later (earlier versions will reject the attachment API calls).

## 0.10.9 — 2026-04-02 22:54 — Björn Allvin
- UX: API key login reads from clipboard (`--from-clipboard`) — copy key, run command, done
- Validates key starts with `sk_` before calling service
- Clears clipboard after successful login

## 0.10.8 — 2026-04-02 22:37 — Björn Allvin
- Fix: API key login supports `SPECS_API_KEY` env var — works in Claude Code `!` commands where getpass fails
- Falls back gracefully with instructions if interactive input unavailable

## 0.10.7 — 2026-04-02 22:34 — Björn Allvin
- Fix: `/specs-login` removes Bash from allowed-tools so it must ask auth method first

## 0.10.6 — 2026-04-02 22:30 — Björn Allvin
- Fix: `/specs-login` now forces auth method question — cannot be skipped or assumed
- Docs: added update command to README and SKILL.md
- Docs: updated README with full command list and current setup flow

## 0.10.5 — 2026-04-02 22:16 — Björn Allvin
- UX: `/specs-login` now asks user to choose auth method (Azure CLI or API key) before proceeding

## 0.10.4 — 2026-04-02 22:11 — Björn Allvin
- Security: API key login now uses `getpass` (hidden prompt) — key never appears in args or conversation
- Login verifies key against service before saving
- Command instructs user to run via `!` prefix so key stays in their terminal

## 0.10.3 — 2026-04-02 19:08 — Björn Allvin
- Fix: create-feature now sends required `title` and `contextPath` to API (was failing with 400)
- Fix: create-doc now sends required `content` to API (was failing with 400)
- Fix: list-features reads `documentCount` instead of missing `documents` array
- Fix: frontmatter parsing tolerates BOM, `\r\n` line endings, and trailing whitespace
- Fix: push strips any leaked/double frontmatter from body before sending
- Fix: render_frontmatter normalizes body join to prevent double-newline compounding
- Refactor: create_backlog_item passes dict instead of pre-serialized JSON string

## 0.10.2 — 2026-04-01 21:57 — Björn Allvin
- Fix: specs-pull updates local frontmatter (spec_version, feature_status, doc_status) when content matches but metadata has drifted — prevents stale base_version causing false 409 conflicts on push

## 0.10.1 — 2026-03-31 12:02 — Björn Allvin
- Align marketplace and plugin versions

## 0.10.0 — 2026-03-31 11:47 — Björn Allvin
- Feature and document management commands (create, rename, delete features and documents)

## 0.9.1 — 2026-03-31 13:56 — Björn Allvin
- Fix: remove explicit hooks reference — auto-discovered by convention

## 0.9.0 — 2026-03-31 13:52 — Björn Allvin
- Phased spec commands: `/spec requirements`, `/spec design`, `/spec infra`, `/spec plan`

## 0.8.1 — 2026-03-29 13:23 — Björn Allvin
- Fix: register hooks in plugin manifest
