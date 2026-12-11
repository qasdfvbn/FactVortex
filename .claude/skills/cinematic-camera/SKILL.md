---
name: cinematic-camera
description: Camera language: dolly, track, orbit-like parallax, crane, push-in, rack focus, match moves. Use when framing or motion of a shot.
---

# cinematic-camera

**Purpose.** Camera language: dolly, track, orbit-like parallax, crane, push-in, rack focus, match moves.

**Trigger.** Use when framing or motion of a shot.

**Inputs.** shot cam keys (x, y, zoom, roll)

**Outputs.** Camera per frame

## Execution
1. Shot functions return cam=(x, y, zoom, roll); consecutive shots blend over 0.7 s (match move)
2. Rack focus: params dof (background blur sigma)
3. World change -> macro zoom transition
4. Avoid shake except on motivated impacts

**Tools.** studio/core.py Camera, studio/director.py

**Errors.** Motion sickness risk: keep roll < 3 deg and zoom changes smooth (smootherstep).

**Quality standard.** Motivated moves only; no random zooms.

## Example
```bash
hook_emerge(): dolly-in establishing; outro_wide(): crane up + pull back
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
