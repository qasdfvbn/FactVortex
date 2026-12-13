"""Release-time experiment report: documentaries at 23:10 vs 03:10 Amman (schedule.json
"documentary_experiment"), plus like-for-like comparisons of every kind of video.

Rules (from the owner):
  * documentaries are compared only with documentaries, Shorts with Shorts, documentary Shorts
    with documentary Shorts, and every platform on its own;
  * every video is read at the same ages: 24 h, 72 h and 7 days;
  * nothing here changes the schedule: the weekly review only reports; the decision is taken
    by the owner after the experiment ends (or the experiment is extended);
  * numbers come only from the analytics database (real API values). A metric the APIs do not
    give is listed as missing, never estimated.
Per-video numbers stay inside the encrypted dashboard; the public job log only gets counts."""
import json
import statistics as st
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGES = ("24h", "72h", "7d")
MIN_PER_ARM = 5          # documentaries per arm with a 7 d reading before a decision is suggested
ARM_NAMES = {"A": "23:10 عمّان", "B": "03:10 عمّان"}
GROUP_NAMES = {**ARM_NAMES, "late": "متأخر عن موعده (خارج المقارنة)"}
KIND_NAMES = {"documentary": "وثائقيات", "short": "شورتس", "doc_short": "شورتس الوثائقي"}

# What each platform's API gives us, and what it does not (said once, in every report).
MISSING = {
    "youtube": ["impressions و CTR: من Reporting API (تقرير channel_reach_basic_a1، تقارير يومية بتوقيت المحيط "
                "الهادئ، أول تقرير خلال 48 ساعة من إنشاء المهمة، ومعه 30 يومًا سابقة). يظهر الرقم فقط عندما "
                "تغطي التقارير النافذة كاملة؛ غير ذلك يبقى فارغًا وليس صفرًا",
                "Shorts: viewed vs swiped away: من YouTube Studio فقط"],
    "instagram": ["منحنى الاحتفاظ ونسبة المشاهدة: غير متاحين في Graph API (متوسط المشاهدة ومجموعها فقط)",
                  "المتابعون من كل ريل: غير متاح لكل ريل"],
    "facebook": ["منحنى الاحتفاظ الكامل و impressions: محدودة في Graph API للريلز",
                 "المتابعون من كل ريل: post_video_followers فقط عندما تعطيه Meta"],
}


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def metrics(platform, m):
    """The same five measures for every platform (None when the API does not give it)."""
    m = m or {}
    if platform == "youtube":
        return {"views": _num(m.get("views")),
                "watch_min": _num(m.get("estimatedMinutesWatched")),
                "avg_view_s": _num(m.get("averageViewDuration")),
                "retention_pct": _num(m.get("averageViewPercentage")),
                "subs": _num(m.get("subscribersGained")),
                "impressions": _num(m.get("impressions")), "ctr": _num(m.get("impressionsCtr"))}
    if platform == "instagram":
        total = _num(m.get("ig_reels_video_view_total_time"))
        return {"views": _num(m.get("views")),
                "watch_min": round(total / 60000, 2) if total is not None else None,   # ms -> min
                "avg_view_s": _num(m.get("avg_watch_s")),
                "retention_pct": None, "subs": None}
    if platform == "facebook":
        total, avg = _num(m.get("post_video_view_time")), _num(m.get("post_video_avg_time_watched"))
        return {"views": _num(m.get("fb_reels_total_plays", m.get("blue_reels_play_count"))),
                "watch_min": round(total / 60000, 2) if total is not None else None,
                "avg_view_s": round(avg / 1000, 2) if avg is not None else None,
                "retention_pct": None, "subs": _num(m.get("post_video_followers"))}
    return {}


def load_schedule():
    try:
        return json.loads((ROOT / "schedule.json").read_text())
    except (OSError, ValueError):
        return {}


def doc_ids():
    out = set()
    for f in (ROOT / "content/documentaries").glob("*.json"):
        out.add(f.stem)
        try:
            out.add(json.loads(f.read_text()).get("id") or f.stem)
        except ValueError:
            pass
    return out


def arms(sched):
    """documentary id -> experiment arm, from the planned slots."""
    out = {}
    for s in (sched.get("documentary_experiment") or {}).get("slots", []):
        if s.get("doc"):
            out[Path(s["doc"]).stem] = s.get("arm")
    return out


ON_TIME_MIN = 10     # public within 10 minutes of the planned time = released at its planned time
WEEKDAYS_AR = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر",
             "أكتوبر", "نوفمبر", "ديسمبر"]


