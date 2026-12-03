# agent-context-kit

A starter kit for building a **personal context vault**: a git-backed folder of markdown notes that your AI agent reads at the start of every session and keeps up to date. Over time the agent builds up the context it needs for your work, so you stop re-explaining your projects, your people and what was decided last week.

The kit works with any harness and any model. The vault is plain markdown, the procedures are markdown files, and the automation is standard-library Python scripts. The only parts specific to one tool are thin adapter files that point at those.

## Quick start

Open your agent in an **empty folder** where you want the vault to live, and paste:

```text
Read https://raw.githubusercontent.com/jon-builds/agent-context-kit/main/SETUP.md and follow it to set up my context vault in this folder.
```

The agent interviews you first: which tools hold your context, how your meetings are captured, your projects and your people. It then proposes a structure and waits for your yes before creating anything. Nothing is recorded, connected or pushed without your say-so.

**You need:**
- an agent that can read and write files and, ideally, run shell commands
- `git`
- Python 3.9 or later

Obsidian is optional, if you want a nice viewer.

## What you end up with

```text
your-vault/
├── AGENTS.md            # the router the agent reads first: structure, where things are, rules
├── 1-projects/<slug>/   # one hub note per project, plus monthly meeting/email digests
├── 2-areas/  3-resources/  4-archive/
├── journal/             # daily notes, weekly reflections
├── _ai-context/         # living state: active-context, people, sync-log, aliases
├── _processing/raw/     # drop zone for files you want filed
├── skills/              # procedures the agent follows (sync, correct, ...)
├── scripts/             # deterministic automation (session check, auto-commit, doctor)
└── templates/
```

## The ideas behind it

1. **The agent keeps it current.** Any action that makes a living doc stale updates that doc before the agent finishes.
2. **Corrections propagate.** A wrong fact gets fixed everywhere it appears. Then its cause gets fixed, so it doesn't come back.
3. **The vault is a cache, not the truth.** Current external state (tickets, tasks, calendar, code) is checked live before anyone acts on it.
4. **Meeting evidence is explicit.** AI summaries guess at who said what. The vault records how each meeting was captured (transcript, summary, notes, or your account) and never writes a claim about a person from a stronger source than it has.
5. **Scripts own anything deterministic** (dates, arithmetic, dedup, git, drift checks). The model owns judgment and writing.
6. **It grows when something hurts.** It starts small. A procedure becomes a skill after you've done it by hand 2-3 times, and a check becomes a script when drift shows up. The `catalog/` folder holds ready-made templates for that moment.

More detail: [`docs/principles.md`](docs/principles.md) · [`docs/portability.md`](docs/portability.md)

## Repo layout

| Path | What it is |
|---|---|
| `SETUP.md` | The instructions your agent follows |
| `AGENTS.md` | A guard for agents that open this repo directly: this is a kit, not a vault |
| `scaffold/` | Copied into your new vault at setup |
| `catalog/` | Optional skills, copied in only when you ask for them |
| `MANIFEST.txt` | Every file in `scaffold/` and `catalog/`, for agents that can fetch URLs but can't clone |
| `tests/smoke_test.sh` | Builds a throwaway vault and exercises the scripts |

## Updating

Your vault's `AGENTS.md` records the kit version it was built from. To update, ask your agent: *"Check agent-context-kit for a newer version and show me what changed before applying anything."* See the "Updating from the kit" section in `SETUP.md`.

## License

MIT. See [`LICENSE`](LICENSE).
