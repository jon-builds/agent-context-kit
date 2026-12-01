# Portability: running the vault with any harness or model

The vault has three layers. Only the last one is specific to your tool.

| Layer | Lives in | Specific to a harness? |
|---|---|---|
| Knowledge | markdown notes, `_ai-context/` | No |
| Procedures | `skills/<name>/SKILL.md`, `AGENTS.md` | No |
| Automation | `scripts/*.py` (standard library only) | No |
| **Adapters** | whatever your harness reads | **Yes, and kept thin** |

Switching harness means rewriting the adapters. Nothing else changes.

## Adapter 1: the instructions file
`AGENTS.md` is canonical, and many harnesses read that filename natively. If yours expects a different name, check its docs. Then point that file at `AGENTS.md`:
```sh
ln -s AGENTS.md <EXPECTED_NAME>.md          # symlink (macOS/Linux)
# or a one-line file:
echo "Read AGENTS.md in this folder and follow it." > <EXPECTED_NAME>.md
```
Never keep two copies of the content: they will drift.

## Adapter 2: skills
- **Your harness loads skills or commands natively:** expose each `skills/<name>/SKILL.md` in the location it expects, with a symlink or a one-line wrapper ("Follow skills/<name>/SKILL.md"). The `name` and `description` frontmatter follows a common skill format, so many harnesses can read the files as they are.
- **It doesn't:** the Skills table in `AGENTS.md` maps trigger phrases to files. That works everywhere, because it's just instructions.

## Adapter 3: automation triggers
Most reliable first:

1. **OS scheduler.** It runs whether or not any agent is open. It runs without a model and usually without logged-in connectors, so only deterministic, local jobs belong here (`doctor.py --report`, a `--watch` auto-commit).
   - cron (Linux/macOS): `30 7 * * * cd /path/to/vault && python3 scripts/doctor.py --report`
   - launchd (macOS): a `~/Library/LaunchAgents/*.plist` with `StartCalendarInterval`, or `KeepAlive` for `--watch`
   - systemd (Linux): a user `.service` plus a `.timer`
   - Windows: Task Scheduler, action `python scripts\doctor.py --report`, start in the vault folder
2. **File watcher.** `python3 scripts/auto_commit.py --watch` as a login item or user service. It commits after every quiet period, whatever edited the files: an agent, Obsidian, or you.
3. **Harness lifecycle hooks.** Session start → `session_check.py`. After a file edit → `auto_commit.py --background`.
4. **An instruction in `AGENTS.md`** ("At the start of every session, run `python3 scripts/session_check.py`"). This is the least reliable layer, because a model can skip it. Use it only when nothing above is available.

## Worked example: Claude Code
This is one harness's adapter set, shown as an example of how thin adapters can be. Check your own harness's docs for its equivalents.

- **Instructions:** Claude Code reads `CLAUDE.md`, so `ln -s AGENTS.md CLAUDE.md`.
- **Skills:** it loads `.claude/skills/<name>/SKILL.md`, so `mkdir -p .claude/skills && ln -s ../../skills/sync .claude/skills/sync` (repeat per skill).
- **Hooks:** in `.claude/settings.json`:
  ```json
  {
    "hooks": {
      "SessionStart": [
        { "hooks": [{ "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/session_check.py\"" }] }
      ],
      "PostToolUse": [
        { "matcher": "Write|Edit",
          "hooks": [{ "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/auto_commit.py\" --background" }] }
      ]
    }
  }
  ```

## Models
The procedures are written explicitly enough for a mid-tier model to follow: exact paths, numbered steps, and the checks to run before reporting done. If you use a smaller model:
- Keep `AGENTS.md` short. Move anything longer into notes it points to.
- Lean harder on scripts. Anything you catch the model getting wrong twice is a candidate.
- Keep the evidence policy at its strictest setting. Smaller models paraphrase more freely.

## Connectors
Reach each source the most standard way available:
1. a standard tool protocol (MCP), if your harness supports it
2. the tool's own CLI or API
3. exports dropped into `_processing/raw/`

The `sync` skill records the route per source, so swapping routes later only changes the "How to reach it" line.
