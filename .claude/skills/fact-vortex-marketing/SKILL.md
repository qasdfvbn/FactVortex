---
name: fact-vortex-marketing
description: Package Fact Vortex videos honestly - titles, hooks, platform captions, hashtags, calls to action, pinned-comment suggestions and packaging QA - saving original and optimized metadata side by side. Use when asked to improve titles or captions, prepare pinned comments, or review packaging.
---

# Fact Vortex marketing

Module: `growth/marketing.py` → `content/marketing/<id>.json` (rebuilt by `tools/save_state.sh` and `python -m growth.marketing all`).

## What a package holds
- `original`: what the publishing job actually sends (yt/metadata.py, social/captions.py).
- `optimized`: a proposal (title from the script's own complete, sourced hook; platform captions; 3-5 topical hashtags; CTA).
- `pinned_comment`: source + question, status `pending`. Never posted automatically: the owner posts and pins it.
- `qa`: title length, visible length in the Shorts feed, no clickbait, title delivered by the narration, numbers sourced, Instagram first line, sources, content QC.
- `applied: false`. Proposals are adopted only by editing the script by hand, after the owner agrees.

## Why nothing is applied automatically
Instagram and Facebook find our own earlier post by the caption's first line (`social.captions.dedupe_key`); an automatic rewrite could post a video twice after a retry. Titles are also part of the experiment records.

## Rules
No clickbait or invented stakes; no numbers the sources don't contain; no re-uploading a video to test titles; no fake engagement; replies and pinned comments need the owner's approval.
