"""Render the month ahead: final copies that pass every check, kept in the ready store
(yt/readystore.py) until their slot. Publishing times do not change; the job at the slot uses the
stored copy (and renders as before only if there is none).

  python -m yt.prerender plan [--limit N]        JSON list of the nearest items not ready yet
  python -m yt.prerender render <kind> <path>    render + check + store one item

Checks before a copy is stored (the same gates as at publish time):
  Shorts / documentary Shorts: content QC (sources, no clickbait), accurate real footage
  (footage filters + shot check), studio QC (black frames, duration, loudness, captions),
  natural voice (edge-tts, never the robotic fallback), documentary-Short checks (18-45 s,
  call to the full film, mostly moving footage, every source licensed);
  documentaries: QC report PASS, 480-600 s, 1920x1080, natural voice in every paragraph,
  credits + meta + thumbnail present."""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILURES = ROOT / "content/prerender_failures.json"   # {id: {count, reason, last, run}}
FAIL_DIR = ROOT / "output/_prerender_fail"            # one file per failed item (job artifact)
MAX_TRIES = 3     # after 3 failed preparations an item is left to the render at its slot (as before)


def failures():
    try:
        return json.loads(FAILURES.read_text())
    except Exception:
        return {}


def script_exists(sid):
    """True while a script with this id is still in the repository (any kind)."""
    c = ROOT / "content"
    return any(p.exists() for p in (c / "queue" / f"{sid}.json", c / "documentaries" / f"{sid}.json",
                                     c / "creative" / f"{sid}.json", c / "done" / f"{sid}.json")) \
        or bool(list((c / "doc_shorts").glob(f"*/{sid}.json")))


def merge_failures(found_dir, stored_ids, now=None):
    """Add this run's failures (files from the render jobs) to content/prerender_failures.json;
    an item stored since then is removed from it."""
    now = now or dt.datetime.now(dt.timezone.utc)
    db = failures()
    for f in sorted(Path(found_dir).rglob("*.fail.json")):
        x = json.loads(f.read_text())
        e = db.get(x["id"], {"count": 0})
        db[x["id"]] = {"count": e["count"] + 1, "reason": x.get("reason", "")[:300],
                       "last": x.get("at") or now.strftime("%Y-%m-%dT%H:%MZ"), "run": x.get("run")}
    for sid in stored_ids:
        db.pop(sid, None)
    for sid in [k for k in db if not script_exists(k)]:
        db.pop(sid)                        # renamed or removed script: an old failure, not a fault now
    FAILURES.write_text(json.dumps(db, indent=1, sort_keys=True) + "\n")
    return db


def plan(limit=20, now=None):
    from growth import inventory
    from . import readystore
    inv = inventory.build(days=31, now=now)
    tried = failures()
    out = []
    for i in inv["items"]:
        if i["status"] in ("Published", "Missing", "Failed") or not i.get("id"):
            continue
        if i["kind"] == "short":
            path = ROOT / "content/queue" / f"{i['id']}.json"
        elif i["kind"] == "documentary":
            path = ROOT / "content/documentaries" / f"{i['id']}.json"
        elif i["kind"] == "creative":
            path = ROOT / "content/creative" / f"{i['id']}.json"
        else:
            hit = sorted((ROOT / "content/doc_shorts").glob(f"*/{i['id']}.json"))
            path = hit[0] if hit else None
        if not path or not path.exists():
            continue
        if readystore.is_ready(json.loads(path.read_text())):
            continue
        if tried.get(i["id"], {}).get("count", 0) >= MAX_TRIES:
            continue                       # shown in MONTH_READINESS; the slot job renders it
        out.append({"id": i["id"], "kind": i["kind"], "path": str(path.relative_to(ROOT)),
                    "at": i["at"].strftime("%Y-%m-%dT%H:%M:%SZ")})
        if len(out) >= limit:
            break
    return out


