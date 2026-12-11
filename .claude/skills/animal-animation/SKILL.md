---
name: animal-animation
description: Species-correct locomotion: jet propulsion, bell pulsing, fish body waves, wing/tail beats. Use when an animal must swim/fly/walk.
---

# animal-animation

**Purpose.** Species-correct locomotion: jet propulsion, bell pulsing, fish body waves, wing/tail beats.

**Trigger.** Use when an animal must swim/fly/walk.

**Inputs.** species + behaviour

**Outputs.** rig motion

## Execution
1. Octopus: mantle contraction -> jet; arms stream behind, flare on refill (swimness 0..1)
2. Jellyfish: fast power stroke (30%), slow recovery; tentacles as ropes with drag
3. Fish: body wave amplitude grows to the tail (fish_body)
4. Keep pupils level for octopus (statocysts)

**Tools.** studio/octopus.py, studio/creatures.py

**Errors.** Unknown gait -> research before animating; do not guess a behaviour.

**Quality standard.** Motion matches published behaviour descriptions.

## Example
```bash
Jellyfish.step(t) then draw(c, t)
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
