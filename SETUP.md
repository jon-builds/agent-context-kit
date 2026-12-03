# Setting up a context vault: instructions for the agent

You're helping the user build a **personal context vault**: a git-backed folder of markdown notes that you read at the start of every session and keep up to date, so that over time you have the context they need for their work. Build it with them step by step. Don't create everything at once, and don't create anything before they say yes.

**Kit:** `https://github.com/jon-builds/agent-context-kit`
**Raw file base:** `https://raw.githubusercontent.com/jon-builds/agent-context-kit/main/`

The vault must stay portable, because the user may change harness or model later:
- Procedures are markdown (`skills/*/SKILL.md`).
- Automation is standard-library Python (`scripts/`), with no model calls inside.
- Anything specific to one harness is a thin adapter that points at those two. Never put logic in the adapter.

---

## Step 0: get the kit files (don't write anything to the vault yet)

- **If you can run shell commands:** `git clone --depth 1 https://github.com/jon-builds/agent-context-kit "<a temp dir outside the vault>"`. Read the files from there.
- **If you can only fetch URLs:** fetch `MANIFEST.txt` from the raw base. Then fetch each path it lists when you need it. Every path is relative to the raw base.
- Never scaffold inside the kit clone. The vault goes in the folder the user chose (usually the current, empty folder).

Read these now, before the interview:
- `scaffold/AGENTS.md.tmpl`: the operating rules you'll install. The interview fills its blanks.
- `scaffold/skills/sync/SKILL.md` and `scaffold/skills/correct/SKILL.md`
- `scaffold/templates/`
- `docs/portability.md`

**Dates:** whenever you need today's date or the time, read it from the system (for example `date -u +%Y-%m-%dT%H:%M:%S+00:00`). Never guess it.

## Step 1: interview the user, then stop

Ask all of these in one message, then wait for the answers. Fewer projects or people than the ranges suggest is fine, and so is "skip" for anything.

1. **Harness and model.** Which agent harness and model are you running in? (Answer from your own knowledge of yourself, and confirm with the user.) Then check the harness's docs (don't assume) for four things:
   - how it loads project instructions (which filename)
   - whether it supports skills or custom commands
   - whether it supports lifecycle hooks (session start, after a file edit)
   - how it connects to external tools (MCP, CLI, plugins)

   If you can't reach the docs, answer from what you know about your own harness, tell the user it's unverified, and use `docs/portability.md` as a guide.
2. **Sources.** Which tools hold your context today? Meeting notes, email, calendar, task manager, chat, docs, a notes app. Which can I reach from here?
3. **Meeting capture.** How are your meetings captured, and what does each capture leave behind? It could be a full transcript, an AI summary only, your own notes, or nothing. Does it differ between work and personal, or by who organised the meeting? Would you be willing to start recording or transcribing where it's allowed?
4. **Projects.** What are your 3-8 active projects or ongoing areas, work and personal? Give each one a sentence.
5. **People.** Who are the 10-20 people you deal with most? What's each one's role or relationship to you?
6. **Gaps.** Name 3 recent tasks where an AI was missing context. What would it have needed to know?
7. **Machine.** Which OS are you on? Is there a private git remote for the vault? Do you want Obsidian as a viewer?

## Step 2: propose, then wait for a yes

Propose, in one message:
- the folder structure (from `scaffold/`, adjusted to their answers)
- the project hubs you'll create, with slugs
- the **meeting-evidence policy** that fits their answer to question 3 (see below)
- the **first source** to wire up. Only one.
- the harness adapters you'll add (Step 4) and which automation trigger layer each script will use

Wait for an explicit yes. Adjust if they push back.

### Meeting-evidence policy (choose with the user)

AI summaries are reliable for topics, decisions and action items. They're unreliable for **who said what, who agreed to what, and whose fault something is**. That's where a summariser guesses: it drops negations, invents agreement, and confuses speakers. Rank sources from strongest to weakest:
1. Raw transcript
2. The user's own notes or first-hand account
3. AI summary
4. Nothing captured

Choose with the user and write the result into the vault's `AGENTS.md`:
- **If they have transcripts:** check every claim about a person against the transcript before writing it.
- **If they have summaries or notes only:** write topics, decisions and action items normally. Write a claim about a person only if they confirm it, or mark it inline as `(per AI summary, unverified)`. They choose which.
- **If nothing is captured:** after a meeting, offer to take a quick account from them and file it as `(my account)`.
- **In all cases:** each meeting stub records `evidence: transcript | summary | notes | account`.
- **If transcripts are possible but not set up:** explain what it would take (a transcription tool, local recording, the meeting organiser turning transcription on) and let them decide. Never record anything without their say-so, and mention that recording laws and workplace policies vary.

## Step 3: scaffold

