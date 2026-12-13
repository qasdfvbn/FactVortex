# Project memory: decisions and standing rules

Dates are 2026 unless noted. The owner writes in Arabic; reports to the owner are in Arabic.

## Owner's standing rules (apply always)
- Safe code changes may be made, tested and merged without asking. Ask first for: paid services, deleting published content, changing account data or sensitive permissions, dangerous or irreversible changes, changing publishing times, changing the schedule automatically.
- No fake followers, bought views, engagement bots or other violations. No invented statistics (only what the APIs return). No copying competitors. No misleading claims. No re-uploading a video to test titles.
- Suggested replies and pinned comments need the owner's approval before posting.
- Quality over quota: never publish a weak video to hit the daily count.
- Keep reports and data permanent and safe; nothing sensitive in the public repository.
- Do not disturb current publishing on YouTube, Instagram and Facebook; keep dedupe and error handling.
- No access tokens in code or logs; secrets only in GitHub Secrets; never print responses containing tokens.
- Never claim a step succeeded before verifying it.

## Key decisions
| Date | Decision | Why |
|---|---|---|
| 11 Dec | Publishing switched on for Shorts and documentaries | owner approved test videos |
| 12 Dec | Documentaries every 2 days | owner request |
| 13 Dec | Shorts slots 00:40, 02:40, 04:40, 12:40, 15:40 UTC | data: US-evening slots got far more views (schedule.json `changes`) |
| 13 Dec | `auto=false`: timing only recommends, owner decides | owner request |
| 13 Dec | Documentary time experiment: 23:10 vs 03:10 Jordan, 4 weeks | owner request |
| 13 Dec | Delivery batch 14 Dec 2026 - 13 Jan 2027: 150 Shorts, 15 documentaries, 45 documentary Shorts, rendered ahead into the ready store | owner request |
| 13 Dec | YouTube Reporting API job `channel_reach_basic_a1` created; impressions/CTR only from its reports | owner request; never invent numbers |
| 13 Dec | Weekly video research from public metadata only (no downloads, no retention/CTR of others) | master prompt; YouTube terms |
| 13 Dec | Creative engine with 6 styles; from 14 Dec 04:40 UTC slots 04:40 and 12:40 UTC are creative (90 real + 60 creative per 30 days); fallback to a real Short on any failure; no change to the split for 30 days | master prompt |
| 13 Dec | Marketing optimizations are proposals only; live captions unchanged (dedupe on first caption line) | avoid duplicate posts |
| 13 Dec | Lemo-Opuscar docs (CC BY-NC) and watch-video (no licence, downloads YouTube) not copied or automated | licensing and platform terms |

## Lessons learned
- GitHub cron barely fires in this repo: `slot-clock.yml` re-dispatches itself and restarts the other periodic jobs.
- `tools/save_state.sh` must stage generated reports, or retries fail on unstaged changes; it falls back to re-applying records on top of main.
- A clip that yields no frames must hold the previous shot, never black (doc 05 black-frame failure).
- Local edge-tts is blocked; CI has it. A local render is only a preview.
