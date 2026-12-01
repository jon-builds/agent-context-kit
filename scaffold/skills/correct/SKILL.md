---
name: correct
description: Fix a factual error in the vault after the user flags it, everywhere it appears, and fix the cause so it doesn't come back. Use when the user says "that's wrong", "actually it's...", "X should be Y", "fix that", "correct the vault", or otherwise corrects a name, date, number, status, decision or attribution the vault recorded.
---

# Correct

A wrong fact copied into five notes is still wrong in four of them after a one-line fix. This skill fixes every copy, then the cause.

## Steps
1. **Pin down the correction.** Restate the wrong fact and the right one in one line, and confirm it with the user if there's any ambiguity.
2. **Verify, if the wrong fact came from a meeting.** If a transcript exists, read the relevant passage, and say so if it contradicts the user's correction. The user may be misremembering, or the summary may be at fault. If there's no transcript, the user's first-hand account wins.
3. **Find every copy.** Search the whole vault, including `_ai-context/archive/`, for:
   - the exact wrong value
   - its paraphrases (different wording, an abbreviation, a nickname, a rounded number)
   - wikilinks or names that carry it

   List the files and lines before editing.
4. **Fix each copy in place.** On living docs and anywhere the fact is load-bearing, leave a dated marker at the line:
   `> Corrected YYYY-MM-DD: previously said <X> (source: <where it came from>); actually <Y> because <reason>.`
   This stops a later sync from flipping it back from the same bad source. In archives, add the marker but keep the historical text readable.
5. **Fix the cause.** Ask: will this error come back?
   - **A transcription or summary mangled a name or term:** add a row to `_ai-context/aliases.md`.
   - **The agent applied a wrong assumption:** add a one-line rule with its reason to "Operating rules" in `AGENTS.md`.
   - **A source system holds the wrong value:** tell the user, so they can fix it there.
   - **A one-off slip:** nothing more is needed.
6. **Log it.** Add one line to today's daily note under `## Notes`: what was wrong, how many files were fixed, and what was codified.
7. **Report** the files changed, any copies you couldn't fix (for example, in an external system), and the rule or alias you added.
