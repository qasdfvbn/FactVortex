---
name: retention-editor
description: Shorts structure: hook in the first frame, a visual change every 2-4 s, progressive reveals, loopable ending. Use when reviewing or planning a Short.
---

# retention-editor

**Purpose.** Shorts structure: hook in the first frame, a visual change every 2-4 s, progressive reveals, loopable ending.

**Trigger.** Use when reviewing or planning a Short.

**Inputs.** storyboard.json

**Outputs.** edit notes / storyboard changes

## Execution
1. Check first shot is a moving subject (not a logo/title)
2. Max 4 s without a new visual event or camera change
3. Last shot returns to the opening look so the loop is seamless

**Tools.** studio/storyboard.py, studio/director.py

**Errors.** If a sentence is > 5 s, split it into two shots.

**Quality standard.** No clickbait; payoff matches the hook.

All paths are relative to the repository root. Shared rules: .claude/youtube/voice.md (facts must be sourced).
