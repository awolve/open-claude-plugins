---
description: Add a document to an existing feature
argument-hint: [project-id] [feature-name] [filename]
---

# /awolve-signum:create-doc

Add a new document to an existing feature, registered in Signum with sync frontmatter.

## Instructions

If the user didn't provide all arguments, ask:
1. Which project?
2. Which feature? (list folders in specs path if needed)
3. What filename? (e.g. `design.md`, `requirements.md`, `plan.md`, or a Visual `visuals/login.html`)

A Visual is a static HTML page under `visuals/` (lower case, no subfolders); they were called mockups, under `mockups/`, and a `mockups/` name is registered as `visuals/`. Its sync header sits in an HTML comment at the top. The `visual` skill says how to write one, and `visual create` makes one with no feature.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" create-doc <project-id> <feature-name> <filename>
```

The file is created locally with sync frontmatter. If the file already exists without frontmatter, frontmatter is added. From this point, the PostToolUse hook handles auto-push on edits.
