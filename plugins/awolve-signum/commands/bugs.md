---
description: List bugs for a project — open by default, any status on request
---

# /bugs

List open bugs for a project.

## Instructions

First determine which project to show bugs for. If the user specifies one, use it. Otherwise:
- Check the specs config for configured projects (with no config: `/awolve-signum:projects` lists the ones the user can reach, and a project id is then required)
- If only one project, use that
- If multiple, ask which one

Then run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" bugs <project-id> [--status STATUS | --all] [--json] [--assignee EMAIL|--unassigned] [--tag TAG ...] [--untagged]
```

Filters:
- **`--status STATUS`** — only bugs in exactly that status (`open`, `triaged`, `in_progress`, `ready_for_retest`, `resolved`, `closed`). Without it the list is open bugs only, which excludes `resolved` and `closed`; ask for those by name — "what did the tester sign off on a preview?" is `--status resolved`.
- **`--all`** — every bug regardless of status.
- **`--json`** — print the filtered rows as JSON (the service's own fields: `number`, `status`, `severity`, `title`, `assignedToName`, `deployedStage`, `deployedUrl`, …) instead of the text list. For tooling; never scrape the text layout.
- **`--assignee EMAIL`** — only bugs assigned to that person (matches email, or a fragment of their name).
- **`--unassigned`** — only bugs nobody has picked up. Useful as a triage sweep.
- **`--tag TAG`** — only bugs carrying that tag. Repeatable and OR-ed; matches on slug or display name.
- **`--untagged`** — only bugs with no tags at all, which combines with `--tag` as another OR arm.

Omitting the project id runs across every configured project — that's how to answer "which bugs are mine, everywhere".

Show the results. Each row carries its tags as `#name` after the title, and the assignee as `· @Name` when there is one. If there are critical or high severity bugs, highlight them — and call out high-severity bugs sitting unassigned, since those are the ones nobody has picked up.

Also mention that bugs can be viewed in the portal at `signum.awolve.ai/portal/<project>/bugs`.

## Source filter

`--source widget` narrows the list to reports filed through a project's feedback user — an in-app widget, not a person with an account. The reporter shown on those rows is what the host app asserted; the feedback user's own name is the fallback. See `/awolve-signum:feedback-users`.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" bugs <project-id> --source widget
```
