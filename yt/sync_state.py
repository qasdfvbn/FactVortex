"""Merge two copies of content/publish_state.json (ours after a publish, theirs from main):
every video and platform from both is kept; for the same platform, a 'published' record wins,
else the most recently updated one. Used when two jobs save their records at the same time."""
import json
import sys

RANK = {"published": 3, "skipped": 2, "uncertain": 1}


def merge(ours, theirs):
    out = json.loads(json.dumps(theirs))
    for vid, v in ours.get("videos", {}).items():
        t = out.setdefault("videos", {}).setdefault(vid, v)
        if t is v:
            continue
        for k, val in v.items():
            if k != "platforms":
                t.setdefault(k, val)
        for p, rec in v.get("platforms", {}).items():
            cur = t.setdefault("platforms", {}).get(p)
            if cur is None or (RANK.get(rec.get("status"), 0), rec.get("updated", "")) > \
                    (RANK.get(cur.get("status"), 0), cur.get("updated", "")):
                t["platforms"][p] = rec
    for k, val in ours.items():
        out.setdefault(k, val)
    return out


if __name__ == "__main__":
    ours, theirs, dest = sys.argv[1:4]
    m = merge(json.load(open(ours)), json.load(open(theirs)))
    open(dest, "w").write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