def render_short(path: Path, kind: str):
    from . import readystore
    from .run import ContentRejected, RealMediaUnavailable, doc_short_gate, make, quality_gate
    os.environ["USE_READY"] = "0"
    raw = json.loads(path.read_text())
    try:
        out, meta = make(path, require_real=True)
    except ContentRejected as exc:
        raise SystemExit(f"[prerender] {raw['id']}: content QC failed: {exc}")
    except RealMediaUnavailable:
        raise SystemExit(f"[prerender] {raw['id']}: not enough accurate real footage")
    words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
    checks = {}
    ok = quality_gate(out, words)
    checks["studio_qc"] = "PASS" if ok else "FAIL"
    engine = (out / "voice.engine").read_text().strip() if (out / "voice.engine").exists() else "unknown"
    checks["voice"] = engine
    if engine != "edge-tts":
        ok = False
    if kind == "doc-short":
        problems = doc_short_gate(out, raw, words)
        checks["doc_short"] = problems or "PASS"
        ok = ok and not problems
    cred = out / "photos" / "credits.json"
    if cred.exists():
        c = json.loads(cred.read_text())
        checks["sources"] = len(c)
        checks["video_shots"] = sum(x.get("kind") == "video" for x in c)
    if not ok:
        raise SystemExit(f"[prerender] {raw['id']}: checks failed, nothing stored: {checks}")
    try:                                   # vertical cover for the stored copy (never blocks it)
        from studio.covers import vertical
        checks["cover"] = "PASS" if vertical(out, raw)["ok"] else "CHECK"
    except Exception as exc:
        print(f"[cover] skipped ({exc.__class__.__name__}: {exc})")
    return readystore.store(raw, out, kind, checks)


def render_creative(path: Path):
    """A creative Short (studio/creative.py): same checks as any Short, then stored."""
    from studio import creative
    from . import readystore
    from .run import ContentRejected, quality_gate
    os.environ["USE_READY"] = "0"
    raw = json.loads(path.read_text())
    try:
        out, meta = creative.make(path, raw.get("style"))
    except ContentRejected as exc:
        raise SystemExit(f"[prerender] {raw['id']}: content QC failed: {exc}")
    words = json.loads((out / "voice.words.json").read_text()) if (out / "voice.words.json").exists() else None
    ok = quality_gate(out, words)
    engine = (out / "voice.engine").read_text().strip() if (out / "voice.engine").exists() else "unknown"
    checks = {"studio_qc": "PASS" if ok else "FAIL", "voice": engine, "style": meta.get("style")}
    if not ok or engine != "edge-tts":
        raise SystemExit(f"[prerender] {raw['id']}: checks failed, nothing stored: {checks}")
    return readystore.store(raw, out, "creative", checks)


def render_documentary(path: Path):
    from studio.publish_ready import usable
    from . import readystore
    doc = json.loads(path.read_text())
    r = subprocess.run([sys.executable, "-m", "studio.realdoc", str(path)], cwd=ROOT)
    out = ROOT / "output" / doc["id"]
    ok, why = usable(doc, out) if out.exists() else (False, "no output")
    print(f"[prerender] {doc['id']}: {why}")
    if r.returncode or not ok:
        raise SystemExit(f"[prerender] {doc['id']}: not stored ({why})")
    return readystore.store(doc, out, "documentary", {"documentary_qc": why})


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--kinds", default="short,creative,documentary,doc-short")
    m = sub.add_parser("failures")
    m.add_argument("found_dir")
    r = sub.add_parser("render")
    r.add_argument("kind", choices=["short", "creative", "documentary", "doc-short"])
    r.add_argument("path")
    a = ap.parse_args()
    if a.cmd == "plan":
        kinds = set(a.kinds.split(","))
        items = [i for i in plan(a.limit * 3) if i["kind"] in kinds][:a.limit]
        print(json.dumps(items))
        return
    if a.cmd == "failures":
        stored = [f.stem for f in (ROOT / "content/ready").glob("*.json")]
        db = merge_failures(a.found_dir, stored)
        print(f"[prerender] {len(db)} items with failed preparations; "
              f"{sum(v['count'] >= MAX_TRIES for v in db.values())} left to the slot render")
        return
    path = ROOT / a.path
    try:
        rec = (render_documentary(path) if a.kind == "documentary" else
               render_creative(path) if a.kind == "creative" else render_short(path, a.kind))
    except BaseException as exc:          # keep the reason for the report, then fail the job
        FAIL_DIR.mkdir(parents=True, exist_ok=True)
        (FAIL_DIR / f"{path.stem}.fail.json").write_text(json.dumps({
            "id": path.stem, "kind": a.kind, "reason": str(exc) or type(exc).__name__,
            "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "run": os.environ.get("GITHUB_RUN_ID")}))
        raise
    print(f"[prerender] stored {rec['id']} ({rec['bytes'] / 1e6:.1f} MB) checks={json.dumps(rec['checks'])}")


if __name__ == "__main__":
    main()
