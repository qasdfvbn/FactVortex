# Start here (new Claude session or new maintainer)

Fact Vortex is an automated science channel: English Shorts and real-footage documentaries,
published to YouTube, Instagram and Facebook by GitHub Actions. No Claude session is needed for
publishing; Claude is only needed for development.

## Read in this order
0. **PUBLISHED_CONTENT_PROTECTION.md**: the no-deletion policy and the daily read-only monitor.
1. **PROJECT_STATUS.md**: what is live today, links, open items.
2. **PROJECT_MEMORY.md**: decisions and the owner's standing rules (follow them exactly).
3. **PROJECT_ARCHITECTURE.md**: modules and data flow.
4. **AUTOMATION_GUIDE.md**: workflows, the slot clock, how to restart things.
5. **PUBLISHING_SCHEDULE.md**: slots in UTC and Jordan time.
6. Then as needed: CONTENT_STRATEGY.md, STYLE_GUIDE.md, MARKETING_STRATEGY.md, VIDEO_RESEARCH_GUIDE.md,
   RECOVERY_GUIDE.md, SECURITY_GUIDE.md, ACCOUNT_HANDOVER.md, COST_REPORT.md, MONTH_READINESS.md (generated),
   CONTENT_CALENDAR.md (generated), DEVELOPMENT_PROGRESS.md (history), ENGINE.md (cinematic studio).

## Ten rules that matter most
0. **Never delete, hide, unlist or re-upload published content** (PUBLISHED_CONTENT_PROTECTION.md).
   Weak numbers are not an error. Only the owner removes a video, by hand, per video.
1. Never print, log or commit secrets; they live only in GitHub Secrets (SECURITY_GUIDE.md).
2. Never change publishing times or the 3 real + 2 creative split without the owner's approval.
3. Never publish the same video twice; keep `is_repeat`, `content/publish_state.json` and caption dedupe.
4. Never publish the robotic fallback voice; never publish a video that failed QC.
5. Never delete published content, scripts or videos; never disable publishing code.
6. No paid services, no fake engagement, no clickbait, no copying other creators.
7. Never claim success without a log line or link that proves it.
8. Develop on `feature/shorts-real`, run `python -m pytest -q`, then merge to `main` (see below).
9. Commits that touch `.github/workflows/` must be authored by the owner identity (cron runs as the last author).
10. Do not run `python -m studio.doc2shorts plan` locally (it rewrites the real schedule).

## Everyday commands
```bash
python -m pytest -q                                   # all tests (about 2 minutes)
python -m growth.inventory                            # rebuild CONTENT_CALENDAR.md / MONTH_READINESS.md
python -m studio.creative content/creative/<id>.json  # preview a creative Short (local voice = espeak)
python -m yt.run --dry-run                            # render + check the next Short, publish nothing
python -m growth.marketing all                        # rebuild packaging proposals
```

## Merge procedure
```bash
git push https://github.com/qasdfvbn/FactVortex feature/shorts-real
git fetch https://github.com/qasdfvbn/FactVortex main
git checkout main-merge && git reset --hard FETCH_HEAD && git merge --no-ff feature/shorts-real
python -m pytest -q && git push https://github.com/qasdfvbn/FactVortex main-merge:main
git checkout feature/shorts-real
```
(Owner identity for workflow changes: `git -c user.name=qasdfvbn -c user.email=190007505+qasdfvbn@users.noreply.github.com commit ...`)
