---
description: Your own order of work across every project, with your Now on top when you have set one
---

# /my-work

Show a person's open work from every project, in their own order: bugs and items assigned to them, and features they are responsible for. A feature shows by its folder name (`project/038-pocket-recorder`), an item or bug as `project/#N`.

The **Now** is only ever set by hand (`/awolve-signum:order-move … --now`, or the Now card on the portal's My work page). When there is one it comes first, marked `NOW`. Most people have none, and then the first row is just first, not a Now. Rows nobody has placed by hand sit where the service's landing rule puts them: in progress first, then the soonest date (an item's own due date, else its milestone's), then priority, then the oldest.

## Instructions

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" my-work [--person EMAIL] [--json]
```

- **No `--person`:** your own order.
- **`--person EMAIL`:** someone else's, exactly as they see it.
- **`--json`:** the service's answer, `{ person, items }`. Each row has `type` (`item` or `feature`), `key` (`item:<id>` or `feature:<id>`), `rank` (1-based, the real place), `now` (true only for a Now set by hand), `placed` (`pin` when placed by hand, else `rule`), `projectId`, `number`, `featureName` (features), `kind`, `status`, `state` (the status shared across kinds), `date`, `dateSource` (`own` or `milestone`) and `warning` (set when a dated item sits below a later date). It is for tooling, so never scrape the text layout.

Lead with the Now if there is one, else say none is set, then the next few rows. Call out any warnings: a warning means an item with a date sits below one due later. If the list is empty, say there are no open items.

To change the order, use `/awolve-signum:order-move`. (At Awolve the portal's My work page shows the same order, with drag and drop.)

Needs a Signum service with personal work order (spec-service spec 053).
