---
description: Add, remove or replace the tags on a feature
argument-hint: [feature-id] [--tags a,b | --add-tag T | --remove-tag T | --clear-tags]
---

# /awolve-signum:feature-tags

Tag a feature. Features use the same tags as the project's items and bugs, so one tag means the same thing on all of them. Tags show in the portal and in `list-features`.

## Instructions

If the user didn't provide arguments, ask:
1. Which feature? (format: `project-id/001-feature-name`)
2. Which tags to add or remove?

Then run one of:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" feature-tags <feature-id> --add-tag <tag>     # repeatable
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" feature-tags <feature-id> --remove-tag <tag>  # repeatable
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" feature-tags <feature-id> --tags a,b          # replaces the set
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" feature-tags <feature-id> --clear-tags
```

If the user refers to a feature by name, resolve the project from config and local files to get the full `project-id/feature-name` ID. `/awolve-signum:tags <project-id>` lists the tags that exist.

The tags must already exist on the project. When one doesn't, the CLI says so and suggests close matches; create it with `/awolve-signum:tag-create` only if the user wants a new tag. Tagging a feature needs the developer or admin role on the project.
