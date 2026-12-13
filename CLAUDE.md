# Fact Vortex — project notes for Claude

**NEVER delete, hide, unlist or re-upload a published video (YouTube, Instagram, Facebook) for performance, duplicates or strategy; only the owner decides, per video. Read PUBLISHED_CONTENT_PROTECTION.md.**

**Read NEW_CLAUDE_START_HERE.md first** (rules, docs map, commands, merge procedure). Owner reports are in Arabic.
Project skills: `.claude/skills/fact-vortex-*` (video research, creative styles, marketing, cover engine).

- Channel: Fact Vortex (YouTube Shorts, English, general audience, faceless, mind-blowing facts).
- Voice profile for all yt-* skills: `.claude/youtube/voice.md` (use this instead of
  `~/.claude/youtube/voice.md`).
- Skills in `.claude/skills/yt-*` come from github.com/Jakeschincariol/youtube-agent-skill (MIT).
  Their Python tools are run from their own folder, e.g.
  `python3 .claude/skills/yt-script/hookscore.py --hook "..."`.
- Never put secrets in files; YouTube keys live in GitHub Secrets.

## Cinematic studio (studio/)
- Engine overview, tool evaluation and limits: ENGINE.md
- Cinematic Shorts: `python -m studio.make_short content/cinematic/<id>.json`
- Documentaries: `python -m studio.doc content/documentaries/<file>.json [--seconds 60]`
- 25 production skills: .claude/skills/<name>/SKILL.md (tests: .claude/skills/*/test.sh)
- Scheduled publishing is controlled by publishing.json (false until the owner approves test videos).
