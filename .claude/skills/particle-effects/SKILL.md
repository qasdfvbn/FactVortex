---
name: particle-effects
description: Marine snow, bubbles, bokeh, bioluminescent flashes, blood cells, nerve impulses. Use when a scene needs depth or a visible process (flow, signals).
---

# particle-effects

**Purpose.** Marine snow, bubbles, bokeh, bioluminescent flashes, blood cells, nerve impulses.

**Trigger.** Use when a scene needs depth or a visible process (flow, signals).

**Inputs.** particle kind + density

**Outputs.** drawn particles

## Execution
1. Depth layers with parallax (Ocean._snow)
2. Flow particles along spline paths (Octopus._flow)
3. Signals racing along nerves (_arm_nerve)

**Tools.** studio/ocean.py, studio/octopus.py

**Errors.** Too busy -> halve density; keep particles out of caption band.

**Quality standard.** Particles explain or add depth; never random noise.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