def both_times(at):
    """'الثلاثاء 15 ديسمبر 2026، 03:10 بالأردن = الثلاثاء 15 ديسمبر 2026، 00:10 UTC'"""
    from datetime import timedelta
    j = at.astimezone(timezone(timedelta(hours=3)))
    u = at.astimezone(timezone.utc)
    f = lambda t: f"{WEEKDAYS_AR[t.weekday()]} {t.day} {MONTHS_AR[t.month - 1]} {t.year}، {t:%H:%M}"
    return f"{f(j)} بالأردن = {f(u)} UTC"


def planned_releases(sched):
    """documentary id -> planned public time (UTC) from the experiment slots."""
    out = {}
    for s in (sched.get("documentary_experiment") or {}).get("slots", []):
        if s.get("doc") and s.get("release_utc"):
            out[Path(s["doc"]).stem] = datetime.fromisoformat(s["release_utc"].replace("Z", "+00:00"))
    return out


def actual_release(vid, rec):
    """When the film really became public: YouTube's own publish time when the collector has it,
    else the release record written at upload (publishAt, or the upload time when it was late)."""
    yt = (rec.get("platforms") or {}).get("youtube") or {}
    for v in (yt.get("public_at"), ((rec.get("release") or {}).get("public_at")), _done_public(vid)):
        if v:
            return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    return None


def _done_public(vid):
    f = ROOT / "content/done" / f"{vid}.json"
    try:
        return (json.loads(f.read_text()).get("release") or {}).get("public_at") if f.exists() else None
    except ValueError:
        return None


def kind_of(vid, rec, docs):
    f = rec.get("features") or {}
    if f.get("doc_kind") or f.get("documentary"):
        return "doc_short"
    if vid in docs:
        return "documentary"
    return "short"


def readings(db, sched=None, docs=None):
    """One row per (video, platform): kind, arm, and the five measures at 24 h / 72 h / 7 d."""
    sched = sched if sched is not None else load_schedule()
    docs = docs if docs is not None else doc_ids()
    arm, planned = arms(sched), planned_releases(sched)
    out = []
    for vid, rec in db.get("videos", {}).items():
        kind = kind_of(vid, rec, docs)
        timing = {}
        if kind == "documentary" and vid in planned:
            act = actual_release(vid, rec)
            late = round((act - planned[vid]).total_seconds() / 60) if act else None
            timing = {"planned": planned[vid].strftime("%Y-%m-%dT%H:%MZ"),
                      "actual": act.strftime("%Y-%m-%dT%H:%MZ") if act else None, "late_min": late,
                      "on_time": late is not None and abs(late) <= ON_TIME_MIN}
        for p, pr in rec.get("platforms", {}).items():
            row = {"id": vid, "platform": p, "kind": kind, "arm": arm.get(vid) if kind == "documentary" else None,
                   "url": pr.get("url"), "at": {}, **timing}
            if kind == "documentary" and timing and not timing["on_time"]:
                row["arm"] = "late"            # not counted as released at its planned time
            for label in AGES:
                snap = next((s for s in pr.get("snapshots", []) if s.get("label") == label and s.get("metrics")), None)
                if snap:
                    row["at"][label] = metrics(p, snap["metrics"])
                if p == "youtube" and pr.get("post_id"):
                    # impressions + CTR from the Reporting API: only when its daily reports cover the
                    # whole window (report days are Pacific time); otherwise absent, never 0
                    from .reach import window
                    w = window(db, pr["post_id"], pr.get("published_at"), {"24h": 1, "72h": 3, "7d": 7}[label])
                    if w:
                        row["at"].setdefault(label, {}).update(impressions=w["impressions"], ctr=w["ctr"])
            out.append(row)
    return out


def _median(vals):
    vals = [v for v in vals if v is not None]
    return (round(st.median(vals), 2) if vals else None), len(vals)


def compare(rows, kind, platform, by=None):
    """{group: {age: {measure: (median, n)}}} for one kind on one platform."""
    mine = [r for r in rows if r["kind"] == kind and r["platform"] == platform]
    groups = {}
    for r in mine:
        groups.setdefault(r[by] if by else "all", []).append(r)
    out = {}
    for g, rs in groups.items():
        out[g] = {}
        for age in AGES:
            have = [r["at"][age] for r in rs if age in r["at"]]
            if not have:
                continue
            keys = sorted({k for h in have for k in h})
            out[g][age] = {k: _median([h.get(k) for h in have]) for k in keys}
            out[g][age]["videos"] = (len(have), len(have))
    return out


