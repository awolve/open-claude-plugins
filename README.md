# Awolve Signum Plugin

Claude Code plugin for spec-driven development with [Awolve Signum](https://signum.awolve.ai).

**Invited to a Signum project from outside Awolve?** Start with [docs/getting-started.md](docs/getting-started.md): portal sign-in, API key, install, project config and day-to-day use, written so Claude Code can walk you through it.

## What it does

- **Auto-pulls** latest spec files when you start a Claude Code session
- **Auto-pushes** spec changes when you edit a spec file
- Keeps local spec files in sync so Claude Code always has the latest context

## Install

Run these as slash commands inside Claude Code:

```
/plugin marketplace add awolve/open-claude-plugins
/plugin install awolve-signum@awolve-open-claude-plugins
/reload-plugins
```

## Moving from awolve-spec

`awolve-signum` is the same plugin under its new name. `awolve-spec` stays in the marketplace so existing installs keep working.

- Install `awolve-signum` as above and reload. Login and `.claude/specs.md` are shared, so there is nothing to set up again.
- With both enabled, `awolve-spec`'s sync hooks do nothing, so each spec edit is pushed once. Its commands keep working under `/awolve-spec:` until you remove it.
- `awolve-spec` will be retired later. Until then, nothing changes for installs that keep it.

## Update

```
/plugin marketplace update awolve-open-claude-plugins
```

## Setup

1. **Login** — run `/awolve-signum:login` in Claude Code (Azure CLI or API key)
2. **Configure project** — create `.claude/specs.md` (shared) or `.claude/specs.local.md` (personal override):

```yaml
---
service_url: https://signum.awolve.ai
projects:
  - id: my-project
    path: ./specs
---
```

3. **Done** — specs will sync automatically on each session

## Commands

Run `/awolve-signum:help` for the full list, or see below:

### Setup & Sync

| Command | Description |
|---------|-------------|
| `/awolve-signum:login` | Authenticate (Azure CLI or API key) |
| `/awolve-signum:projects` | List the projects you can reach, with the id other commands take |
| `/awolve-signum:status` | Show sync status and auth info |
| `/awolve-signum:pull` | Pull latest spec files |

### Spec Writing

| Command | Description |
|---------|-------------|
| `/awolve-signum:req` | Write requirements.md — what to build and why |
| `/awolve-signum:design` | Write design.md — how to build it |
| `/awolve-signum:plan` | Write plan.md — implementation approach and task breakdown |
| `/awolve-signum:infra` | Enrich design.md with infrastructure specifications |
| `/awolve-signum:retro` | Document work after the fact from what was built |

### Features & Documents

| Command | Description |
|---------|-------------|
| `/awolve-signum:list-features` | List features in a project, or the ones someone is responsible for |
| `/awolve-signum:set-responsible` | Set or clear the person responsible for a feature |
| `/awolve-signum:feature-tags` | Add, remove or replace the tags on a feature |
| `/awolve-signum:create-feature` | Create a new feature |
| `/awolve-signum:rename-feature` | Rename a feature |
| `/awolve-signum:delete-feature` | Delete a feature and all its documents |
| `/awolve-signum:create-doc` | Add a document to an existing feature |
| `/awolve-signum:rename-doc` | Rename a document |
| `/awolve-signum:delete-doc` | Delete a document |
| `/awolve-signum:set-status` | Change feature or document status |

### Backlog & Bugs

| Command | Description |
|---------|-------------|
| `/awolve-signum:backlog` | List backlog items |
| `/awolve-signum:backlog-add` | Add a new idea or feature request (`--epic E<n>` files it under an epic) |
| `/awolve-signum:epics` | List a project's epics |
| `/awolve-signum:epic-create` | Create an epic |
| `/awolve-signum:epic-set` | Put a feature or an item under an epic |
| `/awolve-signum:epic-promote` | Turn an item with sub-items into an epic |
| `/awolve-signum:phase` | Show the current phase(s); `phase-add`, `phase-update`, `phase-delete` manage them |
| `/awolve-signum:milestones` | List deadlines and dates; `milestone-create`, `-update`, `-delete` manage them |
| `/awolve-signum:milestone-add` | Put items in a deadline (single items, or an epic's or feature's open items) |
| `/awolve-signum:programmes` | List programmes, projects that hold member projects; `programme <id>` shows where one stands |
| `/awolve-signum:project-kind` | Make a project a programme; `programme-add` / `programme-remove` manage its members |
| `/awolve-signum:milestone-link` | Link a programme deadline to a member deadline; `milestone-unlink` removes it |
| `/awolve-signum:bugs` | List open bugs |
| `/awolve-signum:bug-report` | Bug SLA report for a period: new bugs, time to handled, fixed and done |
| `/awolve-signum:my-daily` | What was assigned to you recently, across all your projects (the daily mail's list) |
| `/awolve-signum:my-weekly` | Everything open assigned to you, across all your projects (the weekly mail's list) |
| `/awolve-signum:my-work` | Your own order of work across projects (or a person's), with the Now on top when one is set |
| `/awolve-signum:order-move` | Move one item or feature in that order: into the Now, to the top, or after another |
| `/awolve-signum:bug` | Report a new bug |
| `/awolve-signum:edit-backlog-comment` | Edit your own comment on a backlog item |
| `/awolve-signum:edit-bug-comment` | Edit your own comment on a bug |
| `/awolve-signum:tags` | List a project's tags and how many items and features use each |
| `/awolve-signum:tag-create` | Create a tag (warns when a similar one exists) |

### Prototypes

| Command | Description |
|---------|-------------|
| `/awolve-signum:prototype` | Push a prototype folder as a new version (`push`), get a version back to change it (`pull`), list a project's prototypes (`list`), read open review comments with their screenshots (`comments --open`), and reply (`reply`) |

### Visuals

| Command | Description |
|---------|-------------|
| `/awolve-signum:visual` | Create a Visual — a static HTML page reviewed with boxes and arrows (formerly a mockup) — in a feature or with no feature (`create`), set its title and description (`describe`), set its status (`status`), move it (`move`), link it to items and epics (`link`, `unlink`), and list a project's Visuals (`list`) |

### Feedback users

| Command | Description |
|---------|-------------|
| `/awolve-signum:feedback-users` | List a project's feedback users (write-only credentials for in-app feedback widgets) |
| `/awolve-signum:feedback-user-create` | Create one; `feedback-user-update` / `feedback-user-delete` manage it |
| `/awolve-signum:feedback-key-create` | Mint its key, shown once; `feedback-key-revoke` is the kill switch |

## How it works

- **SessionStart hook** — pulls latest specs from the service, writes them to configured paths with version metadata in YAML frontmatter. The pull runs in its own process, so the session does not wait for it: a pull longer than 3 seconds finishes in the background
- **PostToolUse hook** — detects edits to spec files, pushes changes as new versions with optimistic locking (409 on conflict)
- **Sweep (Bash and Stop)** — a spec changed by a Bash command or a script is found by mtime under the configured paths and pushed the same way, at the latest when the turn ends
- **Personal drafts** — `specs-cli.py draft create <spec-file> <copy>` links a private copy outside the synced folder to a draft only you see in Signum; every save of the copy updates it, until you send it as a suggestion, publish it or discard it (`draft --help`)
- **No dependencies** — pure Python 3 stdlib, works everywhere
