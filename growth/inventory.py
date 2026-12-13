"""Content Inventory Engine: the next 30 days of Fact Vortex, slot by slot.

  python -m growth.inventory            # writes content/inventory.json and CONTENT_CALENDAR.md

Every publishing slot of the next N days (schedule.json: 5 Shorts a day, a documentary every
two days, three documentary Shorts after each film) gets the item that will fill it, in the same
order the publishing jobs pick them, with a status:

  Planned          the slot is projected (e.g. the Shorts of a documentary not yet released)
  Script Ready     an English script with sources and a real-footage plan exists
  Rendering        a production run for it is in progress (only known inside a workflow)
  QC Passed        a test render passed QC (pre-test record in content/ready/)
  Ready to Publish QC passed and the render is stored as an artifact for this slot
  Scheduled        uploaded/planned with an exact release time (documentary Shorts)
  Published        done (content/done/)
  Failed           parked in content/failed/ (never published as it is)
  Missing          no script yet: the stock must be refilled

Nothing here is guessed: statuses come from files in the repository. The inventory is rebuilt
after every publication (the publishing jobs call it), so it always looks 30 days ahead; the
shortfall tells the content team (and the trend engine) how many scripts to add."""
import argparse
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE, DONE, FAILED = ROOT / "content/queue", ROOT / "content/done", ROOT / "content/failed"
DOCS, READY, DOCSHORTS = ROOT / "content/documentaries", ROOT / "content/ready", ROOT / "content/doc_shorts"
JORDAN = dt.timezone(dt.timedelta(hours=3))          # Asia/Amman, UTC+3 all year

CATEGORIES = {
    "Wildlife and Animals": {"animals", "animal facts", "wildlife", "birds", "insects", "mammals", "big cats", "predators"},
    "Ocean and Deep Sea": {"ocean", "deep sea", "marine life", "sea", "sharks", "whales", "fish", "marine"},
    "Space and Astronomy": {"space", "astronomy", "planets", "nasa", "solar system", "universe", "space facts"},
    "Human Body": {"human body", "body", "anatomy", "brain", "health", "biology"},
    "Dinosaurs": {"dinosaurs", "dinosaur", "paleontology", "fossils", "prehistoric"},
    "Extreme Nature": {"extreme nature", "volcano", "volcanoes", "weather", "earth", "geology", "natural phenomena"},
    "Strange Science Facts": {"science facts", "physics", "chemistry", "strange science"},
    "Scientific Mysteries": {"mystery", "mysteries", "unexplained"},
    "Animal Survival": {"survival", "adaptation", "camouflage", "migration"},
    "Extraordinary Scientific Discoveries": {"discovery", "discoveries", "research", "new species"},
}


def category(script):
    if script.get("category") in CATEGORIES:   # set by the writer when tags span several themes
        return script["category"]
    tags = {t.lower() for t in script.get("tags", [])}
    best = max(CATEGORIES.items(), key=lambda kv: len(kv[1] & tags))
    return best[0] if best[1] & tags else "Strange Science Facts"


def _load(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return None


def _status(sid, has_plan=True):
    if (DONE / f"{sid}.json").exists():
        return "Published"
    if (FAILED / f"{sid}.json").exists():
        return "Failed"
    r = _load(READY / f"{sid}.json")
    if r:
        return "Ready to Publish" if r.get("artifact") else "QC Passed"
    return "Script Ready" if has_plan else "Planned"


def is_creative(t, sc):
    try:
        from yt.creative_slots import is_creative as f
    except Exception:
        return False
    return f(t, sc)


def creative_queue():
    try:
        from yt.creative_slots import queue
    except Exception:
        return []
    return [s for _, s in queue()]


def slots(days, now, sc):
    """(utc datetime, kind) for every regular slot of the next `days` days."""
    shorts = [tuple(map(int, x.split(":"))) for x in sc.get("shorts_utc", [])]
    from yt.docslots import releases
    out = []
    for d in range(days + 1):
        day = (now + dt.timedelta(days=d)).date()
        for h, m in shorts:
            t = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=dt.timezone.utc)
            out.append((t, "creative" if is_creative(t, sc) else "short"))
    end = now + dt.timedelta(days=days)
    out += [(r["at"], "documentary") for r in releases(sc, now, end)]
    return sorted(s for s in out if now <= s[0] < end)


