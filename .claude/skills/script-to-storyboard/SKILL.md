---
name: script-to-storyboard
description: Analyse a narration and produce the timed JSON storyboard (entities, event, camera, lighting, sfx, transitions, labels per sentence). Use when a new script is added, or shots look unrelated to the narration.
---

# script-to-storyboard

**Purpose.** Analyse a narration and produce the timed JSON storyboard (entities, event, camera, lighting, sfx, transitions, labels per sentence).

**Trigger.** Use when a new script is added, or shots look unrelated to the narration.

**Inputs.** script JSON + TTS word timings (output/<id>/voice.words.json)

**Outputs.** output/<id>/storyboard.json

## Execution
1. from studio import storyboard; sb = storyboard.build(script, words, duration)
2. Each sentence -> storyboard.analyze() entities -> storyboard.choose() rule from RIGS[rig]
3. Add rules to RIGS when a rig gains a new event; unmatched sentences become 'ai_scene' (never random)

**Tools.** studio/storyboard.py

**Errors.** If a sentence maps to 'ai_scene' for a rigged subject, add a rule instead of forcing an unrelated shot.

**Quality standard.** One visual event per sentence/clause; no event repeated back-to-back; timings within 0.2 s of speech.

## Example
```bash
python -c "from studio.storyboard import sentences, choose; print([choose('octopus', s, i, 8)[0] for i, s in enumerate(sentences(open('x.txt').read()))])"
```

## Test
```bash
python -c "from studio.storyboard import sentences,choose; s=sentences('Imagine having three hearts. Two hearts pump blood through its gills, while the third sends blood around its body.'); assert [choose('octopus',x,i,len(s))[0] for i,x in enumerate(s)][1:]==['xray_branchial','outro_wide']"
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
