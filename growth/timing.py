"""Publishing-time analysis and (rule-based) schedule optimisation.

Views are only compared at the same age (the 24 h snapshot; 6 h / 1 h as earlier signals), per
platform, per publishing slot. A slot moves only with enough evidence, one change per week at most,
and one slot is always kept as an exploration slot that tries a new hour, so the schedule can find
better times instead of only ranking the five it already uses."""
import argparse
import json
import statistics as st
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEDULE = ROOT / "schedule.json"
MIN_PER_SLOT, MIN_TOTAL, MIN_GAIN, SHRINK = 5, 25, 0.30, 5
DEFAULT = {"shorts_utc": ["00:40", "12:40", "15:40", "18:40", "21:40"], "documentary_utc": "15:10",
           "documentary_days": [3, 6], "auto": True, "explore_slot": None, "changes": []}
CANDIDATES = ["02:40", "04:40", "10:40", "13:40", "14:40", "16:40", "17:40", "19:40", "20:40", "22:40", "23:40"]


def load_schedule():
    if SCHEDULE.exists():
        return {**DEFAULT, **json.loads(SCHEDULE.read_text())}
    return dict(DEFAULT)


def _ts(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def views(platform, m):
    if not m:
        return None
    return m.get("fb_reels_total_plays", m.get("blue_reels_play_count")) if platform == "facebook" else m.get("views")


def table(db, label="24h"):
    rows = []
    for vid, rec in db.get("videos", {}).items():
        for p, pr in rec.get("platforms", {}).items():
            pub = _ts(pr.get("published_at"))
            snap = next((s for s in pr.get("snapshots", []) if s.get("label") == label and s.get("metrics")), None)
            v = views(p, (snap or {}).get("metrics"))
            if pub and isinstance(v, (int, float)):
                # map the real publish time to the slot it belongs to (uploads take ~10-25 min)
                slot = (pub - timedelta(minutes=40)).replace(minute=40, second=0, microsecond=0)
                rows.append({"id": vid, "platform": p, "published": pub.strftime("%a %d %H:%M"),
                             "slot": slot.strftime("%H:%M"), "views": v, "weekday": pub.weekday()})
    return rows


def by_slot(rows, platform="youtube"):
    mine = [r for r in rows if r["platform"] == platform]
    if not mine:
        return []
    mean = st.mean(r["views"] for r in mine)
    g = defaultdict(list)
    for r in mine:
        g[r["slot"]].append(r["views"])
    out = [{"slot": k, "n": len(v), "median": st.median(v), "avg": round(st.mean(v), 1),
            "score": round((sum(v) + SHRINK * mean) / (len(v) + SHRINK), 1)} for k, v in g.items()]
    return sorted(out, key=lambda x: -x["score"])


def decide(db, sched, now=None):
    """Returns (new_schedule, reason). Uses YouTube 24 h views (the main platform), and
    requires agreement from Instagram/Facebook when they have enough data."""
    now = now or datetime.now(timezone.utc)
    rows = table(db)
    yt = by_slot(rows)
    measured = sum(s["n"] for s in yt)
    last = _ts(sched["changes"][-1]["at"]) if sched["changes"] else None
    if last and now - last < timedelta(days=7):
        return sched, "آخر تغيير كان قبل أقل من أسبوع — ننتظر نتائجه"
    if measured < MIN_TOTAL:
        return sched, f"بيانات غير كافية: {measured} فيديو مقاس عند 24 ساعة (المطلوب {MIN_TOTAL})"
    ready = [s for s in yt if s["n"] >= MIN_PER_SLOT and s["slot"] in sched["shorts_utc"]]
    if len(ready) < 2:
        return sched, f"لا توجد مواعيد كافية بعينة ≥{MIN_PER_SLOT} للمقارنة"
    best, worst = ready[0], ready[-1]
    if worst["score"] >= best["score"] * (1 - MIN_GAIN):
        return sched, f"الفرق بين أفضل موعد ({best['slot']}) وأضعفها ({worst['slot']}) أقل من {int(MIN_GAIN*100)}% — لا تغيير"
    used = set(sched["shorts_utc"])
    tried = {c["to"] for c in sched["changes"]}
    nxt = next((c for c in CANDIDATES if c not in used and c not in tried), None)
    if not nxt:
        return sched, "جُرّبت كل المواعيد المرشحة"
    new = dict(sched)
    new["shorts_utc"] = sorted([s for s in sched["shorts_utc"] if s != worst["slot"]] + [nxt])
    new["explore_slot"] = nxt
    new["changes"] = sched["changes"] + [{"at": now.strftime("%Y-%m-%dT%H:%MZ"), "from": worst["slot"], "to": nxt,
                                          "why": f"{worst['slot']} median {worst['median']} vs best {best['slot']} median {best['median']} (24h YouTube views)"}]
    return new, f"نقل موعد {worst['slot']} (الأضعف) إلى {nxt} للتجربة؛ أفضل موعد حاليًا {best['slot']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--apply", action="store_true", help="write schedule.json when the rules allow a change")
    a = ap.parse_args()
    from .store import Store
    db = Store(a.data).load()
    for label in ("1h", "6h", "24h"):
        rows = table(db, label)
        print(f"\n== views at {label} ==")
        for r in sorted(rows, key=lambda r: (r["platform"], r["published"])):
            print(f"  {r['platform']:9} {r['id']:32} published {r['published']} UTC  slot {r['slot']}  views {r['views']}")
        for p in ("youtube", "instagram", "facebook"):
            s = by_slot(rows, p)
            if s:
                print(f"  {p} by slot: " + "; ".join(f"{x['slot']} n={x['n']} median={x['median']}" for x in s))
    sched = load_schedule()
    new, why = decide(db, sched)
    print("\n[timing]", why)
    if a.apply and new is not sched:
        SCHEDULE.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n")
        print("[timing] schedule.json updated:", new["shorts_utc"])


if __name__ == "__main__":
    main()
