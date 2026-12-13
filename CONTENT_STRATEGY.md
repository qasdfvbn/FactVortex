# Content strategy

## Formats
| Format | Share | Where | Made by |
|---|---|---|---|
| Real-footage Short (25-45 s) | 3 a day | YT Shorts, IG Reels, FB Reels | `yt/run.py` + `yt/realmedia.py` (licensed stock, NASA, Wikimedia) |
| Creative Short (25-35 s) | 2 a day | same | `studio/creative.py`, six styles (STYLE_GUIDE.md) |
| Real-footage documentary (9-12 min) | every 2 days | YouTube | `studio/realdoc.py` |
| Documentary Short | 3 per film | all three | `studio/doc2shorts.py` |

## Topics
Categories (growth/inventory.py): Wildlife and Animals, Ocean and Deep Sea, Space and Astronomy, Human Body, Dinosaurs, Extreme Nature, Strange Science Facts, Scientific Mysteries, Animal Survival, Extraordinary Scientific Discoveries. Data so far: animals and space do best; times in the US evening do best on YouTube.

## Every script
- A sourced fact (journal, agency, museum or encyclopaedia), every number repeated in the description.
- Hook in the first second, a turn mid-way, the payoff, one call to action.
- No topic already published (`is_repeat`); no clickbait (`growth/content_qc.py`).

## Stock (13 Dec 2026)
- Real-footage Short scripts: about 150 in `content/queue` (the month needs 90 + 2 before activation).
- Creative scripts: 60 in `content/creative` (c001-c060), styles assigned.
- Documentaries: 05-19 written for the batch (15), each with 3 documentary Shorts planned.
- Research library: `research/youtube-learning/` (hooks, storytelling, editing, visualisation, audience, experiments).
