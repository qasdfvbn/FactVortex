---
name: physics-simulation
description: Simple physical simulation for motion: verlet constraints, springs, drag, buoyancy. Use when objects must fall, float, swing, drag or collide believably.
---

# physics-simulation

**Purpose.** Simple physical simulation for motion: verlet constraints, springs, drag, buoyancy.

**Trigger.** Use when objects must fall, float, swing, drag or collide believably.

**Inputs.** forces + constraints

**Outputs.** positions per frame

## Execution
1. Rope.step(gravity, drag, current)
2. Spring(freq, damping) for overshoot
3. Fixed dt = 1/fps for determinism

**Tools.** studio/rig.py

**Errors.** Explosions/instability: reduce dt, increase iterations, clamp velocity.

**Quality standard.** Deterministic, stable at 30 fps.

## Example
```bash
Jellyfish tentacles
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
