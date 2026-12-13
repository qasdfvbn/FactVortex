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


def slots(days, now, sc):
    """(utc datetime, kind) for every regular slot of the next `days` days."""
    shorts = [tuple(map(int, x.split(":"))) for x in sc.get("shorts_utc", [])]
    from yt.docslots import releases
    out = []
    for d in range(days + 1):
        day = (now + dt.timedelta(days=d)).date()
        for h, m in shorts:
            out.append((dt.datetime(day.year, day.month, day.day, h, m, tzinfo=dt.timezone.utc), "short"))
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
    sq, dq = short_queue(), documentary_queue()
    sched = _load(DOCSHORTS / "schedule.json") or []
    items = []
    si = di = 0
    for t, kind in slots(days, now, sc):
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
        st = "Published" if (DONE / f"{e['id']}.json").exists() else "Scheduled"
        items.append({"at": at, "kind": "doc-short", "id": e["id"], "title": s.get("title", e["id"]),
                      "category": category(s), "status": st, "doc": e.get("doc"), "doc_kind": e.get("kind"),
                      "platforms": ", ".join(p.capitalize().replace("Youtube", "YouTube") for p in
                                             e.get("platforms", "youtube,instagram,facebook").split(","))})
    items.sort(key=lambda i: i["at"])
    return {"generated": now.strftime("%Y-%m-%dT%H:%MZ"), "days": days, "items": items,
            "summary": summary(items, sq, dq, si, di)}


def projected_doc_shorts(doc, release, sc, sched, now, days):
    """The three Shorts a not-yet-released documentary will get (titles from the planner)."""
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
# inventory status -> the furthest stage reached (one stage per item, never counted twice)
STAGE_OF = {"Planned": None, "Script Ready": "script ready", "QC Passed": "passed review",
            "Ready to Publish": "passed review", "Scheduled": "scheduled", "Published": "published"}


def stages(items):
    """Owner's view: how many items of each kind have reached each stage. A Short's video is made
    and checked only in its own run, 40 minutes before its slot (documentaries: test render the
    day before, final render 4 h before), so future items honestly stay at "script ready"."""
    out = {}
    for kind in ("short", "documentary", "doc-short"):
        mine = [i for i in items if i["kind"] == kind]
        row = {st: 0 for st in STAGES}
        row["planned only"] = sum(1 for i in mine if i["status"] == "Planned")
        row["missing"] = sum(1 for i in mine if i["status"] in ("Missing", "Failed"))
        for i in mine:
            st = STAGE_OF.get(i["status"])
            if st:
                row[st] += 1
        # "Ready to Publish" has a stored render: produced and reviewed
        row["video produced"] = sum(1 for i in mine if i["status"] in ("Ready to Publish", "Published"))
        out[kind] = row
    return out


# ------------------------------------------------------------------ resources ---
def resources(inv):
    """Free-limit budget for the inventory (estimates from measured runs, stated as such)."""
    n_s = sum(1 for i in inv["items"] if i["kind"] in ("short", "doc-short"))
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
        L += ["", "## Stage of each item (furthest stage reached)", "",
              "| Kind | " + " | ".join(STAGES) + " | planned only | missing |",
              "|---|" + "---|" * (len(STAGES) + 2)]
        L += [f"| {k} | " + " | ".join(str(r[x]) for x in STAGES + ["planned only", "missing"]) + " |"
              for k, r in st.items()]
        L += ["", "_A Short is rendered and checked only in its own run, 40 minutes before its slot; a documentary "
              "gets a test render the day before and its final render 4 h before release. Until then an item is "
              "only a script: the month is complete when these become published, not when scripts exist. "
              "\"planned only\" = documentary Shorts cut from a film after it is released (extra to the daily Shorts)._"]
    L += ["", "## Categories", ""] + [f"- {c}: {n}" for c, n in sorted(s["categories"].items(), key=lambda x: -x[1])]
    L += ["", "## Resources (free limits)", "",
          f"- {res['shorts']} Shorts + {res['documentaries']} documentaries ≈ {res['runner_hours']} runner hours, "
          f"≈ {res['artifact_gb']} GB of artifacts if all were pre-rendered at once"] + [f"- {n}" for n in res["notes"]]
    L += ["", "## Calendar", "", "| Date (Jordan) | Time (Jordan) | UTC | Type | Title | Status | Platforms |", "|---|---|---|---|---|---|---|"]
    kinds = {"short": "Short", "documentary": "**Documentary**", "doc-short": "Doc Short"}
    for i in inv["items"]:
        j = i["at"].astimezone(JORDAN)
        title = i["title"].replace("|", "–")
        if i["kind"] == "doc-short":
            title += f" ({i.get('doc_kind')})"
        L.append(f"| {j:%a %d %b} | {j:%H:%M} | {i['at']:%H:%M} | {kinds[i['kind']]} | {title} | {i['status']} | {i['platforms']} |")
    return "\n".join(L) + "\n"


def write(days=30, now=None):
    inv = build(days, now)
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
