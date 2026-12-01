---
name: sync
description: Pull new meetings, email, tasks or other items from the user's connected sources into the vault, file them under the right project, and update the living docs. Use when the user says "sync my vault", "pull my meetings", "update the vault", "what happened since last sync", or when scripts/session_check.py reports a stale source.
---

# Sync

Pull everything new since the last sync from each connected source, file it, and leave the living docs current. Running it twice in one day must be safe.

## Inputs
- `_ai-context/sync-log.md`: the "Last pulled" timestamp per source.
- Every hub in `1-projects/*/` and `2-areas/*/`: the `sync:` frontmatter (keywords per source). **Read all hubs, whatever their status.**
- The connected sources listed below.

## Sources
<!-- FILL: setup fills this in. One subsection per source: how to reach it (MCP tool name, CLI command, or export folder),
what it returns, and its quirks. Add a source only after the previous one has worked for about a week. -->

### <source name>
- **How to reach it:** <MCP tool / CLI command / files dropped in `_processing/raw/`>
- **Query:** everything since the "Last pulled" timestamp
- **Evidence level of its meetings:** <transcript | summary | notes>
- **Quirks:** <rate limits, paging, names it gets wrong (add these to `_ai-context/aliases.md`)>

**File or folder sources** (exports, a synced folder):
- Read the folder in place if you can reach it. Otherwise the user drops files into `_processing/raw/`.
- `source_id` is the file name, or a content hash if names get reused.
- A file counts as new when no stub carries its `source_id`, whatever its date says.
- After filing, leave originals in an external folder where they are. Move drop-zone files to `_processing/processed/YYYY-MM-DD-<name>`, which is git-ignored by default.

## Steps
1. **Read the window.** Take the last-pulled timestamp per source from `sync-log.md`. Read the current time from the system (for example `date -u +%Y-%m-%dT%H:%M:%S+00:00`), never guessed: it becomes the new timestamp.
2. **Fetch** new items from each source since its timestamp.
3. **Dedup.** For each meeting, check whether a stub with the same `source_id` already exists under `1-projects/*/meetings/transcripts/` or `2-areas/*/meetings/transcripts/`. If one does, skip the meeting. For email, dedup by thread id in the month's email digest.
4. **Match each item to a project** using the hubs' `sync:` keywords. If nothing matches, read the content and attendees and infer. If it's still unclear, file it in `journal/unmatched/YYYY-MM.md` and list it in your report.
5. **Write the digest entry.** Meetings go in `<project>/meetings/YYYY-MM-digest.md` and email in `<project>/emails/YYYY-MM-email-digest.md`. **Append** to the month's file. If it's missing, create it from `templates/digest.md` (or `templates/email-digest.md` for email). Never write a file per meeting. Each entry contains:
   - a heading with the date, title and `evidence:` level
   - **Decisions**, with the rationale
   - **Action items**, with owner and deadline
   - **Details**: the specific names, numbers, dates, amounts, products and options discussed
   - **Context**: why it matters, and what it connects to or depends on

   The test: could the user search the vault for a detail from this meeting and find it here?

   Write people's names exactly as they appear in `_ai-context/people.md`. Wikilink a person only if they have their own note: plain names are fine, and a link to a note that doesn't exist shows up as broken. Apply `_ai-context/aliases.md` to fix known misspellings.
6. **Apply the meeting evidence policy** in `AGENTS.md` to any claim about who said what, who agreed, or who's at fault. With no transcript behind the meeting, follow the policy: confirm with the user, mark the claim `(per AI summary, unverified)`, or leave it out.
7. **Write the stub** from `templates/meeting-stub.md` in `<project>/meetings/transcripts/YYYY-MM-DD-<slug>.md`, and link it from the digest entry. Never copy a full transcript into the vault.
8. **Extract commitments.** Promote an action item to the "My Commitments" table in `_ai-context/active-context.md` only if:
   - (a) the user personally owns it
   - (b) it isn't already tracked in another system (a ticket or task tool). If it is, reference it instead of duplicating it.
   - (c) the user would want a reminder about it in two weeks

   Add a 2-4 sentence entry under "Commitment Details" for each new row. Mark rows `done` when a later item confirms completion.
9. **Update the living docs:**
   - each touched hub's Current Status (dated bullet) and Recent Meetings links
   - new people in `people.md`
   - decisions in `active-context.md` → Recent Decisions
10. **Update `sync-log.md`.** Set each source's "Last pulled" to the timestamp from step 1, as full ISO with timezone. Add a 2-4 line entry under "Recent runs", and keep only the last 3.
11. **Check.** Run `python3 scripts/doctor.py` and fix anything this sync introduced.
12. **Report** to the user in a few lines:
   - counts per project
   - new commitments
   - unmatched items
   - claims you held back for lack of evidence
   - anything surprising
