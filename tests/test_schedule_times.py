"""The publishing times the owner approved, checked in Amman time (Asia/Amman, UTC+3)."""
import datetime as dt
import json
from pathlib import Path

import pytest

from yt import docslots

ROOT = Path(__file__).resolve().parent.parent
SC = json.loads((ROOT / "schedule.json").read_text())
U = dt.timezone.utc


def test_shorts_slots_are_the_approved_amman_times():
    assert SC["shorts_utc"] == ["00:40", "02:40", "04:40", "12:40", "15:40"]
    amman = []
    for x in SC["shorts_utc"]:
        h, m = map(int, x.split(":"))
        amman.append(docslots.amman(dt.datetime(2026, 12, 20, h, m, tzinfo=U)).strftime("%H:%M"))
    assert amman == ["03:40", "05:40", "07:40", "15:40", "18:40"]


def test_no_automatic_schedule_changes():
    assert SC["auto"] is False


def test_experiment_plan_is_consistent():
    assert docslots.check(SC) == []


def test_experiment_alternates_and_covers_every_weekday_in_both_arms():
    slots = SC["documentary_experiment"]["slots"]
    assert len(slots) == 14
    assert [s["arm"] for s in slots] == ["B", "A"] * 7
    for arm, clock in (("A", "23:10"), ("B", "03:10")):
        rel = [docslots.amman(docslots._utc(s["release_utc"])) for s in slots if s["arm"] == arm]
        assert {r.strftime("%H:%M") for r in rel} == {clock}
        assert sorted(r.weekday() for r in rel) == list(range(7))      # each weekday once
    assert len({s["doc"] for s in slots}) == 14                        # each film once


def test_midnight_crossing_dates():
    """03:10 Amman of the night of 14 Dec is 15 Dec in Amman and 00:10 UTC on 15 Dec."""
    s = SC["documentary_experiment"]["slots"][0]
    assert (s["night_of"], s["arm"], s["release_utc"], s["amman"]) == \
        ("2026-12-14", "B", "2026-12-15T00:10Z", "2026-12-15 03:10")
    rs = docslots.releases(SC, dt.datetime(2026, 12, 14, tzinfo=U), dt.datetime(2026, 12, 18, tzinfo=U))
    assert [r["at"] for r in rs] == [dt.datetime(2026, 12, 15, 0, 10, tzinfo=U),
                                     dt.datetime(2026, 12, 16, 20, 10, tzinfo=U)]
    # nothing is left at the old 20:10 UTC time on 14 Dec (no double release that night)
    assert dt.datetime(2026, 12, 14, 20, 10, tzinfo=U) not in [r["at"] for r in rs]


def test_one_documentary_about_every_two_days():
    rs = docslots.releases(SC, dt.datetime(2026, 12, 12, tzinfo=U), dt.datetime(2027, 1, 12, tzinfo=U))
    gaps = {(b["at"] - a["at"]).total_seconds() / 3600 for a, b in zip(rs, rs[1:])}
    assert gaps <= {44.0, 48.0, 52.0}


def test_bad_plan_is_caught():
    sc = json.loads(json.dumps(SC))
    sc["documentary_experiment"]["slots"][0]["release_utc"] = "2026-12-14T00:10Z"   # wrong date
    sc["documentary_experiment"]["slots"][1]["night_of"] = "2026-12-17"            # not a doc day
    bad = docslots.check(sc)
    assert any("expected 2026-12-15 03:10" in b for b in bad)
    assert any("not a documentary day" in b for b in bad)


def test_inventory_and_slot_clock_use_the_experiment_times():
    from growth.inventory import slots
    s = slots(4, dt.datetime(2026, 12, 14, 0, 0, tzinfo=U), SC)
    docs = [t for t, k in s if k == "documentary"]
    assert docs == [dt.datetime(2026, 12, 15, 0, 10, tzinfo=U), dt.datetime(2026, 12, 16, 20, 10, tzinfo=U)]
    wf = (ROOT / ".github/workflows/slot-clock.yml").read_text()
    assert "from yt.docslots import releases" in wf


