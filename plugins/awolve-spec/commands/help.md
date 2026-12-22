---
description: Show available awolve-spec commands and what they do
---

# /awolve-spec:help

Show a quick reference of all available awolve-spec commands.

## Instructions

Print the following command reference. Do NOT run any scripts — just display this information.

### Setup & Sync
| Command | Description |
|---------|-------------|
| `/awolve-spec:login` | Authenticate with Signum (Azure CLI or API key) |
| `/awolve-spec:status` | Show sync status and authentication info |
| `/awolve-spec:pull` | Pull latest spec files from the service |
| `/awolve-spec:conflicts` | List spec-sync conflicts staged out-of-tree (per-machine cache) |
| `/awolve-spec:cleanup-synced-tree` | Purge legacy in-tree sync/build artifacts from the synced specs tree |
| `/awolve-spec:update-plugins` | Refresh the marketplace and reload the session |
| `/awolve-spec:help` | Show this reference |

### Spec Writing
| Command | Description |
|---------|-------------|
| `/awolve-spec:req` | Write requirements.md — what to build and why |
| `/awolve-spec:design` | Write design.md — how to build it |
| `/awolve-spec:plan` | Write plan.md — implementation approach and task breakdown |
| `/awolve-spec:infra` | Enrich design.md with infrastructure specifications |
| `/awolve-spec:retro` | Document work after the fact from what was built |

### Features & Documents
| Command | Description |
|---------|-------------|
| `/awolve-spec:list-features` | List features in a project, or the ones someone is responsible for (`--mine`, `--responsible`, `--unassigned`) |
| `/awolve-spec:create-feature` | Create a new feature |
| `/awolve-spec:rename-feature` | Rename a feature |
| `/awolve-spec:delete-feature` | Delete a feature and all its documents |
| `/awolve-spec:create-doc` | Add a document to an existing feature |
| `/awolve-spec:rename-doc` | Rename a document |
| `/awolve-spec:delete-doc` | Delete a document |
| `/awolve-spec:set-status` | Change the status of a feature or document |
| `/awolve-spec:set-description` | Set or clear a feature's short description |
| `/awolve-spec:set-title` | Update a feature's display title without renaming the slug |
| `/awolve-spec:set-responsible` | Set or clear the person responsible for a feature |
| `/awolve-spec:feature-tags` | Add, remove or replace the tags on a feature |

