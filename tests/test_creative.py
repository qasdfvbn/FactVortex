"""Creative engine: visual specs, style selection, frames (never black or still), slot routing
with fallback to the real-footage Short, and the 3 real + 2 creative accounting."""
import datetime as dt
import glob
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
UTC = dt.timezone.utc
SC = {"shorts_utc": ["00:40", "02:40", "04:40", "12:40", "15:40"],
      "creative": {"enabled": True, "activate_at": "2026-12-14T04:40Z", "slots_utc": ["04:40", "12:40"]}}


def _script(**kw):
    s = {"id": "c900-test", "title": "Test", "beats": [
        {"text": "One two three four five six.", "keyword": "ONE", "visual": {"type": "number", "value": 18, "unit": "min"}},
        {"text": "Seven eight nine ten eleven.", "keyword": "TWO",
         "visual": {"type": "compare", "unit": "m", "items": [{"label": "A", "value": 10}, {"label": "B", "value": 3}]}},
        {"text": "Twelve thirteen fourteen fifteen.", "keyword": "THREE",
         "visual": {"type": "scale", "unit": "km", "items": [{"label": "Big", "size": 1000}, {"label": "Small", "size": 10}]}},
        {"text": "Sixteen seventeen eighteen nineteen.", "keyword": "FOUR",
         "visual": {"type": "layers", "unit": "km", "items": [{"label": "Out", "thickness": 3}, {"label": "In", "thickness": 1}]}},
        {"text": "Twenty twenty-one twenty-two.", "keyword": "FIVE",
         "visual": {"type": "sweep", "unit": "m", "range": 5, "items": [{"label": "X", "distance": 3}]}},
    ]}
    s.update(kw)
    return s


def test_check_visuals_catches_bad_specs():
    from studio.creative import check_visuals
    assert check_visuals(_script()) == []
    bad = _script()
    bad["beats"][1]["visual"]["items"] = [{"label": "A"}]
    bad["beats"][0]["visual"] = {"type": "nonsense"}
    probs = check_visuals(bad)
    assert any("unknown visual" in p for p in probs) and any("compare" in p for p in probs)


def test_style_selector_respects_script_and_varies():
    from studio.creative import STYLES, select_style
    assert select_style(_script(style="radar")) == "radar"
    s = _script()
    first = select_style(s)
    assert first in STYLES
    assert select_style(s, recent=[first, "whiteboard"]) != first


@pytest.mark.parametrize("style", ["whiteboard", "chalkboard", "cutaway", "radar", "scale", "investigation"])
def test_frames_are_never_black_or_still(style):
    pytest.importorskip("skia")
    from PIL import Image
    from studio.creative import Film
    s = _script()
    words, t = [], 0.0
    for b in s["beats"]:
        for w in b["text"].split():
            words.append({"word": w, "start": t, "end": t + 0.3})
            t += 0.32
    film = Film(s, words, t + 0.5, style)
    small = lambda a: np.asarray(Image.fromarray(a).convert("L").resize((108, 192)), np.float32)
    still = 0
    times = np.arange(0.1, t, 0.25)
    prev = None
    for x in times:
        f = small(film.frame(float(x)))
        assert f.mean() > 15, f"{style}: frame at {x:.2f}s is (near) black"
        if prev is not None and np.abs(f - prev).mean() < 0.6:
            still += 1
        prev = f
    assert still / (len(times) - 1) < 0.15, f"{style}: {still} still intervals"   # studio QC limit


def test_creative_slots_follow_activation_and_times():
    from yt.creative_slots import is_creative, slot_is_creative
    at = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=UTC)
    assert not is_creative(at("2026-12-13T04:40"), SC)          # before activation: no backfill
    assert is_creative(at("2026-12-14T04:40"), SC)
    assert is_creative(at("2026-12-20T12:40"), SC)
    assert not is_creative(at("2026-12-20T00:40"), SC)          # real slots stay real
    assert not is_creative(at("2026-12-20T15:40"), SC)
    assert not is_creative(at("2026-12-20T12:40"), {"creative": {"enabled": False}})
    assert slot_is_creative("2026-12-15T04:40:00Z", SC)
    assert not slot_is_creative("", SC) and not slot_is_creative("garbage", SC)


