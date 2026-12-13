# Video research guide

Engine: `growth/research.py`, workflow `.github/workflows/youtube-research.yml` (weekly, Monday 09:41 UTC, also restarted by the slot clock), skill `.claude/skills/fact-vortex-video-research`.

## What it does
- Picks 20-30 recent English science videos (search on 12 topics plus a list of verified science channels; at most 3 per channel) through the YouTube Data API.
- Reads only public metadata: title, description chapters, duration, views, likes (if shown), publish date, channel size.
- Ranks within format (Short or long) by views per day per 1,000 subscribers, not by raw views.
- Compares the top third with the rest for title features (question, number, superlative, second person, stakes, length) and chapter structure.
- Writes `research/youtube-learning/<year>-W<week>/videos.json` and `REPORT.md`, and updates `patterns.json`.

## Limits (stated in every report)
No retention, CTR or audience data of other channels exists in the API, so none is claimed. Videos are not downloaded or copied (YouTube terms). Research never changes code or the schedule by itself: it feeds the library, where people turn patterns into original ideas (HOOK_LIBRARY.md, CREATIVE_EXPERIMENTS.md).

## Using the results
Pattern ids (H1-H6 and others in the library) can be stored in a script as `pattern_ids`; marketing packages carry them, so performance can later be compared by pattern with the channel's own analytics.
