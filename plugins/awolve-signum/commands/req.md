---
description: Write requirements.md for a feature — what to build and why
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion]
argument-hint: [project/feature-name | project item-number]
---

# /awolve-signum:req

Write `requirements.md` for a feature. Use this when stakeholders need to approve *what* gets built before design begins.

## Instructions

### 1. Resolve project and feature

The user's argument "$ARGUMENTS" may contain a project name, feature name, or both (as `project/feature-name`) — or a project and a **backlog item** (`my-project 208`, `my-project #208`).

**Starting from a backlog item.** When the argument names an item, the feature is created *from* it, and the item is linked to the new feature as the one that delivers it:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" create-feature <project-id> --from-item <item-number> --responsible <your email>
```

`--responsible` is the person running the session unless they name someone else (see `/awolve-signum:create-feature`).

This picks the folder name from the item's title (pass `--name <slug>` to choose your own — a title that works as a backlog line is not always a good folder name), keeps the item's title as the feature's title, creates the folder, registers the feature and sets the link. It refuses an epic, since an epic ships nothing of its own, and an item that already delivers a feature. It does **not** change the item's status: whether work has started is still the item's own fact.

Then read the item for context before gathering requirements:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" view-backlog <project-id> <item-number>
```

Its description and comments are the starting material for step 2 — ask about what they leave open rather than asking again what they already answer. **Quote the item's own words verbatim, in their original language,** wherever the exact wording matters, and write everything around the quote in the spec's language: a reporter's phrasing is evidence, and a translation of it is a paraphrase. Skip the folder creation below; the command above has already done it.

If no argument given, ask the user:
- Which project is this for?
- What's the feature name?

Find the specs path for the project. Check if:
- The project has a specs config in `.claude/specs.md` or `.claude/specs.local.md`
- The feature folder already exists

If the feature folder doesn't exist, determine the next spec number:

```bash
ls -d ${SPEC_DIR}/*/ 2>/dev/null | sort -V | tail -1
```

Create the folder: `${SPEC_DIR}/{NNN}-{feature-name}/`

### 2. Gather requirements

Use AskUserQuestion to gather:
- Who are the users of this feature?
- What problem does this solve?
- What are the key behaviors needed?
- What are the constraints?
- What is explicitly out of scope?

### 3. Write requirements.md

Create `${SPEC_DIR}/{NNN}-{feature-name}/requirements.md`:

```markdown
# {Feature Name} — Requirements

## Overview

[What this feature does and why it's needed — 2-3 sentences]

## User Stories

**As a** [user type]
**I want** [capability]
**So that** [value/benefit]

## Acceptance Criteria

1. WHEN [event] THEN system SHALL [response]
2. IF [precondition] THEN system SHALL [response]

## Edge Cases

- [Edge case 1]
- [Edge case 2]

## Constraints

- [Technical constraints]
- [Business constraints]

## Out of Scope

- [What this feature explicitly does NOT include]
```

**Requirements style — write for the humans who will use it and the AI that will build it:**
- **Name the real users** when they are known (from interviews or the project's contact records) instead of abstract personas — "Maria in customer service" beats "As a support agent". It skips an abstraction layer and explains the need better.
- **Quote the source.** When requirements come from interviews or meetings, include short verbatim quotes — they carry more signal than paraphrase.
- **Describe the user's journey**, not just isolated capabilities — where does this feature sit in their working day?
- **State the target role explicitly** — who may use this and who must not. The implementing AI reads requirements for security scope, so access boundaries belong in the *what*, not only in the design.

**Visuals — show it when a picture explains it faster.** Requirements are approved by people who may not read code, so show them what they are approving.

- **Use one for:** the screens a user meets (a wireframe when layout is the question), the user's journey through several steps or roles, today's way of working beside the new one.
- **Skip it when** the acceptance criteria already say it plainly, or the feature has no screens and no flow. Show *what* the user gets, not how it is built; that belongs in `design.md`.
- **How:** follow the `awolve-signum:visual` skill (§ Show it in a spec document): register the Visual in this feature, then put `![What it shows](visuals/<name>.html)` on a line of its own in the section it explains. Keep a sentence or two of text beside it that says the same thing in short.
- Never draw boxes and arrows as text in a code block. For a small diagram that needs no design or comments of its own, a ```` ```mermaid ```` block also shows as a picture.

The feature must be registered before a Visual can be, so do step 4 first and add the Visual after it.

### 4. Register and push

If the feature was created from a backlog item (step 1), it is already registered and linked — register only the document, below.

If this is a new feature (folder didn't exist before), register it in Signum:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" create-feature <project-id> <feature-name> --responsible <your email>
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" create-doc <project-id> <feature-name> requirements.md
```

Then re-read the file to pick up the sync frontmatter that was added. The PostToolUse hook will handle pushes from here.

If the feature already exists but the document is new, register just the document:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" create-doc <project-id> <feature-name> requirements.md
```

If the file already has sync frontmatter, the PostToolUse hook handles the push automatically.

### 5. Stop

Tell the user:

```
Requirements written: {path to requirements.md}

Next step: get this reviewed on the spec portal. Once approved, run `/awolve-signum:design` to write the design.
```

Do NOT proceed to write design.md or plan.md. Signum gates progression between phases.
