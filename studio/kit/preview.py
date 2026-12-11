"""Contact sheet of a kit script without TTS: each shot gets 4 s; frames at chosen fractions.

    python -m studio.kit.preview content/cinematic/004-honey-never-spoils.json out.jpg [--at 0.2,0.8]
"""
import argparse
import json

import cv2
import numpy as np

from .director import KitDirector


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--at", default="0.5")
    ap.add_argument("--shots", default=None, help="comma list of shot indices")
    a = ap.parse_args()
    sc = json.loads(open(a.script).read())
    shots = [{"start": i * 4.0, "end": (i + 1) * 4.0, "spec": s, "narration": ""} for i, s in enumerate(sc["shots"])]
    sb = {"shots": shots, "duration": len(shots) * 4.0}
    words = [{"word": "preview", "start": 0.0, "end": 0.1}]
    d = KitDirector(sb, words)
    fr = [float(x) for x in a.at.split(",")]
    idx = [int(x) for x in a.shots.split(",")] if a.shots else range(len(shots))
    tiles = []
    for k in idx:
        for f in fr:
            t = k * 4.0 + f * 4.0
            img = d.frame(t, int(t * 30))[..., :3]
            img = cv2.resize(img, (360, 640))
            cv2.putText(img, f"{k}:{sc['shots'][k]['scene']}@{f}", (8, 630), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 0), 1)
            tiles.append(img)
    cols = min(len(tiles), 6)
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    cv2.imwrite(a.out, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(a.out)


if __name__ == "__main__":
    main()
