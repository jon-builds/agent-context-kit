---
name: process-inbox
description: File everything in the vault's drop zone (_processing/raw/) - PDFs, documents, screenshots, exports, pasted text - as structured notes in the right place. Use when the user says "process my inbox", "file these", "I dropped some files in", or when _processing/raw/ has files.
---

# Process inbox

## Steps
1. List the files in `_processing/raw/`, ignoring `.gitkeep`.
2. For each file:
   - Read it. Images need vision. For audio or video, use an `ingest-*` skill if there is one, otherwise ask.
   - Classify it: **type** (meeting notes, email, document, reference, receipt, decision...) and **project or area**. If either is unclear, ask, and batch the questions into one message.
3. Write a note using the matching template, with `type`, `source: inbox` and `original: _processing/processed/<file>` in the frontmatter:
   - meeting content goes into the project's monthly digest
   - reference material goes in `3-resources/`
   - project documents go in `<project>/docs/`
4. Update the living docs the content affects (rule 1 in AGENTS.md): hub status, people, decisions, commitments.
5. Move the original to `_processing/processed/YYYY-MM-DD-<original-name>`.
6. Report what was filed where, plus anything skipped and why.

Never paste secrets, credentials or ID numbers from a document into a note. Describe the document instead and leave the original where it is.
