---
name: character-designer
description: Design a new rigged subject (procedural 2D/2.5D creature) with anatomy-correct parts. Use when a script's subject has no rig yet (storyboard shows ai_scene for it).
---

# character-designer

**Purpose.** Design a new rigged subject (procedural 2D/2.5D creature) with anatomy-correct parts.

**Trigger.** Use when a script's subject has no rig yet (storyboard shows ai_scene for it).

**Inputs.** species references (anatomy, colour, proportions, locomotion)

**Outputs.** studio/<animal>.py with draw(c, t, ...) + organ anchors

## Execution
1. Copy the structure of studio/octopus.py (body path, limbs via rig.FKChain, eyes, anchors dict)
2. Take proportions and colours from references; keep them as module constants
3. Register events for it in storyboard.RIGS and shot functions in director.SHOTS

**Tools.** skia-python, studio/rig.py

**Errors.** If anatomy is uncertain, show less detail and label the shot 'SIMPLIFIED DIAGRAM' rather than invent structures.

**Quality standard.** Recognisable silhouette at 270 px; correct organ positions; consistent palette.

## Example
```bash
studio/creatures.py: Jellyfish, Anglerfish, FishSchool
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
