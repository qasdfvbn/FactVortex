# DEVELOPMENT_PROGRESS — FactVortex

The running record of tasks, progress, problems and tests. A new session reads this first and
continues from "Next". Times are UTC. Never put secrets, tokens or private analytics in this file
(the repository is public).

## Live publishing (must keep working)
- `slot-clock.yml` reads `schedule.json` from main: Shorts 00:40, 02:40, 04:40, 12:40, 15:40 UTC
  (03:40, 05:40, 07:40, 15:40, 18:40 Jordan); from 14 Dec 04:40 UTC the 04:40 and 12:40 slots are
  creative Shorts (`studio/creative.py`, fallback to real footage), the other three real footage; documentaries from `yt/docslots.py`: the 4-week
  release-time experiment (14 Dec - 10 Jan, 23:10 vs 03:10 Jordan, alternating, every weekday in
  each arm, one film every 2 days), then the base rule (20:10 UTC every 2 days). `auto: false`:
  nothing changes the schedule by itself; the owner decides after 17 Jan (or extends).
- Documentary Shorts (moment / fact / teaser) are extra to the 5 daily Shorts, on YouTube,
  Instagram and Facebook, released after their film is public.
- `publishing.json`: all flags on; `instagram_shares_to_facebook: false` (set true only if the
  Instagram account auto-shares Reels to the Page; then the direct Facebook post is skipped).
- Duplicate protection: `content/done/`, `is_repeat()` topic check, per-platform publish state with
  post id + URL, a look on the platform (by caption / title) before every post, YouTube recent
  uploads checked by title before an upload.
- YouTube limits: API quota errors (quotaExceeded / dailyLimitExceeded / rateLimitExceeded) and the
  channel's uploadLimitExceeded are told apart (`yt/upload.py limit_reason`); a documentary Short
  hit by one is moved (only its YouTube upload) and the reason is logged
  (`studio/doc2shorts.py reschedule_youtube`). No fixed daily cap is assumed.
- Rollback: every change lands on main as a `--no-ff` merge commit; `git revert -m 1 <merge>`
  undoes one feature without touching the rest.

## Engines
| Part | File | State |
|---|---|---|
| Real-footage Shorts | `yt/realmedia.py` (sources, accuracy filters, tracking), `yt/render.py` (editing, grade, captions) | default for every Short since 2026-12-12 |
| Real-footage documentaries | `studio/realdoc.py` | live; QC gate 480-600 s, upload refused on QC fail or robotic voice |
| Sound | `studio/audio.py` (`VOICE_CHAIN`, `BED_CHAIN`, `DUCK`) | voice cleaned; music + ambience ducked |
| Animated Shorts | `studio/` kit engine, `yt/visuals.py` | emergency fallback only |
| QC | `studio/qc.py`, `yt/run.py quality_gate` | black frames, duration, loudness, voice engine |

## Done (with test evidence)
- 13 Dec (main 8e8ca39, 67d89ca; 132 tests): YouTube quota per the official page (videos.insert
  has its own bucket, 1 unit, default 100/day and 100/min per project; 10,000 units/day for other
  endpoints; resets midnight PT; the project's real allocation is NOT verified). Rate limit
  (+15 min), daily quota (next midnight PT) and channel upload limit (+24 h) are separate; a failed
  YouTube upload of any kind (Short, doc Short, documentary) stays queued for YouTube only
  (`yt/ytretry.py`, `retry-publish.yml`) while Instagram/Facebook continue.
- Ready store (`yt/readystore.py`, release `ready-media`, records `content/ready/`): final QC-passed
  renders kept ahead of their slot (`prerender.yml`, `yt/prerender.py`); publishing uses the stored
  copy when its video_key still matches. The 8 earlier test Shorts were dry-run artifacts outside
  this pipeline and are re-rendered through it.
- Concurrency: publish groups per content id; tests/pushes use other groups (no live job was ever
  cancelled: 0 cancelled make-video/make-documentary runs).
- Impressions/CTR: `growth/reach.py` (Reporting API, channel_reach_basic_a1). Blocked: the
  YouTube Reporting API is disabled in the analytics client's Cloud project (403 SERVICE_DISABLED,
  run 49135104173). Unavailable data is never written as 0.
