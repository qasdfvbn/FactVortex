---
name: cinematic-lighting
description: Volumetric god rays, depth-dependent light falloff, rim light, emissive glows. Use when mood or readability of a shot.
---

# cinematic-lighting

**Purpose.** Volumetric god rays, depth-dependent light falloff, rim light, emissive glows.

**Trigger.** Use when mood or readability of a shot.

**Inputs.** depth/light parameters

**Outputs.** lit frames

## Execution
1. Ocean depth 0..1 controls ray/caustic strength and water colour
2. Rim light strokes on subjects (RIM colour)
3. Emissive: glow_paint for hearts, lures, photophores

**Tools.** studio/ocean.py, studio/core.py glow_paint

**Errors.** Avoid over-bloom: Grade(bloom<=0.45).

**Quality standard.** Subject always separated from background.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