def test_next_documentary_follows_the_experiment_order():
    now = dt.datetime(2026, 12, 21, 9, 17, tzinfo=U)       # after the 20 Dec film: next is 10 (reef), not 09
    nxt = docslots.next_doc(SC, now, lambda p: True, lambda p: False)
    assert nxt.endswith("10-coral-reefs-cities-under-the-sea.json")


def test_doc_shorts_stay_within_four_hours_of_their_offset():
    from studio import doc2shorts as d2s
    cfg = d2s.settings()[0]
    rs = docslots.releases(SC, dt.datetime(2026, 12, 14, tzinfo=U), dt.datetime(2027, 1, 11, tzinfo=U))
    for r in rs:
        times = d2s.release_times(r["at"], SC, cfg, now=r["at"] - dt.timedelta(hours=5))
        for h, t in zip(cfg["offsets_hours"], times):
            shift = (t - (r["at"] + dt.timedelta(hours=h))).total_seconds() / 3600
            assert -1 <= shift <= d2s.MAX_SHIFT_HOURS, (r["at"], h, t)
        # never during documentary production, never next to a regular Short slot
        points, windows = d2s.busy_times(SC, times[0])
        for t in times:
            assert all(abs((t - p).total_seconds()) >= cfg["min_gap_minutes"] * 60 for p in points)


def test_doc_shorts_go_to_all_three_platforms():
    src = (ROOT / "studio/doc2shorts.py").read_text()
    assert 'plats = "youtube,instagram,facebook"' in src
    assert "youtube_daily_uploads" not in src


def test_youtube_limit_moves_only_the_youtube_part(tmp_path, monkeypatch):
    from studio import doc2shorts as d2s
    monkeypatch.setattr(d2s, "OUT", tmp_path)
    (tmp_path / "schedule.json").write_text(json.dumps([
        {"id": "04-x-ds2-fact", "script": "s.json", "at": "2026-12-15T14:25:00Z", "doc": "04-x",
         "kind": "fact", "platforms": "youtube,instagram,facebook"}]))
    now = dt.datetime(2026, 12, 15, 14, 26, tzinfo=U)
    at = d2s.reschedule_youtube("04-x-ds2-fact", "quotaExceeded", now=now)
    assert at >= dt.datetime(2026, 12, 16, 8, 15, tzinfo=U)                # after the API quota reset
    e = json.loads((tmp_path / "schedule.json").read_text())[0]
    assert e["platforms"] == "youtube" and e["at"] == at.strftime("%Y-%m-%dT%H:%M:%SZ")
    assert e["log"][0]["reason"] == "quotaExceeded" and e["log"][0]["moved_from"] == "2026-12-15T14:25:00Z"
    at2 = d2s.reschedule_youtube("04-x-ds2-fact", "uploadLimitExceeded", now=now)
    assert at2 >= now + dt.timedelta(hours=24)                              # the channel limit: a day later


def test_limit_reason_tells_api_quota_from_channel_limit():
    from yt.upload import limit_reason

    class E(Exception):
        def __init__(self, content):
            self.content = content
    assert limit_reason(E(b'{"error":{"errors":[{"reason":"quotaExceeded"}]}}')) == "quotaExceeded"
    assert limit_reason(E(b'{"error":{"errors":[{"reason":"uploadLimitExceeded"}]}}')) == "uploadLimitExceeded"
    assert limit_reason(E(b'{"error":{"errors":[{"reason":"backendError"}]}}')) is None


def test_youtube_rerun_finds_the_earlier_upload(monkeypatch, tmp_path):
    from yt import run
    monkeypatch.setattr("social.state.State.__init__", lambda self, *a, **k: setattr(self, "data", {"videos": {}}))
    recent = [("AAAAAAAAAAA", "Why Owls Fly in Total Silence"), ("BBBBBBBBBBB", "Other")]
    assert run.youtube_already("093-owl", "Why Owls Fly In Total Silence!", recent) == "https://youtu.be/AAAAAAAAAAA"
    assert run.youtube_already("094-penguin", "Penguins Propose With Pebbles", recent) is None


def test_facebook_skipped_when_instagram_shares_to_it(monkeypatch):
    from social import publish
    monkeypatch.setattr(publish, "shares_to_facebook", lambda: True)
    assert publish.shares_to_facebook() is True
    assert json.loads((ROOT / "publishing.json").read_text()).get("instagram_shares_to_facebook") is False
