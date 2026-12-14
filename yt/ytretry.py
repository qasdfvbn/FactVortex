"""YouTube's own queue: uploads that failed earlier (rate limit, daily quota, channel limit, a
network error) are tried again here, YouTube only, with the exact file that passed the checks
(ready store). Instagram / Facebook are never touched (they have social.publish --retry).

  python -m yt.ytretry            # try every queued upload whose retry time has come

Before each try the channel is searched for the title: an upload whose result was not saved is
recorded, not uploaded again. A documentary that missed its planned release time is published
public now and recorded as late (it does not count as released at its planned time)."""
import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _now():
    return dt.datetime.now(dt.timezone.utc)


def run(log=print, now=None, state=None):
    from social.publish import record_youtube, script_path_for
    from social.state import State
    from . import readystore
    from .run import OUT, ChannelCheckUnavailable, from_ready, youtube_already
    from .upload import LIMIT_REASONS, limit_reason, retry_after, upload
    now = now or _now()
    st = state or State()
    due = list(st.youtube_due(now.strftime("%Y-%m-%dT%H:%M:%SZ")))
    if not due:
        log("[yt-retry] nothing queued for YouTube")
        return {}
    out = {}
    for vid, e in due:
        path = script_path_for(vid)
        if not path:
            log(f"[yt-retry] {vid}: script not found, left queued")
            continue
        raw = json.loads(path.read_text())
        title = raw.get("title", vid)
        try:
            prior = youtube_already(vid, title)
        except ChannelCheckUnavailable as exc:
            log(f"[yt-retry] {vid}: {exc}; left queued (no upload without the duplicate check)")
            continue
        if prior:
            record_youtube(vid, title, url=prior, state=st)
            readystore.drop(vid)
            out[vid] = prior
            log(f"[yt-retry] {vid}: already on the channel {prior} (recorded, not uploaded again)")
            continue
        kind = e.get("kind") or ("documentary" if path.parent.name == "documentaries" else "short")
        if kind == "documentary":
            folder = readystore.fetch(raw, OUT / vid)
            if not folder:
                log(f"[yt-retry] {vid}: no stored final copy; the film is rendered again by make-documentary")
                continue
            from studio.publish_ready import upload_documentary
            planned = e.get("planned_release")
            if planned and dt.datetime.fromisoformat(planned.replace("Z", "+00:00")) > now + dt.timedelta(minutes=15):
                os.environ["PUBLISH_AT"] = planned
            else:
                os.environ.pop("PUBLISH_AT", None)       # late: public now, recorded as late
            vid_id = upload_documentary(path, folder, log=log)
            out[vid] = f"https://youtu.be/{vid_id}" if vid_id else None
            continue
        got = from_ready(raw)
        if not got:
            log(f"[yt-retry] {vid}: no stored final copy, left queued")
            continue
        folder, meta = got
        try:
            yid = upload(folder / "video.mp4", meta, folder / "thumbnail.png")
        except Exception as exc:
            why = limit_reason(exc)
            at = retry_after(why, now)
            record_youtube(vid, title, error=f"{exc.__class__.__name__}: {why or exc}", state=st,
                           retry_at=at, reason=why, kind=kind)
            log(f"❌ [yt-retry] {vid}: {LIMIT_REASONS.get(why, exc.__class__.__name__)}; next try {at:%Y-%m-%d %H:%M} UTC")
            if why in ("quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded"):
                break                                    # the same limit stops every other upload too
            continue
        url = f"https://youtu.be/{yid}"
        record_youtube(vid, title, url=url, state=st)
        out[vid] = url
        log(f"✅ [yt-retry] {vid}: {url}")
        if all(p.get("status") in ("published", "skipped") for p in st.data["videos"][vid]["platforms"].values()):
            readystore.drop(vid)
    return out


if __name__ == "__main__":
    sys.exit(0 if run() is not None else 1)
