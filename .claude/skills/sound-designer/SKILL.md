---
name: sound-designer
description: Original music bed, ambience and SFX synced to visual events, ducking and loudness. Use when every render.
---

# sound-designer

**Purpose.** Original music bed, ambience and SFX synced to visual events, ducking and loudness.

**Trigger.** Use when every render.

**Inputs.** storyboard sfx + heartbeat events

**Outputs.** mix.m4a at -14 LUFS

## Execution
1. audio.score / audio.underwater / audio.library
2. Events from storyboard shots + audio.heartbeat_events (locked to visual systole)
3. audio.mix(): sidechain ducking + two-pass loudnorm

**Tools.** NumPy/SciPy, ffmpeg

**Errors.** Loudness outside -16..-12 LUFS -> QC warning; re-run mix.

**Quality standard.** Voice always intelligible; silence used deliberately.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
