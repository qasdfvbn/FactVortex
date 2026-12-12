from datetime import datetime, timedelta, timezone

from growth import timing

NOW = datetime(2026, 12, 30, tzinfo=timezone.utc)


def db(per_slot):
    vids = {}
    i = 0
    for slot, views in per_slot.items():
        for v in views:
            h, m = map(int, slot.split(":"))
            pub = (NOW - timedelta(days=2 + i % 9)).replace(hour=h, minute=m + 5)
            vids[f"v{i}"] = {"platforms": {"youtube": {"published_at": pub.isoformat(),
                             "snapshots": [{"label": "24h", "metrics": {"views": v}}]}}}
            i += 1
    return {"videos": vids}


def test_no_change_on_small_sample():
    s = dict(timing.DEFAULT, changes=[])
    new, why = timing.decide(db({"00:40": [900, 500], "12:40": [5]}), s, NOW)
    assert new is s and "غير كافية" in why


def test_moves_weakest_slot_with_enough_evidence():
    s = dict(timing.DEFAULT, changes=[])
    data = db({"00:40": [800] * 5, "12:40": [10] * 5, "15:40": [400] * 5, "18:40": [300] * 5, "21:40": [350] * 5})
    new, why = timing.decide(data, s, NOW)
    assert "12:40" not in new["shorts_utc"] and len(new["shorts_utc"]) == 5 and new["changes"][-1]["from"] == "12:40"
    # at most one change per week
    again, why2 = timing.decide(data, new, NOW + timedelta(days=2))
    assert again is new and "أسبوع" in why2


def test_slot_mapping_tolerates_upload_delay():
    rows = timing.table(db({"00:40": [1]}))
    assert rows[0]["slot"] == "00:40"