def short_queue():
    """Queue scripts in the order the Shorts job takes them (real-footage plan, not a repeat)."""
    try:
        from yt.run import is_repeat
        from yt.realmedia import plan_for
    except Exception:                       # light environment: plain file order
        is_repeat, plan_for = (lambda p: False), (lambda s: s.get("media"))
    out = []
    for f in sorted(QUEUE.glob("*.json")):
        s = _load(f)
        if not s:
            continue
        if is_repeat(f):
            continue
        out.append((s, bool(plan_for(s))))
    out.sort(key=lambda x: not x[1])         # real-footage scripts first, as the job does
    return out


def documentary_queue():
    out = []
    for f in sorted(DOCS.glob("*.json")):
        d = _load(f)
        if d and d.get("engine") == "real" and not (DONE / f.name).exists():
            out.append(d)
    return out


def build(days=30, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    sc = _load(ROOT / "schedule.json") or {}
    sq, dq, cq = short_queue(), documentary_queue(), creative_queue()
    sched = _load(DOCSHORTS / "schedule.json") or []
    items = []
    si = di = ci = 0
    for t, kind in slots(days, now, sc):
        if kind == "creative" and ci < len(cq):
            s = cq[ci]
            ci += 1
            items.append({"at": t, "kind": "creative", "id": s["id"], "title": s["title"],
                          "category": category(s), "status": _status(s["id"]), "style": s.get("style", "auto"),
                          "platforms": "YouTube, Instagram, Facebook", "sources": len(s.get("sources", []))})
            continue
        if kind == "creative":                 # no creative script: the job makes a real Short
            kind = "short"
        if kind == "short":
            if si < len(sq):
                s, plan = sq[si]
                si += 1
                items.append({"at": t, "kind": "short", "id": s["id"], "title": s["title"],
                              "category": category(s), "status": _status(s["id"], plan),
                              "platforms": "YouTube, Instagram, Facebook", "sources": len(s.get("sources", []))})
            else:
                items.append({"at": t, "kind": "short", "id": None, "title": "— script needed —",
                              "category": "", "status": "Missing", "platforms": "YouTube, Instagram, Facebook"})
        else:
            if di < len(dq):
                d = dq[di]
                di += 1
                words = sum(len(p["text"].split()) for c in d["chapters"] for p in c["paragraphs"])
                items.append({"at": t, "kind": "documentary", "id": d["id"], "title": d["title"],
                              "category": category(d), "status": _status(d["id"]), "platforms": "YouTube",
                              "minutes": round(words / 150, 1), "sources": len(d.get("sources", []))})
                items += projected_doc_shorts(d, t, sc, sched, now, days)
            else:
                items.append({"at": t, "kind": "documentary", "id": None, "title": "— documentary script needed —",
                              "category": "", "status": "Missing", "platforms": "YouTube"})
    # documentary Shorts already planned with exact times (films published before today)
    known = {i["id"] for i in items if i.get("id")}
    for e in sched:
        at = dt.datetime.fromisoformat(e["at"].replace("Z", "+00:00"))
        if e["id"] in known or not (now - dt.timedelta(hours=2) <= at < now + dt.timedelta(days=days)):
            continue
        s = _load(ROOT / e["script"]) or {}
        st = _status(e["id"])          # time fixed in the schedule; the file may or may not exist yet
        items.append({"at": at, "kind": "doc-short", "id": e["id"], "title": s.get("title", e["id"]),
                      "category": category(s), "status": st, "doc": e.get("doc"), "doc_kind": e.get("kind"),
                      "platforms": ", ".join(p.capitalize().replace("Youtube", "YouTube") for p in
                                             e.get("platforms", "youtube,instagram,facebook").split(","))})
    items.sort(key=lambda i: i["at"])
    return {"generated": now.strftime("%Y-%m-%dT%H:%MZ"), "days": days, "items": items,
            "summary": summary(items, sq, dq, si, di)}


def projected_doc_shorts(doc, release, sc, sched, now, days):
    """The three Shorts a not-yet-released documentary will get (titles from the planner). Films
    whose Shorts are already written use those scripts (added from the schedule by build())."""
    if any((DOCSHORTS / doc["id"]).glob("*.json")):
        return []
    try:
        from studio import doc2shorts
        cfg = {**doc2shorts.DEFAULTS, **(sc.get("doc_shorts") or {})}
        if not cfg.get("enabled", True):
            return []
        plans = doc2shorts.plan(doc)
        times = doc2shorts.release_times(release, sc, cfg, now=release)
    except Exception:
        return []
    out = []
    for n, (p, at) in enumerate(zip(plans, times), start=1):
        if at >= now + dt.timedelta(days=days):
            continue
        s = doc2shorts.to_script(doc, p, n, None)
        out.append({"at": at, "kind": "doc-short", "id": s["id"], "title": s["title"], "category": category(doc),
                    "status": "Planned", "doc": doc["id"], "doc_kind": p["kind"],
                    "platforms": "YouTube, Instagram, Facebook"})
    return out


def summary(items, sq, dq, used_s, used_d):
    from collections import Counter
    by_kind = Counter(i["kind"] for i in items)
    by_status = Counter((i["kind"], i["status"]) for i in items)
    missing_s = by_status[("short", "Missing")]
    missing_d = by_status[("documentary", "Missing")]
    first_gap = next((i["at"].strftime("%Y-%m-%d %H:%M UTC") for i in items if i["status"] == "Missing"), None)
    return {
        "stages": stages(items),
        "slots": dict(by_kind),
        "status": {f"{k}: {s}": n for (k, s), n in sorted(by_status.items())},
        "short_scripts_in_stock": len(sq), "documentary_scripts_in_stock": len(dq),
        "short_scripts_needed": missing_s, "documentary_scripts_needed": missing_d,
        "first_gap": first_gap,
        "categories": dict(Counter(i["category"] for i in items if i.get("category"))),
    }


STAGES = ["script ready", "video produced", "passed review", "scheduled", "published"]


def stages(items):
    """Owner's view, cumulative: how many items of each kind have reached each stage.
    A video counts as produced and reviewed only when its final file passed every check and is
    kept in the ready store (or it is already published); "scheduled" = such a file with its slot.
    An item that is only a script counts in the first column alone."""
    out = {}
    for kind in ("short", "creative", "documentary", "doc-short"):
        mine = [i for i in items if i["kind"] == kind]
        has_file = sum(1 for i in mine if i["status"] in ("Ready to Publish", "Published"))
        row = {"script ready": sum(1 for i in mine if i["status"] not in ("Missing", "Planned")),
               "video produced": has_file, "passed review": has_file, "scheduled": has_file,
               "published": sum(1 for i in mine if i["status"] == "Published")}
        row["planned only"] = sum(1 for i in mine if i["status"] == "Planned")
        row["missing"] = sum(1 for i in mine if i["status"] in ("Missing", "Failed"))
        row["to prepare"] = len(mine) - has_file
        out[kind] = row
    return out


# ------------------------------------------------------------------ resources ---
def resources(inv):
    """Free-limit budget for the inventory (estimates from measured runs, stated as such)."""
    n_s = sum(1 for i in inv["items"] if i["kind"] in ("short", "creative", "doc-short"))
    n_d = sum(1 for i in inv["items"] if i["kind"] == "documentary")
    short_min, doc_min, pre_min = 14, 55, 55          # measured job times (render + QC), minutes
    return {
        "shorts": n_s, "documentaries": n_d,
        "runner_hours": round((n_s * short_min + n_d * (doc_min + pre_min)) / 60, 1),
        "artifact_gb": round((n_s * 25 + n_d * 480) / 1024, 1),
        "notes": [
            "GitHub Actions: standard runners are free for public repositories (no minute cap); a job may run 6 h.",
            "Artifacts: kept 14-30 days; full documentary renders ~480 MB, Shorts ~15-30 MB.",
            "YouTube Data API (official quota page): videos.insert has its own bucket, 1 unit per upload, default 100 uploads per day and 100 per minute per project; all other methods share 10,000 units per day; reset at midnight Pacific time. Our project's actual limits are NOT verified (Google Cloud console > Quotas; not readable with our tokens). The channel's own upload limit is separate. A real error keeps only the YouTube upload in YouTube's queue (rate limit: 15 min; daily quota: after midnight Pacific; channel limit: 24 h).",
            "Pixabay API: 100 requests/minute (24 h cache); NASA and Wikimedia: free, no key.",
            "Instagram: 50 API posts per 24 h; Facebook Reels: no practical limit at this volume.",
        ],
    }


# ------------------------------------------------------------------ calendar ---
def markdown(inv):
    s = inv["summary"]
    res = resources(inv)
    L = ["# CONTENT_CALENDAR — Fact Vortex (next %d days)" % inv["days"], "",
         f"Generated {inv['generated']} by `python -m growth.inventory` (rebuilt after every publication).",
         "Times: Jordan (UTC+3) and UTC. Shorts go to YouTube, Instagram and Facebook; documentaries to YouTube.", "",
         "## Stock", "",
         f"- Short scripts in stock: **{s['short_scripts_in_stock']}**; Short slots without a script: **{s['short_scripts_needed']}**",
         f"- Documentary scripts in stock: **{s['documentary_scripts_in_stock']}**; documentary slots without a script: **{s['documentary_scripts_needed']}**",
         f"- First empty slot: {s['first_gap'] or 'none in this window'}", ""]
    L += ["| Kind | Status | Count |", "|---|---|---|"]
    L += [f"| {k.split(': ')[0]} | {k.split(': ')[1]} | {n} |" for k, n in s["status"].items()]
    st = s.get("stages") or {}
    if st:
        L += ["", "## Stage of each item (cumulative)", "",
              "| Kind | " + " | ".join(STAGES) + " | planned only | missing | still to prepare |",
              "|---|" + "---|" * (len(STAGES) + 3)]
        L += [f"| {k} | " + " | ".join(str(r[x]) for x in STAGES + ["planned only", "missing", "to prepare"]) + " |"
              for k, r in st.items()]
        L += ["", "_Final files are rendered ahead by prerender.yml and kept only when every check passes "
              "(ready store: release \"ready-media\" + content/ready/). The month is prepared when "
              "\"still to prepare\" is 0; publishing then follows the calendar. Documentary Shorts are extra to "
              "the 5 daily Shorts; \"planned only\" = their scripts are not written yet._"]
    L += ["", "## Categories", ""] + [f"- {c}: {n}" for c, n in sorted(s["categories"].items(), key=lambda x: -x[1])]
    L += ["", "## Resources (free limits)", "",
          f"- {res['shorts']} Shorts + {res['documentaries']} documentaries ≈ {res['runner_hours']} runner hours, "
          f"≈ {res['artifact_gb']} GB of artifacts if all were pre-rendered at once"] + [f"- {n}" for n in res["notes"]]
    L += ["", "## Calendar", "", "| Date (Jordan) | Time (Jordan) | UTC | Type | Title | Status | Platforms |", "|---|---|---|---|---|---|---|"]
    kinds = {"short": "Short", "creative": "Creative Short", "documentary": "**Documentary**", "doc-short": "Doc Short"}
    for i in inv["items"]:
        j = i["at"].astimezone(JORDAN)
        title = i["title"].replace("|", "–")
        if i["kind"] == "doc-short":
            title += f" ({i.get('doc_kind')})"
        L.append(f"| {j:%a %d %b} | {j:%H:%M} | {i['at']:%H:%M} | {kinds[i['kind']]} | {title} | {i['status']} | {i['platforms']} |")
    return "\n".join(L) + "\n"


STATUS_AR = {"Script Ready": "نص جاهز (لا ملف بعد)", "Ready to Publish": "ملف نهائي جاهز: اجتاز الفحص ومجدول",
             "Published": "منشور", "Planned": "مخطط (النص لم يُكتب بعد)", "Missing": "ناقص: يحتاج نصًا",
             "Failed": "فشل", "QC Passed": "اختبار ناجح (ليس ملفًا نهائيًا)"}
DAYS_AR = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
PLAN_START = "2026-12-13"      # the month being prepared starts here (owner's request of 13 Dec)
KIND_AR = {"short": "شورت", "creative": "شورت إبداعي", "documentary": "وثائقي", "doc-short": "مقتطف وثائقي"}


def batch(inv):
    """Counts of the fixed delivery batch (content/batch.json): published or a stored final copy
    that passed every check = done; the rest is listed with the reason."""
    b = _load(ROOT / "content/batch.json")
    if not b:
        return None
    start, end = b["start"], b["end"]
    iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
    done = {k: [] for k in b["targets"]}
    todo = {k: [] for k in b["targets"]}
    seen = set()
    for f in DONE.glob("*.json"):              # published inside the batch
        r = _load(f) or {}
        when = r.get("published_at") or (r.get("release") or {}).get("public_at") or ""
        sid = r.get("id") or f.stem
        if sid in b["documentaries"]:
            done["documentary"].append(sid); seen.add(sid)
        elif any(sid[:3] == "d" + d[:2] and sid.endswith(d[3:]) for d in b["documentaries"]):
            done["doc-short"].append(sid); seen.add(sid)
        elif start <= when < end and not sid.startswith("d"):
            k = "creative" if r.get("format") == "creative" and "creative" in done else "short"
            done[k].append(sid); seen.add(sid)
    for i in inv["items"]:
        sid = i.get("id")
        if sid in seen:
            continue
        if i["kind"] not in done:
            continue
        if i["kind"] in ("short", "creative") and not (start <= iso(i["at"]) < end):
            continue
        if i["kind"] == "documentary" and sid not in b["documentaries"]:
            continue
        if i["kind"] == "doc-short" and i.get("doc") not in b["documentaries"]:
            continue
        seen.add(sid)
        (done if i["status"] in ("Ready to Publish", "Published") else todo)[i["kind"]].append(sid or "—")
    for doc in b["documentaries"]:            # Shorts of films whose times fall past the window
        for f in sorted((DOCSHORTS / doc).glob("*.json")):
            if f.stem in seen:
                continue
            seen.add(f.stem)
            (done if _status(f.stem) in ("Ready to Publish", "Published") else todo)["doc-short"].append(f.stem)
    return {"start": start, "end": end, "start_jordan": b.get("start_jordan"), "end_jordan": b.get("end_jordan"),
            "targets": b["targets"], "done": {k: len(v) for k, v in done.items()},
            "remaining": {k: max(0, b["targets"][k] - len(done[k])) for k in b["targets"]},
            "not_ready": todo}


def readiness(inv):
    """MONTH_READINESS.md: every item with its id, topic, status, final file, slot (Jordan + UTC)
    and its links once published. Generated; nothing in it is typed by hand."""
    state = (_load(ROOT / "content/publish_state.json") or {}).get("videos", {})
    s = inv["summary"]["stages"]
    tot = lambda k: sum(r[k] for r in s.values())
    L = ["# MONTH_READINESS — كل قطعة في الأيام الثلاثين القادمة", "",
         f"أُنشئ {inv['generated']} من `python -m growth.inventory` (يُعاد بناؤه بعد كل حفظ).", ""]
    bt = inv.get("batch")
    if bt:
        L += ["## دفعة التسليم الحالية", "",
              f"من الاثنين 14 ديسمبر 2026 الساعة 03:00 بالأردن (= 00:00 UTC) حتى الأربعاء 13 يناير 2027 الساعة 03:00 "
              f"بالأردن (= 13 يناير 00:00 UTC، غير شامل)، أي 30 يوماً من 14/12/2026 إلى 12/01/2027.", "",
              "| النوع | المطلوب | جاهز فعلاً (ملف نهائي محفوظ اجتاز الفحص، أو منشور) | المتبقي |", "|---|---|---|---|"]
        for k in bt["targets"]:
            L.append(f"| {KIND_AR[k]} | {bt['targets'][k]} | {bt['done'][k]} | {bt['remaining'][k]} |")
        L += ["", "التجهيز يكتمل عند وجود الملف النهائي لكل قطعة؛ النشر يبقى موزعاً على الجدول.", ""]
    from yt.prerender import MAX_TRIES, failures
    fl = failures()
    pstate = (_load(ROOT / "content/publish_state.json") or {}).get("videos", {})
    from social.state import MAX_ATTEMPTS
    exhausted = [(vid, p, e) for vid, v in pstate.items() for p, e in (v.get("platforms") or {}).items()
                 if e.get("status") in ("failed", "queued", "uncertain") and e.get("attempts", 0) >= MAX_ATTEMPTS]
    if fl or exhausted:
        L += ["## أعطال تحتاج انتباهاً", ""]
        for sid, e in sorted(fl.items()):
            tag = "استنفد محاولات التجهيز المسبق (سيُنتَج في موعده كالمعتاد)" if e["count"] >= MAX_TRIES else "سيعاد تجهيزه"
            L.append(f"- تجهيز {sid}: فشل {e['count']} مرة، آخرها {e.get('last', '?')} — {tag}. السبب: {e.get('reason', '')[:160]}")
        for vid, p, e in exhausted:
            L.append(f"- نشر {vid} على {p}: استنفد محاولاته ({e.get('attempts')}) — السبب: {str(e.get('error') or e.get('reason') or '')[:160]}")
        L.append("")
    L += [
         "| النوع | نص جاهز | فيديو مُنتَج | اجتاز المراجعة | مجدول بملف نهائي | منشور | مخطط فقط | المتبقي للتجهيز |",
         "|---|---|---|---|---|---|---|---|"]
    for k, r in s.items():
        L.append(f"| {KIND_AR[k]} | {r['script ready']} | {r['video produced']} | {r['passed review']} | "
                 f"{r['scheduled']} | {r['published']} | {r['planned only']} | {r['to prepare']} |")
    L.append(f"| **المجموع** | {tot('script ready')} | {tot('video produced')} | {tot('passed review')} | "
             f"{tot('scheduled')} | {tot('published')} | {tot('planned only')} | {tot('to prepare')} |")
    L += ["", "\"اجتاز المراجعة\" = فحوص آلية: فحص المحتوى، تطابق اللقطات مع النص، فحص الاستوديو "
          "(إطارات سوداء، المدة، الصوت، الترجمة)، الصوت الطبيعي، وفحوص الوثائقي/المقتطف. لا توجد مراجعة بشرية.", "",
          "| موعد الأردن | UTC | النوع | المعرّف | الموضوع | الحالة | الملف النهائي | الروابط |",
          "|---|---|---|---|---|---|---|---|"]
    for i in inv["items"]:
        j = i["at"] + dt.timedelta(hours=3)
        rec = _load(READY / f"{i['id']}.json") if i.get("id") else None
        file = f"ready-media/{rec['asset']} (sha256 {rec['sha256'][:10]})" if rec and rec.get("asset") else "—"
        st = STATUS_AR.get(i["status"], i["status"])
        links = []
        for p, e in ((state.get(i.get("id") or "") or {}).get("platforms") or {}).items():
            if e.get("status") == "published" and e.get("url"):
                links.append(f"[{p}]({e['url']})")
            elif e.get("status") == "queued":
                st += f"؛ {p} بالانتظار حتى {e.get('retry_after', '?')} ({e.get('reason') or 'خطأ'})"
        title = (i.get("title") or "").replace("|", "/")
        L.append(f"| {DAYS_AR[j.weekday()]} {j:%d/%m %H:%M} | {i['at']:%d/%m %H:%M} | {KIND_AR[i['kind']]} | "
                 f"{i.get('id') or '—'} | {title} | {st} | {file} | {' '.join(links) or '—'} |")
    since = PLAN_START
    pub = []
    for vid, v in state.items():
        ps = v.get("platforms") or {}
        when = min((e.get("updated", "") for e in ps.values() if e.get("status") == "published"), default="")
        if when >= since:
            pub.append((when, vid, v.get("title", vid), ps))
    if pub:
        L += ["", f"## منشور منذ {since[:10]} (روابط مؤكدة من سجل النشر)", "",
              "| وقت النشر UTC | المعرّف | العنوان | يوتيوب | إنستغرام | فيسبوك |", "|---|---|---|---|---|---|"]
        cell = lambda e: (f"[رابط]({e['url']})" if e.get("status") == "published" and e.get("url")
                          else (e.get("status") or "—") if e else "—")
        for when, vid, title, ps in sorted(pub):
            L.append(f"| {when[:16].replace('T', ' ')} | {vid} | {str(title).replace('|', '/')} | "
                     f"{cell(ps.get('youtube'))} | {cell(ps.get('instagram'))} | {cell(ps.get('facebook'))} |")
    return "\n".join(L) + "\n"


def write(days=30, now=None):
    inv = build(days, now)
    inv["batch"] = batch(inv)
    (ROOT / "MONTH_READINESS.md").write_text(readiness(inv))
    js = dict(inv, items=[dict(i, at=i["at"].strftime("%Y-%m-%dT%H:%M:%SZ")) for i in inv["items"]],
              resources=resources(inv))
    (ROOT / "content/inventory.json").write_text(json.dumps(js, indent=1, ensure_ascii=False) + "\n")
    (ROOT / "CONTENT_CALENDAR.md").write_text(markdown(inv))
    return inv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    a = ap.parse_args()
    inv = write(a.days)
    s = inv["summary"]
    print(f"[inventory] {len(inv['items'])} slots in {a.days} days; Short scripts {s['short_scripts_in_stock']} "
          f"(missing {s['short_scripts_needed']}), documentaries {s['documentary_scripts_in_stock']} "
          f"(missing {s['documentary_scripts_needed']}); first gap {s['first_gap']}")


if __name__ == "__main__":
    main()
