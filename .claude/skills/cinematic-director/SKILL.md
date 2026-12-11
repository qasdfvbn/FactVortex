---
name: cinematic-director
description: Plan and run a complete cinematic Short from an approved narration script. Use when the user asks to make, re-make or direct a cinematic Short; a script in content/cinematic/ is approved.
---

# cinematic-director

**Purpose.** Plan and run a complete cinematic Short from an approved narration script.

**Trigger.** Use when the user asks to make, re-make or direct a cinematic Short; a script in content/cinematic/ is approved.

**Inputs.** a script JSON (id, title, narration, rig, thumbnail_text, description, tags, sources)

**Outputs.** output/<id>/: video.mp4, storyboard.json, mix.m4a, thumbnail.png, qc.md, qc.json, manifest.json, meta.json

## Execution
1. python -m studio.make_short content/cinematic/<id>.json
2. Read output/<id>/qc.md; if FAIL, fix the cause (never publish a failed QC)
3. For review on GitHub: dispatch .github/workflows/cinematic-test.yml and inspect the cinematic-previews branch

**Tools.** studio/make_short.py, studio/director.py

**Errors.** Exit code 2 = QC failed: read qc.md, fix, re-run (stages are cached per output folder).

**Quality standard.** 30-50 s, 1080x1920, 30 fps, every sentence shown by a matching visual event, QC PASS.

## Example
```bash
python -m studio.make_short content/cinematic/035-octopus-three-hearts.json --seconds 6   # quick 6 s preview
```

## Test
```bash
python -m studio.make_short content/cinematic/035-octopus-three-hearts.json --seconds 2 && test -f output/035-octopus-three-hearts/qc.json
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
