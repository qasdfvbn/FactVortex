# Account handover

Accounts belong to the owner. This file lists what exists and where, never any value.

## Platforms
- YouTube channel: Fact Vortex (Data API uploads with an OAuth refresh token; Analytics + Reporting API with a separate token).
- Instagram: @fact.vortexofficial (professional account linked to the Page).
- Facebook Page: Fact Vortex (Reels via the "Fact Vortex Publisher" Meta app).
- GitHub: repository qasdfvbn/FactVortex (public). Owner identity for workflow commits: qasdfvbn.

## GitHub Secrets (Settings → Secrets and variables → Actions)
| Name | For |
|---|---|
| YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN | YouTube uploads |
| YT_API_KEY | read-only Data API calls |
| YT_ANALYTICS_CLIENT_ID, YT_ANALYTICS_CLIENT_SECRET, YT_ANALYTICS_REFRESH_TOKEN | YouTube Analytics, Reporting API, research |
| META_ACCESS_TOKEN | Page token for publishing |
| META_ANALYTICS_TOKEN | Meta insights |
| FACEBOOK_PAGE_ID, INSTAGRAM_ACCOUNT_ID | target accounts |
| PIXABAY_API_KEY, PEXELS_API_KEY | stock footage |
| ANALYTICS_KEY | encrypts the analytics database on `growth-data` |

## When a token expires
- Meta: runs show `blocked … re-authorization needed`. Make a new long-lived Page token for the app and replace `META_ACCESS_TOKEN` (README, "Token").
- YouTube: an `invalid_grant` error means the refresh token was revoked or expired; repeat the OAuth consent for the same Google Cloud project and replace the refresh token secret.
- Never paste tokens in chat, issues, commits or logs.

## Owner-only tasks
YouTube channel verification (custom thumbnails), Google Cloud quota requests, Meta app review, changing schedule times, posting replies and pinned comments, adopting marketing proposals.

## Published videos
- Deleting or hiding a published video is an owner-only action, done by hand in YouTube Studio /
  Meta Business Suite, per video. No automation does it (PUBLISHED_CONTENT_PROTECTION.md).
- The "Video monitor (read-only)" workflow opens an issue when a published video is no longer
  public or available. Look at the issue; nothing has been changed automatically.
