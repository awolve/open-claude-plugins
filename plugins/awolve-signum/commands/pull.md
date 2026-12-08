---
description: Pull latest spec files from Signum
---

# /awolve-signum:pull

Pull the latest spec documents from Awolve Signum.

## Instructions

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" pull
```

If the user is not authenticated, tell them to run `/awolve-signum:login` first.

If there is no `.claude/specs.md` or `.claude/specs.local.md` config file in the project, help them create one with:
```yaml
---
service_url: https://signum.awolve.ai
projects:
  - id: <project-id>
    path: ./specs
---
```

`/awolve-signum:projects` lists the project ids they can reach.

**Only create the config in a lasting project folder.** A session started without a project folder (the Claude desktop app allows this) runs in a temporary folder that is deleted with the session: specs pulled there are lost, and edits may never reach Signum. When the session has no project folder, do not create the config and do not pull. Stop, say why, and ask the user to open or choose a project folder first.

After pulling, briefly summarize what was synced.
