# Fact Vortex 🌀

Automation for the **Fact Vortex** YouTube channel: mind-blowing facts as daily Shorts.

- `assets/brand/` — avatar, banner, channel description and brand colours
- `assets/fonts/` — Anton + Montserrat (SIL Open Font License)
- `yt/` — pipeline code (TTS, rendering, upload)
- `config.json` — channel settings

Rebuild the brand images: `python -m yt.brand`

## Documentation
New maintainer or new Claude session: **[NEW_CLAUDE_START_HERE.md](NEW_CLAUDE_START_HERE.md)**.
Status [PROJECT_STATUS.md](PROJECT_STATUS.md) · decisions [PROJECT_MEMORY.md](PROJECT_MEMORY.md) ·
architecture [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md) · schedule [PUBLISHING_SCHEDULE.md](PUBLISHING_SCHEDULE.md) ·
automation [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) · content [CONTENT_STRATEGY.md](CONTENT_STRATEGY.md) ·
styles [STYLE_GUIDE.md](STYLE_GUIDE.md) · marketing [MARKETING_STRATEGY.md](MARKETING_STRATEGY.md) ·
research [VIDEO_RESEARCH_GUIDE.md](VIDEO_RESEARCH_GUIDE.md) · recovery [RECOVERY_GUIDE.md](RECOVERY_GUIDE.md) ·
security [SECURITY_GUIDE.md](SECURITY_GUIDE.md) · accounts [ACCOUNT_HANDOVER.md](ACCOUNT_HANDOVER.md) ·
cost [COST_REPORT.md](COST_REPORT.md) · month readiness [MONTH_READINESS.md](MONTH_READINESS.md) (generated).

## Publishing to YouTube, Instagram and Facebook

Every Short is rendered **once**. The same original MP4 goes to YouTube Shorts (`yt/upload.py`),
Instagram Reels and Facebook Reels (`social/`). Documentaries stay YouTube-only.

| Piece | What it does |
|---|---|
| `social/graph.py` | Graph API client: token only in the `Authorization` header, never logged (`redact()`), exponential backoff, rate limits, timeouts, transient vs permanent errors |
| `social/instagram.py` | Reels: container (`media_type=REELS`, `upload_type=resumable`) → binary upload to `rupload.facebook.com` → status polling → `media_publish` → permalink |
| `social/facebook.py` | Page Reels: `video_reels` start → binary upload → finish (`video_state=PUBLISHED`) → status polling → `permalink_url` |
| `social/captions.py` | Per-platform English captions (IG: hook + CTA + hashtags; FB: description + a real question + hashtags; YouTube keeps `yt/metadata.py`) |
| `social/media.py` | ffprobe check (MP4, H.264 yuv420p, AAC, 1080×1920, 30 fps, moov at start); remux/transcode only when something is off |
| `social/state.py` | `content/publish_state.json`: per video and platform status, post id, URL, attempts, errors, content hash |
| `social/publish.py` | Orchestration, duplicate prevention, retry of failed platforms only, Job Summary, `--check` |

**Switches** (`publishing.json`): `shorts`, `documentaries`, `instagram`, `facebook`.
Instagram/Facebook are `false` until the owner approves a live test.

**Secrets** (GitHub → Settings → Secrets → Actions): `META_ACCESS_TOKEN` (Page token of the
*Fact Vortex Publisher* app), `FACEBOOK_PAGE_ID`, `INSTAGRAM_ACCOUNT_ID`. Optional repository
*variable* `META_GRAPH_VERSION` (default `v24.0`).

**Statuses**: `published` only after the platform returns the post · `failed` (retryable, max 4
attempts, the next slot retries just that platform with the stored MP4 from the `media` release) ·
`uncertain` (checked on the platform before any retry, so no duplicates) · `blocked` (token,
permission or video problem: needs a person, never retried automatically).

**Token**: the check prints validity, scopes, expiry and the *data access* expiry. A Page token
from a long-lived user token shows "never expires", but Meta can still invalidate it (password
change, app removed, permissions revoked) and data access lapses after about 90 days without use.
When that happens runs show `⛔ blocked … re-authorization needed`: make a new Page token and
update `META_ACCESS_TOKEN`.

```bash
python -m pytest -q tests                      # unit tests (mocked API)
python -m social.publish --check               # read-only: secrets, connection, Page, IG, permissions
python -m yt.run --dry-run                     # render + check every platform, publish nothing
python -m social.publish --retry               # retry failed Meta platforms only
```

Workflows: `make-video.yml` (slots, now also Meta when switched on), `meta-check.yml` (dry run on
pushes to the development branch), `meta-publish.yml` (manual: dry-run / one-video live test with
`confirm=PUBLISH` / retry). All share the `make-video` concurrency group, so two runs never touch
the same video or state at once.
