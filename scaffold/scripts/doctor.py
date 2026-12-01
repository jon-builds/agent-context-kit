#!/usr/bin/env python3
"""Find drift in the vault. Read-only unless --report.

Checks:
  - notes missing YAML frontmatter (or a `type:` field), or with unfilled {{placeholders}}
  - wikilinks that don't resolve to a file
  - project/area folders with no row in AGENTS.md, and rows pointing at missing folders
  - open commitments with no Source, or whose source date is older than commitment_age_days
  - living docs over the size limit; sources overdue for a sync

  doctor.py            print findings
  doctor.py --report   also write _ai-context/drift-report.md (session_check.py reads its issue count)
  doctor.py --strict   exit 1 when anything is found (for CI or a pre-commit hook)

Fixes are deliberately left to the agent or the user: add an auto-fix here only once
a fix has proven mechanical and safe several times.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I too
from vaultlib import AI, VAULT, load_config, markdown_table_after, size_findings, stale_findings

SKIP_DIRS = {".git", ".obsidian", "templates", "skills", "scripts", "_processing", "node_modules"}
SKIP_FILES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md"}
WIKILINK = re.compile(r"\[\[([^\]|#\n]+)(?:#[^\]|\n]*)?(?:\|[^\]\n]*)?\]\]")
FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)


def notes() -> list[Path]:
    out = []
    for p in VAULT.rglob("*.md"):
        rel = p.relative_to(VAULT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        out.append(p)
    return out


def all_files_index() -> tuple[set[str], set[str]]:
    names, paths = set(), set()
    for p in VAULT.rglob("*"):
        rel = p.relative_to(VAULT)
        if p.is_dir() or ".git" in rel.parts:
            continue
        names.add(p.name.lower())
        paths.add(rel.as_posix().lower())
        if p.suffix == ".md":
            names.add(p.stem.lower())
            paths.add(rel.with_suffix("").as_posix().lower())
    return names, paths


def check_frontmatter(files: list[Path]) -> list[str]:
    found = []
    for p in files:
        rel = p.relative_to(VAULT).as_posix()
        if p.name in SKIP_FILES or "/archive/" in f"/{rel}" or rel.startswith("journal/unmatched/"):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if not text.startswith("---"):
            found.append(f"{rel}: no YAML frontmatter")
            continue
        end = text.find("\n---", 3)
        if end == -1:
            found.append(f"{rel}: frontmatter is not closed")
        elif not re.search(r"^type:\s*\S", text[3:end], re.M):
            found.append(f"{rel}: frontmatter has no type")
        body = HTML_COMMENT.sub("", INLINE_CODE.sub("", FENCE.sub("", text)))
        if "{{" in body or re.search(r"^(?:[\w-]+:\s*|#+ .*)YYYY-MM-DD", body, re.M):
            found.append(f"{rel}: unfilled template placeholder")
    return found


def check_links(files: list[Path]) -> list[str]:
    names, paths = all_files_index()
    found = []
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        text = HTML_COMMENT.sub("", INLINE_CODE.sub("", FENCE.sub("", text)))
        for m in WIKILINK.finditer(text):
            target = m.group(1).strip().lower().rstrip("/")
            if "{{" in target:
                continue
            bare = target[:-3] if target.endswith(".md") else target
            if target in names or target in paths or bare in paths:
                continue
            found.append(f"{p.relative_to(VAULT).as_posix()}: broken link [[{m.group(1).strip()}]]")
    return found


def check_project_table() -> list[str]:
    agents = VAULT / "AGENTS.md"
    if not agents.exists():
        return ["AGENTS.md is missing"]
    text = HTML_COMMENT.sub("", agents.read_text(encoding="utf-8"))
    listed = set(re.findall(r"(?:1-projects|2-areas|4-archive)/([a-z0-9][a-z0-9-]*)/", text))
    found = []
    for area in ("1-projects", "2-areas"):
        base = VAULT / area
        if not base.exists():
            continue
        for d in sorted(x for x in base.iterdir() if x.is_dir()):
            if (d / f"{d.name}.md").exists() and d.name not in listed:
                found.append(f"{area}/{d.name}/ has no row in AGENTS.md")
            if not (d / f"{d.name}.md").exists():
                found.append(f"{area}/{d.name}/ has no hub note {d.name}.md")
    for slug in sorted(listed):
        if not any((VAULT / a / slug).exists() for a in ("1-projects", "2-areas", "4-archive")):
            found.append(f"AGENTS.md lists '{slug}' but no folder exists")
    return found


def check_commitments(cfg: dict) -> list[str]:
    path = AI / "active-context.md"
    if not path.exists():
        return []
    now = datetime.now(timezone.utc).date()
    found = []
    for row in markdown_table_after(path.read_text(encoding="utf-8"), "My Commitments"):
        what = row.get("commitment", "").strip()
        status = row.get("status", "").strip().lower()
        source = row.get("source", "").strip()
        if not what or status not in ("open", "overdue", ""):
            continue
        if not source:
            found.append(f"commitment '{what[:60]}' has no Source")
            continue
        m = re.search(r"(\d{4}-\d{2}-\d{2})", source)
        if m and not row.get("due", "").strip():
            try:
                age = (now - datetime.strptime(m.group(1), "%Y-%m-%d").date()).days
            except ValueError:
                continue
            if age > cfg["commitment_age_days"]:
                found.append(f"commitment '{what[:60]}' open {age}d with no due date - still live, done, or dropped?")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description="Find drift in the vault.")
    ap.add_argument("--report", action="store_true", help="write _ai-context/drift-report.md")
    ap.add_argument("--strict", action="store_true", help="exit 1 if anything is found")
    args = ap.parse_args()

    cfg = load_config()
    files = notes()
    sections = {
        "Frontmatter": check_frontmatter(files),
        "Broken links": check_links(files),
        "Project table": check_project_table(),
        "Commitments": check_commitments(cfg),
        "Living doc size": size_findings(cfg),
        "Sync freshness": stale_findings(cfg),
    }
    total = sum(len(v) for v in sections.values())

    if total == 0:
        print("doctor: no drift found")
    else:
        print(f"doctor: {total} issue(s)")
        for name, items in sections.items():
            if items:
                print(f"\n{name}")
                for i in items:
                    print(f"  - {i}")

    if args.report:
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        lines = ["---", "type: drift-report", f"generated: {stamp}", f"issues: {total}", "---", "", "# Drift report", ""]
        for name, items in sections.items():
            lines.append(f"## {name}")
            if items:
                lines.extend(f"- {i}" for i in items)
            else:
                lines.append("- none")
            lines.append("")
        (AI / "drift-report.md").write_text("\n".join(lines), encoding="utf-8")

    return 1 if (args.strict and total) else 0


if __name__ == "__main__":
    sys.exit(main())
