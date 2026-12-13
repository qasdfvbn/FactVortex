# Publishing schedule

Source of truth: `schedule.json` (times in UTC) and `content/doc_shorts/schedule.json`.
Jordan time is UTC+3 all year. Changing any time needs the owner's approval (`auto=false`).

## Daily Shorts (5 a day, all three platforms)
| Jordan | UTC | Engine (from 14 Dec 2026 04:40 UTC) |
|---|---|---|
| 03:40 | 00:40 | real footage |
| 05:40 | 02:40 | real footage |
| 07:40 | 04:40 | creative (fallback: real footage) |
| 15:40 | 12:40 | creative (fallback: real footage) |
| 18:40 | 15:40 | real footage |

90 real + 60 creative per 30 days; the split stays fixed until at least 13 Jan 2027. Before 14 Dec 04:40 UTC all slots were real (no backfill).

## Documentaries (YouTube only)
Every 2 days. Four-week experiment from 13 Dec: alternate releases at 23:10 and 03:10 Jordan (20:10 and 00:10 UTC); see `yt/docslots.py` and the experiment table in MONTH_READINESS.md. Uploaded private with a scheduled `publishAt`, produced 240 minutes ahead.

## Documentary Shorts (all three platforms)
Three per film (moment, fact, teaser) about 6, 18 and 36 hours after the film, at the nearest time clear of the regular slots. A documentary Short never goes out before its film is public; it is postponed instead.

## Lead times
Shorts start 40 minutes before their slot, documentary Shorts 50, documentaries 240. A finished video waits and is published at the slot (`SLOT_AT`). A stored ready copy is used when it matches the script.

## Monitoring (no effect on the schedule)
The daily read-only video monitor runs at 09:17 UTC (12:17 Jordan). It publishes nothing and changes
no slot.
