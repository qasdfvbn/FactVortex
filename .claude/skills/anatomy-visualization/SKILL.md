---
name: anatomy-visualization
description: X-ray cutaways, organ isolation, labelled anatomy, circulation flow. Use when the narration names organs, blood, nerves or internal structures.
---

# anatomy-visualization

**Purpose.** X-ray cutaways, organ isolation, labelled anatomy, circulation flow.

**Trigger.** Use when the narration names organs, blood, nerves or internal structures.

**Inputs.** rig with organ layout + references

**Outputs.** x-ray shots with labels

## Execution
1. draw(xray=0..1, highlight='branchial'|'systemic'|'all', nerves=0..1)
2. Organs only where references place them (see octopus.py docstring)
3. Blood colours follow chemistry (deoxy pale, oxy blue for hemocyanin)
4. Labels via ui.Label + anchors; add 'SIMPLIFIED DIAGRAM' badge

**Tools.** studio/octopus.py, studio/ui.py

**Errors.** Never invent organs; if unsure, show fewer structures.

**Quality standard.** Correct count/position/sequence of organs; flow direction correct.

## Example
```bash
xray_branchial / xray_systemic shots
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
