---
description: Edit a bug comment (author only). Audited.
---

# /awolve-signum:edit-bug-comment

Edit the body of an existing bug comment. Only the comment's original author may edit it — a comment is the author's own words, and internal users lost this override in spec-service 0.63.0. Every body change writes a `bug_comment.update` audit event, and the comment is marked as edited wherever it is displayed.

## Instructions

Parse the user's argument. Expected forms:

- `<project> <bug-number> <comment-id> <body>` — explicit project + bug ref + comment UUID + new body
- `<bug-number> <comment-id> <body>` — use the configured project (only when exactly one is in config)

Bug references accept the short numeric form (with or without `#`). The comment ID is the UUID shown in brackets by `/awolve-signum:bug-comments`. Quote the body if it contains spaces.

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" edit-bug-comment <project-id> <bug-number> <comment-id> "<body>"
```

Examples:

```bash
# Fix a typo in a resolution note
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" edit-bug-comment spec-service 15 7f5d… "Shipped in awolve-signum v0.16.3 — commit abc1234."
```

## Notes

- **Add images:** `--attach <file>`, once per image (PNG, JPEG, GIF or WebP; ten on a comment in all), adds them to the comment. The body is still the full replacement text, so pass the current text to keep it. An image is removed with `/awolve-signum:delete-attachment <attachment-id>`.
- Use `/awolve-signum:bug-comments <project> <bug-number>` first to find the comment ID.
- **403 means it is not your comment.** There is no override, for internal users or anyone else.
- Re-sending the identical body is not treated as an edit and will not mark the comment.
- The edit is logged with the bug's project as the audit scope, so it shows up in `/awolve-signum:log` for that project.
