---
name: image-to-video
description: Evaluate and (when GPU infrastructure exists) run image-to-video / text-to-video models; otherwise use the procedural engine or the 2.5D image pipeline. Use when a shot cannot be built procedurally and AI video is considered.
---

# image-to-video

**Purpose.** Evaluate and (when GPU infrastructure exists) run image-to-video / text-to-video models; otherwise use the procedural engine or the 2.5D image pipeline.

**Trigger.** Use when a shot cannot be built procedurally and AI video is considered.

**Inputs.** scene prompt (subject, action, environment, camera, lighting, style, motion, science, duration, continuity)

**Outputs.** clip or a documented 'not available' decision

## Execution
1. Check ENGINE.md: Wan / LTX-Video / ComfyUI need an NVIDIA GPU (not available on GitHub-hosted runners)
2. Free fallback: yt/visuals.py Pollinations stills + 2.5D motion
3. Reject any generated clip that misrepresents the science

**Tools.** none active (GPU required)

**Errors.** Never claim a GPU model ran when it did not.

**Quality standard.** Only scientifically correct clips; no extra limbs, flicker or text.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
