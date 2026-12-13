"""Analytics Engine: snapshots of every published video at about 1 h, 6 h, 24 h, 48 h and 7 days,
plus a daily channel snapshot, from the official APIs only.

  python -m growth.collect --data DIR            # collect what is due, save (encrypted)
  python -m growth.collect --data DIR --check    # which metrics/permissions work (read-only)

A snapshot records the real age in hours. If a run is late, the missed labels are written as
"missed" (never back-filled with guesses)."""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from social.graph import Graph, MetaError, redact
from .store import Store

ROOT = Path(__file__).resolve().parent.parent
SNAPS = [("1h", 1), ("6h", 6), ("24h", 24), ("48h", 48), ("72h", 72), ("7d", 168)]
LATE_72H = 96   # a "72h" reading taken after 96 h would not compare with the others
NOW = lambda: datetime.now(timezone.utc)


def ts(s):
    if not s:
        return None
    s = s.replace("Z", "+00:00")
    if re.search(r"[+-]\d{4}$", s):
        s = s[:-2] + ":" + s[-2:]
    return datetime.fromisoformat(s)


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ video registry
def scripts():
    out = {}
    for d in ("content/done", "content/cinematic", "content/queue", "content/documentaries"):
        for f in (ROOT / d).glob("*.json"):
            try:
                s = json.loads(f.read_text())
            except ValueError:
                continue
            out.setdefault(s.get("id", f.stem), s)
    return out


def features(s):
    """What the learning engine compares later (all from our own script, nothing guessed)."""
    narr = s.get("narration") or " ".join(b.get("text", "") for b in s.get("beats", []))
    try:
        from studio.storyboard import sentences
        sents = sentences(narr)
    except Exception:
        sents = re.split(r"(?<=[.!?])\s+", narr)
    return {"title": s.get("title"), "tags": s.get("tags", [])[:8], "hook": sents[0] if sents else "",
            "words": len(narr.split()), "sentences": len(sents), "cinematic": bool(s.get("shots")),
            "scenes": [sh.get("scene") for sh in s.get("shots", [])][:12], "ambience": s.get("ambience"),
            "priority": s.get("priority", 1), "series": s.get("series"), "experiment": s.get("experiment"),
            "topic": s.get("topic") or (s.get("tags") or [""])[0], "cta": s.get("cta_variant"),
            # documentary Shorts: which film they come from and which of the three kinds they are
            "doc_kind": (s.get("doc_short") or {}).get("kind"),
            "documentary": (s.get("documentary") or {}).get("id")}


def register(db, state_path=ROOT / "content/publish_state.json"):
    """Add every published post we know of (publishing state) to the analytics db."""
    st = json.loads(state_path.read_text()) if state_path.exists() else {"videos": {}}
    known = scripts()
    for vid, v in st["videos"].items():
        rec = db["videos"].setdefault(vid, {"id": vid, "platforms": {}})
        if vid in known and "features" not in rec:
            try:
                rec["features"] = features(known[vid])
            except Exception:
                rec["features"] = {"title": known[vid].get("title")}
        rec["title"] = v.get("title") or rec.get("title")
        for p, e in v.get("platforms", {}).items():
            if e.get("status") == "published" and e.get("post_id"):
                pr = rec["platforms"].setdefault(p, {"snapshots": []})
                pr.update(post_id=e["post_id"], url=e.get("url"))
                if e.get("public_at"):     # a documentary uploaded ahead: public at its release time
                    pr["public_at"] = e["public_at"]
                    pr["published_at"] = e["public_at"]
                pr.setdefault("published_at", e.get("updated"))
    return db