def test_month_split_is_three_real_two_creative():
    from growth import inventory
    now = dt.datetime(2026, 12, 14, 0, 0, tzinfo=UTC)
    kinds = [k for t, k in inventory.slots(30, now, dict(SC, documentary_days=[]))
             if k in ("short", "creative")]
    assert kinds.count("creative") == 60 and kinds.count("short") == 90


def test_run_falls_back_to_real_when_creative_fails(monkeypatch):
    from yt import creative_slots, run
    p = ROOT / "content/creative" / "c900-x.json"
    monkeypatch.setattr(creative_slots, "queue", lambda: [(p, {"id": "c900-x"})])
    monkeypatch.setattr(run, "is_repeat", lambda path: False)

    def boom(path):
        raise RuntimeError("renderer crashed")
    monkeypatch.setattr(run, "make_creative", boom)
    assert run.run_creative(["youtube"], True, True, False) is False   # the real Short takes the slot
    monkeypatch.setattr(creative_slots, "queue", lambda: [])
    assert run.run_creative(["youtube"], True, True, False) is False


def test_run_keeps_fallback_voice_out(monkeypatch, tmp_path):
    from yt import creative_slots, run
    out = tmp_path / "out"
    out.mkdir()
    (out / "voice.engine").write_text("espeak-ng")
    monkeypatch.setattr(creative_slots, "queue", lambda: [(tmp_path / "c.json", {"id": "c"})])
    monkeypatch.setattr(run, "is_repeat", lambda path: False)
    monkeypatch.setattr(run, "make_creative", lambda path: (out, {"title": "t"}))
    monkeypatch.setattr(run, "quality_gate", lambda out, words=None: True)
    published = []
    monkeypatch.setattr(run, "publish", lambda *a, **k: published.append(a) or True)
    assert run.run_creative(["youtube"], True, True, False) is False
    assert not published


def test_creative_turn_reads_slot(monkeypatch):
    from yt import run
    monkeypatch.setenv("SLOT_AT", "2030-01-01T00:40:00Z")
    assert run.creative_turn() is False                       # 00:40 is a real-footage slot
    monkeypatch.setenv("CREATIVE", "0")
    monkeypatch.setenv("SLOT_AT", "2030-01-01T04:40:00Z")
    assert run.creative_turn() is False                       # switch off


def test_all_creative_scripts_are_valid_and_styled():
    from growth import content_qc
    from studio.creative import STYLES, check_visuals
    files = sorted(glob.glob(str(ROOT / "content/creative/*.json")))
    assert len(files) >= 60
    ids = set()
    for f in files:
        s = json.loads(Path(f).read_text())
        assert s["id"] == Path(f).stem and s["id"] not in ids
        ids.add(s["id"])
        assert check_visuals(s) == [], s["id"]
        assert content_qc.check(s)["ok"], s["id"]
        assert s.get("style") in STYLES, s["id"]
        assert s.get("sources") and s.get("description")


def test_batch_counts_creative_separately(tmp_path, monkeypatch):
    from growth import inventory as inv
    root = tmp_path
    for d in ("content/done", "content/ready", "content/doc_shorts"):
        (root / d).mkdir(parents=True)
    (root / "content/batch.json").write_text(json.dumps({
        "start": "2026-12-14T00:00:00Z", "end": "2027-01-13T00:00:00Z",
        "targets": {"short": 90, "creative": 60, "documentary": 15, "doc-short": 45}, "documentaries": []}))
    (root / "content/done/c001-a.json").write_text(json.dumps(
        {"id": "c001-a", "format": "creative", "published_at": "2026-12-14T04:40:00Z"}))
    (root / "content/done/170-b.json").write_text(json.dumps(
        {"id": "170-b", "format": "real", "published_at": "2026-12-14T00:40:00Z"}))
    monkeypatch.setattr(inv, "ROOT", root)
    monkeypatch.setattr(inv, "DONE", root / "content/done")
    monkeypatch.setattr(inv, "READY", root / "content/ready")
    monkeypatch.setattr(inv, "DOCSHORTS", root / "content/doc_shorts")
    b = inv.batch({"items": []})
    assert b["done"]["creative"] == 1 and b["done"]["short"] == 1
