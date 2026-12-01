---
name: doctor
description: Heal vault drift - run scripts/doctor.py, fix the findings that are mechanical, and reconcile the ones that need judgment (stale statuses, resolved blockers, commitments that are done but still open). Use when the user says "heal my vault", "fix drift", "vault doctor", or session_check reports drift.
---

# Doctor

`scripts/doctor.py` detects. This skill decides and fixes.

## Steps
1. Run `python3 scripts/doctor.py --report`.
2. **Mechanical fixes.** Apply these directly:
   - add missing frontmatter (infer `type` from the folder)
   - fix a broken link when exactly one file is the obvious target
   - add a missing project row to AGENTS.md from the hub's one-liner
3. **Judgment fixes.** Propose each one and apply it only after the user confirms:
   - an aging commitment: is it still live, done, or dropped? Check the live source first.
   - a link with several possible targets, or none
   - a folder with no hub note
4. **Semantic drift the script can't see.** Spot-check it:
   - each hub's Current Status against its latest digest entry
   - "blocked" items whose blocker was resolved in a later meeting
   - commitments marked open that a later digest says are done
   - people mentioned in digests but missing from `people.md`
5. Re-run `python3 scripts/doctor.py --report` and confirm the count dropped.
6. **Codify repeats.** If the same mechanical fix has come up 3+ times, suggest adding it to `scripts/doctor.py` as an auto-fix.
