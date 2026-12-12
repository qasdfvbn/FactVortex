"""Comment management — read and SUGGEST replies only.

Nothing here can post: there is no write call in this module. Suggested replies are stored
(encrypted) with status "pending" and shown in the dashboard for the owner to approve and post
by hand. No bots, no mass replies, no private messages. Comments are personal data, so they are
kept only inside the encrypted database (never in the public repository)."""
import re

QUESTION = re.compile(r"\?|^(how|why|what|is|are|does|do|can|where|when|who)\b", re.I)
PRAISE = re.compile(r"\b(cool|amazing|awesome|wow|love|great|nice|interesting|mind ?blown|didn'?t know|learned)\b", re.I)
CORRECTION = re.compile(r"\b(wrong|false|fake|not true|actually|incorrect|misinformation|source\??|citation)\b", re.I)
SPAM = re.compile(r"(https?://|www\.|telegram|whatsapp|crypto|bitcoin|forex|promo|sub4sub|check my channel|dm me)", re.I)


def classify(text):
    if SPAM.search(text):
        return "spam"
    if CORRECTION.search(text):
        return "correction"
    if QUESTION.search(text.strip()):
        return "question"
    if PRAISE.search(text):
        return "praise"
    return "other"


def suggest(kind, video):
    """A short, human reply draft. Corrections get the real source; spam gets no reply."""
    src = (video.get("sources") or [None])[0]
    title = video.get("title", "this one")
    if kind == "spam":
        return None
    if kind == "correction":
        return (f"Thanks for checking! Our source for this is {src}. If you have a newer study, please share it and we'll look at it."
                if src else "Thanks for checking — we'll re-verify this fact against the original source.")
    if kind == "question":
        return (f"Great question! The full source is in the description ({src})." if src
                else "Great question! We'll look into it — maybe a future video.")
    if kind == "praise":
        return f"Glad you liked it! {title} surprised us too."
    return None


_public = None


def _yt_public(yt):
    """Public comments are read with a plain API key (YT_API_KEY, read-only) when one is set:
    the analytics OAuth token only has youtube.readonly, which commentThreads does not accept."""
    global _public
    import os
    key = os.environ.get("YT_API_KEY")
    if not key:
        return yt.data
    if _public is None:
        from googleapiclient.discovery import build
        _public = build("youtube", "v3", developerKey=key, cache_discovery=False)
    return _public


def youtube_comments(yt, video_id, max_results=50):
    r = _yt_public(yt).commentThreads().list(part="snippet", videoId=video_id, maxResults=max_results,
                                      order="time", textFormat="plainText").execute()
    out = []
    for it in r.get("items", []):
        c = it["snippet"]["topLevelComment"]["snippet"]
        out.append({"id": it["id"], "text": c.get("textDisplay", "")[:500], "at": c.get("publishedAt"),
                    "likes": c.get("likeCount", 0), "replies": it["snippet"].get("totalReplyCount", 0)})
    return out


def meta_comments(g, object_id, platform):
    fields = "id,text,timestamp,like_count" if platform == "instagram" else "id,message,created_time,like_count"
    d = g.get(f"{object_id}/comments", fields=fields, limit=50).get("data", [])
    return [{"id": c["id"], "text": (c.get("text") or c.get("message") or "")[:500],
             "at": c.get("timestamp") or c.get("created_time"), "likes": c.get("like_count", 0)} for c in d]


def update(db, clients, scripts, log=print, per_run=15):
    """Fetch new comments on recent posts and add reply suggestions (pending owner approval)."""
    store = db.setdefault("comments", {})
    errors = {}
    n_new, done = 0, 0
    for vid, rec in sorted(db.get("videos", {}).items(), reverse=True):
        if done >= per_run:
            break
        video = {"title": rec.get("title"), "sources": (scripts.get(vid) or {}).get("sources")}
        for p, pr in rec.get("platforms", {}).items():
            if p not in clients or not pr.get("post_id"):
                continue
            try:
                if p == "youtube":
                    got = youtube_comments(clients[p], pr["post_id"])
                else:
                    got = meta_comments(clients[p].g, pr["post_id"], p)
            except Exception as exc:
                msg = str(exc)
                if p == "youtube" and "403" in msg:
                    msg = "403: needs a read-only YT_API_KEY secret (youtube.readonly cannot list comments)" \
                        if "insufficient" in msg.lower() or not __import__("os").environ.get("YT_API_KEY") else "403 (comments disabled on this video?)"
                elif p == "facebook" and "#200" in msg:
                    msg = "missing permission pages_read_user_content"
                from social.graph import redact   # API errors can echo the request URL (key=...)
                errors[p] = redact(msg)[:200]
                continue
            done += 1
            for c in got:
                key = f"{p}:{c['id']}"
                if key in store:
                    continue
                kind = classify(c["text"])
                store[key] = {**c, "platform": p, "video": vid, "kind": kind,
                              "suggestion": suggest(kind, video), "status": "pending" if suggest(kind, video) else "no_reply"}
                n_new += 1
    log(f"[comments] {n_new} new comments, suggestions pending approval: "
        f"{sum(1 for c in store.values() if c['status'] == 'pending')}"
        + (f"; unavailable: {errors}" if errors else ""))
    return n_new, errors
