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


def plan(limit=20, now=None):
    from growth import inventory
    from . import readystore
    inv = inventory.build(days=30, now=now)
    out = []
    for i in inv["items"]:
        if i["status"] in ("Published", "Missing", "Failed") or not i.get("id"):
            continue
        if i["kind"] == "short":
            path = ROOT / "content/queue" / f"{i['id']}.json"
        elif i["kind"] == "documentary":
            path = ROOT / "content/documentaries" / f"{i['id']}.json"
        else:
            hit = sorted((ROOT / "content/doc_shorts").glob(f"*/{i['id']}.json"))
            path = hit[0] if hit else None
        if not path or not path.exists():
            continue
        if readystore.is_ready(json.loads(path.read_text())):
            continue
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
    return readystore.store(raw, out, kind, checks)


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
    p.add_argument("--kinds", default="short,documentary,doc-short")
    r = sub.add_parser("render")
    r.add_argument("kind", choices=["short", "documentary", "doc-short"])
    r.add_argument("path")
    a = ap.parse_args()
    if a.cmd == "plan":
        kinds = set(a.kinds.split(","))
        items = [i for i in plan(a.limit * 3) if i["kind"] in kinds][:a.limit]
        print(json.dumps(items))
        return
    path = ROOT / a.path
    rec = render_documentary(path) if a.kind == "documentary" else render_short(path, a.kind)
    print(f"[prerender] stored {rec['id']} ({rec['bytes'] / 1e6:.1f} MB) checks={json.dumps(rec['checks'])}")


if __name__ == "__main__":
    main()
