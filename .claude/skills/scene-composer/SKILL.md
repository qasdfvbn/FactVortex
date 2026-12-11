---
name: scene-composer
description: Compose a frame: environment layers, subject, foreground particles, graphics, in mobile-safe areas. Use when a shot needs a new layout, or graphics collide with captions/subjects.
---

# scene-composer

**Purpose.** Compose a frame: environment layers, subject, foreground particles, graphics, in mobile-safe areas.

**Trigger.** Use when a shot needs a new layout, or graphics collide with captions/subjects.

**Inputs.** shot parameters (world, cam, subject position/scale, labels)

**Outputs.** frames via ShortDirector._world / DocDirector.frame

## Execution
1. Keep captions at 0.70H (Shorts) / 0.88H (docs); labels above 0.65H
2. Subject in upper 2/3 for Shorts; right side free for YouTube UI
3. Use ui.Label for anatomy, ui.badge('SIMPLIFIED DIAGRAM') on diagrams

**Tools.** studio/director.py, studio/ui.py

**Errors.** Overlaps: move label dy/side in the shot function; re-render a 2 s window with --seconds.

**Quality standard.** Nothing important within 120 px of the bottom 20% or right 15% on Shorts.

## Example
```bash
see studio/director.py xray_systemic()
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
