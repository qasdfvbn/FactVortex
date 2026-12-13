"""Growth dashboard data + Arabic daily/weekly reports + weekly content plan + learning engine.

Everything here is computed only from the analytics database (real API numbers). When there
is not enough data the report says so instead of drawing conclusions:
  * a group (topic, series, hour) is compared only with >= MIN_GROUP videos in it;
  * a recommendation needs >= MIN_TOTAL videos measured at the same age (24 h);
  * schedule changes are recommendations only — publishing times are never changed here;
  * EXPLORE share of new ideas is always reserved, whatever wins.
Output is encrypted with ANALYTICS_KEY (dashboard.enc) and opened in docs/dashboard.html."""
import json
import statistics as st
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_GROUP, MIN_TOTAL, EXPLORE, SHRINK = 5, 20, 0.2, 5
SLOTS_UTC = ["00:40", "02:40", "15:40", "18:40", "22:40"]   # fallback; schedule.json wins
DOC_SLOTS = "كل يومين 20:10 UTC"
NAMES = {"youtube": "يوتيوب", "instagram": "إنستغرام", "facebook": "فيسبوك"}
YPP = {"subs": 1000, "watch_hours": 4000, "shorts_views_90d": 10_000_000,
       "lower_subs": 500, "lower_watch_hours": 3000, "lower_shorts_views_90d": 3_000_000}


