---
description: Push a prototype folder to Signum as a new version, list a project's prototypes, read open review comments with their screenshots, and reply
argument-hint: push <project>/<name> <folder> [--title "..."] [--description "..."] | list <project> | comments <project>/<name> [--open] | reply <project>/<name> <n> "<text>" | describe <project>/<name> ["<text>"] [--title "..."] [--status <status>]
---

# /awolve-signum:prototype

A prototype is a small working app with fake data: several screens, state, and buttons that do something. It is built in the project's own code repo (by convention under `prototypes/<name>/`, with `index.html` at the top) and pushed to Signum as a numbered version. Reviewers open it in Signum, click through it, and pin comments to a screen and a spot; each comment keeps the version it was made on and a screenshot of what the reviewer saw. Versions never change once pushed: a fix is a new push.

## Instructions

Parse `$ARGUMENTS` and run the matching form:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py prototype push <project>/<name> <folder> [--title "..."] [--description "..."]
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py prototype list <project> [--json]
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py prototype comments <project>/<name> [--open] [--json] [--no-screenshots]
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py prototype reply <project>/<name> <n> "<text>"
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py prototype describe <project>/<name> ["<description>"] [--title "..."] [--status draft|in_review|done|archived]
```

- **push:** sends every file in the folder (hidden files and `node_modules/` are left out) as the next version, v1 on the first push, which also creates the prototype with you as its owner. Refused before upload when the folder has no `index.html`, is over 10 MB, or holds more than 200 files; the message names the rule. A warning lists images loaded from another site: they may show as grey boxes in reviewers' screenshots, so prefer copying them into the folder. Prints the version and the review link. `--description` sets what the prototype is for, shown on its page; without it the description stays as it was. Pushing needs the developer or admin role on the project, or being the prototype's owner. A `done` or `archived` prototype refuses every push.
- **list:** name, latest version, status (`draft`, `in_review`, `done`, `archived`), open comment count, owner, description, and linked features and items.
- **comments:** every top-level comment with its number, screen, version, spot (as a share of the width and height, or "whole screen"), author, text and replies. `--open` keeps the unresolved ones. Screenshots are saved to `.signum/proto/<name>/c<n>.png` under the current folder and their paths printed, so you can open them with the Read tool. `--json` prints the comments as the service returns them, plus `screenshotFile`.
- **reply:** adds a reply to comment `#n` as you.
- **describe:** sets the description, and with `--title` the title, without pushing a new version. `""` clears the description. Same rights as push. `--status` sets the status, and only the prototype's owner may:
  - `draft`: still being built, not sent to reviewers yet. A new prototype starts here.
  - `in_review`: sent out, feedback wanted.
  - `done`: the review is over. Locked: no new versions, no new comments or replies, and comments can't be edited, resolved or reopened. An item can still be made from a comment.
  - `archived`: old or dropped. Locked like `done`, and hidden from the project's Prototypes tab unless "Show archived" is clicked.

  Nothing changes the status by itself. To change a locked prototype, its owner sets it back to `in_review`.

## The review loop

1. Run `comments <project>/<name> --open` and read each screenshot.
2. Fix the prototype in its folder in the code repo.
3. `push` it as the next version.
4. `reply` to each comment you handled, saying what changed and in which version. Leave resolving to the reviewer.

## Making the prototype report its screen

Signum adds a small script to every HTML page it serves. Call `Signum.screen("<id>", "<label>")` whenever the prototype shows a new screen, so comments land on the right screen, and register `Signum.onGoto(id => …)` to jump to a screen when a reviewer clicks a comment. `Signum.version` holds the version number, for keying fake data in local storage. A prototype that never calls `Signum.screen` gets one screen, `main`. How to build a prototype that works well in review is in the `prototype` skill.

Needs a Signum service with prototypes (at Awolve: Signum spec 066).
