---
name: color-grading
description: Filmic tone curve, split toning presets, bloom, vignette, grain. Use when final look of every frame.
---

# color-grading

**Purpose.** Filmic tone curve, split toning presets, bloom, vignette, grain.

**Trigger.** Use when final look of every frame.

**Inputs.** RGBA frame + preset

**Outputs.** graded frame

## Execution
1. Grade(W,H).apply(arr, frame_idx, preset in ocean|deep|space|micro|warm|neutral)
2. Pick preset per world/depth in the director

**Tools.** studio/fx.py (OpenCV LUTs)

**Errors.** Crushed blacks -> raise lift; banding -> keep grain on.

**Quality standard.** Consistent preset within a scene; skin/organ colours readable.

## Test
```bash
python -c "import numpy as np; from studio.fx import Grade; g=Grade(64,64); a=np.full((64,64,4),128,np.uint8); assert g.apply(a,0).shape==(64,64,4)"
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
