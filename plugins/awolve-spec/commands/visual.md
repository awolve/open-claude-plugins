---
description: Create a Visual (in a feature or with no feature), set its title and description, set its status, move it, link it to items and epics, or list a project's Visuals
---

# /visual

A Visual is a static HTML page reviewed in Signum with boxes and arrows (screens, wireframes, flows, diagrams; they were called mockups). Read the `visual` skill before writing one.

## Instructions

Parse the user's argument into one of these and run it:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual create <project-id> [<feature-name>] <name>
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual status <path> <draft|in_review|done|archived>
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual describe <path> ["<description>"] [--title "<title>"]
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual move <path> <feature-name>|--no-feature
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual link <path> '#N'|E<n>
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual unlink <path> '#N'|E<n>
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" visual list <project-id>
```

- `create` without a feature makes a Visual of the project only, at `<specs folder>/visuals/<name>.html`. With a feature it is `<feature>/visuals/<name>.html`. A new Visual is Draft and owned by the person running the command. Report the path it prints.
- `describe` sets the title and description people see in Signum. It makes no new version and works on a Done or Archived Visual too. An empty description (`""`) clears it.
- `status` is for the Visual's owner. Done and Archived lock it (no new versions, comments, reviews or suggestions) until it is set back to In review.
- `move` moves it on the service and the local file with it. Links inside the page are not rewritten.
- `link` / `unlink` take an item as `#N` and an epic as `E<n>`, in the Visual's project. It is the same link the item or epic page shows.

Report what changed in one line.
