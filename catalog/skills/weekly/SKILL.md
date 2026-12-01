---
name: weekly
description: Run the weekly vault maintenance - sync every source, triage aging commitments, rotate living docs, check drift, and write a short weekly reflection. Use when the user says "run weekly maintenance", "do the weekly", "weekly review", or at their chosen weekly slot.
---

# Weekly maintenance

Adopt this once there are 2+ sources or the commitments list is getting long. Adapt the steps to the vault before first use.

## Steps
1. **Sync** every source by following `skills/sync/SKILL.md`.
2. **Triage commitments.** For every `open` row in `_ai-context/active-context.md` whose source is older than 30 days and has no due date:
   - check the live source (the task tool, a ticket, the latest digest)
   - propose one of **still live** / **done** / **dropped (reason)**
   - apply the answers the user confirms

   Move `done` and `dropped` rows, with their Details entries, to `_ai-context/archive/commitments-archive.md`. Keep the source link and the reason.
3. **Rotate living docs.**
   - In `active-context.md`, keep only the current and previous week under "Current Focus" and about a month of "Recent Decisions". Move the rest to `_ai-context/archive/active-context-archive-YYYY-MM.md`.
   - In `sync-log.md`, keep the last 3 runs.
4. **Check drift.** Run `python3 scripts/doctor.py --report` and fix what it finds, or list it for the user.
5. **Refresh project hubs.** For each active hub, re-check any external state it cites (ticket status, repo activity, documents) against the live source, and update Current Status and Goals. Live wins on conflict, and note what changed.
6. **Process the inbox** if `skills/process-inbox/` exists and `_processing/raw/` has files.
7. **Write the reflection.** Use `templates/weekly-reflection.md` to write `journal/YYYY-Www-reflection.md`, drafted from the week's digests and commitments. Keep it short. It's a draft for the user to react to.
8. **Report** in 5-8 lines: what synced, commitments closed or dropped, drift fixed, and anything that needs a decision.
