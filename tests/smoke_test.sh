#!/usr/bin/env bash
# Build a throwaway vault from scaffold/ and exercise every script.
# Usage: tests/smoke_test.sh   (needs bash, git, python3; touches nothing outside a temp dir)
set -uo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'pkill -f "$TMP/vault/scripts/auto_commit.py" 2>/dev/null; rm -rf "$TMP"' EXIT
export VAULT_NO_DESKTOP_NOTIFY=1 GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid \
       GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid
PY="python3 -I"
pass=0; fail=0
ok()   { echo "  PASS  $1"; pass=$((pass+1)); }
bad()  { echo "  FAIL  $1"; fail=$((fail+1)); }
check(){ if eval "$2"; then ok "$1"; else bad "$1"; fi; }

V="$TMP/vault"
commits() { git -C "$V" rev-list --count HEAD 2>/dev/null || echo 0; }

echo "== scaffold"
git init -q --bare "$TMP/remote.git"
mkdir -p "$V" && cp -R "$KIT/scaffold/." "$V/"
mv "$V/AGENTS.md.tmpl" "$V/AGENTS.md"
git -C "$V" init -q -b main && git -C "$V" remote add origin "$TMP/remote.git"
mkdir -p "$V/1-projects/kitchen-reno"
sed -e 's/{{date}}/2026-01-01/' -e 's/{{title}}/Kitchen renovation/' \
  "$V/templates/project.md" > "$V/1-projects/kitchen-reno/kitchen-reno.md"
$PY - "$V/AGENTS.md" <<'EOF'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
t = t.replace("|---|---|---|\n<!-- FILL: one row per project",
              "|---|---|---|\n| Kitchen renovation | `1-projects/kitchen-reno/kitchen-reno.md` | Active |\n<!-- FILL: one row per project", 1)
