# Fact Vortex — project notes for Claude

- Channel: Fact Vortex (YouTube Shorts, English, general audience, faceless, mind-blowing facts).
- Voice profile for all yt-* skills: `.claude/youtube/voice.md` (use this instead of
  `~/.claude/youtube/voice.md`).
- Skills in `.claude/skills/yt-*` come from github.com/Jakeschincariol/youtube-agent-skill (MIT).
  Their Python tools are run from their own folder, e.g.
  `python3 .claude/skills/yt-script/hookscore.py --hook "..."`.
- Never put secrets in files; YouTube keys live in GitHub Secrets.
