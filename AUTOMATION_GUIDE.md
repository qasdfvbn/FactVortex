# Automation guide (GitHub Actions)

Everything runs in GitHub Actions; no Claude session or local computer is needed.

## The clock
GitHub's own cron rarely fires in this repository, so **`slot-clock.yml`** keeps time: it reads `schedule.json`, starts each job ahead of its slot (Shorts 40 min, documentary Shorts 50, documentaries 240), then re-dispatches itself before its 6 h limit. Its cron (`17 */6 * * *`) only restarts it if the chain ever stops. On every round it also restarts the periodic jobs if they have not run recently:

| Job | Every | Does |
|---|---|---|
| `retry-publish.yml` | 3 h | retries only the platforms that failed (YouTube queue after quota/rate errors, Meta) from the stored copy |
| `prerender.yml` | 4 h (and chains itself while work remains) | renders upcoming items ahead, checks them, stores them in the `ready-media` release |
| `growth-clock.yml` | 2 h | collects analytics (encrypted, branch `growth-data`), Reporting API reach, dashboard, reports |
| `youtube-research.yml` | weekly | metadata research (VIDEO_RESEARCH_GUIDE.md) |

## Publishing jobs
| Workflow | Started by | Does |
|---|---|---|
| `make-video.yml` | slot clock (`slot_at`) | one Short: ready copy or render, QC, publish YouTube + Instagram + Facebook at the slot; creative slots try the creative engine first |
| `make-video.yml` with `script` | slot clock | one documentary Short |
| `make-documentary.yml` | slot clock | one documentary, uploaded private with publishAt |
| `meta-publish.yml` | manual | Meta dry run / one live test / retry |

Each publishing job saves its records with `tools/save_state.sh` (records merged safely if two jobs save at once). Live jobs are never cancelled by another run; each content item has its own concurrency group.

## Checks you can run (GitHub → Actions → Run workflow)
- `make-video.yml` with `dry_run=true` (and `slot_at` to test a creative slot): renders and checks, publishes nothing.
- `youtube-capabilities.yml`, `check-youtube.yml`, `meta-check.yml`: read-only API checks.

## Restart anything
If nothing has published for a slot: run `slot-clock.yml` manually on `main`. It restarts the rest.

## Video monitor (read-only)
`video-monitor.yml`, daily 09:17 UTC (12:17 Jordan) and on demand: checks every published video ID
against the YouTube API and opens one issue if a video is not public / available. It never deletes,
hides, re-uploads or edits (PUBLISHED_CONTENT_PROTECTION.md). It does not touch the publishing schedule.
