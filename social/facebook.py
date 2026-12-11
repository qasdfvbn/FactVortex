"""Facebook Page Reels via the Graph API Reels publishing flow.

  1. POST /{page-id}/video_reels upload_phase=start           -> {"video_id", "upload_url"}
  2. POST rupload.facebook.com/video-upload/{ver}/{video_id}  (binary, headers offset/file_size)
  3. POST /{page-id}/video_reels upload_phase=finish video_id video_state=PUBLISHED description
  4. GET  /{video_id}?fields=status  until publishing_phase is complete (or an error)
  5. GET  /{video_id}?fields=permalink_url                    (platform confirmation)
"""
import time

from .graph import MetaError
from .captions import dedupe_key


def find_existing(g, page_id, caption, limit=25):
    key = dedupe_key(caption)
    items = g.get(f"{page_id}/video_reels", fields="id,description,permalink_url,created_time",
                  limit=limit).get("data", [])
    for m in items:
        if key and dedupe_key(m.get("description") or "") == key:
            return m
    return None


def _phase(st, name):
    return (st.get(name) or {}).get("status")


def wait_published(g, video_id, timeout=900, every=10, clock=time.monotonic, sleep=time.sleep):
    end = clock() + timeout
    while True:
        st = g.get(video_id, fields="status").get("status", {})
        if st.get("video_status") == "error" or "error" in (_phase(st, "processing_phase"),
                                                            _phase(st, "uploading_phase"),
                                                            _phase(st, "publishing_phase")):
            errs = [e.get("message") for ph in ("uploading_phase", "processing_phase", "publishing_phase")
                    for e in (st.get(ph) or {}).get("errors", [])]
            raise MetaError(f"reel processing error: {'; '.join(filter(None, errs)) or st}", "permanent")
        pub = st.get("publishing_phase") or {}
        if pub.get("status") == "complete" or pub.get("publish_status") == "published":
            return st
        if clock() > end:
            raise MetaError(f"reel not published after {timeout}s (status {st.get('video_status')})",
                            "uncertain")
        sleep(every)


def publish(g, page_id, video, description, log=print, sleep=time.sleep, clock=time.monotonic):
    s = g.post(f"{page_id}/video_reels", upload_phase="start")
    vid = s["video_id"]
    log(f"   [facebook] video {vid}")
    up = g.rupload("video-upload", vid, video)
    if not up.get("success", True):
        raise MetaError(f"upload not accepted: {up}", "transient")
    try:
        f = g.request("POST", g.url(f"{page_id}/video_reels"),
                      {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                       "description": description}, retries=0)
    except MetaError as e:
        if e.kind in ("timeout", "transient"):
            e.kind = "uncertain"
        e.video_id = vid
        raise
    if not f.get("success", False):
        raise MetaError(f"finish phase not accepted: {f}", "permanent")
    log("   [facebook] uploaded, waiting for processing…")
    try:
        wait_published(g, vid, sleep=sleep, clock=clock)
    except MetaError as e:
        e.video_id = vid
        raise
    link = g.get(vid, fields="permalink_url").get("permalink_url") or ""
    if link.startswith("/"):
        link = "https://www.facebook.com" + link
    return {"post_id": vid, "url": link or f"https://www.facebook.com/reel/{vid}"}


def video_status(g, video_id):
    """For verifying an uncertain result: published?"""
    st = g.get(video_id, fields="status").get("status", {})
    pub = st.get("publishing_phase") or {}
    return pub.get("status") == "complete" or pub.get("publish_status") == "published"
