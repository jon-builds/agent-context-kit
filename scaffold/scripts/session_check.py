#!/usr/bin/env python3
"""Session-start nudge: stale sources, oversized living docs, failed pushes, open drift.

Prints nothing when all is well (use --verbose to print an all-clear).
Always exits 0 so it can never block a session.

Run it from a harness session-start hook, or have the agent run it at the start of every session.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I too
from vaultlib import AI, git_dir, load_config, size_findings, stale_findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--verbose", action="store_true", help="print an all-clear when nothing is wrong")
    args = ap.parse_args()

    try:
        cfg = load_config()
        lines = stale_findings(cfg) + size_findings(cfg)

        gd = git_dir()
        if gd and (gd / "vault-push-failed").exists():
            msg = (gd / "vault-push-failed").read_text(encoding="utf-8").strip().splitlines()[:1]
            lines.append(
                "last push failed"
                + (f" ({msg[0]})" if msg else "")
                + " - commits are safe locally; run: git pull --rebase && git push"
            )

        if gd and (gd / "vault-commit-failed").exists():
            msg = (gd / "vault-commit-failed").read_text(encoding="utf-8").strip()
            lines.append(f"last auto-commit failed ({msg}) - run: git status")

        report = AI / "drift-report.md"
        if report.exists():
            m = re.search(r"^issues:\s*(\d+)", report.read_text(encoding="utf-8"), re.M)
            if m and int(m.group(1)) > 0:
                lines.append(f"{m.group(1)} drift issue(s) in _ai-context/drift-report.md")

        if lines:
            print("Vault check:")
            for line in lines:
                print(f"  - {line}")
        elif args.verbose:
            print("Vault check: all clear")
    except Exception as e:  # never block a session
        print(f"Vault check failed to run: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
