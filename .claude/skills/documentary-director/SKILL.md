---
name: documentary-director
description: Long-form documentaries: chapters, depth/time journeys, labels, chapter timestamps. Use when a documentary script in content/documentaries/ is approved.
---

# documentary-director

**Purpose.** Long-form documentaries: chapters, depth/time journeys, labels, chapter timestamps.

**Trigger.** Use when a documentary script in content/documentaries/ is approved.

**Inputs.** doc JSON (chapters -> paragraphs with visual, depth, label)

**Outputs.** output/<id>/video.mp4 (or sample.mp4), storyboard.json, chapters.txt, qc.md, manifest.json (modules_missing)

## Execution
1. python -m studio.doc content/documentaries/<file>.json [--seconds 60]
2. Missing visual modules are listed in manifest.modules_missing; build them before a full release
3. Description must include chapters.txt (first line 0:00)

**Tools.** studio/doc.py, studio/creatures.py

**Errors.** Duration outside 8-10 min -> edit script length, not playback speed.

**Quality standard.** 1920x1080, 8-10 min, verified sources, no repeated filler shots.

## Example
```bash
python -m studio.doc content/documentaries/01-deep-ocean.json --seconds 60
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
