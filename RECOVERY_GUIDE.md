# Recovery guide

| Symptom | Likely cause | Fix |
|---|---|---|
| No video at a slot | clock chain stopped | run `slot-clock.yml` on main; it restarts the periodic jobs too |
| Job log: "narration fell back to the robotic voice" | edge-tts unavailable | nothing to do: the script stays queued, the next slot retries; creative slots fall back to a real Short |
| YouTube "quotaExceeded" / rate limit | daily upload quota | the YouTube upload is queued and `retry-publish.yml` retries after midnight Pacific; other platforms ran already |
| Instagram/Facebook `blocked … re-authorization needed` | Meta token invalid | new Page token in `META_ACCESS_TOKEN` (ACCOUNT_HANDOVER.md) |
| A platform failed 4 times | permanent error | listed under "أعطال تحتاج انتباهاً" in MONTH_READINESS.md; fix the cause, then `python -m social.publish --retry` via meta-publish.yml |
| Prerender failed for an item 3 times | footage/QC problem | shown in MONTH_READINESS.md; the slot job renders it live; if it still fails the script is parked in `content/failed/` and the next one is used |
| Documentary QC fails | footage too short / black frame | see the job's qc.md; fix the script or footage, re-run `make-documentary.yml` for it |
| save_state conflict lines in a log | two jobs saved at once | expected; the script re-applies records on top of main ("records merged") |
| Wrong schedule | — | edit `schedule.json` only with the owner's approval; never run `studio.doc2shorts plan` locally |

Nothing is ever deleted from the platforms automatically. To undo a code change: `git revert <commit>` on main (tests must pass).