In the vault folder:
1. `git init`. Then copy the **contents** of `scaffold/` into the vault root, dotfiles included (`cp -R <kit>/scaffold/. <vault>/`, because `scaffold/*` misses `.gitignore`).
2. Rename `AGENTS.md.tmpl` to `AGENTS.md` and fill every `<!-- FILL -->` marker:
   - kit URL and version (from the kit's `VERSION`)
   - the projects table
   - the "How to find context" list
   - the chosen evidence policy
   - the Skills and Automation tables
3. Create one hub per project at `1-projects/<slug>/<slug>.md` from `templates/project.md`:
   - The slug is a short, lowercase, hyphenated name, for example `kitchen-reno`.
   - Seed the hub with their one-liner, and fill the `sync:` keywords from their answers.
   - Put each of their **gaps** (question 6) where the missing context will live: a hub section, a note in `3-resources/`, or an Open Question. Add a pointer to it in "How to find context".
   - **If it has an end date, it's a project.** A responsibility with no end date (health, finances, a home) goes in `2-areas/<slug>/<slug>.md`, using the same template with `type: area` and `status: ongoing`.
4. Seed `_ai-context/people.md` from their answer to question 5 (name, role, organisation, how they know them, projects). Seed `_ai-context/active-context.md` with this week's focus.
   Replace every placeholder in the files you seed (`{{...}}`, and `YYYY-MM-DD` in frontmatter and headings). `doctor.py` flags any you miss.
5. Write today's daily note in `journal/` from `templates/daily.md`, recording that the vault was set up.
6. Run `python3 scripts/doctor.py`, fix anything it reports, then make the first commit.
7. **Privacy check before anything is pushed.** The vault will hold notes about real people and private matters, and auto-commit pushes on every edit. Push is off by default (`"push": false` in `scripts/config.json`).
   - If the user gave a remote, add it, then **confirm the remote is private**. Use the host's CLI if it's available (for example `gh repo view --json visibility`), or have the user confirm explicitly.
   - Only then set `"push": true` and do the first push.
   - If the remote can't be confirmed private, leave push off. The vault still commits locally.
   - Either way, record the push state in the Automation section of `AGENTS.md` (for example "push: off - no remote yet"), so a later session knows to revisit it.
   - `_processing/raw/` and `_processing/processed/` are git-ignored by default, so dropped statements and scans never leave the machine. Mention this, and change it only if the user asks.

## Step 4: harness adapters (thin)

- **Instructions file.** If the harness expects a filename other than `AGENTS.md`, make that file a symlink to `AGENTS.md`, or a one-line file saying "Read AGENTS.md and follow it." Never keep two copies of the content.
- **Skills.** If the harness loads skills or commands natively, register each `skills/<name>/SKILL.md` through a thin wrapper or a symlink in the location the harness expects. If it doesn't, the Skills table in `AGENTS.md` is the trigger ("when the user says X, read `skills/x/SKILL.md` and follow it").
- **Automation.** Pick the trigger for each script by reliability, most reliable first:
  1. **OS scheduler** (cron, launchd, systemd timer, Task Scheduler). This works with any harness, but it runs without a model and usually without logged-in connectors, so only deterministic, local jobs belong here.
  2. **File watcher or git hook.** For example, `python3 scripts/auto_commit.py --watch` as a login item or service.
  3. **Harness lifecycle hooks**, if the harness has them.
  4. **Last resort:** an instruction in `AGENTS.md` ("at session start, run `python3 scripts/session_check.py` and show the output"). Tell the user plainly that this is the least reliable layer, because a model can forget.

  Wire these two now, choosing per script:
  - **`scripts/session_check.py`:** use the harness's session-start hook. If there isn't one, use the instruction in `AGENTS.md` (layer 4). A scheduler doesn't help here, because it needs to run when a session opens.
  - **`scripts/auto_commit.py`:** use the harness's after-edit hook with `--background` if it has one, because it fires exactly when the agent edits. If not, or if the user also edits in another app (such as Obsidian), run `--watch` as a login item or user service (layer 2). That catches every edit, whatever made it.

  Offer `scripts/doctor.py --report` as a daily scheduled job, but don't install it without a yes.

`docs/portability.md` in the kit has a worked example for one harness.

## Step 5: the first source, end to end

First, replace the `<!-- FILL -->` "Sources" block in the vault's `skills/sync/SKILL.md` with the real details of the source the user picked. Then follow that skill for the source. Prefer a standard connector protocol (MCP) if the harness supports one, then the tool's own CLI or API, then exported files dropped into `_processing/raw/`. Run it once with the user watching. Fix the procedure in `SKILL.md` wherever it didn't match reality. Add the next source only after this one has worked for about a week.

## Step 6: hand-off

Tell the user, briefly:
- what was created
- the two phrases they'll actually use: **"sync my vault"** and **"that's wrong, actually..."** (which triggers `correct`)
- which automation is running and what triggers it
- what's deliberately *not* built yet (the `catalog/` skills), and the signal that means it's time to add each one

Delete the temporary kit clone.

---

## Growing it later

Offer each of these only once the need shows up, and ask first. Copy the template from `catalog/skills/<name>/` and adapt it to the vault:

| Skill | Add it when |
|---|---|
| `weekly` | There are 2+ sources, or the commitments list is getting long |
| `daily-capture` | The user wants daily notes but faces a blank page |
| `process-inbox` | Files are piling up in `_processing/raw/` |
| `doctor` | Drift shows up: duplicate commitments, dead links, stale statuses |
| `ingest-source` | A new source needs its own handling (transcription tool, voice notes, video, exports) |
| `voice` | The agent drafts messages the user sends, and they keep editing the tone |
| `tracker` | Something has numbers where a wrong value hurts (medication stock, money, deadlines) |

## Updating from the kit

The vault's `AGENTS.md` records `kit_version`. When the user asks to update:
1. Fetch the kit's `VERSION` and `CHANGELOG.md`.
2. Diff the kit's `scaffold/scripts/` and `scaffold/skills/` against the vault's copies.
3. Show the user what changed. The user's own edits win. Never overwrite a file they changed without showing the diff.
4. Update `kit_version` after applying.
