---
description: Add a comment to a backlog item, with images when given
---

# /awolve-signum:backlog-comment

Post a comment on a backlog item. Useful for clarifying scope, recording a decision, or capturing implementation notes that don't belong in the description proper.

## Instructions

Gather:
1. **Project** — which project? Check config; if only one configured, use it.
2. **Item reference** — `#N` or UUID.
3. **Body** — the comment text. Markdown is supported.

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-comment <project-id> <item-id-or-#N> "<body>"
```

The command prints the new comment id on success.

**Images:** add `--attach <file>` once per image (PNG, JPEG, GIF or WebP, at most ten) to put screenshots on the comment. They show as thumbnails under it in the portal. With an image the body may be empty (`""`). Another kind of file goes on the item itself with `/awolve-signum:attach`.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" backlog-comment <project-id> <item-id-or-#N> "<body>" --attach ./sketch.png
```

After commenting, mention that comments can be listed with `/awolve-signum:backlog-comments` and removed with `/awolve-signum:delete-backlog-comment`.
