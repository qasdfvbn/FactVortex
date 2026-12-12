"""YouTube upload via the YouTube Data API v3.

Credentials come from environment variables (GitHub Secrets), never files:
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

  python -m yt.upload --check          # verify the connection, print channel
  python -m yt.upload VIDEO.mp4 META.json [--thumbnail THUMB.png]
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]


def youtube():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
               if not os.environ.get(k)]
    if missing:
        sys.exit(f"Missing secrets: {', '.join(missing)}")
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def check():
    yt = youtube()
    res = yt.channels().list(part="snippet,statistics", mine=True).execute()
    items = res.get("items", [])
    if not items:
        sys.exit("Connected, but this Google account has no YouTube channel.")
    ch = items[0]
    print("✅ Connected to channel:", ch["snippet"]["title"])
    print("   Subscribers:", ch["statistics"].get("subscriberCount"),
          "| Videos:", ch["statistics"].get("videoCount"))


def upload(video: Path, meta: dict, thumbnail: Path | None = None) -> str:
    from googleapiclient.http import MediaFileUpload

    cfg = json.loads((ROOT / "config.json").read_text())["upload"]
    yt = youtube()
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta.get("description", "")[:5000],
            "tags": meta.get("tags", [])[:30],
            "categoryId": cfg["category_id"],
            "defaultLanguage": cfg["default_language"],
            "defaultAudioLanguage": cfg["default_language"],
        },
        "status": {
            "privacyStatus": meta.get("privacy", cfg["privacy"]),
            "selfDeclaredMadeForKids": cfg["made_for_kids"],
            "containsSyntheticMedia": cfg["contains_synthetic_media"],
        },
    }
    meta = dict(meta)
    if not meta.get("publish_at") and os.environ.get("PUBLISH_AT"):
        meta["publish_at"] = release_time(os.environ["PUBLISH_AT"])
    if meta.get("publish_at"):  # scheduled release (requires privacy=private)
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = meta["publish_at"]
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=-1,
                                                        resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    print(f"✅ Uploaded: https://youtu.be/{vid}")
    info = yt.videos().list(part="status,snippet", id=vid).execute().get("items", [])
    if info:
        st = info[0]["status"]
        print(f"   title: {info[0]['snippet']['title']}")
        print(f"   uploadStatus={st.get('uploadStatus')} privacy={st.get('privacyStatus')}"
              f" madeForKids={st.get('madeForKids')}")
        if st.get("publishAt"):
            print(f"   scheduled: becomes public at {st['publishAt']} (UTC)")
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a") as f:
            f.write(f"### ✅ Uploaded\n\nhttps://youtu.be/{vid}\n")
    if thumbnail and thumbnail.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=str(thumbnail)).execute()
        except Exception as exc:  # usually: channel not phone-verified yet
            reason = getattr(exc, "reason", "") or exc.__class__.__name__
            print(f"   (thumbnail not set: {reason} — verify the channel at youtube.com/verify)")
    return vid


def release_time(when, now=None):
    """Scheduled public release for a video produced ahead of its slot: YouTube keeps it private
    and makes it public at `when` (UTC ISO time). Returns None, meaning publish now, when that
    time is less than 15 minutes away or already past (a late render is not held back)."""
    import datetime as dt
    try:
        t = dt.datetime.fromisoformat(when.replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    now = now or dt.datetime.now(dt.timezone.utc)
    if t - now < dt.timedelta(minutes=15):
        return None
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("video", nargs="?")
    ap.add_argument("meta", nargs="?")
    ap.add_argument("--thumbnail")
    a = ap.parse_args()
    if a.check:
        return check()
    upload(Path(a.video), json.loads(Path(a.meta).read_text()),
           Path(a.thumbnail) if a.thumbnail else None)


if __name__ == "__main__":
    main()
