"""Validate every cinematic kit script: shot groups match narration sentences, scenes exist,
labels reference anchors the scene sets (by rendering each shot once).

    python -m studio.kit.check [files...]
"""
import json
import sys
from pathlib import Path

from ..storyboard import sentences, shot_groups
from . import load_all

ROOT = Path(__file__).resolve().parents[2]


def check(path):
    sc = json.loads(Path(path).read_text())
    if "shots" not in sc:
        return []
    errs = []
    sents = [s for s in sentences(sc["narration"]) if not s.lower().startswith("follow")]
    g = shot_groups(sc["shots"])
    if len(g) != len(sents):
        errs.append(f"{len(g)} shot groups for {len(sents)} sentences")
    scenes = load_all()
    from .director import KitDirector
    for k, spec in enumerate(sc["shots"]):
        if spec["scene"] not in scenes:
            errs.append(f"shot {k}: unknown scene {spec['scene']}")
    if errs:
        return errs
    shots = [{"start": i * 4.0, "end": (i + 1) * 4.0, "spec": s} for i, s in enumerate(sc["shots"])]
    d = KitDirector({"shots": shots, "duration": len(shots) * 4.0}, [{"word": "x", "start": 0, "end": 0.1}])
    for k, spec in enumerate(sc["shots"]):
        _, anchors = d.render_shot(k, k * 4.0 + 2.0)
        for lab in spec.get("labels", []):
            if isinstance(lab["at"], str) and lab["at"] not in anchors:
                errs.append(f"shot {k}: label anchor '{lab['at']}' not set by {spec['scene']}")
    for key in ("title", "description", "sources", "tags", "thumbnail_text"):
        if not sc.get(key):
            errs.append(f"missing {key}")
    return errs


def main():
    files = sys.argv[1:] or sorted(str(p) for p in (ROOT / "content/cinematic").glob("*.json"))
    bad = 0
    for f in files:
        e = check(f)
        print(("OK   " if not e else "FAIL ") + Path(f).name + ("" if not e else ": " + "; ".join(e)))
        bad += bool(e)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
