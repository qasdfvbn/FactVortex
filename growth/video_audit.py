"""Read-only audit of published videos (YouTube first; IG/FB links are listed from the records).

It compares what the repository recorded (content/publish_state.json, content/done,
documentary/doc-short records, content/audit/youtube_ledger.json recovered from Actions logs)
with what the YouTube Data API reports now, and prints a table plus counts.

POLICY (PUBLISHED_CONTENT_PROTECTION.md): this module ONLY reads. It never deletes, hides,
re-uploads or edits a video, whatever the status or the numbers. The only "action" it can
return is an alert for a human. Calls used: channels.list, playlistItems.list, videos.list
(1 quota unit per 50 items each).

Usage:  python -m growth.video_audit [--json out.json] [--summary file.md] [--offline]
Exit code 0 always when the audit ran; problems are reported in the output (and the
workflow turns them into an alert). Exit 3 when the API could not be reached at all.
"""
import argparse
import glob
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ACTIONS = ("none", "alert")          # the complete set of outcomes: there is no delete/hide/reupload
READ_METHODS = {"channels.list", "playlistItems.list", "videos.list"}


# ------------------------------------------------------------------ recorded side
def recorded(root=ROOT):
    """{video_id: {content_id, title, recorded_status, sources[], note}} from every record."""
    out = {}

    def add(vid, cid, src, status="published", title=None, note=None):
        if not vid:
            return
        r = out.setdefault(vid, {"content_id": cid, "title": title, "recorded_status": status,
                                 "sources": [], "note": note})
        r["sources"].append(src)
        r["title"] = r["title"] or title
        if note and not r.get("note"):
            r["note"] = note

    st = root / "content/publish_state.json"
    if st.exists():
        for cid, v in json.loads(st.read_text()).get("videos", {}).items():
            y = v.get("platforms", {}).get("youtube", {})
            vid = y.get("post_id") or y.get("id") or y.get("video_id")
            if not vid and "youtu" in (y.get("url") or ""):
                vid = y["url"].rstrip("/").rsplit("/", 1)[-1]
            add(vid, cid, "publish_state", y.get("status", "published"), v.get("title"))
    pats = ["content/done/*.json", "content/documentaries/*.json", "content/doc_shorts/*/*.json"]
    for pat in pats:
        for f in sorted(glob.glob(str(root / pat))):
            try:
                d = json.loads(Path(f).read_text())
            except Exception:
                continue
            if isinstance(d, dict):
                add(d.get("youtube_id"), d.get("id") or Path(f).stem, pat.split("/")[1], title=d.get("title"))
    led = root / "content/audit/youtube_ledger.json"
    if led.exists():
        for u in json.loads(led.read_text()).get("uploads", []):
            add(u["video_id"], u["content_id"], "actions-log", note=u.get("note"))
            out[u["video_id"]].setdefault("privacy_at_upload", u.get("privacy_at_upload"))
    return out


