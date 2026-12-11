---
name: environment-builder
description: Reusable environments with motion: reef, open water descent, deep sea, micro plasma. Use when a new location is needed.
---

# environment-builder

**Purpose.** Reusable environments with motion: reef, open water descent, deep sea, micro plasma.

**Trigger.** Use when a new location is needed.

**Inputs.** location + depth + props

**Outputs.** environment layers

## Execution
1. Ocean(floor_y, kelp=...) for reef/sea floor
2. DocDirector depth descent for open water
3. Micro._plasma for microscopic worlds
4. New biomes: add a module with backdrop()/foreground() like ocean.py

**Tools.** studio/ocean.py, studio/micro.py

**Errors.** Missing biome -> fall back to the nearest one and list it as a missing module in manifest.

**Quality standard.** Environmental motion in every frame (kelp sway, snow, rays).

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
