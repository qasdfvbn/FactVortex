#!/usr/bin/env bash
# Commit the publishing records (content/, CONTENT_CALENDAR.md) to main. When another job saved at
# the same moment, both records are kept: files are re-applied on top of main and the two
# publish_state.json versions are merged per video and platform (yt/sync_state.py).
# Usage: tools/save_state.sh "commit message"
set -u
msg="$1"
git config user.name "Fact Vortex Bot"
git config user.email "actions@users.noreply.github.com"
python -m growth.inventory >/dev/null 2>&1 || echo "inventory not rebuilt"
python -m growth.marketing all >/dev/null 2>&1 || echo "marketing packages not rebuilt"
# Everything the records and the generated reports touch (MONTH_READINESS.md is rebuilt by the
# inventory; leaving it out kept an unstaged change that blocked every retry).
add_records() { for p in content CONTENT_CALENDAR.md MONTH_READINESS.md docs/credits research; do
  [ -e "$p" ] && git add -A -- "$p"; done; return 0; }
add_records
git commit -qm "$msg" || exit 0
for i in 1 2 3 4; do
  git pull --rebase --autostash -q && git push -q && exit 0
  git rebase --abort 2>/dev/null || true
  mine=$(mktemp -d)
  git diff --no-renames --name-only --diff-filter=d HEAD~1 HEAD -- content docs/credits research MONTH_READINESS.md > $mine/files
  git diff --no-renames --name-only --diff-filter=D HEAD~1 HEAD -- content > $mine/gone
  cp content/publish_state.json $mine/state.json 2>/dev/null || echo '{"videos": {}}' > $mine/state.json
  tar -cf $mine/files.tar -T $mine/files 2>/dev/null || true
  git fetch -q origin main && git reset -q --hard origin/main && cp content/publish_state.json $mine/theirs.json
  tar -xf $mine/files.tar 2>/dev/null || true
  xargs -r rm -f < $mine/gone
  python -m yt.sync_state $mine/state.json $mine/theirs.json content/publish_state.json
  python -m growth.inventory >/dev/null 2>&1 || true
  add_records
  git commit -qm "$msg (records merged)" || exit 0
  sleep $((i * 5))
done
exit 1
