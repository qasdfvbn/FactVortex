---
name: visual-effects
description: Glows, x-ray fresnel edges, transitions, defocus, chapter-card blur. Use when a reveal or transition needs emphasis.
---

# visual-effects

**Purpose.** Glows, x-ray fresnel edges, transitions, defocus, chapter-card blur.

**Trigger.** Use when a reveal or transition needs emphasis.

**Inputs.** effect + timing

**Outputs.** composited frames

## Execution
1. glow_paint, xray edges in octopus._mantle
2. Macro zoom transition (director._zoom)
3. Chapter blur in DocDirector.frame

**Tools.** skia-python, OpenCV

**Errors.** Effects must not hide the subject or captions.

**Quality standard.** Subtle, motivated, short.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
