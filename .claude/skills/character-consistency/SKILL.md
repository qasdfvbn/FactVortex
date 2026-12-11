---
name: character-consistency
description: Keep a subject identical between shots: same palette, proportions, rig seed and scale range. Use when a subject appears in more than one shot or video.
---

# character-consistency

**Purpose.** Keep a subject identical between shots: same palette, proportions, rig seed and scale range.

**Trigger.** Use when a subject appears in more than one shot or video.

**Inputs.** rig module constants + director seeds

**Outputs.** consistent renders

## Execution
1. Never change SKIN/UNDER/etc. per shot; use draw(color_shift=...) only for narrated colour change
2. One Octopus(seed=...) instance per video
3. Blend parameters across shots (director.blend) instead of cutting to a new pose

**Tools.** studio/octopus.py, studio/director.py

**Errors.** QC 'repeated_footage' and visual review of cinematic-previews frames.

**Quality standard.** Same colours (+/- grading), same proportions, same eye style in every shot.

## Example
```bash
director.ShortDirector creates one Octopus for the whole video
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
