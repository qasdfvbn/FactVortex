import datetime as dt
import json

from yt import run
from yt.upload import release_time

U = dt.timezone.utc


def test_release_time_future_and_late():
    now = dt.datetime(2026, 12, 14, 16, 20, tzinfo=U)
    assert release_time("2026-12-14T20:10:00Z", now) == "2026-12-14T20:10:00.000Z"
    assert release_time("2026-12-14T16:30:00Z", now) is None     # under 15 min away: publish now
    assert release_time("2026-12-14T15:00:00Z", now) is None     # late render: publish now
    assert release_time("not a time", now) is None


def test_wait_for_slot(monkeypatch):
    slept = []
    monkeypatch.setenv("SLOT_AT", "2026-12-14T18:40:00Z")
    assert run.wait_for_slot(now=dt.datetime(2026, 12, 14, 18, 5, tzinfo=U), sleep=slept.append) == 2100
    assert slept == [2100]
    assert run.wait_for_slot(now=dt.datetime(2026, 12, 14, 18, 45, tzinfo=U), sleep=slept.append) == 0
    monkeypatch.delenv("SLOT_AT")
    assert run.wait_for_slot(sleep=slept.append) == 0


def test_ready_copy_rejected(tmp_path):
    from studio.publish_ready import usable
    doc = {"id": "04-x"}
    ok, why = usable(doc, tmp_path)
    assert not ok and "missing" in why
    for f in ("video.mp4", "meta.json", "thumbnail.png", "credits.json"):
        (tmp_path / f).write_text("x")
    (tmp_path / "qc.md").write_text("**Result: FAIL**")
    (tmp_path / "manifest.json").write_text(json.dumps({"id": "04-x", "voice_fallback_paragraphs": 0}))
    assert usable(doc, tmp_path) == (False, "QC report is not PASS")
    (tmp_path / "qc.md").write_text("**Result: PASS**")
    (tmp_path / "manifest.json").write_text(json.dumps({"id": "04-x", "voice_fallback_paragraphs": 2}))
    assert usable(doc, tmp_path)[1] == "narration used the robotic fallback voice"
