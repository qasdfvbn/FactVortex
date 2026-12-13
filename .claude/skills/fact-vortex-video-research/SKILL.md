---
name: fact-vortex-video-research
description: Study public English science videos (YouTube) to learn general production patterns for Fact Vortex - hooks, titles, structure, pacing hints - and turn them into ORIGINAL proposals. Use when asked to research competitors, study successful science videos, update the hook/storytelling library, or plan creative experiments.
---

# Fact Vortex video research

Research informs; it never copies. Output is general patterns plus original applications
to our own sourced facts.

## Run it
- Automatic: `.github/workflows/youtube-research.yml` (weekly; started by the slot clock).
- By hand in CI: Actions -> "Video research (weekly, read-only)" -> Run workflow.
- Locally (needs the analytics OAuth env vars): `python -m growth.research --limit 30`.
Output: `research/youtube-learning/<year>-W<week>/REPORT.md` + `videos.json`, and the
running totals in `research/youtube-learning/patterns.json`.

## What is allowed (and what is not)
- Allowed: YouTube Data API metadata (title, dates, duration, public counts, tags,
  description chapters, channel size, thumbnail URL). Quota: search.list has its own
  default bucket (100/day per project); the job uses <= 8 searches.
- Not allowed in automation: downloading other channels' videos, audio or captions
  (YouTube terms; captions.download needs the owner). So analysis is labelled
  `metadata-only` and makes no claim about visuals, pacing inside a video, voice or music.
- Never estimate retention, CTR, watch time, revenue or subscriber conversion of other
  channels: they are not public.
- Views alone never rank a video: views/day within format, and views/day per 1k subscribers.
- A strong video is a case study, not proof that a technique caused its success.

## Frame + transcript analysis (manual, rights required)
The community skill Vidaaieg/watch-video (reviewed 13 Dec 2026: plain Python calling
yt-dlp + ffmpeg, optional faster-whisper; no license file = all rights reserved, so it is
NOT copied into this repository) can analyse frames + transcript. Use it only on videos we
have the right to download: our own Fact Vortex uploads (from our own files is simplest),
or material whose licence allows it. Never on other creators' YouTube videos.

## Turning findings into work
1. Read the latest REPORT.md and `research/youtube-learning/HOOK_LIBRARY.md`.
2. Add a proposal to `research/youtube-learning/CREATIVE_EXPERIMENTS.md` (pattern, the
   original application, which scripts, how it will be measured at 24h/72h/7d).
3. Production code changes are proposals first; a working template is never replaced on the
   strength of one research week.
4. Store the pattern id in a script's `research_patterns` field so analytics can compare.
