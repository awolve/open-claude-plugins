---
description: Write plan.md for a feature — implementation approach and task breakdown
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion]
argument-hint: [project/feature-name]
---

# /awolve-signum:plan

Write `plan.md` for a feature. Covers the implementation approach, sequencing, task breakdown, and dependencies. Use this when the feature is complex enough to need a structured implementation plan.

## Instructions

### 1. Resolve project and feature

The user's argument "$ARGUMENTS" may contain a project name, feature name, or both.

Find the feature folder. It must have a `design.md` — if it doesn't, tell the user to run `/awolve-signum:design` first.

### 2. Read existing context

Read all existing spec files in the feature folder:
- `requirements.md` (if present) — what needs to be built
- `design.md` (required) — how it will be built

### 3. Write plan.md

Create `${SPEC_DIR}/{NNN}-{feature-name}/plan.md`:

```markdown
# {Feature Name} — Plan

## Approach

[Brief implementation strategy — what order, why that order, key sequencing decisions. 2-4 sentences.]

## Tasks

- [ ] 1. [Phase or major component]
  - [ ] 1.1 [Specific task]
    - Files: [files to create/modify]
  - [ ] 1.2 [Specific task]
    - Files: [files to create/modify]

- [ ] 2. [Next phase]
  - [ ] 2.1 [Task]
  ...

## Dependencies

- [External dependencies to install]
- [APIs or services to set up]
- [Other teams or repos involved]
```

**Task guidelines:**
- Each leaf task should be a few hours of work at most
- Tasks should produce testable results
- Include file paths for clarity
- Order tasks so each builds on the previous
- Include tests in the plan — unit tests for pure logic, e2e where feasible; testing is a task, not an afterthought
- Where the feature touches infrastructure or shared project knowledge, add explicit closing tasks for the project's living documents so they aren't dropped at the end (at Awolve: "update SIGL", "update taxonomy.md"; other orgs: whatever architecture/domain docs the project keeps)

Adapt the template — if dependencies aren't relevant, skip that section. If phases don't make sense for this feature, use a flat task list.

### 4. Register and push

If the document is new (no spec_doc_id frontmatter), register it:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" create-doc <project-id> <feature-name> plan.md
```

Then re-read the file to pick up the sync frontmatter. The PostToolUse hook handles pushes from here.

If the file already has sync frontmatter, the PostToolUse hook handles the push automatically.

### 5. Offer backlog items (optional)

A backlog item can carry what a spec cannot: a status of its own, an assignee, and — where the project's pipeline reports it — a deployment stage and a preview URL a tester can open. Offer to create items that deliver this feature. **Offer, never require:** a feature with no items is complete, and a plan with no items is complete.

**The test for more than one item is how the work deploys, not how the plan is phased.** One item per part that reaches production on its own — a second repository, a separately released service, a CLI or plugin shipped at its own version, a part that goes live before the rest. Phases of one branch that ship together are **one** item. Never one item per task.

Ask with AskUserQuestion, without arguing for any answer:

1. **Items?** — *one item for the whole plan* (the answer whenever the work ships in one place at one time, which is most of the time), *one per part that deploys on its own* (name the parts), or *no items*.
2. **Which epic?** Ask only if items are being created, and skip it for a single item unless the user asks: *an existing epic* (list them with `epics <project-id>`), *a new epic* named after the feature, or *no epic*. An epic sits above features: the feature goes under the epic, and the items linked to the feature follow it.

If the answer is no items, or there is no answer: create nothing, write nothing, and say nothing more about it — not now, not on a later run.

Otherwise create each item and link it to the feature:

```bash
# A new epic, if chosen — read its number (E<n>) from the output:
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" epic-create <project-id> "<feature title>"
# Put the feature under the epic (new or existing); its items follow it:
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" epic-set <project-id> <feature-name> E<n>
# Each item, assigned to the person running the session unless they name someone else:
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-add <project-id> "<item title>" "<one-paragraph description>" medium --assignee <your email>
# Link it — read the item number from the previous command's output:
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-update <project-id> <item-number> --feature <feature-name>
```

- **An item linked to the feature takes the feature's epic**, so don't also pass `--epic E<n>` to `backlog-add` for these items — the link would replace it. `--epic E<n>` is for an item that stays unlinked.
- **If the CLI says the service has no real epics yet**, don't create an epic. Offer *top level*, or an existing item to hold the items as its sub-items (`backlog-add … --parent <item-number>`).
- **A part released by another Signum project lives in that project**, and is linked across with `--feature <this-project>/<feature-name>` — the pipeline that deploys it can only report on items in its own project. A part in a repository with no Signum project of its own stays in this one.
- **Order stays in plan.md.** Write each item's number beside its phase heading (`- [ ] 1. Service changes → #212`). Do not add dependencies between the items to express order: a dependency marks the later item as blocked until the earlier one is *finished*, which is not what "ships second" means. Add one by hand only where a part genuinely cannot begin before another is done.

### 6. Stop

Tell the user:

```
Plan written: {path to plan.md}

Ready to implement. Start with task 1.1.
```

## During implementation — keep the plan current

The plan is the durable record that later sessions (and the portal) read to know where the work stands. Whoever implements against this plan must:

- **Flip the feature to `in_progress` at the first implementation commit** (`specs-cli.py set-status <feature> in_progress`) — one command, and the portal shows what's actually being built
- Check off tasks (`- [x]`) in the same turn the work completes — not in a batch at the end, and never only when the user asks "is the plan up to date?"
- When a decision changes the approach mid-build, update the affected tasks and `design.md` immediately — specs track reality, not intentions
- If the feature has items and the parts change, add, move (`backlog-update <project> <n> --feature <other>`) or unlink (`--clear-feature`) them in the same turn — the feature page lists them as what delivers it
- The PostToolUse hook pushes each edit automatically; no manual sync needed

When the last task is checked off, run the closure checklist in the `awolve-signum:spec` skill (docs match reality → shipped per the repo's ship cycle → statuses flipped → living docs updated).