def _ts(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def views_of(platform, m):
    if not m:
        return None
    if platform == "facebook":
        return m.get("fb_reels_total_plays", m.get("blue_reels_play_count"))
    return m.get("views")


def watch_s(platform, m):
    if platform == "instagram":
        return m.get("avg_watch_s")
    if platform == "facebook":
        v = m.get("post_video_avg_time_watched")
        return round(v / 1000, 2) if isinstance(v, (int, float)) else None
    return m.get("averageViewDuration")


def latest(pr):
    snaps = [s for s in pr.get("snapshots", []) if s.get("metrics")]
    return snaps[-1] if snaps else None


def at_label(pr, label):
    return next((s for s in pr.get("snapshots", []) if s.get("label") == label and s.get("metrics")), None)


def rows(db):
    """One row per (video, platform) with the latest numbers and the 24 h numbers."""
    out = []
    for vid, rec in db.get("videos", {}).items():
        f = rec.get("features") or {}
        for p, pr in rec.get("platforms", {}).items():
            last, d1 = latest(pr), at_label(pr, "24h")
            m = (last or {}).get("metrics", {})
            pub = _ts(pr.get("published_at"))
            out.append({"id": vid, "title": rec.get("title") or f.get("title") or vid, "platform": p,
                        "url": pr.get("url"), "published_at": pr.get("published_at"),
                        "hour": pub.strftime("%H:%M") if pub else None,
                        "views": views_of(p, m), "views_24h": views_of(p, (d1 or {}).get("metrics")),
                        "likes": m.get("likes"), "comments": m.get("comments"), "shares": m.get("shares"),
                        "saves": m.get("saves"), "reach": m.get("reach"), "watch_s": watch_s(p, m),
                        "avg_pct": m.get("averageViewPercentage"), "completion": m.get("completion_ratio"),
                        "subs_gained": m.get("subscribersGained"), "followers_from_video": m.get("post_video_followers"),
                        "age_label": (last or {}).get("label"), "topic": f.get("topic"), "series": f.get("series"),
                        "cinematic": f.get("cinematic"), "cta": f.get("cta"),
                        "doc_kind": f.get("doc_kind"), "documentary": f.get("documentary")})
    return out


def platform_totals(rs):
    t = {}
    for p in NAMES:
        mine = [r for r in rs if r["platform"] == p]
        s = lambda k: sum(r[k] for r in mine if isinstance(r[k], (int, float)))
        ws = [r["watch_s"] for r in mine if isinstance(r["watch_s"], (int, float))]
        t[p] = {"videos": len(mine), "views": s("views"), "likes": s("likes"), "comments": s("comments"),
                "shares": s("shares"), "saves": s("saves"),
                "avg_watch_s": round(st.mean(ws), 2) if ws else None}
    return t


def followers(db):
    """Latest follower counts and change over ~1 day and ~7 days (from channel snapshots)."""
    ch = db.get("channel", [])
    key = {"youtube": "subscribers", "instagram": "followers", "facebook": "followers"}
    out = {}
    for p, k in key.items():
        pts = [(_ts(s["at"]), s.get(p, {}).get(k)) for s in ch if isinstance(s.get(p, {}).get(k), (int, float))]
        if not pts:
            out[p] = None
            continue
        now_t, now_v = pts[-1]
        def ago(days):
            old = [v for t, v in pts if t and now_t and (now_t - t) >= timedelta(days=days * 0.8)]
            return now_v - old[-1] if old else None
        out[p] = {"now": now_v, "d1": ago(1), "d7": ago(7)}
    return out


def compare(rs, key, platform="youtube", metric="views_24h"):
    """Shrunk average of a 24 h metric per group; groups with too few videos are listed but not ranked."""
    mine = [r for r in rs if r["platform"] == platform and isinstance(r[metric], (int, float)) and r.get(key)]
    if not mine:
        return {"n": 0, "groups": [], "enough": False}
    mean = st.mean(r[metric] for r in mine)
    g = defaultdict(list)
    for r in mine:
        g[r[key]].append(r[metric])
    groups = [{"group": k, "n": len(v), "avg": round(st.mean(v)), "median": st.median(v),
               "score": round((sum(v) + SHRINK * mean) / (len(v) + SHRINK)), "enough": len(v) >= MIN_GROUP}
              for k, v in g.items()]
    groups.sort(key=lambda x: -x["score"])
    return {"n": len(mine), "groups": groups, "enough": len(mine) >= MIN_TOTAL}


def schedule_advice(rs):
    c = compare(rs, "hour")
    good = [g for g in c["groups"] if g["enough"]]
    if not c["enough"] or len(good) < 2:
        return {"recommend": None, "why": f"بيانات غير كافية ({c['n']} فيديو مقاس عند 24 ساعة؛ المطلوب {MIN_TOTAL} على الأقل و{MIN_GROUP} لكل موعد)", "groups": c["groups"]}
    best, worst = good[0], good[-1]
    if best["score"] < worst["score"] * 1.25:
        return {"recommend": None, "why": "لا فرق واضح بين المواعيد (أقل من 25%) — يبقى الجدول كما هو", "groups": c["groups"]}
    return {"recommend": f"اقتراح فقط: موعد {best['group']} UTC يتفوق على {worst['group']} UTC بنحو "
                         f"{round(100 * (best['score'] / max(1, worst['score']) - 1))}% — لن يتغير أي موعد دون موافقتك",
            "why": "", "groups": c["groups"]}


def monetization(db):
    ch = [s for s in db.get("channel", []) if s.get("youtube")]
    if not ch:
        return None
    y = ch[-1]["youtube"]
    daily = y.get("daily") or []
    views = sum(int(r.get("views", 0)) for r in daily)
    hours = round(sum(float(r.get("estimatedMinutesWatched", 0)) for r in daily) / 60, 1)
    subs = y.get("subscribers") or 0
    return {"subscribers": subs, "views_window": views, "watch_hours_window": hours, "window_days": len(daily),
            "subs_pct": round(100 * subs / YPP["subs"], 1),
            "note": "معايير برنامج شركاء يوتيوب المنشورة: 1000 مشترك + 4000 ساعة مشاهدة عامة (12 شهرًا، لا تُحتسب فيها مشاهدات Shorts) "
                    "أو 10 ملايين مشاهدة Shorts خلال 90 يومًا. المستوى الأدنى: 500 مشترك + 3 فيديوهات خلال 90 يومًا + 3000 ساعة أو 3 ملايين مشاهدة Shorts. "
                    "الأرقام هنا من نافذة البيانات المتاحة فقط؛ الحالة الرسمية تظهر في YouTube Studio."}


def countries(db):
    ch = [s for s in db.get("channel", []) if (s.get("youtube") or {}).get("geography")]
    if not ch:
        return []
    return [{"country": r.get("country"), "views": int(r.get("views", 0))} for r in ch[-1]["youtube"]["geography"][:10]]


def publish_errors(state_path=ROOT / "content/publish_state.json"):
    out = []
    if state_path.exists():
        for vid, v in json.loads(state_path.read_text()).get("videos", {}).items():
            for p, e in v.get("platforms", {}).items():
                if e.get("status") not in ("published", None):
                    out.append({"id": vid, "platform": p, "status": e.get("status"), "error": (e.get("error") or "")[:200]})
    failed = sorted(f.name for f in (ROOT / "content/failed").glob("*.json"))
    return {"platform_failures": out, "failed_scripts": failed}


def _slots():
    try:
        return sorted(json.loads((ROOT / "schedule.json").read_text())["shorts_utc"])
    except Exception:
        return SLOTS_UTC


def content_plan(days=7, now=None):
    """Upcoming slots filled in queue order (the real publisher order), documentaries, and
    research ideas. The plan reads the queue; it never reorders or edits it."""
    now = now or datetime.now(timezone.utc)
    queue = sorted(f.stem for f in (ROOT / "content/queue").glob("*.json"))
    done = {f.stem for f in (ROOT / "content/done").glob("*.json")}
    docs = [f.stem for f in sorted((ROOT / "content/documentaries").glob("*.json")) if f.stem not in done]
    slots, qi = [], 0
    for d in range(days):
        day = (now + timedelta(days=d)).date()
        for s in _slots():
            hh, mm = map(int, s.split(":"))
            when = datetime(day.year, day.month, day.day, hh, mm, tzinfo=timezone.utc)
            if when <= now:
                continue
            slots.append({"when": when.strftime("%a %d %b %H:%M UTC"), "script": queue[qi] if qi < len(queue) else None})
            qi += 1
        if day.weekday() in (3, 6):
            slots.append({"when": f"{day:%a %d %b} 15:10 UTC (وثائقي)", "script": docs.pop(0) if docs else None})
    ideas = []
    p = ROOT / "content/ideas/ideas.json"
    if p.exists():
        ideas = [{"title": i["title"], "score": i["score"], "hook": i["hooks"][0]["text"] if i["hooks"] else ""}
                 for i in json.loads(p.read_text())["ideas"] if i["eligible"]][:10]
    empty = sum(1 for s in slots if not s["script"])
    return {"slots": slots, "queue_left": len(queue), "docs_left": len(docs), "empty_slots": empty,
            "ideas": ideas, "explore_share": EXPLORE}


def build(db, now=None):
    now = now or datetime.now(timezone.utc)
    rs = rows(db)
    with_views = [r for r in rs if isinstance(r["views"], (int, float))]
    # ranked within each platform: a Facebook play and a YouTube view are not comparable
    top, weak = [], []
    for p in NAMES:
        mine = [r for r in with_views if r["platform"] == p]
        top += sorted(mine, key=lambda r: -r["views"])[:3]
        weak += sorted([r for r in mine if r["age_label"] in ("48h", "72h", "7d")], key=lambda r: r["views"])[:3]
    return {"generated": now.strftime("%Y-%m-%dT%H:%MZ"), "totals": platform_totals(rs),
            "followers": followers(db), "top": top, "weak": weak,
            "topics": compare(rs, "topic"), "series": compare(rs, "series"),
            "schedule": schedule_advice(rs), "monetization": monetization(db), "countries": countries(db),
            "errors": publish_errors(), "checks": db.get("last_check"), "plan": content_plan(now=now),
            "comments": sorted([c for c in db.get("comments", {}).values() if c.get("status") == "pending"],
                               key=lambda c: c.get("at") or "", reverse=True)[:50],
            "cta": compare(rs, "cta", metric="subs_gained"),
            # which kind of documentary Short works best (moment / fact / teaser), same 24 h age,
            # groups below the minimum sample are shown but not ranked
            "doc_shorts": {"views": compare(rs, "doc_kind"), "retention": compare(rs, "doc_kind", metric="avg_pct"),
                           "subs": compare(rs, "doc_kind", metric="subs_gained")},
            "costs": "0$ — GitHub Actions للمستودع العام وواجهات YouTube وMeta وWikipedia مجانية؛ لا خدمات مدفوعة",
            "videos": rs}


def _n(x):
    return "—" if x is None else (f"{x:,}" if isinstance(x, int) else str(x))


def arabic(d, weekly=False):
    L = [f"# {'التقرير الأسبوعي' if weekly else 'التقرير اليومي'} — Fact Vortex", f"_{d['generated']}_", ""]
    L.append("## المنصات")
    for p, name in NAMES.items():
        t, f = d["totals"][p], d["followers"].get(p) or {}
        L.append(f"- **{name}**: {t['videos']} فيديو مُقاس · مشاهدات {_n(t['views'])} · إعجابات {_n(t['likes'])} · "
                 f"تعليقات {_n(t['comments'])}" + (f" · مشاركات {_n(t['shares'])} · حفظ {_n(t['saves'])}" if p == "instagram" else "")
                 + f" · متوسط المشاهدة {_n(t['avg_watch_s'])} ث · المتابعون {_n(f.get('now'))}"
                 + (f" ({'+' if (f.get('d1') or 0) >= 0 else ''}{f.get('d1')} اليوم)" if f.get("d1") is not None else ""))
    L += ["", "## الأفضل أداءً"] + [f"- {r['title']} ({NAMES[r['platform']]}): {_n(r['views'])} مشاهدة" for r in d["top"]] or ["- لا بيانات بعد"]
    if weekly:
        L += ["", "## الأضعف (بعد 48 ساعة على الأقل)"] + ([f"- {r['title']} ({NAMES[r['platform']]}): {_n(r['views'])}" for r in d["weak"]] or ["- لا بيانات كافية بعد"])
        for key, label in (("topics", "المواضيع"), ("series", "السلاسل")):
            c = d[key]
            L += ["", f"## {label} (مشاهدات يوتيوب عند 24 ساعة)"]
            if not c["enough"]:
                L.append(f"- بيانات غير كافية للحكم ({c['n']} فيديو؛ المطلوب {MIN_TOTAL}). لا قرارات بعد.")
            L += [f"- {g['group']}: متوسط {g['avg']} ({g['n']} فيديو){'' if g['enough'] else ' — عينة صغيرة'}" for g in c["groups"][:8]]
        ds = d.get("doc_shorts") or {}
        if ds and ds["views"]["n"]:
            names = {"moment": "المشهد المثير", "fact": "المعلومة المدهشة", "teaser": "الإعلان التشويقي"}
            L += ["", "## شورتس الوثائقيات (يوتيوب عند 24 ساعة)"]
            if not ds["views"]["enough"]:
                L.append(f"- بيانات غير كافية للحكم ({ds['views']['n']} فيديو). لا قرارات بعد.")
            ret = {g["group"]: g for g in ds["retention"]["groups"]}
            L += [f"- {names.get(g['group'], g['group'])}: متوسط {g['avg']} مشاهدة"
                  + (f"، نسبة المشاهدة {ret[g['group']]['avg']}%" if g["group"] in ret else "")
                  + f" ({g['n']} فيديو){'' if g['enough'] else ' — عينة صغيرة'}" for g in ds["views"]["groups"]]
        L += ["", "## مواعيد النشر", f"- {d['schedule']['recommend'] or d['schedule']['why']}"]
        m = d["monetization"]
        if m:
            L += ["", "## التقدم نحو تحقيق الدخل",
                  f"- المشتركون: {m['subscribers']} من 1000 ({m['subs_pct']}%)",
                  f"- آخر {m['window_days']} يومًا: {m['views_window']:,} مشاهدة، {m['watch_hours_window']} ساعة مشاهدة (تشمل Shorts)",
                  f"- {m['note']}"]
        if d["countries"]:
            L += ["", "## أهم الدول"] + [f"- {c['country']}: {c['views']}" for c in d["countries"][:5]]
        p = d["plan"]
        L += ["", "## خطة الأسبوع", f"- في الطابور {p['queue_left']} سكربت Shorts، و{p['docs_left']} وثائقي غير منشور؛ مواعيد فارغة خلال 7 أيام: {p['empty_slots']}",
              f"- يُحجز {int(p['explore_share'] * 100)}% من الأفكار الجديدة للتجربة مهما كانت النتائج السابقة"]
        L += [f"- فكرة جاهزة ({i['score']}/100): {i['title']} — «{i['hook']}»" for i in p["ideas"][:5]]
    L += ["", f"## التعليقات: {len(d.get('comments', []))} رد مقترح بانتظار موافقتك (لا يُنشر أي رد تلقائيًا)"]
    e = d["errors"]
    L += ["", "## الأخطاء والصلاحيات",
          f"- إخفاقات نشر مسجلة: {len(e['platform_failures'])} · سكربتات فشلت: {len(e['failed_scripts'])}"]
    ck = d.get("checks") or {}
    bad = [r for r in ck.get("rows", []) if not r[2]]
    L.append(f"- آخر فحص للصلاحيات ({ck.get('at', '—')}): " + ("كل شيء يعمل" if ck and not bad else
             "; ".join(f"{r[0]} {r[1]}" for r in bad[:6]) or "لا يوجد فحص بعد"))
    L += [f"- التكلفة: {d['costs']}"]
    return "\n".join(L) + "\n"