def register_youtube_history(db, yt):
    """Videos uploaded before the publishing state existed (matched to scripts by title)."""
    ch = yt.channel()
    ids = [v for v, _ in yt.uploads(ch["uploads"])]
    mine = {r["platforms"]["youtube"]["post_id"]: r["platforms"]["youtube"]
            for r in db["videos"].values() if "youtube" in r["platforms"]}
    undated = [i for i, pr in mine.items() if not pr.get("published_at")]
    for yid, s in (yt.stats(undated) if undated else {}).items():   # posted before the state existed
        mine[yid]["published_at"] = s["published_at"]
    new = [i for i in ids if i not in mine]
    if not new:
        return 0
    by_title = {s.get("title", "").strip().lower(): (k, s) for k, s in scripts().items()}
    info = yt.stats(new)
    for yid, s in info.items():
        key, script = by_title.get((s["title"] or "").strip().lower(), (f"yt-{yid}", None))
        if key in db["videos"] and "youtube" in db["videos"][key]["platforms"]:
            key = f"yt-{yid}"
        rec = db["videos"].setdefault(key, {"id": key, "platforms": {}, "title": s["title"]})
        if script and "features" not in rec:
            try:
                rec["features"] = features(script)
            except Exception:
                pass
        rec["platforms"]["youtube"] = {"post_id": yid, "url": f"https://youtu.be/{yid}",
                                       "published_at": s["published_at"], "snapshots": [],
                                       "duration": s["duration"]}
    return len(info)


# ------------------------------------------------------------------ scheduling
def due(pr, now):
    """The snapshot label to take now (the largest one reached), and labels that were missed."""
    pub = ts(pr.get("published_at"))
    if not pub:
        return None, []
    age = (now - pub).total_seconds() / 3600
    taken = {s["label"] for s in pr["snapshots"]}
    # never go back in time: labels below the last one already taken are not taken any more
    last = max((h for l, h in SNAPS if l in taken), default=0)
    reached = [(l, h) for l, h in SNAPS if age >= h and l not in taken and h > last]
    # 72 h was added later: a video already well past it gets it marked missed, not a late reading
    if reached and reached[-1][0] == "72h" and age > LATE_72H:
        return None, ["72h"]
    if not reached:
        return None, []
    label = reached[-1][0]
    # a label is "missed" only when we are already past the next one
    missed = [l for l, h in reached[:-1]]
    return label, missed


def collect(db, sources, now=None, log=print, limit=60):
    now = now or NOW()
    n = 0
    for vid, rec in db["videos"].items():
        for p, pr in rec["platforms"].items():
            label, missed = due(pr, now)
            if not label or p not in sources or n >= limit:
                continue
            for m in missed:
                pr["snapshots"].append({"label": m, "missed": True})
            age = round((now - ts(pr["published_at"])).total_seconds() / 3600, 2)
            try:
                metrics, unavailable = sources[p](pr, rec)
            except Exception as exc:
                metrics, unavailable = {}, {"error": redact(f"{exc.__class__.__name__}: {exc}")[:300]}
            pr["snapshots"].append({"label": label, "at": iso(now), "age_h": age, "metrics": metrics,
                                    "unavailable": unavailable})
            n += 1
            log(f"[{p}] {vid} {label} (age {age} h): " + ", ".join(
                f"{k}={v}" for k, v in metrics.items() if not isinstance(v, (list, dict)))[:300])
    return n


def channel_due(db, now, every_h=20):
    if not db["channel"]:
        return True
    return (now - ts(db["channel"][-1]["at"])).total_seconds() / 3600 >= every_h


# ------------------------------------------------------------------ sources
def make_sources(log=print):
    src, clients = {}, {}
    from .yt_source import SECRETS
    if all(os.environ.get(k) for k in SECRETS):
        from .yt_source import YouTube
        yt = YouTube()
        clients["youtube"] = yt
        cache = {}

        def youtube(pr, rec):
            got = dict(yt.stats([pr["post_id"]]).get(pr["post_id"], {}))
            for k in ("title", "published_at"):
                got.pop(k, None)
            an, miss = yt.video_analytics(pr["post_id"], (pr.get("published_at") or iso(NOW()))[:10])
            got.update(an)
            return got, miss
        src["youtube"] = youtube
    else:
        log("[youtube] YT_ANALYTICS_* secrets missing: skipped")
    # Analytics reads Meta with its own token (META_ANALYTICS_TOKEN); the publishing token
    # META_ACCESS_TOKEN is never used here, so revoking one never breaks the other.
    if os.environ.get("META_ANALYTICS_TOKEN"):
        from .meta_source import Facebook, Instagram
        g = Graph(token=os.environ["META_ANALYTICS_TOKEN"])
        ig, fb = Instagram(g, os.environ.get("INSTAGRAM_ACCOUNT_ID", "")), Facebook(g, os.environ.get("FACEBOOK_PAGE_ID", ""))
        clients.update(instagram=ig, facebook=fb)
        src["instagram"] = lambda pr, rec: ig.media(pr["post_id"])
        src["facebook"] = lambda pr, rec: fb.reel(pr["post_id"])
    else:
        log("[meta] META_ANALYTICS_TOKEN missing: skipped")
    return src, clients