# ------------------------------------------------------------------ API side (read-only)
class ReadOnlyYouTube:
    """Wraps a googleapiclient service and refuses anything that is not a listed read call."""

    def __init__(self, service):
        self._s = service
        self.calls = []

    def _list(self, resource, **kw):
        name = f"{resource}.list"
        assert name in READ_METHODS, name
        self.calls.append(name)
        return getattr(self._s, resource)().list(**kw).execute()

    def videos(self, ids):
        got = {}
        for i in range(0, len(ids), 50):
            r = self._list("videos", id=",".join(ids[i:i + 50]),
                           part="snippet,status,contentDetails,processingDetails")
            for it in r.get("items", []):
                got[it["id"]] = it
        return got

    def uploads(self, channel_id=None):
        kw = {"id": channel_id} if channel_id else {"mine": True}
        ch = self._list("channels", part="contentDetails", **kw).get("items", [])
        if not ch:
            return []
        pl = ch[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, tok = [], None
        for _ in range(20):
            r = self._list("playlistItems", playlistId=pl, part="contentDetails", maxResults=50,
                           **({"pageToken": tok} if tok else {}))
            ids += [it["contentDetails"]["videoId"] for it in r.get("items", [])]
            tok = r.get("nextPageToken")
            if not tok:
                break
        return ids


def connect():
    """Owner view with the analytics OAuth client (read-only scopes), else the API key (public
    view only: private videos then look 'unavailable', so the result says which view was used)."""
    from googleapiclient.discovery import build
    if all(os.environ.get(k) for k in ("YT_ANALYTICS_CLIENT_ID", "YT_ANALYTICS_CLIENT_SECRET",
                                       "YT_ANALYTICS_REFRESH_TOKEN")):
        from growth.yt_source import _creds
        return ReadOnlyYouTube(build("youtube", "v3", credentials=_creds(), cache_discovery=False)), "owner"
    if os.environ.get("YT_API_KEY"):
        return ReadOnlyYouTube(build("youtube", "v3", developerKey=os.environ["YT_API_KEY"],
                                     cache_discovery=False)), "public"
    return None, "none"


# ------------------------------------------------------------------ classification
def classify(item, view="owner", api_ok=True):
    """(verified_status, issue) from a videos.list item. Never guesses: without data the
    status is 'unverifiable'."""
    if not api_ok:
        return "unverifiable", "API not reachable"
    if item is None:
        if view == "public":
            return "unavailable", "not returned to the public view (private, deleted or removed)"
        return "unavailable", "not returned to the channel owner (deleted or removed)"
    st = item.get("status", {})
    cd = item.get("contentDetails", {})
    up = st.get("uploadStatus")
    if up == "rejected":
        return "restricted", f"rejected by YouTube: {st.get('rejectionReason', 'no reason given')}"
    if up == "failed":
        return "restricted", f"processing failed: {st.get('failureReason', 'no reason given')}"
    if up in ("uploaded",):
        return "processing", "still processing"
    rr = cd.get("regionRestriction") or {}
    age = (cd.get("contentRating") or {}).get("ytRating") == "ytAgeRestricted"
    privacy = st.get("privacyStatus", "unknown")
    if privacy != "public":
        return privacy, f"privacy is {privacy}"
    if rr.get("blocked") or age:
        return "restricted", ("age-restricted" if age else f"blocked in {len(rr['blocked'])} regions")
    return "public", ""


def decide(verified, recorded_status="published"):
    """The only decision the monitor ever makes. Low views, no engagement, duplicates, weak CTR,
    failed record saves... none of them lead to anything but a human alert."""
    if verified in ("public", "processing") and recorded_status == "published":
        return "none"
    return "alert"


# ------------------------------------------------------------------ report
def audit(client, view, rec, channel_id=None):
    ids = sorted(rec)
    api_ok, err, items, channel = True, "", {}, None
    try:
        items = client.videos(ids) if ids else {}
        channel = client.uploads(channel_id)
    except Exception as e:  # noqa: BLE001 - report, never act
        api_ok, err = False, f"{e.__class__.__name__}: {str(e)[:160]}"
    rows = []
    for vid in ids:
        r = rec[vid]
        it = items.get(vid)
        v, issue = classify(it, view, api_ok)
        notes = [x for x in (issue, r.get("note")) if x]
        if channel is not None and api_ok and it is not None and vid not in channel:
            notes.append("not in the channel uploads list")
        sn = (it or {}).get("snippet", {})
        rows.append({"content_id": r["content_id"], "video_id": vid,
                     "title": sn.get("title") or r.get("title") or "",
                     "url": f"https://youtu.be/{vid}", "recorded_status": r["recorded_status"],
                     "recorded_in": sorted(set(r["sources"])),
                     "privacy_at_upload": r.get("privacy_at_upload"),
                     "verified_status": v, "published_at": sn.get("publishedAt"),
                     "processing": ((it or {}).get("processingDetails") or {}).get("processingStatus"),
                     "upload_status": ((it or {}).get("status") or {}).get("uploadStatus"),
                     "issue": "; ".join(notes), "action": decide(v, r["recorded_status"])})
    extra = sorted(set(channel or []) - set(ids))
    counts = {"recorded": len(rows)}
    for k in ("public", "private", "unlisted", "restricted", "processing", "unavailable", "unverifiable"):
        counts[k] = sum(1 for x in rows if x["verified_status"] == k)
    return {"view": view, "api_ok": api_ok, "api_error": err, "rows": rows, "counts": counts,
            "channel_uploads": None if channel is None else len(channel),
            "on_channel_not_recorded": extra}


def markdown(rep):
    L = [f"# Published video audit (read-only, view: {rep['view']})", ""]
    if not rep["api_ok"]:
        L += [f"**API not reachable:** {rep['api_error']} - every status below is unverifiable.", ""]
    L += ["| Content ID | Video ID | Title | URL | Recorded Status | Verified Status | Issue |",
          "|---|---|---|---|---|---|---|"]
    for r in rep["rows"]:
        t = r["title"].replace("|", "/")[:60]
        L.append(f"| {r['content_id']} | {r['video_id']} | {t} | {r['url']} | {r['recorded_status']} "
                 f"| {r['verified_status']} | {r['issue'].replace('|', '/')} |")
    c = rep["counts"]
    L += ["", "Counts: " + ", ".join(f"{k} {v}" for k, v in c.items()),
          f"Channel uploads list: {rep['channel_uploads']} videos; on the channel but not in any record: "
          f"{', '.join(rep['on_channel_not_recorded']) or 'none'}",
          "", "Nothing was changed. This audit never deletes, hides or re-uploads a video."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--summary")
    ap.add_argument("--offline", action="store_true", help="records only, no API call")
    a = ap.parse_args(argv)
    rec = recorded()
    if a.offline:
        client, view = None, "offline"
    else:
        client, view = connect()
    if client is None:
        rep = {"view": view, "api_ok": False, "api_error": "no read-only credentials", "counts": {},
               "rows": [{"content_id": r["content_id"], "video_id": v, "title": r.get("title") or "",
                         "url": f"https://youtu.be/{v}", "recorded_status": r["recorded_status"],
                         "verified_status": "unverifiable", "issue": r.get("note") or "",
                         "action": "alert"} for v, r in sorted(rec.items())],
               "channel_uploads": None, "on_channel_not_recorded": []}
    else:
        from growth.yt_source import CHANNEL_ID
        rep = audit(client, view, rec, CHANNEL_ID if view == "public" else None)
    md = markdown(rep)
    print(md)
    if a.summary:
        Path(a.summary).write_text(md + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1))
    return 3 if (client is not None and not rep["api_ok"]) else 0


if __name__ == "__main__":
    sys.exit(main())
