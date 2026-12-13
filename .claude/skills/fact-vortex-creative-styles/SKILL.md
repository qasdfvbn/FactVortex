---
name: fact-vortex-creative-styles
description: Write, render and check Fact Vortex creative Shorts in the six house styles (whiteboard, chalkboard, cutaway, radar, scale, investigation). Use when asked to add creative scripts, change or preview a style, debug a creative render, or explain how the 04:40/12:40 UTC creative slots work.
---

# Fact Vortex creative styles

Engine: `studio/creative.py`. Scripts: `content/creative/cNNN-*.json`. Style rules: `STYLE_GUIDE.md`.

## How it runs
- `schedule.json` → `creative`: from `activate_at` (2026-12-14T04:40Z), Short slots 04:40 and 12:40 UTC take the next unpublished creative script (`yt/creative_slots.py`). 00:40, 02:40, 15:40 stay real footage.
- `yt/run.py` → `run_creative()`: ready copy if stored, else render; content QC, studio QC, natural voice. ANY failure returns False and the slot publishes a real-footage Short (never an empty slot, never the robotic voice).
- Prerender renders creative items ahead (`python -m yt.prerender render creative <path>`), kind `creative` in the ready store.

## Write a script
1. 5 beats, 60-90 words; hook <= 8 words with a sourced number when possible; a turn mid-way; CTA last.
2. Each beat: `keyword` (<= 18 chars) and a `visual`: number | compare | scale | layers | steps | sweep | title (fields in STYLE_GUIDE.md). Numbers are true values; the engine draws true ratios.
3. `sources` (journal/agency/museum/encyclopaedia), `description` repeating every number, `tags`, `category`, `media` (for investigation), `style` (run `select_style` with the last two styles as `recent`).
4. Check: `python -m pytest tests/test_creative.py` (all scripts valid, QC ok) and `python -m growth.content_qc`.

## Preview
`python -m studio.creative content/creative/c001-bat-echolocation.json --style radar` → `output/<id>/video.mp4`, then
`python -c "from studio import qc; print(qc.check('output/<id>/video.mp4',(1080,1920),(8,60),30)[1]['summary'])"`.
Locally the voice falls back to espeak (edge-tts host blocked); that copy must never be published.

## Do not
- Copy Lemo-Opuscar style docs or prompts (CC BY-NC 4.0); our specs are our own.
- Change the 3 real + 2 creative split during the first 30 days (until 13 Jan 2027) without the owner.
- Backfill creative slots before `activate_at`.