- `MONTH_READINESS.md`: every item of the next 30 days with stage, slot (Jordan = UTC), final file
  and links.
- 2026-12-12 Pixabay video source + accuracy filters (species words, tag position, negative
  terms, captivity/show filters). Savanna documentary: QC PASS, 89.9% video shots (run 49012618640).
- 2026-12-12 Documentary length gate 480-600 s, full-video artifacts (30 days), daily pre-test
  of the next documentary (`doc-pretest.yml`, 09:17).
- 2026-12-12 Narration safeguards: edge-tts retries; a robotic (espeak) narration is never published.
- 2026-12-12 Clear narration mix: speech-band voice-to-background 12 -> 28 dB, below 300 Hz
  0-8 -> 19 dB (measured on a test mix). Merged 3a43723.
- 2026-12-12 Every Short uses the real-footage engine (next real script on failure; the animated
  engine only as an emergency fallback). Merged 3a43723.

- 2026-12-12 Produce ahead, publish on time (merged f2a6cd9): documentaries start 240 min before
  release and are uploaded private with YouTube publishAt (public 20:10 UTC = 23:10 Jordan);
  Shorts start 40 min early, pass QC, then publish at the slot on all platforms; a QC-passed
  pre-test render is reused instead of rendering again; one documentary per day; a restarted
  clock starts a missed production window. Cause of the 12 Dec delay: production started only at
  20:10, so the film could not be public at 23:10.
- 2026-12-12 Actions on Node 24 (merged 9c5ce1a; dry run 49020394945 without warnings).
- 2026-12-12 Savanna documentary published on time-of-run: https://youtu.be/X-HKS5LLkxg (public,
  QC PASS, 89.9% video shots; public at 20:34 UTC because production started at 20:10 under the
  old schedule).
- 2026-12-12 Shorts test 2 (49022648183, after the subject-word fix): 10/10 QC PASS, 60/93 video
  shots (owl 9/9, Earth's core 11/11, Great Red Spot 7/7, magnetic shield 9/10, dolphins 7/8,
  bamboo 7/9); no wrong-animal, food or museum shots in the frame review. Low video share where
  free accurate footage is rare (axolotl, starfish, falcon): accurate photos are used instead.
- 2026-12-12 Documentary 06 test 49016772865: QC PASS, 504 s, natural voice, 55.6% video; found
  museum jaws, food footage, soap bubbles, a bird feeder -> fixed on feature/shorts-real.

- 2026-12-13 Release-time experiment + docslots (merged 3b64ec4): 14 planned releases, Jordan
  midnight crossing handled (03:10 Jordan on the night of D = 00:10 UTC on D+1), 15 schedule tests.
- 2026-12-13 Shot check (`yt/shotcheck.py`, free CLIP ViT-B/32 on CPU): every checked frame of a
  clip must show the named animal. Test 49119547749: 14/14 as expected (the two known wrong clips
  - cheetah->warthog, crocodile - rejected; 12 correct clips kept).
- 2026-12-13 Documentaries 16-19 (1,230-1,251 words each) and Shorts 110-165 (56 new, 8 themes):
  0 content-QC failures, 0 repeats. Each documentary plans 3 Shorts (56-98 words).
- 2026-12-13 Measurement: 72 h snapshot; `growth/experiment.py` compares documentaries with
  documentaries, Shorts with Shorts, documentary Shorts with documentary Shorts, per platform and
  per experiment arm at 24 h / 72 h / 7 d (encrypted dashboard; the public log shows counts only).
  Missing from the APIs: YouTube impressions + CTR (YouTube Studio), IG/FB retention curves.
