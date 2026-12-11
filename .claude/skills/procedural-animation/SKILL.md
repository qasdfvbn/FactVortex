---
name: procedural-animation
description: Drive rigs with procedural motion: travelling waves, gaits, breathing, blinks, secondary motion. Use when a subject must move naturally without hand keyframes.
---

# procedural-animation

**Purpose.** Drive rigs with procedural motion: travelling waves, gaits, breathing, blinks, secondary motion.

**Trigger.** Use when a subject must move naturally without hand keyframes.

**Inputs.** rig + gait parameters

**Outputs.** per-frame poses

## Execution
1. Waves: curvature_j = amp*(0.35+1.3s)*sin(6s - w t + phase_i) with a different phase per limb
2. Breathing: mantle/chest scale 2-4% on a 2.4-3 s cycle
3. Blinks every 3-4 s; gaze follows a target
4. Secondary motion: core.Track keyframes + rig.Spring

**Tools.** studio/core.py (Track, easing), studio/octopus.py arms()

**Errors.** Jitter -> lower amplitude/frequency; make motion depend on t, never on random per frame.

**Quality standard.** Every limb moves independently; nothing frozen > 1.5 s (QC freezedetect).

## Example
```bash
Octopus.arms(t, mode='swim'|'hover', energy=...)
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
