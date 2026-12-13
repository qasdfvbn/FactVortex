# Fact Vortex: Style Guide

How every Fact Vortex video looks and sounds. Two engines share one brand:

| Engine | Used for | Code |
|---|---|---|
| Real footage | Shorts at 00:40, 02:40, 15:40 UTC; documentaries; documentary Shorts | `yt/run.py`, `yt/realmedia.py`, `studio/realdoc.py` |
| Creative | Shorts at 04:40 and 12:40 UTC (from 14 Dec 2026 04:40 UTC) | `studio/creative.py`, scripts in `content/creative/` |

## Shared rules (both engines)

- 1080x1920, 30 fps, 25-45 s for Shorts; natural voice only (edge-tts). The robotic fallback voice is never published: the slot falls back to another Short or waits.
- Karaoke captions in the lower third (y ≈ 1600), three words at a time, current word highlighted.
- "FACT VORTEX" mark top left; the keyword of each beat at the top in the style's heading font.
- Every number on screen is a sourced number from the script (`sources` + `description`). Nothing is drawn that the narration does not say.
- No frame is black, frozen or static: the studio QC (`studio/qc.py`) fails videos with black segments, frozen segments over 1.5 s, or more than 15 % nearly-static sampled intervals.
- Honest scale: sizes drawn to true ratio; when a ratio is too large to draw, the scale style zooms (the ratio is kept and the zoom factor is shown), the other styles show "not to scale" or "log scale".

## The six creative styles

| Style | Look | Best for | Fonts | Background motion |
|---|---|---|---|---|
| `whiteboard` | Off-white board, hand-drawn rough ink, warm pastel fills | processes, step-by-step explanations | Caveat (bold) | grid sliding sideways |
| `chalkboard` | Dark green slate, chalk strokes, translucent fills, grain | single numbers, comparisons | Caveat (bold) | drifting chalk dust |
| `cutaway` | Paper beige, clean technical line art, earth-tone layers | layers, inside views (Earth, atmosphere, ocean zones) | Anton + Montserrat | faint blueprint grid sliding |
| `radar` | Dark green scope, phosphor lines, scan lines, amber blips | detection, distance, echoes, GPS, earthquakes | Share Tech Mono | rolling scan band + rotating arm |
| `scale` | Deep blue space, twinkling stars | size comparisons (cells to stars) with true-ratio zoom | Anton + Montserrat | drifting, twinkling stars |
| `investigation` | Licensed real footage behind an "evidence" frame, dark overlay | animals and places with good real footage | Anton + Montserrat | Ken Burns on the footage |

All fonts are in `assets/fonts` under the SIL Open Font License (OFL text files alongside).

## Visual primitives (beat `visual.type`)

| Type | Fields | Drawn as |
|---|---|---|
| `number` | value, unit, label | count-up number in an ellipse |
| `compare` | unit, items[label, value] | bars at true ratio; log scale (labelled) when the ratio is over 60 |
| `scale` | unit, items[label, size] | circles at true ratio; zoom into the smallest in the scale style |
| `layers` | unit, items[label, thickness], shape disc/bands, show_values | quarter-cutaway disc or stacked bands at true thickness |
| `steps` | items[text] (2-4) | boxes drawn one after another with arrows |
| `sweep` | unit, range, items[label, distance] | radar rings, sweeping arm, blips at true distance |
| `title` | text | the beat keyword, large |

`studio.creative.check_visuals()` rejects missing items, non-numeric or non-positive values, and unknown types before anything is rendered.

## Choosing a style

Each script carries `"style"`, chosen when it was written by the selector (`studio.creative.select_style`): the style that suits the script's visuals (layers → cutaway, scale → scale, sweep → radar, steps → whiteboard, number/compare → chalkboard), never the same as either of the last two, and balanced across the month. `investigation` is set by hand for topics with strong licensed footage; if the footage is not found at render time, the video is made in `whiteboard` instead and `meta.json` records the style actually used.

## Writing creative scripts

- 5 beats, about 60-90 words (25-35 s). Hook first sentence at most 8 words with a concrete number where possible; a turn in the middle ("But...", "So why...?", "Here's..."); one call to action at the end.
- Every beat has a `keyword` of at most 18 characters; thumbnail lines at most 14 characters.
- Sources: journals, agencies (NASA, NOAA, USGS, NIH), museums, encyclopaedias. Every number in the narration must appear in the description or the sources.
- No topic that is already published or queued (`yt.run.is_repeat`); no clickbait wording (`growth/content_qc.py`).

## References and licensing

- Lemo-Opuscar (lemomo-ai/lemo-opuscar) was reviewed as inspiration only: its code is MIT, but its style documents and prompts are CC BY-NC 4.0, so they were not copied. The style specifications above were written for Fact Vortex.
- Watch-video (Vidaaieg/watch-video) has no licence (all rights reserved) and downloads YouTube videos, so it is not part of any automation.
