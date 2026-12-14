"""Publish a documentary that was already rendered and QC-checked ahead of time (the daily
pre-test), instead of rendering it again.

  python -m studio.publish_ready content/documentaries/04-x.json <folder with the pre-test files>

The copy is used only if everything checks out: QC report PASS, natural voice everywhere
(manifest voice_fallback_paragraphs == 0), the video really is 480-600 s at 1920x1080, and
meta/thumbnail/credits are present. Exit code 3 means "not usable" (nothing was uploaded: the
caller renders the film normally). Once the upload has started, any failure is a plain error,
so a caller never uploads a second copy.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from .realdoc import DOC_MAX_S, DOC_MIN_S, credits_html

ROOT = Path(__file__).resolve().parent.parent
NOT_USABLE = 3


def usable(doc: dict, d: Path):
    """(ok, reason) for a pre-rendered documentary folder."""
    for f in ("video.mp4", "qc.md", "manifest.json", "meta.json", "thumbnail.png", "credits.json"):
        if not (d / f).exists():
            return False, f"missing {f}"
    if "**Result: PASS**" not in (d / "qc.md").read_text():
        return False, "QC report is not PASS"
    man = json.loads((d / "manifest.json").read_text())
    if man.get("id") != doc["id"]:
        return False, f"pre-test was for {man.get('id')}, not {doc['id']}"
    if man.get("voice_fallback_paragraphs", 1):
        return False, "narration used the robotic fallback voice"
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height:format=duration", "-of", "json", str(d / "video.mp4")],
                        capture_output=True, text=True)
    info = json.loads(pr.stdout or "{}")
    st = (info.get("streams") or [{}])[0]
    dur = float((info.get("format") or {}).get("duration") or 0)
    if (st.get("width"), st.get("height")) != (1920, 1080):
        return False, f"video is {st.get('width')}x{st.get('height')}"
    if not DOC_MIN_S <= dur <= DOC_MAX_S:
        return False, f"video is {dur:.0f}s (needs {DOC_MIN_S}-{DOC_MAX_S}s)"
    return True, f"QC PASS, {dur:.0f}s, natural voice"


def upload_documentary(doc_path: Path, d: Path, log=print):
    """Upload a checked documentary folder. Success: content/done record with the YouTube id.
    Failure: the film stays in YouTube's own queue (state "queued", stored final copy, retry time by
    the kind of limit); returns None. Never uploads twice (a re-run looks at the channel first)."""
    doc = json.loads(doc_path.read_text())
    meta = json.loads((d / "meta.json").read_text())
    done = ROOT / "content" / "done"
    from yt.run import ChannelCheckUnavailable, youtube_already
    try:
        prior, check_err = youtube_already(doc["id"], meta["title"]), None
    except ChannelCheckUnavailable as exc:
        prior, check_err = None, exc         # cannot rule out a duplicate: queued, not uploaded
    try:
        from social.publish import record_youtube
    except Exception:                       # light environment
        record_youtube = None
    if prior:
        vid = prior.rsplit("/", 1)[-1]
        log(f"[youtube] {doc['id']} is already on the channel: {prior} (no duplicate)")
    else:
        from yt.upload import LIMIT_REASONS, limit_reason, retry_after, upload
        try:
            if check_err:
                raise check_err
            vid = upload(d / "video.mp4", meta, d / "thumbnail.png")
        except Exception as exc:
            why = limit_reason(exc)
            at = retry_after(why)
            log(f"❌ [youtube] {doc['id']}: {exc.__class__.__name__}: {LIMIT_REASONS.get(why, exc)}")
            try:
                from yt import readystore
                if not readystore.is_ready(doc):
                    readystore.store(doc, d, "documentary", {"kept_for": "YouTube retry", "reason": why})
                if record_youtube:
                    record_youtube(doc["id"], meta["title"], error=f"{exc.__class__.__name__}: {why or exc}",
                                   retry_at=at, reason=why, kind="documentary",
                                   planned_release=os.environ.get("PUBLISH_AT") or None)
                log(f"[youtube] {doc['id']} kept in YouTube's queue: next try after {at:%Y-%m-%d %H:%M} UTC")
                print(f"::warning::documentary {doc['id']} not uploaded ({why or exc.__class__.__name__}); queued for {at:%Y-%m-%d %H:%M} UTC")
            except Exception as e2:
                log(f"[youtube] could not queue the retry: {e2.__class__.__name__}: {e2}")
                raise exc
            return None
    done.mkdir(exist_ok=True)
    # release record for the timing experiment: planned time vs the time YouTube makes it public
    # (publishAt when the upload was early enough; otherwise "now", i.e. late)
    import datetime as dt
    planned = os.environ.get("PUBLISH_AT") or None
    public = meta.get("publish_at") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rel = {"planned_release": planned, "public_at": public, "uploaded": not prior}
    (done / doc_path.name).write_text(json.dumps(dict(doc, youtube_id=vid, release=rel), indent=1,
                                                 ensure_ascii=False) + "\n")
    if record_youtube:
        record_youtube(doc["id"], meta["title"], url=f"https://youtu.be/{vid}", planned_release=planned,
                       public_at=public)
    try:
        from yt import readystore
        readystore.drop(doc["id"])
    except Exception:
        pass
    return vid


def main():
    doc_path, d = Path(sys.argv[1]), Path(sys.argv[2])
    doc = json.loads(doc_path.read_text())
    ok, why = usable(doc, d) if d.exists() else (False, "no pre-rendered copy")
    print(f"[ready] {doc['id']}: {'using the pre-rendered copy' if ok else 'not usable'} ({why})", flush=True)
    if not ok:
        sys.exit(NOT_USABLE)
    page = ROOT / "docs" / "credits" / f"{doc['id']}.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(credits_html(doc, json.loads((d / "credits.json").read_text())))
    upload_documentary(doc_path, d)


if __name__ == "__main__":
    main()
