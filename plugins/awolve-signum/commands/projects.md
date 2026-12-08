---
description: List the Signum projects you can reach, with the project id every other command takes
---

# /awolve-signum:projects

List the projects the signed-in user can reach. Use it whenever a command needs a project id and the user does not know it, such as right after `/awolve-signum:login`, or in a session with no `.claude/specs.md`.

## Instructions

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" projects [--json]
```

Each row shows the project id, its name, the client when there is one, and the user's role. The id in the first column is what the other commands take as `<project-id>`.

This command needs a login but no local config. If the list is empty, the user has not been added to a project yet: tell them to ask the person who invited them.