p.write_text(t)
EOF
sed -i.bak 's/YYYY-MM-DD/2026-01-01/g' "$V/_ai-context/active-context.md" "$V/_ai-context/people.md" && rm "$V"/_ai-context/*.bak
git -C "$V" add -A && git -C "$V" commit -qm init && git -C "$V" push -q origin main 2>/dev/null
check "scaffold copies and commits" '[ "$(commits)" = 1 ]'

echo "== doctor"
out="$($PY "$V/scripts/doctor.py")"
check "filled-in fresh vault has no drift" 'grep -q "no drift found" <<<"$out" || { echo "$out"; false; }'
echo -e "---\ntype: daily\n---\nSee [[does-not-exist]] and [[kitchen-reno]]." > "$V/journal/2026-01-02.md"
echo "no frontmatter here" > "$V/3-resources/loose.md"
echo "Budget: {{budget}}" >> "$V/1-projects/kitchen-reno/kitchen-reno.md"
mkdir -p "$V/1-projects/orphan" && echo -e "---\ntype: project\n---" > "$V/1-projects/orphan/orphan.md"
$PY - "$V/_ai-context/active-context.md" <<'EOF'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
t = t.replace("| Commitment | Project | Source | Due | Status |\n|---|---|---|---|---|",
              "| Commitment | Project | Source | Due | Status |\n|---|---|---|---|---|\n| Get three quotes | kitchen-reno | [[2020-01-01-call]] | | open |\n| Pick tiles | kitchen-reno | | | open |", 1)
p.write_text(t)
EOF
out="$($PY "$V/scripts/doctor.py" --report)"; $PY "$V/scripts/doctor.py" --strict >/dev/null; strict=$?
check "flags broken wikilink"            'grep -q "broken link \[\[does-not-exist\]\]" <<<"$out"'
check "resolves valid wikilink"          '! grep -q "\[\[kitchen-reno\]\]" <<<"$out"'
check "flags missing frontmatter"        'grep -q "3-resources/loose.md: no YAML frontmatter" <<<"$out"'
check "flags unfilled placeholder"       'grep -q "kitchen-reno.md: unfilled template placeholder" <<<"$out"'
check "flags project missing from table" 'grep -q "1-projects/orphan/ has no row" <<<"$out"'
check "flags aging commitment"           'grep -q "Get three quotes.*open" <<<"$out"'
check "flags commitment without source"  'grep -q "Pick tiles.*no Source" <<<"$out"'
check "--strict exits 1 on drift"        '[ "$strict" = 1 ]'
check "--report writes issue count"      'grep -q "^issues: [1-9]" "$V/_ai-context/drift-report.md"'

sed -i.bak '/{{budget}}/d' "$V/1-projects/kitchen-reno/kitchen-reno.md" && rm "$V/1-projects/kitchen-reno/kitchen-reno.md.bak"
check "pycache is git-ignored" 'git -C "$V" check-ignore -q scripts/__pycache__/x.pyc'
echo "== session_check"
out="$($PY "$V/scripts/session_check.py")"
check "silent about sources when sync-log is empty" '! grep -q "last pulled" <<<"$out"'
check "surfaces drift report count"     'grep -q "drift issue" <<<"$out"'
$PY - "$V/_ai-context/sync-log.md" <<'EOF'
import sys, pathlib
from datetime import datetime, timezone
p = pathlib.Path(sys.argv[1]); t = p.read_text()
now = datetime.now(timezone.utc).isoformat(timespec="seconds")
t = t.replace("| Source | Last pulled | Notes |\n|---|---|---|",
              f"| Source | Last pulled | Notes |\n|---|---|---|\n| Meetings | 2020-01-01T09:00:00+00:00 | |\n| Email | {now} | |\n| Tasks | yesterday | |", 1)
p.write_text(t)
EOF
out="$($PY "$V/scripts/session_check.py")"
check "flags stale source"              'grep -q "Meetings.* last pulled" <<<"$out"'
check "fresh source not flagged"        '! grep -q "Email" <<<"$out"'
check "flags non-ISO timestamp"         'grep -q "Tasks.*no valid ISO" <<<"$out"'
$PY -c "import pathlib; pathlib.Path('$V/_ai-context/people.md').write_text('---\ntype: living-doc\n---\n' + 'x'*110000)"
out="$($PY "$V/scripts/session_check.py")"
check "flags oversized living doc"      'grep -q "people.md is .*KB" <<<"$out"'
git -C "$V" checkout -q -- _ai-context/people.md

echo "== auto_commit"
git -C "$V" add -A && git -C "$V" commit -qm "test fixtures" && git -C "$V" push -q origin main 2>/dev/null
echo "local only" >> "$V/journal/2026-01-02.md"
$PY "$V/scripts/auto_commit.py" --debounce 0 2>/dev/null
check "push is off by default (commits stay local)" '[ "$(git -C "$V" rev-parse HEAD)" != "$(git --git-dir="$TMP/remote.git" rev-parse main)" ]'
check "drop zone is git-ignored by default" '(echo secret > "$V/_processing/raw/statement.pdf"; git -C "$V" check-ignore -q _processing/raw/statement.pdf)'
rm -f "$V/_processing/raw/statement.pdf"
sed -i.bak 's/"push": false/"push": true/' "$V/scripts/config.json" && rm "$V/scripts/config.json.bak"
git -C "$V" commit -qam "enable push" && git -C "$V" push -q origin main 2>/dev/null
base=$(commits)
for i in 1 2 3; do echo "edit $i" >> "$V/journal/2026-01-02.md"; done
$PY "$V/scripts/auto_commit.py" --debounce 1
check "3 quick edits -> 1 commit"       '[ "$(commits)" = $((base+1)) ]'
check "commit pushed to remote"         '[ "$(git -C "$V" rev-parse HEAD)" = "$(git --git-dir="$TMP/remote.git" rev-parse main)" ]'
check "message names scope and count"   'git -C "$V" log -1 --format=%s | grep -q "^vault(journal): 1 file$"'

base=$(commits)
$PY "$V/scripts/auto_commit.py" --debounce 2 & pid=$!
sleep 1; echo "late edit" >> "$V/journal/2026-01-02.md"; wait $pid
check "skips while edits are still landing" '[ "$(commits)" = "$base" ]'
$PY "$V/scripts/auto_commit.py" --background --debounce 1
sleep 3
check "--background commits after quiet" '[ "$(commits)" = $((base+1)) ]'

base=$(commits)
mkdir -p "$V/.git/rebase-merge"; echo "during rebase" >> "$V/journal/2026-01-02.md"
$PY "$V/scripts/auto_commit.py" --debounce 0
check "skips during rebase"             '[ "$(commits)" = "$base" ]'
rmdir "$V/.git/rebase-merge"

git -C "$V" remote set-url origin "$TMP/missing.git"
echo "offline edit" >> "$V/journal/2026-01-02.md"
$PY "$V/scripts/auto_commit.py" --debounce 0 2>/dev/null
check "push failure still commits locally" '[ "$(commits)" = $((base+1)) ]'
check "push failure writes sentinel"     '[ -f "$V/.git/vault-push-failed" ]'
check "session_check reports failed push" '$PY "$V/scripts/session_check.py" | grep -q "last push failed"'
git -C "$V" remote set-url origin "$TMP/remote.git"
echo "back online" >> "$V/journal/2026-01-02.md"
$PY "$V/scripts/auto_commit.py" --debounce 0 2>/dev/null
check "recovery clears sentinel"        '[ ! -f "$V/.git/vault-push-failed" ]'
check "recovery pushes backlog"         '[ "$(git -C "$V" rev-parse HEAD)" = "$(git --git-dir="$TMP/remote.git" rev-parse main)" ]'

base=$(commits)
git -C "$V" rm -q --cached 3-resources/loose.md >/dev/null 2>&1; git -C "$V" commit -qm "untrack" >/dev/null 2>&1; base=$(commits)
echo -e "---\ntype: resource\n---" > "$V/3-resources/to-delete.md"; git -C "$V" add -A; git -C "$V" commit -qm fixture; base=$(commits)
rm "$V/3-resources/to-delete.md"
$PY "$V/scripts/auto_commit.py" --debounce 1 2>/dev/null
check "delete-only change commits"      '[ "$(commits)" = $((base+1)) ]'
mv "$V/journal/2026-01-02.md" "$V/4-archive/2026-01-02.md"
$PY "$V/scripts/auto_commit.py" --debounce 1 2>/dev/null
check "moved file commits"              '[ "$(commits)" = $((base+2)) ]'

base=$(commits)
printf '#!/bin/sh\necho "hook says no" >&2\nexit 1\n' > "$V/.git/hooks/pre-commit"; chmod +x "$V/.git/hooks/pre-commit"
echo "blocked" >> "$V/4-archive/2026-01-02.md"
$PY "$V/scripts/auto_commit.py" --debounce 0 2>/dev/null
check "commit failure writes sentinel"  '[ -f "$V/.git/vault-commit-failed" ]'
check "session_check reports failed commit" '$PY "$V/scripts/session_check.py" | grep -q "last auto-commit failed"'
rm "$V/.git/hooks/pre-commit"
$PY "$V/scripts/auto_commit.py" --debounce 0 2>/dev/null
check "next good commit clears sentinel" '[ ! -f "$V/.git/vault-commit-failed" ] && [ "$(commits)" = $((base+1)) ]'

base=$(commits)
$PY "$V/scripts/auto_commit.py" --watch --debounce 1 --interval 0.3 & wpid=$!
sleep 0.5; echo "watched edit" >> "$V/4-archive/2026-01-02.md"; sleep 3; kill $wpid 2>/dev/null; wait $wpid 2>/dev/null
check "--watch commits after quiet"     '[ "$(commits)" = $((base+1)) ]'

echo "== kit"
check "MANIFEST.txt is current" '(cd "$KIT" && diff <(grep -v "^#" MANIFEST.txt) <(bash tests/make_manifest.sh >/dev/null && grep -v "^#" MANIFEST.txt) >/dev/null)'
check "every MANIFEST path exists" '(cd "$KIT" && grep -v "^#" MANIFEST.txt | while read -r f; do [ -f "$f" ] || exit 1; done)'

echo
echo "passed: $pass  failed: $fail"
[ "$fail" = 0 ]
