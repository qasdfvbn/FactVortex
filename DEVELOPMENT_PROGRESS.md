# DEVELOPMENT_PROGRESS — FactVortex

The running record of tasks, progress, problems and tests. A new session reads this first and
continues from "Next". Times are UTC. Never put secrets, tokens or private analytics in this file
(the repository is public).

## Live publishing (must keep working)
- `slot-clock.yml` reads `schedule.json` from main: Shorts 00:40, 02:40, 15:40, 18:40, 22:40;
  a documentary at 20:10 every 2 days from 2026-12-12 (`make-documentary.yml -f upload=true`).
- `publishing.json`: all flags on (YouTube, Instagram, Facebook Shorts; YouTube documentaries).
- Duplicate protection: `content/done/`, `is_repeat()` topic check, per-platform publish state.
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

## Next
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
