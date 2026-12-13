# Architecture

```
content/ (scripts, records)          schedule.json        publishing.json (switches)
   │                                     │
   ▼                                     ▼
slot-clock.yml ──starts──► make-video.yml / make-documentary.yml ──► YouTube, Instagram, Facebook
   │                            │  ▲
   │                            │  └── ready copy (release ready-media) ◄── prerender.yml
   ├──► retry-publish.yml       ▼
   ├──► growth-clock.yml ──► growth-data (encrypted analytics) ──► docs/dashboard.html, reports
   └──► youtube-research.yml ──► research/youtube-learning/
```

## Code map
| Path | Role |
|---|---|
| `yt/run.py` | Short pipeline: pick script (creative slot → `content/creative`, else `content/queue`), ready copy or render, QC, publish, record |
| `yt/creative_slots.py` | which slots are creative (schedule.json `creative`) |
| `yt/realmedia.py` | licensed real footage search, checks, credits |
| `yt/render.py`, `yt/tts.py`, `yt/sound.py` | real-footage render, narration (edge-tts; fallback never published), sound |
| `yt/upload.py`, `social/` | YouTube upload; Instagram and Facebook Reels, captions, publish state, dedupe |
| `yt/readystore.py`, `yt/prerender.py` | render ahead, check, store in release `ready-media`, use at the slot |
| `yt/docslots.py` | documentary release times (experiment) |
| `yt/ytretry.py`, `yt/sync_state.py` | YouTube retry queue; merge of publish state |
| `studio/creative.py` | creative engine: six styles, visual primitives, motion |
| `studio/covers.py` | vertical covers + cover QA |
| `studio/realdoc.py`, `studio/doc2shorts.py` | documentaries and their Shorts |
| `studio/qc.py` | video QC (resolution, duration, loudness, black, frozen, motion, captions) |
| `growth/content_qc.py` | script QC (sources, clickbait, hook, structure) |
| `growth/inventory.py` | 30-day calendar, readiness, delivery batch → CONTENT_CALENDAR.md, MONTH_READINESS.md |
| `growth/collect.py`, `growth/reach.py`, `growth/report.py`, `growth/store.py` | analytics, Reporting API, reports, encrypted store |
| `growth/marketing.py` | packaging proposals (content/marketing) |
| `growth/research.py` | weekly metadata research |
| `growth/comments.py` | reply suggestions (never posted automatically) |
| `tools/save_state.sh` | safe commit of records to main |

## Data
- `content/queue`, `content/creative`, `content/documentaries`, `content/doc_shorts`: scripts.
- `content/done`: published records (one per item, with YouTube id, format, style, time).
- `content/publish_state.json`: per video and platform status, post ids, attempts.
- `content/ready`: records of stored ready copies (tar in release `ready-media`, sha256 checked).
- `content/marketing`: packaging proposals. `research/`: research outputs.
