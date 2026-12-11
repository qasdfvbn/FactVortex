---
name: voice-direction
description: Narration voice, pace and pauses. Use when narration is generated.
---

# voice-direction

**Purpose.** Narration voice, pace and pauses.

**Trigger.** Use when narration is generated.

**Inputs.** text + voice + rate

**Outputs.** voice audio + word timings

## Execution
1. yt.tts.synthesize(text, path, 'en-US-AndrewNeural', rate) (Shorts '-8%', docs '-4%')
2. Docs: one TTS call per paragraph, placed sample-accurately with pauses (studio/doc.py)
3. Fallback espeak-ng is for tests only; never publish it (manifest voice_engine)

**Tools.** edge-tts, espeak-ng (fallback)

**Errors.** edge-tts unreachable -> stop before upload; QC/manifest shows the engine.

**Quality standard.** Natural English, ~150 wpm, no clipped words.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
