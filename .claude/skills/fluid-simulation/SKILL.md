---
name: fluid-simulation
description: Water look and flow without a fluid solver: caustics, currents, bubbles, plumes, ink/biolum clouds. Use when underwater or fluid scenes.
---

# fluid-simulation

**Purpose.** Water look and flow without a fluid solver: caustics, currents, bubbles, plumes, ink/biolum clouds.

**Trigger.** Use when underwater or fluid scenes.

**Inputs.** environment parameters

**Outputs.** animated fluid layers

## Execution
1. Ocean._caustics (NumPy interference pattern)
2. current vector passed to Rope.step
3. DocDirector.v_biolum_cloud for expanding clouds

**Tools.** studio/ocean.py, studio/doc.py

**Errors.** Real fluid solvers (Mantaflow/Blender) need far more CPU time than a runner allows; document if used.

**Quality standard.** Smooth, loop-free motion; no flicker.

## Example
```bash
Ocean.backdrop(c, cam, t, depth)
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
