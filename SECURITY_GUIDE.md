# Security guide

- Secrets live only in GitHub Secrets. No tokens, keys or `.env` files in the repository (`.gitignore` blocks `.env`).
- Code never prints tokens: the Graph client sends the token only in the Authorization header and redacts it from errors (`social/graph.py`); Google clients use refresh tokens from the environment.
- Never print API responses that may contain tokens; job logs show only aggregated or relative numbers.
- Analytics and comments are personal or business data: stored encrypted (`ANALYTICS_KEY`) on branch `growth-data`, never in plain text in this public repository.
- No code downloads other creators' videos; research uses public metadata only.
- Third-party code is used only with a compatible licence (MIT skills, OFL fonts); Lemo-Opuscar style docs (CC BY-NC) and watch-video (no licence) are not copied.
- Workflow permissions are the minimum each job needs (`contents: write` only for saving records; `actions: write` only where a job starts another).
- Before any commit: `git diff --cached` must contain no secret-looking strings; tests run on every merge.

## Published content protection
- The publishing OAuth token requests only `youtube.upload` + `youtube.readonly`: it cannot delete
  or edit videos. Never widen it to `youtube` / `youtube.force-ssl`.
- The daily video monitor uses the read-only analytics OAuth client and `contents: read`; its alert
  issue contains public data only (content ID, video ID, reason).
- No code may delete, hide or unlist a published post (tests/test_published_protection.py).
  Policy: PUBLISHED_CONTENT_PROTECTION.md.
