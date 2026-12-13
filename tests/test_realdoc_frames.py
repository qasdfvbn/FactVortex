"""A clip that yields no frames must never put black on screen (documentary 05 QC, 13 Dec)."""
import numpy as np
import pytest

rd = pytest.importorskip("studio.realdoc")


class DeadClip:
    def __init__(self, *a): pass
    def next(self): return None
    def close(self): pass


def test_dead_clip_holds_previous_shot(tmp_path, monkeypatch):
    from PIL import Image
    p = tmp_path / "a.jpg"
    Image.new("RGB", (2400, 1400), (90, 120, 160)).save(p)
    monkeypatch.setattr(rd, "Clip", DeadClip)
    doc = rd.RealDoc.__new__(rd.RealDoc)
    doc.photos, doc.clips, doc.frames, doc.last_frame = {}, {}, {}, {}
    doc.shots = [{"start": 0.0, "end": 3.0, "media": {"kind": "photo", "path": str(p)}},
                 {"start": 3.0, "end": 4.3, "media": {"kind": "video", "path": str(tmp_path / "dead.mp4")}}]
    fr = doc._shot_frame(1, 3.5)
    assert fr.mean() > 40                       # the photo, not black
    assert doc.shots[1]["media"]["kind"] == "hold"
    assert doc._shot_frame(1, 4.0).mean() > 40
