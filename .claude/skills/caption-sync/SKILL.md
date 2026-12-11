---
name: caption-sync
description: Karaoke captions from TTS word timings, checked against speech recognition. Use when every render.
---

# caption-sync

**Purpose.** Karaoke captions from TTS word timings, checked against speech recognition.

**Trigger.** Use when every render.

**Inputs.** word timings

**Outputs.** captions + QC caption_sync

## Execution
1. ui.Captions(words, W, H).draw(c, t)
2. QC transcribes with faster-whisper (tiny.en) and compares word starts

**Tools.** skia-python, faster-whisper

**Errors.** Model download blocked -> check is skipped and marked 'info', not passed silently.

**Quality standard.** Median offset < 250 ms; >60% words matched.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
