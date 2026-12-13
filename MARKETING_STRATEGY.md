# Fact Vortex: Marketing Strategy

Honest packaging, no shortcuts. Every rule here is enforced in code where possible.

## Never
- Fake followers, bought views, engagement bots, follow/unfollow, spam comments or DMs.
- Clickbait, invented stakes, numbers the sources do not contain (`growth/content_qc.py`, `growth/marketing.py`).
- Re-uploading the same video to test titles; copying competitors' videos or scripts.
- Posting replies or pinned comments without the owner's approval.

## Packaging per video (`content/marketing/<id>.json`)
| Part | Rule |
|---|---|
| Title | Says the fact the video delivers; a sourced number when there is one; aim for at most 60 characters (Shorts feed), never over 100 |
| Hook (first beat) | First sentence at most 8 words, the fact itself, no greeting or channel name |
| YouTube | Title, description with sources and up to 5 hashtags including #shorts (yt/metadata.py) |
| Instagram | Title + 2 sentences + follow line + up to 6 hashtags; first line under 125 characters (social/captions.py) |
| Facebook | Title + up to 3 sentences + a question + up to 3 hashtags; documentary Shorts link the full film |
| CTA | One at the end of the narration ("Follow for one strange fact a day."), varied by growth/cta.py |
| Pinned comment | Suggested: source + a question; status pending until the owner posts it |
| Cover | Vertical cover with the script's thumbnail words (studio/covers.py); landscape thumbnail for documentaries |

The publishing job sends the `original` version. The `optimized` version is a proposal for the owner. Captions are not rewritten automatically, because Instagram and Facebook duplicate detection keys on the caption's first line.

## Growth levers we do use
- Posting at the times the data supports (schedule.json, weekly review; times change only with the owner's approval).
- Documentary Shorts that point to the full films.
- Weekly research of public metadata (growth/research.py) turned into original hooks and structures.
- Comment replies drafted by growth/comments.py, posted by the owner.
- Measurement by format, style and pattern (growth/report.py), using only numbers the APIs return.
