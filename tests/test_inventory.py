import datetime as dt

from growth import inventory


def test_thirty_days_of_slots():
    now = dt.datetime(2026, 12, 13, 0, 0, tzinfo=dt.timezone.utc)
    inv = inventory.build(30, now)
    kinds = [i["kind"] for i in inv["items"]]
    # 13 Dec is before the creative activation (14 Dec 04:40 UTC): 5 real; then 3 real + 2 creative a day
    assert kinds.count("short") + kinds.count("creative") == 150
    assert kinds.count("creative") == 58
    assert kinds.count("documentary") == 15
    assert all(now - dt.timedelta(hours=2) <= i["at"] < now + dt.timedelta(days=30) for i in inv["items"])
    assert {i["status"] for i in inv["items"]} <= {"Planned", "Script Ready", "QC Passed", "Ready to Publish",
                                                  "Scheduled", "Published", "Failed", "Missing", "Rendering"}
    md = inventory.markdown(inv)
    assert "| Date (Jordan) |" in md and md.count("\n|") > 150


def test_no_script_used_twice():
    inv = inventory.build(30, dt.datetime(2026, 12, 13, tzinfo=dt.timezone.utc))
    ids = [i["id"] for i in inv["items"] if i.get("id")]
    assert len(ids) == len(set(ids))


def test_stages_never_claim_unmade_videos():
    from growth import inventory as inv
    items = [{"kind": "short", "status": "Script Ready"}, {"kind": "short", "status": "Published"},
             {"kind": "documentary", "status": "Ready to Publish"}, {"kind": "doc-short", "status": "Planned"},
             {"kind": "doc-short", "status": "Scheduled"}, {"kind": "short", "status": "Missing"}]
    st = inv.stages(items)
    assert st["short"]["script ready"] == 2 and st["short"]["published"] == 1 and st["short"]["missing"] == 1
    assert st["short"]["video produced"] == 1          # only the published one has a video
    assert st["documentary"]["video produced"] == 1 and st["documentary"]["passed review"] == 1
    assert st["doc-short"]["video produced"] == 0 and st["doc-short"]["planned only"] == 1
