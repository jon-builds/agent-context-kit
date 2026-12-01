"""Shared helpers for the vault scripts. Python 3.8+, standard library only."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
AI = VAULT / "_ai-context"

DEFAULT_CONFIG = {
    "stale_days": {"default": 7},  # per-source overrides: {"default": 7, "Email": 3}
    "living_doc_max_kb": 100,
    "living_docs": [
        "_ai-context/active-context.md",
        "_ai-context/sync-log.md",
        "_ai-context/people.md",
    ],
    "debounce_seconds": 3,
    "push": False,  # set true only after the remote is confirmed PRIVATE
    "commitment_age_days": 30,
}


def load_config() -> dict:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    path = VAULT / "scripts" / "config.json"
    if path.exists():
        try:
            user = json.loads(path.read_text(encoding="utf-8"))
            for k, v in user.items():
                if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                    cfg[k].update(v)
                else:
                    cfg[k] = v
        except (OSError, ValueError) as e:
            print(f"warning: ignoring scripts/config.json ({e})")
    return cfg


def parse_iso(text: str) -> datetime | None:
    text = text.strip().strip("`")
    if not text:
        return None
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def markdown_table_after(text: str, heading: str) -> list[dict]:
    """Rows of the first markdown table under `## heading`, as dicts keyed by lowercased header."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^#{1,6}\s+" + re.escape(heading) + r"\s*$", line.strip(), re.I):
            start = i + 1
            break
    if start is None:
        return []
    header, rows = None, []
    for line in lines[start:]:
        s = line.strip()
        if s.startswith("#"):
            break
        if not s.startswith("|"):
            if header is not None and rows:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(dict(zip(header, cells)))
    return rows


def sync_sources() -> list[tuple[str, datetime | None, str]]:
    """(source, last_pulled, raw_cell) for each row of the sync-log 'Last pulled' table."""
    path = AI / "sync-log.md"
    if not path.exists():
        return []
    out = []
    for row in markdown_table_after(path.read_text(encoding="utf-8"), "Last pulled"):
        name = row.get("source", "").strip()
        raw = row.get("last pulled", "").strip()
        if name:
            out.append((name, parse_iso(raw), raw))
    return out


def stale_findings(cfg: dict, now: datetime | None = None) -> list[str]:
    now = now or datetime.now(timezone.utc)
    found = []
    for name, when, raw in sync_sources():
        limit = cfg["stale_days"].get(name, cfg["stale_days"].get("default", 7))
        if when is None:
            found.append(f"sync-log: '{name}' has no valid ISO timestamp ({raw or 'empty'})")
            continue
        age = (now - when).total_seconds() / 86400
        if age > limit:
            found.append(f"'{name}' last pulled {age:.0f}d ago (limit {limit}d) - run a sync")
    return found


def size_findings(cfg: dict) -> list[str]:
    found = []
    for rel in cfg["living_docs"]:
        p = VAULT / rel
        if p.exists():
            kb = p.stat().st_size / 1024
            if kb > cfg["living_doc_max_kb"]:
                found.append(
                    f"{rel} is {kb:.0f}KB (limit {cfg['living_doc_max_kb']}KB) - rotate older blocks to _ai-context/archive/"
                )
    return found


def git_dir() -> Path | None:
    p = VAULT / ".git"
    if p.is_dir():
        return p
    if p.is_file():  # worktree / submodule: "gitdir: <path>"
        target = p.read_text(encoding="utf-8").split(":", 1)[-1].strip()
        return (VAULT / target).resolve()
    return None
