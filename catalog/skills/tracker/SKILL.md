---
name: tracker-<thing>
description: TEMPLATE - copy to skills/tracker-<thing>/. Tracks something where a wrong number causes real harm (medication stock, budget, renewal deadlines, inventory). A script owns all arithmetic and every write to the data file; the model only reads the script's output and talks to the user.
---

# Tracker: <thing>

**Why the structure matters:** a model-computed run-out date or balance looks exactly like a correct one. When being wrong hurts, the model must never do the arithmetic itself.

## Build it
1. **Data file.** `2-areas/<area>/<thing>.md`, holding a frontmatter or table of raw facts only: quantities, dates of events, rates. Never store derived values.
2. **Script.** `skills/tracker-<thing>/scripts/tracker.py` (standard-library Python) with subcommands:
   - `status`: compute and print every derived value (days left, run-out date, order-by date, balance) from the raw facts
   - `record <event> <args>`: validate the input, append it to the data file, print the new status
   - `selftest`: assert known inputs produce known outputs

   **The script is the only writer of the data file.**
3. **Optional alerts.** The script can emit calendar or notification events. Wire them through the OS scheduler, never through the model.

## Use it
- **For any question about the thing:** run `tracker.py status` and answer **only** from its output. Quote the numbers it prints.
- **When the user reports an event** ("picked up 3 boxes"): run `tracker.py record ...`, then show the new status.
- **Never** compute, estimate or round a derived value yourself, and never edit the data file by hand. If the script can't answer, say so.
