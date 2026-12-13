"""Instagram Reels via the Instagram Graph API (Instagram API with Facebook Login).

Flow (resumable upload of the local MP4, no public hosting needed):
  1. POST /{ig-user-id}/media  media_type=REELS upload_type=resumable caption share_to_feed
       -> {"id": container_id, "uri": "https://rupload.facebook.com/ig-api-upload/..."}
  2. POST rupload.facebook.com/ig-api-upload/{ver}/{container_id}  (binary, headers offset/file_size)
  3. GET  /{container_id}?fields=status_code,status   until FINISHED (or ERROR/EXPIRED)
  4. POST /{ig-user-id}/media_publish  creation_id=container_id   -> {"id": media_id}
  5. GET  /{media_id}?fields=permalink,media_product_type          (platform confirmation)
"""
import time

from .graph import MetaError
from .captions import dedupe_key


def publishing_limit(g, ig_id):
    d = g.get(f"{ig_id}/content_publishing_limit", fields="quota_usage,config").get("data", [{}])
    d = d[0] if d else {}
    return d.get("quota_usage"), (d.get("config") or {}).get("quota_total")


def find_existing(g, ig_id, caption, limit=25):
    """A Reel of ours with the same caption first line (checked before any retry)."""
    key = dedupe_key(caption)
    items = g.get(f"{ig_id}/media", fields="id,caption,permalink,timestamp,media_product_type",
                  limit=limit).get("data", [])
    for m in items:
        if key and dedupe_key(m.get("caption") or "") == key:
            return m
    return None


def wait_container(g, cid, timeout=900, every=10, clock=time.monotonic, sleep=time.sleep):
    end = clock() + timeout
    while True:
        d = g.get(cid, fields="status_code,status")
        code = d.get("status_code")
        if code in ("FINISHED", "PUBLISHED"):
            return code
        if code in ("ERROR", "EXPIRED"):
            raise MetaError(f"container {code}: {d.get('status', '')}", "permanent")
        if clock() > end:
            raise MetaError(f"container still {code} after {timeout}s", "timeout")
        sleep(every)


def publish(g, ig_id, video, caption, log=print, sleep=time.sleep, clock=time.monotonic):
    """Returns {"post_id", "url"} only after Instagram confirms the Reel exists."""
    used, total = publishing_limit(g, ig_id)
    if used is not None and total and used >= total:
        raise MetaError(f"publishing limit reached ({used}/{total} in 24 h)", "rate")
    c = g.post(f"{ig_id}/media", media_type="REELS", upload_type="resumable",
               caption=caption, share_to_feed="true")
    cid = c["id"]
    log(f"   [instagram] container {cid}")
    try:
        up = g.rupload("ig-api-upload", cid, video)
    except MetaError as e:
        # nothing is published until media_publish: a failed upload is safe to try again later
        # with a new container (the run keeps the MP4 for that), so it is never "permanent"
        if e.kind == "permanent":
            e.kind = "transient"
        raise
    if not up.get("success", True):
        raise MetaError(f"upload not accepted: {up}", "transient")
    log("   [instagram] uploaded, waiting for processing…")
    wait_container(g, cid, sleep=sleep, clock=clock)
    try:
        mid = g.request("POST", g.url(f"{ig_id}/media_publish"), {"creation_id": cid}, retries=0)["id"]
    except MetaError as e:
        if e.kind in ("timeout", "transient"):  # may have gone through: let a later run verify
            e.kind = "uncertain"
        raise
    m = g.get(mid, fields="id,permalink,media_product_type")
    if not m.get("id"):
        raise MetaError("published, but the media could not be read back", "uncertain")
    return {"post_id": m["id"], "url": m.get("permalink"), "container_id": cid}