def status(rows, sched, now):
    exp = sched.get("documentary_experiment") or {}
    late = sorted({(r["id"], r.get("planned"), r.get("actual"), r.get("late_min")) for r in rows
                   if r["kind"] == "documentary" and r["arm"] == "late"}, key=lambda x: str(x[1]))
    n7 = {a: len({r["id"] for r in rows if r["kind"] == "documentary" and r["arm"] == a
                  and r["platform"] == "youtube" and "7d" in r["at"]}) for a in ARM_NAMES}
    end = exp.get("decide_after")
    over = bool(end) and now.date().isoformat() >= end
    enough = all(v >= MIN_PER_ARM for v in n7.values())
    if not exp:
        verdict = "لا توجد تجربة توقيت مفعّلة."
    elif not over:
        verdict = (f"التجربة جارية حتى {exp.get('end')}، والقرار بعد {end}. هذه مراجعة أسبوعية فقط، "
                   "ولا يتغير أي موعد تلقائيًا.")
    elif enough:
        verdict = ("انتهت التجربة وتوجد قراءات 7 أيام كافية لكل موعد. القرار للمالك: قارن الوسيط أدناه "
                   "(المشاهدات، مدة المشاهدة، الاحتفاظ، المشتركين) مع impressions و CTR من YouTube Studio.")
    else:
        verdict = (f"انتهت المدة لكن البيانات غير كافية (المطلوب {MIN_PER_ARM} وثائقيات لكل موعد بقراءة 7 أيام). "
                   "التوصية: تمديد التجربة أسبوعين بنفس التناوب.")
    return {"seven_day_per_arm": n7, "over": over, "enough": enough, "verdict": verdict,
            "late": [{"id": i, "planned": p, "actual": a, "late_min": m} for i, p, a, m in late]}


def build(db, now=None, sched=None, docs=None):
    now = now or datetime.now(timezone.utc)
    sched = sched if sched is not None else load_schedule()
    rs = readings(db, sched, docs)
    out = {"generated": now.strftime("%Y-%m-%dT%H:%MZ"), "ages": list(AGES),
           "experiment": status(rs, sched, now), "missing": MISSING, "compare": {}}
    for kind in KIND_NAMES:
        for p in ("youtube", "instagram", "facebook"):
            c = compare(rs, kind, p, by="arm" if kind == "documentary" else None)
            if c:
                out["compare"][f"{kind}/{p}"] = c
    return out


def arabic(d):
    lines = ["# مراجعة تجربة موعد الوثائقي (أسبوعية — بدون تغيير تلقائي)", "", d["experiment"]["verdict"], ""]
    n7 = d["experiment"]["seven_day_per_arm"]
    lines.append("وثائقيات بقراءة 7 أيام على يوتيوب: " + "، ".join(f"{ARM_NAMES[a]}: {n}" for a, n in n7.items()))
    for key, groups in d["compare"].items():
        kind, p = key.split("/")
        lines += ["", f"## {KIND_NAMES[kind]} — {p}"]
        for g, ages in groups.items():
            name = GROUP_NAMES.get(g, "خارج التجربة" if kind == "documentary" else "الكل")
            for age, ms in ages.items():
                vals = ", ".join(f"{k}={v[0]} (n={v[1]})" for k, v in ms.items() if k != "videos" and v[0] is not None)
                lines.append(f"- {name} · {age} · {ms['videos'][0]} فيديو: {vals or 'لا أرقام بعد'}")
    if d["experiment"].get("late"):
        lines += ["", "## أفلام نُشرت متأخرة عن موعدها التجريبي (لا تُحسب على موعدها)"]
        for x in d["experiment"]["late"]:
            lines.append(f"- {x['id']}: المخطط {x['planned']} UTC، الفعلي {x['actual'] or 'غير معروف'} UTC "
                         f"({x['late_min'] if x['late_min'] is not None else '?'} دقيقة)")
    lines += ["", "## بيانات غير متاحة من الـ API"]
    for p, items in d["missing"].items():
        lines += [f"- {p}: {i}" for i in items]
    return "\n".join(lines)


def public_summary(d):
    """Counts only: safe for the public job log."""
    n = {k: sum(a.get("24h", {}).get("videos", (0,))[0] for a in g.values()) for k, g in d["compare"].items()}
    return (f"[experiment] 7d readings per arm: {d['experiment']['seven_day_per_arm']}; "
            f"over={d['experiment']['over']} enough={d['experiment']['enough']}; videos with 24h readings: {n}")
