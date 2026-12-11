---
name: video-quality-control
description: Automatic QC gate before any upload. Use when after every render; before any upload.
---

# video-quality-control

**Purpose.** Automatic QC gate before any upload.

**Trigger.** Use when after every render; before any upload.

**Inputs.** video + word timings

**Outputs.** qc.json / qc.md, exit code

## Execution
1. studio.qc.check(path, (W,H), (min,max), fps, words=...)
2. FAIL blocks upload; WARN needs human review
3. Human review frames: cinematic-previews branch

**Tools.** ffprobe, ffmpeg (ebur128, blackdetect, freezedetect), NumPy, faster-whisper

**Errors.** Any FAIL: do not publish; fix and re-render.

**Quality standard.** Resolution, fps, duration, loudness, no black/frozen frames, motion, no repeats, caption sync.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
