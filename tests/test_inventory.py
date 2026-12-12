import datetime as dt

from growth import inventory


def test_thirty_days_of_slots():
    now = dt.datetime(2026, 12, 13, 0, 0, tzinfo=dt.timezone.utc)
    inv = inventory.build(30, now)
    kinds = [i["kind"] for i in inv["items"]]
    assert kinds.count("short") == 150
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
