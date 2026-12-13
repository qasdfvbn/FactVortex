---
name: fact-vortex-cover-engine
description: Make and check Fact Vortex covers - vertical 1080x1920 covers for Shorts and 1280x720 landscape thumbnails for documentaries - and explain what each platform API lets us apply. Use when asked about covers, thumbnails or why a thumbnail did or did not change.
---

# Fact Vortex cover engine

- Vertical cover: `studio/covers.py` → `output/<id>/cover.png` + `cover.json` (check + `thumb_offset_ms`). Made after every creative render and for every Short stored by prerender; kept in the ready copy.
- Landscape thumbnail: `yt/thumbnail.py` (1280x720), uploaded by `yt/upload.py` with `thumbnails.set`.
- Check: size, not black, text contrast >= 3:1 in the safe band (y 420-1500, inside Instagram's grid crop).

## What the platforms allow (never claim more)
| Platform | Cover control | Our status |
|---|---|---|
| YouTube long videos | `thumbnails.set` (verified channel) | applied at upload; the log says when it was refused |
| YouTube Shorts | API call accepted but the Shorts feed uses a frame YouTube picks | not claimed as applied |
| Instagram Reels | `cover_url` (public URL) or `thumb_offset` (ms) | stored with `thumb_offset_ms`; not sent automatically (no public image hosting; changing live publish calls needs the owner) |
| Facebook Reels | no cover parameter in our Reels path | not applied |
