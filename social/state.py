"""Persistent publishing state, committed to the repo as content/publish_state.json.

One entry per video id, with per-platform status. Statuses:
  pending     not tried yet
  published   the platform confirmed it (post id + URL stored)
  failed      a retryable error; tried again later (up to MAX_ATTEMPTS)
  uploading   a run stopped mid-upload: treated like uncertain
  uncertain   the request may have gone through; check the platform before any retry
  blocked     permanent error (token, permission, bad video): needs a person, no auto-retry
  skipped     platform disabled for this run
"""
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "content" / "publish_state.json"
PLATFORMS = ("youtube", "instagram", "facebook")
MAX_ATTEMPTS = 4


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class State:
    def __init__(self, path=None):
        self.path = Path(path or PATH)
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {"videos": {}}

    def video(self, vid, **info):
        v = self.data["videos"].setdefault(vid, {"id": vid, "created": now(), "platforms": {}})
        v.update({k: x for k, x in info.items() if x is not None})
        for p in PLATFORMS:
            v["platforms"].setdefault(p, {"status": "pending", "attempts": 0})
        return v

    def platform(self, vid, p):
        return self.video(vid)["platforms"][p]

    def is_published(self, vid, p):
        v = self.data["videos"].get(vid)
        return bool(v and v["platforms"].get(p, {}).get("status") == "published")

    def mark(self, vid, p, status, **fields):
        e = self.platform(vid, p)
        e.update({k: x for k, x in fields.items() if x is not None})
        e["status"], e["updated"] = status, now()
        if status == "published":
            e.pop("error", None)
        self.save()
        return e

    def attempt(self, vid, p):
        e = self.platform(vid, p)
        e["attempts"] = e.get("attempts", 0) + 1
        e["last_attempt"] = now()
        self.save()

    def retryable(self, platforms=("instagram", "facebook")):
        """(vid, platform) pairs that a later run should try again."""
        for vid, v in self.data["videos"].items():
            for p in platforms:
                e = v["platforms"].get(p, {})
                if e.get("status") in ("failed", "uncertain", "uploading") and e.get("attempts", 0) < MAX_ATTEMPTS:
                    yield vid, p

    def youtube_due(self, at=None):
        """Videos whose YouTube upload is queued after a failure and may be tried now."""
        at = at or now()
        for vid, v in self.data["videos"].items():
            e = v["platforms"].get("youtube", {})
            if e.get("status") == "queued" and e.get("retry_after", "") <= at and e.get("attempts", 0) < MAX_ATTEMPTS + 2:
                yield vid, e

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(self.data, f, indent=1, ensure_ascii=False, sort_keys=True)
            f.write("\n")
        os.replace(tmp, self.path)
