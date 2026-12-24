#!/usr/bin/env bash
# 만들기 → 점검 → 원본 저장(main) → 게시(gh-pages)
set -euo pipefail
cd "$(dirname "$0")"
MSG="${1:?사용법: bash deploy.sh \"바꾼 내용\"}"
python3 build.py
python3 check.py
git add -A
git diff --cached --quiet || git commit -qm "$MSG"
git push origin main
W="$(mktemp -d)"
trap 'git worktree remove --force "$W" 2>/dev/null || true' EXIT
git fetch -q origin gh-pages
git worktree add -q -B gh-pages "$W" origin/gh-pages
find "$W" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -r dist/. "$W"/
touch "$W/.nojekyll"
git -C "$W" add -A
git -C "$W" diff --cached --quiet || git -C "$W" commit -qm "$MSG"
git -C "$W" push origin gh-pages