- 2026-12-13 Instagram upload errors now keep their real reason (rupload `debug_info`) and a failed
  upload is retried later with the stored MP4 (nothing is published before media_publish).
  Cause found on the Savanna fact Short (run 49116153659): IG answered "HTTP 400" with no reason.

## In progress
- Documentary to Shorts engine (`studio/doc2shorts.py`, settings `doc_shorts` in schedule.json):
  3 Shorts per published real-footage documentary (moment / fact / teaser) from the film's own
  narration, rendered by the real-footage Shorts engine from the original source files, released
  ~6/18/36 h after the film clear of the regular slots (content/doc_shorts/schedule.json, started by
  the slot clock). Kings of the Savanna: 13 Dec 03:55 UTC, 13 Dec 14:25 UTC, 14 Dec 08:30 UTC.
  Test run docshorts-test.yml. YouTube "Related video" cannot be set through the Data API (manual
  in YouTube Studio); comments would need a wider OAuth scope (not changed without the owner).
- Shorts in the documentary style (soft dissolves, documentary callouts and captions, calmer
  voice pace): second 10-Short test after this change.
- Shorts engine v2 (`feature/shorts-real`): subject tracking + auto reframing, slow motion,
  cut every ~2.4 s, strongest shot first, push-in transitions, loop ending, colour correction,
  fact cards with count-up, karaoke captions with highlights. 10-Short test 49020277641: all QC
  PASS, natural voice, 52/93 video shots; wrong-animal clips found (subject-word bug) -> fixed;
  Commons video added; second test 49022648183, documentary 05 test 49022648179.
- Documentary cold open (3 later-chapter clips in the first 5 s): on `feature/space-doc`.
- Documentary 05 (planets) fixes: no near-black clips, Content-Length size check (NASA speed):
  run 49016740377. Documentary 06 (ocean) accuracy fixes: run 49016772865.
- Actions on Node 24 (`chore/actions-node24`): dry-run test 49020394945.

## 13 Dec 2026 (evening): master development prompt, stages 1-5
- Research: `growth/research.py` + weekly `youtube-research.yml` + `research/youtube-learning/` library (metadata only).
- Creative engine: `studio/creative.py` (whiteboard, chalkboard, cutaway, radar, scale, investigation), 60 sourced
  scripts `content/creative/c001-c060`, slot routing `yt/creative_slots.py`, fallback to real Shorts, prerender kind
  `creative`, batch 90 real + 60 creative. Local frame sheets checked; QC motion fixed (camera push-in + moving
  backgrounds); CI dry run 49161634933: edge-tts 30 s, QC PASS.
- Marketing + covers: `growth/marketing.py` (proposals in `content/marketing`, nothing applied automatically),
  `studio/covers.py` (vertical cover + QA). Docs: STYLE_GUIDE, MARKETING_STRATEGY and the handover set
  (NEW_CLAUDE_START_HERE.md first). Tests: 165 passed.
- Ready-copy publish proof at a real slot (run 49155693885): d04-1 on YouTube, Instagram and Facebook.

## Next
0. Development is paused until the owner asks for more (master prompt). Automation continues on its own.
1. Script engine: hook / open loop / rehook / payoff / CTA structure checks for new scripts.
2. Content inventory: 100 Short ideas, 70 ready Short scripts, 15 documentary ideas,
   8 documentary scripts (14 days of publishing in stock).
3. Trend discovery from official, free sources only; growth engine from the platforms' official
   analytics (same-age comparisons, minimum sample sizes).
4. Thumbnails/SEO, Shorts -> related documentary links (supported platform features only).
5. Private admin dashboard (not on public GitHub Pages).

## Known problems
- Some portrait dolphin/bird shots can still show mostly water/sky when the subject is tiny.
- Space Shorts have few real NASA videos for some topics (photos are used instead: accuracy first).
- GitHub job logs are unavailable until a job completes.