### Backlog & Bugs
| Command | Description |
|---------|-------------|
| `/awolve-spec:backlog` | List backlog items for a project (filterable by assignee and tag) |
| `/awolve-spec:backlog-add` | Add a new idea or feature request to the backlog |
| `/awolve-spec:view-backlog` | Show full details of a single backlog item |
| `/awolve-spec:backlog-update` | Update an item's title, description, priority, status, assignee, tags, feature link, deadline, or deployment info |
| `/awolve-spec:backlog-set-parent` | Make an item a sub-item of a top-level item, or clear its parent |
| `/awolve-spec:epics` | List a project's epics (E1, E2, …) with status, owner, counts and due date |
| `/awolve-spec:epic-create` | Create an epic |
| `/awolve-spec:epic-set` | Put a feature or an item under an epic (or none) |
| `/awolve-spec:epic-promote` | Turn an item with sub-items into an epic (shows the plan first) |
| `/awolve-spec:phase` | Show the current phase(s); `--all` lists every phase |
| `/awolve-spec:phase-add` | Add a phase (name, dates, optional colour; phases may overlap) |
| `/awolve-spec:phase-update` | Change a phase's name, dates or colour |
| `/awolve-spec:phase-delete` | Delete a phase |
| `/awolve-spec:milestones` | List deadlines and dates with progress and overdue |
| `/awolve-spec:milestone-create` | Create a deadline (holds items) or a date (holds none) |
| `/awolve-spec:milestone-update` | Change a milestone's name, date, kind or description |
| `/awolve-spec:milestone-delete` | Delete a milestone; a deadline's items go back to Unplanned |
| `/awolve-spec:milestone-add` | Plan an epic or a feature into a deadline (its items follow), or put items in one |
| `/awolve-spec:projects` | List the projects you can reach, with the id other commands take |
| `/awolve-spec:programmes` | List programmes: projects that hold member projects (internal users only) |
| `/awolve-spec:programme` | Where a programme stands: members, current phases, milestones with linked progress |
| `/awolve-spec:project-kind` | Make a project a programme, or a programme a project |
| `/awolve-spec:programme-add` | Add a member project to a programme; `programme-remove` takes one out |
| `/awolve-spec:milestone-link` | Link a programme deadline to a member deadline; `milestone-unlink` removes it |
| `/awolve-spec:backlog-depend` | Make an item wait for another (sets it Blocked) |
| `/awolve-spec:backlog-undepend` | Remove a dependency (restores the previous status) |
| `/awolve-spec:backlog-delete` | Soft-delete a backlog item (cascades to children) |
| `/awolve-spec:restore-backlog` | Restore a soft-deleted backlog item (internal users only) |
| `/awolve-spec:backlog-comments` | List comments on a backlog item |
| `/awolve-spec:backlog-comment` | Add a comment to a backlog item |
| `/awolve-spec:edit-backlog-comment` | Edit a backlog comment (author only) |
| `/awolve-spec:delete-backlog-comment` | Delete a backlog comment (author only) |
| `/awolve-spec:bugs` | List open bugs (filterable by assignee and tag) |
| `/awolve-spec:bug-report` | Bug SLA report for a period: new bugs, time to handled, fixed and done |
| `/awolve-spec:my-daily` | What was assigned to you recently, across all your projects (the daily mail's list) |
| `/awolve-spec:my-weekly` | Everything open assigned to you, across all your projects (the weekly mail's list) |
| `/awolve-spec:my-work` | Your own order of work across projects (or a person's), with the Now on top when one is set |
| `/awolve-spec:order-move` | Move one item or feature in that order: into the Now, to the top, or after another |
| `/awolve-spec:bug` | Report a new bug |
| `/awolve-spec:view-bug` | Show full details of a single bug (`--images` saves its screenshots) |
| `/awolve-spec:update-bug` | Edit a bug's title, description, severity, assignee, tags, deployment info, or epic |
| `/awolve-spec:set-bug-status` | Change a bug's status |
| `/awolve-spec:delete-bug` | Soft-delete a bug (internal users only) |
| `/awolve-spec:bug-comments` | List comments on a bug |
| `/awolve-spec:bug-comment` | Add a comment to a bug |
| `/awolve-spec:edit-bug-comment` | Edit a bug comment (author only) |
| `/awolve-spec:delete-bug-comment` | Delete a bug comment (author only) |
| `/awolve-spec:items` | List items of every kind in one number series, with kind and shared status (newer Signum servers) |
| `/awolve-spec:item` | Show one item of any kind; a bug shows its bug number beside its item number |
| `/awolve-spec:item-kind` | Change an item's kind — implementation, bug, activity (internal users only) |
| `/awolve-spec:edit-comment` | Edit a spec-doc comment (author only) |
| `/awolve-spec:delete-comment` | Delete a spec-doc comment (author only) |


### Feedback users (in-app feedback widgets)
| Command | Description |
|---------|-------------|
| `/awolve-spec:feedback-users` | List a project's feedback users — write-only credentials an app's backend holds so its users can file bugs and ideas |
| `/awolve-spec:feedback-user-create` | Create a feedback user on a project |
| `/awolve-spec:feedback-user-update` | Rename it, or set its origin allowlist and rate limits |
| `/awolve-spec:feedback-user-delete` | Delete it and revoke every key; its reports stay |
| `/awolve-spec:feedback-key-create` | Mint a key (shown once) for the app's backend secret store |
| `/awolve-spec:feedback-key-revoke` | Revoke one key — the kill switch |
### Attachments
| Command | Description |
|---------|-------------|
| `/awolve-spec:attach` | Upload a binary file to a feature, bug, or backlog item |
| `/awolve-spec:list-attachments` | List attachments on a feature, bug, or backlog item |
| `/awolve-spec:download-attachment` | Download an attachment by id |
| `/awolve-spec:delete-attachment` | Delete an attachment by id |

### Prototypes
| Command | Description |
|---------|-------------|
| `/awolve-spec:prototype` | Push a prototype folder as a new version; pull a version back to a folder; list prototypes; read open review comments with screenshots; reply |

### Visuals
| Command | Description |
|---------|-------------|
| `/awolve-spec:visual` | Create a Visual (static HTML reviewed with boxes and arrows) in a feature or with no feature; set its title and description (`describe`); set its status; move it; link it to items and epics; list a project's Visuals |

### Activity
| Command | Description |
|---------|-------------|
| `/awolve-spec:log` | Recent audit activity — what happened since your last visit |

### Tags
| Command | Description |
|---------|-------------|
| `/awolve-spec:tags` | List a project's tags and how many items wear each one |
| `/awolve-spec:tag-create` | Create a tag (nudges you toward an existing one when close) |
| `/awolve-spec:tag-update` | Rename, recolour, or re-describe a tag |
| `/awolve-spec:tag-delete` | Delete a tag, optionally detaching it from every item |

Tags are per-project labels shared by backlog items and bugs. Applying one needs only the right to edit the item; creating and renaming them needs the developer or admin role.

### Skill
| Skill | Description |
|-------|-------------|
| `/awolve-spec:spec` | General spec skill — triggers on spec-related questions |

Offer to run any command the user is interested in.
