#!/usr/bin/env python3
"""Commit and push vault changes once a burst of edits has settled.

Three ways to run it:
  auto_commit.py               wait the debounce period, then commit if edits have stopped
  auto_commit.py --background  same, but detached (use from a harness post-edit hook so it never blocks)
  auto_commit.py --watch       poll forever and commit after each quiet period (a login item / service;
                               works with any harness, or none)

Safety:
  - skips while a rebase, merge, cherry-pick or revert is in progress
  - a lock in .git/ serialises concurrent runs
  - on push failure: one `pull --rebase --autostash` and a retry; if that fails, writes
    .git/vault-push-failed, notifies once, and keeps committing locally (no data lost)
"""
from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I too
from vaultlib import VAULT, git_dir, load_config

LOCK_STALE_SECONDS = 120


def git(*args: str, check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=VAULT, capture_output=True, text=True, check=check)


def op_in_progress(gd: Path) -> bool:
    markers = ["rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG"]
    return any((gd / m).exists() for m in markers)


def changed_paths() -> list[str]:
    out = git("status", "--porcelain=v1", "-z", "--untracked-files=all").stdout
    entries = out.split("\0")
    paths, skip = [], False
    for e in entries:
        if skip:
            skip = False
            continue
        if len(e) < 4:
            continue
        status, path = e[:2], e[3:]
        paths.append(path)
        if status[0] in "RC":  # rename/copy: next entry is the old path
            skip = True
    return paths


def newest_mtime(paths: list[str]) -> float:
    newest = 0.0
    for p in paths:
        try:
            newest = max(newest, (VAULT / p).stat().st_mtime)
        except OSError:
            continue  # deleted or moved away: nothing to wait for
    return newest


def scope_for(paths: list[str]) -> str:
    tops = set()
    for p in paths:
        parts = Path(p).parts
        if len(parts) >= 2 and parts[0] in ("1-projects", "2-areas"):
            tops.add(parts[1])
        elif len(parts) >= 2:
            tops.add(parts[0])
        else:
            tops.add("root")
    return tops.pop() if len(tops) == 1 else "mixed"


def notify(message: str) -> None:
    if os.environ.get("VAULT_NO_DESKTOP_NOTIFY"):
        print(f"[vault] {message}", file=sys.stderr)
        return
    try:
        if platform.system() == "Darwin" and shutil.which("osascript"):
            safe = message.replace('"', "'")
            subprocess.run(["osascript", "-e", f'display notification "{safe}" with title "Vault"'], timeout=5)
            return
        if platform.system() == "Linux" and shutil.which("notify-send"):
            subprocess.run(["notify-send", "Vault", message], timeout=5)
            return
    except Exception:
        pass
    print(f"[vault] {message}", file=sys.stderr)


class Lock:
    def __init__(self, gd: Path):
        self.path = gd / "vault-autocommit.lock"
        self.held = False

    def __enter__(self):
        try:
            if self.path.exists() and time.time() - self.path.stat().st_mtime > LOCK_STALE_SECONDS:
                self.path.rmdir()
            self.path.mkdir()
            self.held = True
        except OSError:
            self.held = False
        return self

    def __exit__(self, *exc):
        if self.held:
            try:
                self.path.rmdir()
            except OSError:
                pass


def push(gd: Path) -> None:
    if not load_config().get("push", False):
        return  # local-only until the remote is confirmed private (scripts/config.json "push": true)
    remotes = git("remote").stdout.split()
    if not remotes:
        return
    remote = "origin" if "origin" in remotes else remotes[0]
    branch = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    sentinel = gd / "vault-push-failed"

    result = git("push", remote, f"HEAD:{branch}")
    if result.returncode != 0:
        pulled = git("pull", "--rebase", "--autostash", remote, branch)
        if pulled.returncode != 0 and op_in_progress(gd):
            git("rebase", "--abort")
        result = git("push", remote, f"HEAD:{branch}")

    if result.returncode == 0:
        if sentinel.exists():
            sentinel.unlink()
            print("[vault] push recovered", file=sys.stderr)
        return

    first_failure = not sentinel.exists()
    reason = (result.stderr or "unknown error").strip().splitlines()[-1][:200]
    sentinel.write_text(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {reason}\n", encoding="utf-8")
    if first_failure:
        notify("Vault push failed - commits are safe locally. Run: git pull --rebase && git push")


def commit_now(gd: Path) -> bool:
    with Lock(gd) as lock:
        if not lock.held or op_in_progress(gd):
            return False
        git("add", "-A")
        staged = [p for p in git("diff", "--cached", "--name-only").stdout.splitlines() if p]
        if not staged:
            return False
        subject = f"vault({scope_for(staged)}): {len(staged)} file{'s' if len(staged) != 1 else ''}"
        body = "\n".join(staged[:200]) + ("\n..." if len(staged) > 200 else "")
        r = git("commit", "-m", subject, "-m", body)
        failed = gd / "vault-commit-failed"
        if r.returncode != 0:
            reason = (r.stderr or r.stdout or "unknown error").strip().splitlines()[-1][:200]
            failed.write_text(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {reason}\n", encoding="utf-8")
            print(f"[vault] commit failed: {reason}", file=sys.stderr)
            return False
        if failed.exists():
            failed.unlink()
        push(gd)
        return True


def run_once(gd: Path, debounce: float) -> None:
    time.sleep(debounce)
    paths = changed_paths()
    if not paths:
        return
    if time.time() - newest_mtime(paths) < debounce:
        return  # still being edited; the run triggered by the latest edit will commit
    commit_now(gd)


def run_watch(gd: Path, debounce: float, interval: float) -> None:
    while True:
        paths = changed_paths()
        if paths and time.time() - newest_mtime(paths) >= debounce:
            commit_now(gd)
        time.sleep(interval)


def main() -> int:
    cfg = load_config()
    ap = argparse.ArgumentParser(description="Commit and push vault changes after edits settle.")
    ap.add_argument("--debounce", type=float, default=float(cfg["debounce_seconds"]))
    ap.add_argument("--background", action="store_true", help="detach and return immediately")
    ap.add_argument("--watch", action="store_true", help="poll forever")
    ap.add_argument("--interval", type=float, default=5.0, help="poll interval for --watch (seconds)")
    args = ap.parse_args()

    if not shutil.which("git"):
        print("[vault] git not found", file=sys.stderr)
        return 0
    gd = git_dir()
    if gd is None:
        print("[vault] not a git repository - run git init first", file=sys.stderr)
        return 0

    if args.background:
        cmd = [sys.executable, str(Path(__file__).resolve()), "--debounce", str(args.debounce)]
        log = open(gd / "vault-autocommit.log", "a", encoding="utf-8")  # background errors land here
        kwargs = {"cwd": VAULT, "stdin": subprocess.DEVNULL, "stdout": log, "stderr": log}
        if os.name == "nt":
            kwargs["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen(cmd, **kwargs)
        return 0

    if args.watch:
        run_watch(gd, args.debounce, args.interval)
    else:
        run_once(gd, args.debounce)
    return 0


if __name__ == "__main__":
    sys.exit(main())
