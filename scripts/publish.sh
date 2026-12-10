#!/usr/bin/env bash
set -euo pipefail
kind="$1"
case "$kind" in
  analytics) files=(dashboard.svg languages.svg city.svg);;
  snake) files=(snake.svg snake-static.svg);;
  *) exit 2;;
esac
# Keep unrelated repository files untouched. Rebase/retry on concurrent updates.
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
for f in "${files[@]}"; do git add -- "assets/animations/$f"; done
python3 scripts/update_readme.py "$kind"
git add -- README.md
if git diff --cached --quiet; then exit 0; fi
git commit -m "chore(profile): refresh $kind assets"
for attempt in 1 2 3; do
  if git push origin "HEAD:refs/heads/${GITHUB_REF_NAME}"; then exit 0; fi
  git fetch origin "${GITHUB_REF_NAME}"
  git rebase FETCH_HEAD || { git rebase --abort; exit 1; }
  sleep $((attempt*2))
done
exit 1
