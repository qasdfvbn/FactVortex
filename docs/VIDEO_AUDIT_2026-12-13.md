# Published video audit — 13 December 2026

Trigger: the owner reported a Short missing from the channel without having asked for a deletion.
Method: read-only. Every YouTube upload was recovered from GitHub Actions logs (make-video,
make-documentary and all test/retry workflows: 28 + 97 runs), compared with the repository records
(content/publish_state.json, content/done, documentary records) and checked with the YouTube Data
API as the channel owner (videos.list + the channel uploads list) in run
https://github.com/qasdfvbn/FactVortex/actions/runs/49164527538. Nothing was deleted, hidden,
edited or re-uploaded during the audit.

## Result (YouTube, owner view, 13 Dec 2026 ~21:20 UTC)
| Content ID | Video ID | Title | URL | Recorded Status | Verified Status | Issue |
|---|---|---|---|---|---|---|
| 006-sharks-older-than-trees | -0o3OJW97lI | Sharks Are Older Than Trees | https://youtu.be/-0o3OJW97lI | published | public |  |
| 035-octopus-three-hearts | -aiYcWrbCOA | The Animal With Three Hearts | https://youtu.be/-aiYcWrbCOA | published | public |  |
| 002-octopus-hearts | 3USh_YCe4C8 | An Octopus Has 3 Hearts (and Blue Blood) | https://youtu.be/3USh_YCe4C8 | published | public |  |
| 003-venus-day | 5vw0lI6gkWE | A Day on Venus Is Longer Than Its Year | https://youtu.be/5vw0lI6gkWE | published | public |  |
| d04-2-fact-savanna-predators | 7uBciYiPLBs | Crocodilians Have the Strongest Bite Ever Measured in a Livi | https://youtu.be/7uBciYiPLBs | published | public |  |
| 008-neutron-star-spoon | 80SHQyE_nSI | A Teaspoon of This Star Weighs a Billion Tons | https://youtu.be/80SHQyE_nSI | published | public |  |
| 005-wombat-cubes | CAprXcUwJww | This Animal Poops Cubes | https://youtu.be/CAprXcUwJww | published | public |  |
| 038-crow-human-faces | DKttiksv_hk | Crows Remember Human Faces | https://youtu.be/DKttiksv_hk | published | public |  |
| 037-immortal-jellyfish | JC5iqLKeHwE | The Jellyfish That Reverses Aging | https://youtu.be/JC5iqLKeHwE | published | public |  |
| 004-honey-never-spoils | K8MyDjdru4A | This Food Never Spoils | https://youtu.be/K8MyDjdru4A | published | public |  |
| 036-jellyfish-no-brain | Osh_asx83jA | The Animal Without a Brain | https://youtu.be/Osh_asx83jA | published | public |  |
| 038-crow-human-faces | TcGj1u45rNs |  | https://youtu.be/TcGj1u45rNs | published | unavailable | not returned to the channel owner (deleted or removed); second upload of 038 by an overlapping run for the same 00:40 slot; its record save failed (rebase conflict), so no repo record points to it |
| 04-savanna-predators | X-HKS5LLkxg | Kings of the Savanna: How Africa's Predators Really Hunt | https://youtu.be/X-HKS5LLkxg | published | public |  |
| 009-sea-otters-hands | i2NEkVC8Kg8 | Why Sea Otters Hold Hands | https://youtu.be/i2NEkVC8Kg8 | published | public |  |
| d04-1-moment-savanna-predators | jhzWLCqPRBo | How Lions Really Hunt | https://youtu.be/jhzWLCqPRBo | published | public |  |
| 039-gecko-feet | nL_JmYGsgvQ | How Geckos Walk on Ceilings | https://youtu.be/nL_JmYGsgvQ | published | public |  |
| 010-cloud-weight | oeCQWDtVOQI | A Cloud Weighs More Than 100 Elephants | https://youtu.be/oeCQWDtVOQI | published | public |  |
| 001-you-glow | vUnjfNg8NAY | Your Body Glows in the Dark (1,000x Too Faint to See) | https://youtu.be/vUnjfNg8NAY | published | public | first pipeline upload; the log shows privacy=private at upload time |
| 007-cleopatra-moon | wEFymAYSK_U | Cleopatra Lived Closer to the Moon Landing Than the Pyramids | https://youtu.be/wEFymAYSK_U | published | public |  |

Counts: recorded uploads 19; public 18; private 0; unlisted 0; restricted 0; processing 0;
**unavailable 1**; unverifiable 0. Channel uploads list: 18 videos, none outside the records.

## The missing Short
- **Title:** Crows Remember Human Faces (content 038-crow-human-faces), second copy.
- **Video ID / link:** TcGj1u45rNs — https://youtu.be/TcGj1u45rNs
- **Uploaded:** 13 Dec 2026 00:44:45 UTC, public (run 49043317303), 3 min 42 s after the first copy
  DKttiksv_hk (00:41:03 UTC, run 49043187650), which is still public.
- **Now:** not returned by the API to the channel owner and not in the uploads list: it no longer
  exists on YouTube (deleted or removed). It is not private, unlisted or merely off the Shorts shelf
  (any of those would still be returned to the owner).
- **Why it existed:** two make-video runs were dispatched for the same 00:40 UTC slot. The second
  waited for the first (concurrency), but `actions/checkout` fetched the commit of its dispatch
  (a34c17c), not main as it was when it started, so it did not see the record the first run had
  saved at 00:41:09 and published 038 again on YouTube, Instagram (Dg3nnyTMQqp) and Facebook
  (1607331131083260). Its record save then failed (rebase conflict), so no record pointed to it.
- **Who removed it:** not provable from the data available. Proven: no repository code can do it —
  there is no delete/update call anywhere, and the publishing token only holds `youtube.upload` +
  `youtube.readonly`, which YouTube does not accept for videos.delete. That leaves YouTube itself
  (duplicate/repetitive-content enforcement) or a manual removal in YouTube Studio. The deciding
  evidence is in YouTube Studio / the channel's email (a removal or policy notice); the Data API
  does not expose it.

## Other findings
- 001-you-glow (vUnjfNg8NAY) was uploaded **private** on 11 Dec 00:26 UTC: config.json had
  `"privacy": "private"` until commit 9abecf5 (00:30 UTC, "Upload videos as public by default").
  It is public now; the code cannot change privacy after upload, so this was done in YouTube Studio.
- No other video is private, unlisted, restricted, unavailable or unrecorded.
- Instagram / Facebook duplicates of 038 (Dg3nnyTMQqp, 1607331131083260) were not checked by API in
  this audit (the monitor covers YouTube); they were left untouched.

## Code review
Searched all Python, shell and workflow files for videos.delete / videos.update, privacyStatus,
set_private, delete_video, cleanup, unlisted, HTTP DELETE, duplicate removal and performance
filters. Findings:
- `yt/upload.py:65,74` set privacyStatus **at upload only** (public; private + publishAt for a
  scheduled documentary). No call changes privacy later.
- `social/publish.py` cleanup / `yt/readystore.py` delete-asset remove our own GitHub release
  copies after publishing (not platform posts).
- `yt/run.py` "park" / topic dedupe moves unpublished scripts only.
- No code deletes, hides, unlists or re-uploads by views, engagement, CTR, similarity or style.
- Gap found and fixed: publishing jobs now check out the branch at job start (`ref: github.ref_name`).

Protection: PUBLISHED_CONTENT_PROTECTION.md, tests/test_published_protection.py, daily
video-monitor.yml (alert: https://github.com/qasdfvbn/FactVortex/issues/1).
