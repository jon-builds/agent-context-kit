---
name: daily-capture
description: Draft today's (or a given day's) journal note from that day's meetings, email and tasks, so the user reacts to a draft instead of starting from a blank page. Use when the user says "draft my daily note", "what did I do today", "daily capture", or when sync finds days with no daily note.
---

# Daily capture

## Steps
1. Choose the date (default: today). **If `journal/YYYY-MM-DD.md` already exists and has no `generated: auto` in its frontmatter, the user wrote it. Don't overwrite it.** Offer to append a clearly marked "Auto-capture" section instead.
2. Gather that day's material: digest entries dated that day, emails filed that day, tasks completed that day, and calendar events.
3. Write the note from `templates/daily.md`. Add `generated: auto` to the frontmatter.
   - **Capture:** one bullet per meeting or thread, grouped under the project name, with a link to the digest entry.
   - **Decisions:** copied from the digests, with links.
   - **Notes:** anything unmatched.
4. **Don't extract commitments from auto-generated notes.** Their action items already came in through the digests, so extracting them again double-counts. Only extract from parts the user wrote. If the user edits the note and removes `generated: auto`, it counts as theirs.
5. Tell the user the note is ready to edit.