def channel_snapshot(clients, now):
    snap = {"at": iso(now)}
    if "youtube" in clients:
        yt = clients["youtube"]
        try:
            c = yt.channel()
            c.pop("uploads", None); c.pop("id", None)
            an, miss = yt.channel_analytics((now - timedelta(days=90)).date().isoformat())
            snap["youtube"] = {**c, **an, "unavailable": miss}
        except Exception as exc:
            snap["youtube"] = {"unavailable": {"error": redact(exc)[:300]}}
    for p, fn in (("instagram", "account"), ("facebook", "page_info")):
        if p in clients:
            try:
                got, miss = getattr(clients[p], fn)()
                snap[p] = {**got, "unavailable": miss}
            except Exception as exc:
                snap[p] = {"unavailable": {"error": redact(exc)[:300]}}
    return snap


# ------------------------------------------------------------------ permission check
def check(clients, db, out=print):
    rows = []

    def row(platform, what, ok, detail):
        rows.append((platform, what, ok, redact(detail)))
        out(f"{'✅' if ok else '⚠️'} {platform} · {what}: {redact(detail)}")

    if "youtube" in clients:
        yt = clients["youtube"]
        try:
            sc = yt.token_scopes()
            row("YouTube", "token scopes", True, ", ".join(sorted(s.rsplit("/", 1)[-1] for s in sc)))
        except Exception as e:
            row("YouTube", "token scopes", False, str(e)[:200])
        try:
            from .yt_source import CHANNEL_ID
            c = yt.channel()
            row("YouTube", "refresh token valid + channel match", c["id"] == CHANNEL_ID,
                "token works; channel matches Fact Vortex" if c["id"] == CHANNEL_ID else
                "token works but belongs to a DIFFERENT channel")
            row("YouTube", "Data API (views, likes, comments, subscribers)", True,
                f"{c['subscribers']} subscribers, {c['videos']} videos, {c['views']} views")
        except Exception as e:
            row("YouTube", "refresh token / Data API", False, redact(e)[:200])
        ok = yt.can_analytics()
        row("YouTube", "Analytics API scope", ok,
            "yt-analytics.readonly granted" if ok else "MISSING scope https://www.googleapis.com/auth/yt-analytics.readonly")
        if ok:  # real queries: what the API actually returns today
            start = (NOW() - timedelta(days=28)).date().isoformat()
            ch, miss = yt.channel_analytics(start)
            days = ch.get("daily", [])
            tot = lambda k: sum(r.get(k, 0) or 0 for r in days)
            row("YouTube", "channel analytics, last 28 days", bool(days),
                f"{len(days)} days with data: views={tot('views')}, watch minutes={tot('estimatedMinutesWatched')}, "
                f"subscribers gained={tot('subscribersGained')}, lost={tot('subscribersLost')}")
            geo = ch.get("geography", [])
            row("YouTube", "audience geography (top countries)", bool(geo),
                ", ".join(f"{r['country']}={r['views']}" for r in geo[:6]) or f"no rows ({miss.get('geography', 'none yet')})")
            src = ch.get("traffic_sources", [])
            row("YouTube", "traffic sources", bool(src),
                ", ".join(f"{r['insightTrafficSourceType']}={r['views']}" for r in src[:6]) or f"no rows ({miss.get('traffic_sources', 'none yet')})")
            dated = [r for r in db["videos"].values() if r["platforms"].get("youtube", {}).get("published_at")]
            best = min(dated, key=lambda r: r["platforms"]["youtube"]["published_at"], default=None)  # oldest: most data
            if best:
                pr = best["platforms"]["youtube"]
                got, vmiss = yt.video_analytics(pr["post_id"], (pr.get("published_at") or "2026-12-01")[:10])
                flat = {k: v for k, v in got.items() if not isinstance(v, list)}
                row("YouTube", f"per-video analytics ({best['id']})", bool(flat),
                    ", ".join(f"{k}={v}" for k, v in flat.items()) + (f"; retention points={len(got['retention'])}" if got.get("retention") else "")
                    + ("; unavailable: " + "; ".join(f"{k}: {v}" for k, v in vmiss.items()) if vmiss else ""))
    else:
        row("YouTube", "secrets", False, "YT_ANALYTICS_CLIENT_ID / _CLIENT_SECRET / _REFRESH_TOKEN missing")
    if "instagram" in clients:
        g = clients["instagram"].g
        try:
            ti = g.token_info()
            sc = set(ti["scopes"])
            exp = ti.get("expires_at")
            row("Meta", "analytics token (META_ANALYTICS_TOKEN)", ti["valid"],
                f"valid={ti['valid']}, type={ti.get('type')}, page matches="
                f"{str(ti.get('profile_id')) == os.environ.get('FACEBOOK_PAGE_ID', '')}, expires="
                + (datetime.fromtimestamp(exp, timezone.utc).strftime('%Y-%m-%d') if exp else "no fixed expiry reported (can still be revoked)")
                + (f", error={ti['error']}" if ti.get("error") else ""))
        except MetaError as e:
            sc = set()
            row("Meta", "token", False, e.short())
        row("Meta", "token scopes", True, ", ".join(sorted(sc)))
        for perm, what in (("instagram_manage_insights", "Instagram insights (reach, views, saves, shares, watch time, geography, active hours)"),
                           ("read_insights", "Facebook Reels/Page insights (plays, watch time, followers from video)")):
            row("Meta", what, perm in sc, "available" if perm in sc else f"MISSING permission {perm}")
        a, miss = clients["instagram"].account()
        row("Instagram", "followers (basic)", "followers" in a, f"followers={a.get('followers')}")
        p, miss = clients["facebook"].page_info()
        row("Facebook", "page followers (basic)", "followers" in p, f"followers={p.get('followers')}, fans={p.get('fans')}")
        # probe one real post per platform
        for plat, fn in (("instagram", clients["instagram"].media), ("facebook", clients["facebook"].reel)):
            post = next((r["platforms"][plat]["post_id"] for r in db["videos"].values() if plat in r["platforms"]), None)
            if post:
                got, miss = fn(post)
                row(plat.title(), "per-video metrics available", bool(got),
                    ", ".join(f"{k}={v}" for k, v in got.items() if not isinstance(v, (list, dict))))
                if miss:
                    row(plat.title(), "per-video metrics unavailable", False,
                        "; ".join(f"{k}: {v}" for k, v in list(miss.items())[:12]))
    else:
        row("Meta", "secrets", False, "META_ANALYTICS_TOKEN missing")
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write("### Analytics permissions check\n\n| Platform | What | OK | Detail |\n|---|---|---|---|\n")
            for p, w, ok, d in rows:
                f.write(f"| {p} | {w} | {'✅' if ok else '⚠️'} | {d.replace('|', '/')[:400]} |\n")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="directory of the growth-data branch")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    store = Store(a.data)
    if not store.encrypted:
        print("::warning::ANALYTICS_KEY is not set: only public counters are stored (no retention, "
              "geography, traffic sources). Add the secret ANALYTICS_KEY (12+ characters).")
    db = store.load()
    register(db)
    sources, clients = make_sources()
    now = NOW()
    if "youtube" in clients:
        try:
            n = register_youtube_history(db, clients["youtube"])
            if n:
                print(f"[youtube] registered {n} earlier uploads")
        except Exception as exc:
            print(f"[youtube] history: {redact(exc)[:200]}")
    if a.check:
        db["last_check"] = {"at": iso(now), "rows": [list(r) for r in check(clients, db)]}
        store.save(db)
        return
    n = collect(db, sources, now)
    if channel_due(db, now):
        db["channel"].append(channel_snapshot(clients, now))
        n += 1
    if "youtube" in clients:   # thumbnail impressions + CTR (YouTube Reporting API, daily reports)
        try:
            from . import reach
            print(reach.update(db, clients["youtube"].creds))
        except Exception as exc:
            msg = redact(exc)
            db.setdefault("reach", {})["status"] = ("YouTube Reporting API is disabled in the analytics "
                                                    "client's Google Cloud project" if "SERVICE_DISABLED" in msg
                                                    or "has not been used" in msg else msg[:200])
            print(f"[reach] not collected: {db['reach']['status']}")
    if store.encrypted:   # comments are personal data: only ever kept encrypted
        try:
            from .comments import update
            update(db, clients, scripts())
        except Exception as exc:
            print(f"[comments] skipped: {redact(exc)[:200]}")
    db["updated"] = iso(now)
    store.save(db)
    print(f"[analytics] {n} snapshots saved ({'encrypted' if store.encrypted else 'public counters only'})")
    if store.encrypted:
        write_reports(store, db, now)


