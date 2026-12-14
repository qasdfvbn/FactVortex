# Published content protection — permanent policy

**NEVER DELETE PUBLISHED CONTENT BASED ON PERFORMANCE.**
This applies to YouTube, Instagram and Facebook, to every workflow, script, skill and to any
future Claude session working on this repository. Read this before touching publishing code.

## Rules (owner's decision, 13 Dec 2026)
1. No deletion of a video because it has few views.
2. No hiding of a video because engagement is weak.
3. No privacy change (private / unlisted) because CTR or retention is low.
4. No deletion because a video had no views in its first 24 or 72 hours.
5. No deletion because the content strategy changed.
6. No deletion because a video uses an older or different style.
7. No deletion of a published duplicate topic without the owner's review.
8. No automatic replacement by re-uploading the same video.
9. Weak performance is not a technical error and is never handled as one.
10. No delete or hide action without the owner's explicit approval **for that specific video**,
    unless the platform itself enforces it (strike, rejection, legal removal).

A deleted queue record, a cleaned release asset or a removed local file is NOT a platform
deletion. Those clean-ups stay allowed; they never touch a published post.

## What the code guarantees (tests/test_published_protection.py)
- No code path calls `videos.delete`, `videos.update`, `playlistItems.delete`, any HTTP DELETE,
  or sets `unlisted`. The tests fail the build if one is added.
- `privacyStatus` is set in one place only: `yt/upload.py`, at upload time
  (public, or private + `publishAt` for a scheduled documentary that YouTube releases itself).
- The publishing token requests only `youtube.upload` + `youtube.readonly`. Those scopes cannot
  delete or edit a video. Do not add `youtube` or `youtube.force-ssl` to it.
- `growth/video_audit.py` is read-only (list calls through a wrapper that refuses anything else).
  Its only possible outcomes are `none` and `alert`.
- Scenario tests: 0 views, under 10 views, no engagement, duplicate topic, record save failed
  after upload, missing from the Shorts shelf but present in the API, recorded but unavailable,
  API failure. In every case: no deletion, no hiding, no re-upload.
- Publishing workflows check out the branch as it is when the job starts, not the commit of the
  dispatch (`ref: ${{ github.ref_name }}`), so a queued run sees the record the previous run saved.

## No duplicate publishing (four layers + fail closed, tests/test_no_duplicate_publish.py)
1. Concurrency: one group for queue Shorts (`publish-queue`) and one per video (`publish-<id>`,
   shared by make-video --id and meta-publish); live runs are never cancelled.
2. Fresh checkout: a run that waited sees the records saved meanwhile.
3. Publish record: `content/publish_state.json` per platform.
4. Platform check right before uploading, independent of the repository: YouTube latest uploads by
   title (`yt.run.youtube_already`, also in the retry and documentary paths); Instagram/Facebook
   latest posts by caption first line (`social.publish._verify_existing`). This is what stops a
   duplicate when a record save failed. Added 13 Dec 13:57 UTC, after the 038 duplicate (00:44 UTC).
5. Fail closed (14 Dec): when the platform cannot be read, nothing is uploaded. YouTube: three
   tries, then `ChannelCheckUnavailable`; the Short / documentary goes to YouTube's retry queue
   (documentary Shorts: YouTube part moved to the next free time), which checks the channel again
   before any upload. Instagram/Facebook: the platform is marked `uncertain` and `--retry` looks
   again first. So "record lost" + "API down" at the same time can delay a post, never double it.

## Daily monitor (`.github/workflows/video-monitor.yml`)
- Runs daily at 09:17 UTC and on demand. Independent of publishing (own concurrency group,
  `contents: read`, `issues: write`). Uses the read-only analytics OAuth client, never the
  publishing credentials. About 3 quota units a day.
- Compares every recorded video ID (publish_state, done, documentary and doc-short records,
  `content/audit/youtube_ledger.json`) with `videos.list` + the channel uploads list.
- A video that is not public, is restricted, unavailable or on the channel without a record ->
  job summary + one open issue "Video monitor: published videos need a look" (public data only:
  content ID, video ID, reason). Same problems are not re-posted.
- It never deletes, hides, re-uploads or edits anything.

Run it by hand: Actions -> "Video monitor (read-only)" -> Run workflow.
Locally (records only): `python -m growth.video_audit --offline`.

## If a video really must go
Only the owner decides, per video, in writing. Do it in YouTube Studio by hand. Do not add code
for it.

## Incident log
- **13 Dec 2026 — audit after a Short was reported missing.** See `docs/VIDEO_AUDIT_2026-12-13.md`.
  No code ever deleted or hid a video. Found: `001-you-glow` was uploaded **private** on 11 Dec
  (first pipeline test, the privacy setting of that day); `038-crow-human-faces` was uploaded
  twice (13 Dec 00:41 and 00:44 UTC) because a queued run checked out the old dispatch commit;
  fixed by the fresh checkout above. The second copy (TcGj1u45rNs) no longer exists on YouTube
  (verified 13 Dec ~21:20 UTC); no repository code can delete videos, so it was removed outside the
  code (YouTube enforcement or YouTube Studio; the notice, if any, is in Studio / the channel email).
  The first copy (DKttiksv_hk) and all other 17 uploads are public.
  The 038 duplicates on Instagram (Dg3nnyTMQqp) and Facebook (1607331131083260) are kept as they
  are: the owner decides (14 Dec instruction: do not delete them without approval).
  All published videos stay as they are, including those with zero views.
