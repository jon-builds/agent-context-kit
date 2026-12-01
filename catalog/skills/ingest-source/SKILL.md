---
name: ingest-<source>
description: TEMPLATE - copy to skills/ingest-<source>/ and rename. Turns one kind of raw source (a transcription tool's export, voice notes, video, a chat export, scanned documents) into vault notes. Use when the user says "ingest <source>", drops that kind of file, or sync reaches this source.
---

# Ingest <source>

Copy this when one source needs handling of its own, beyond what `sync` does generically.

## Decide first (with the user)
- **Where processing happens.** Prefer local tools (local transcription, OCR). Sending audio, video or documents to a cloud service needs the user's explicit OK, once per source.
- **What evidence level the output carries.** A verbatim transcript is `transcript`. A tool's summary is `summary`. See the meeting evidence policy in AGENTS.md.
- **Where the raw file lives afterwards.** Usually the source system or a local folder outside the vault. Media files don't go into git.

## Steps (adapt)
1. Find new items: a folder, an export, or the tool's API since the last-pulled time in `sync-log.md`.
2. Convert each one to text: run the transcription or OCR, keep timestamps, and flag low-confidence spans instead of guessing.
3. Dedup by a stable id (the file hash or the source id).
4. Hand off to the normal pipeline: a digest entry and a stub, as in `skills/sync/SKILL.md` steps 4-9, with the right `evidence:` level.
5. Move or record the raw file per the decision above, and update `sync-log.md`.

## Quirks
<!-- Record the failure modes you hit: names it mangles (also add them to _ai-context/aliases.md), silence hallucinations, rate limits, dead routes not to retry. -->