def write_reports(store, db, now):
    """Daily report once a day, weekly report on Mondays; both kept (encrypted) in the db and
    in dashboard.enc, which docs/dashboard.html decrypts in the browser with ANALYTICS_KEY."""
    from . import report
    from .store import encrypt
    try:
        d = report.build(db, now)
        reps = db.setdefault("reports", [])
        today = now.date().isoformat()
        kinds = ["daily"] + (["weekly"] if now.weekday() == 0 else [])
        for kind in kinds:
            if not any(r["date"] == today and r["kind"] == kind for r in reps):
                reps.append({"date": today, "kind": kind, "text": report.arabic(d, weekly=kind == "weekly")})
                print(f"[report] {kind} report for {today} written (encrypted)")
        # the latest daily report always reflects the newest numbers of the day
        for r in reps:
            if r["date"] == today and r["kind"] == "daily":
                r["text"] = report.arabic(d)
        d["reports"] = [r for r in reps if r["kind"] == "weekly"][-8:] + [r for r in reps if r["kind"] == "daily"][-14:]
        d["weekly_preview"] = report.arabic(d, weekly=True)
        try:   # thumbnail impressions + CTR (Reporting API): coverage and waiting state shown as is
            from . import reach
            titles = {r["platforms"]["youtube"].get("post_id"): r.get("title") or k
                      for k, r in (db.get("videos") or {}).items() if "youtube" in r.get("platforms", {})}
            d["reach"] = reach.summary(db, titles, now)
        except Exception as exc:
            print(f"[reach] summary skipped: {redact(exc)[:200]}")
        try:   # release-time experiment: like-for-like comparison, report only (no schedule change)
            from . import experiment
            e = experiment.build(db, now)
            d["experiment"] = e
            if now.weekday() == 0 and not any(r["date"] == today and r["kind"] == "experiment" for r in reps):
                reps.append({"date": today, "kind": "experiment", "text": experiment.arabic(e)})
            d["experiment_report"] = experiment.arabic(e)
            d["reports"] += [r for r in reps if r["kind"] == "experiment"][-6:]
            print(experiment.public_summary(e))
        except Exception as exc:
            print(f"[experiment] skipped: {redact(exc)[:200]}")
        store.save(db)
        (store.dir / "dashboard.enc").write_text(json.dumps(encrypt(d, store.passphrase)))
    except Exception as exc:  # reports must never stop data collection
        print(f"[report] skipped: {redact(exc)[:200]}")


if __name__ == "__main__":
    sys.exit(main())
