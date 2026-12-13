# HANDOFF — where the work stands (read this first in a new session)

> **Start with NEW_CLAUDE_START_HERE.md** (current state: PROJECT_STATUS.md; history: DEVELOPMENT_PROGRESS.md).
> The sections below are historical notes from 11 Dec 2026; the live schedule is in `schedule.json`
> and PUBLISHING_SCHEDULE.md.

## Live automation (GitHub Actions, no Claude session needed)
- `publishing.json`: shorts=true, documentaries=true (owner approved 2026-12-11).
- `make-video.yml`: 5 Shorts/day at 12:40, 15:40, 18:40, 21:40, 00:40 UTC.
  Order: `content/cinematic/*.json` first (sorted by `priority`, then name), then `content/queue/`.
  A queued topic that also exists in `content/cinematic/` waits for the cinematic version;
  if the cinematic render fails QC it is parked in `content/failed/` and the illustrated
  queue version takes the slot.
- `make-documentary.yml`: Sun/Thu 15:10 UTC, next `content/documentaries/*.json` not in done.

## Current project: make EVERY Short cinematic (owner request)
Engine: `studio/kit/` (scene library) + `studio/kit/director.py` (KitDirector).
A cinematic script = queue script + `narration` + `shots` (one shot per narration sentence;
the "Follow…" CTA extends the last shot). See `content/cinematic/004-honey-never-spoils.json`.

Workflow per topic:
1. Read `content/queue/<id>.json`; print sentences:
   `python3 -c "import json,sys;from studio.storyboard import sentences;print(sentences(json.load(open(sys.argv[1]))['narration']))" file`
2. Write `content/cinematic/<id>.json` (same filename as the queue file!) with shots.
   Reuse scenes; add new scenes in `studio/kit/<domain>.py` with `@scene("domain.name")`.
2b. Validate: `python3 -m studio.kit.check` (shot groups vs sentences, scenes, label anchors). A spec with "join": true shares the previous sentence.
3. Contact sheet: `python3 -m studio.kit.preview content/cinematic/<id>.json /tmp/x.jpg --at 0.3,0.8` and LOOK at it.
4. Optional full render: `python3 -m studio.make_short content/cinematic/<id>.json` (QC must PASS).
5. Commit + push to main.

Scene domains: things (honey jar, cube_spin), micro (honey molecules, bacteria, enzyme),
animals (bee, quadruped species: wombat koala cat rat elephant sloth otter platypus; intestine),
bg (studio, warm, space, sky, meadow, tomb). Stubs to fill: space, earth, sea, nature, history, graphics.

## Progress
Cinematic done: 035 octopus (rig engine), 004-034, 036.
Next in publishing order: 037 onward (skip 035, 049). Draft scenes for 037-041 are in studio/kit/critters.py: NOT yet registered in load_all, previewed or given cinematic JSONs.
Also pending: documentaries 02–08 (only 01-deep-ocean exists), YouTube channel verification (owner) for thumbnails.

## Scheduled runs: who last edited the cron
GitHub runs a schedule as the account that last changed the cron lines. Commits authored
"Claude <noreply@anthropic.com>" map to an unrelated GitHub account, and the schedules never fired
(2026-12-11). Any commit that changes a `cron:` line must be authored by the owner:
`git -c user.name=qasdfvbn -c user.email=190007505+qasdfvbn@users.noreply.github.com commit ...`

## Growth rules (2026-12-11)
- yt/run.py `is_repeat`: a script whose topic is already in content/done is parked, never published twice.
- Cinematic `priority`: 1 = animals/space (stronger on this channel), 2 = history/body/everyday topics (later).
- The first shot's callout is fully visible from frame 0 (hook).
