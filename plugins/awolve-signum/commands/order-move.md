---
description: Move one item in your own order of work (or a person's) — right after another item, or to the top as the Now
---

# /order-move

Move one item in a person's order, the list `/awolve-signum:my-work` shows. The whole list is saved as it looks after the move, so every item keeps the place it has then. Items that become assigned later land by the service's landing rule, but never above a Now that was placed by hand.

## Instructions

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-cli.py" order-move <project-id> '#N' (--now | --top | --after <project>/#M) [--person EMAIL]
```

- **`'#N'`** is the item or bug to move, in `<project-id>`. A **feature** is named by its folder name (`038-pocket-recorder`), as `my-work` prints it, never `#N`: a feature and an item can share a number, and `#N` only ever finds the item. A bare number that fits both is refused. Write `<other-project>/#N` or `<other-project>/<folder>` for another project.
- **`--now`** makes it the Now. **`--top`** puts it first without making it the Now: the Now is only ever set by hand. **`--after <project>/#M`** puts it right after that item. Give exactly one of them.
- **`--person EMAIL`** moves it in someone else's order. You need the right to edit the item.

Both items must be open and assigned to that person. If the order changed in the meantime, the command says so: run `my-work` again and retry.

Confirm with the user before moving an item in someone else's order. Report where the item ended up.

**The default when work starts.** When a session starts working on a feature or item of the person running it, and it isn't their Now yet, making it their Now (`--now`) is the default: propose it ("I'll make Item #42 your Now. OK?") and run it on a yes or a plain go-ahead. Skip it only on a no, and never before they answer.

Needs a Signum service with personal work order (spec-service spec 053).
