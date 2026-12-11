---
name: scientific-animation
description: Molecular, cellular and comparison visuals (macro-to-micro). Use when the narration explains molecules, proteins, cells or comparisons.
---

# scientific-animation

**Purpose.** Molecular, cellular and comparison visuals (macro-to-micro).

**Trigger.** Use when the narration explains molecules, proteins, cells or comparisons.

**Inputs.** concept + references

**Outputs.** micro scenes

## Execution
1. studio/micro.py: blood_compare, hemocyanin (Cu2 site binds O2 -> blue)
2. Macro->micro transition is automatic when world changes (director)
3. Label elements (Cu, O2) and keep stylisation honest

**Tools.** studio/micro.py

**Errors.** If the real structure cannot be shown accurately, show a labelled schematic.

**Quality standard.** Chemistry/biology statements match the sources in the script.

## Example
```bash
Micro.hemocyanin(c, t, dur)
```

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
