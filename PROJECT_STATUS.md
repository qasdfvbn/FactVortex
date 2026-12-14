# Project status (13 December 2026, evening, Jordan time)

## Live
- Publishing runs in GitHub Actions on YouTube, Instagram and Facebook: 5 Shorts a day, a documentary every 2 days, 3 documentary Shorts per film.
- From **14 Dec 2026 07:40 Jordan (04:40 UTC)**: 3 real-footage + 2 creative Shorts a day (PUBLISHING_SCHEDULE.md).
- Proof of a ready copy published at its real slot (13 Dec 23:40 Jordan, run 49155693885): d04-1 "How Lions Really Hunt"
  - YouTube https://youtu.be/jhzWLCqPRBo
  - Instagram https://www.instagram.com/reel/Dg5wiU2N3Sa/
  - Facebook https://www.facebook.com/reel/1472397831730695/
- Creative path proven in CI (dry run 49161634933): creative slot detected, c001 rendered with edge-tts (30 s), QC PASS.
- YouTube Reporting API: job `channel_reach_basic_a1` created 13 Dec 18:49 UTC; first daily reports expected about 48 h later; impressions/CTR show "not available" until then (never 0).

## Published content protection (13 Dec 2026)
- Policy: PUBLISHED_CONTENT_PROTECTION.md (no deletion/hiding/re-upload for performance; owner decides per video).
- Daily read-only monitor: `video-monitor.yml` (09:17 UTC). Audit of all uploads: docs/VIDEO_AUDIT_2026-12-13.md.
- Duplicate-upload cause fixed: publishing jobs now check out the branch at job start, not the dispatch commit.
- 14 Dec: the platform check fails closed (record lost + API down = delayed, never doubled); see
  PUBLISHED_CONTENT_PROTECTION.md "No duplicate publishing". 038 IG/FB duplicates kept pending the owner.
- Documentaries: black-frame guard runs on the finished frame (luma, after shade/chapter cards).
  Documentary 05 re-rendered and stored with QC PASS (run 49174592047) for Tue 15 Dec 00:10 UTC.

## Delivery batch (14 Dec 2026 03:00 → 13 Jan 2027 03:00 Jordan)
Targets: 90 real Shorts, 60 creative Shorts, 15 documentaries, 45 documentary Shorts. Live counts: **MONTH_READINESS.md** (https://github.com/qasdfvbn/FactVortex/blob/main/MONTH_READINESS.md), rebuilt on every save. Prerender keeps working through the list in batches of 40 until everything has a checked final copy; items that fail 3 times are listed there and rendered at their slot.

**Complete on 14 Dec 2026 06:26 UTC:** all 211 items of the window have a stored final copy that passed QC (90 Shorts, 60 creative, 15 documentaries, 46 documentary Shorts; batches 49174592047, 49192110321, 49208598980). Publishing follows the schedule; nothing is published early.

## New this session
Research engine and library; creative engine (6 styles) + 60 sourced creative scripts; marketing packages and covers; handover docs; skills `fact-vortex-video-research`, `fact-vortex-creative-styles`, `fact-vortex-marketing`, `fact-vortex-cover-engine`.

## Open items
- Owner: YouTube channel verification for custom thumbnails (if not done); decide on adopting marketing proposals; approve any pinned comments.
- Owner decision pending: the two 038 duplicates on Instagram (Dg3nnyTMQqp) and Facebook (1607331131083260) are kept until the owner decides.
- Instagram covers are stored, not applied (needs public image hosting or the owner's OK to send `thumb_offset`).
