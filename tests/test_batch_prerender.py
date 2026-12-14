"""Delivery batch counts and the limited retries of the month preparation."""
import datetime as dt
import json

U = dt.timezone.utc


def test_failures_are_counted_and_cleared(tmp_path, monkeypatch):
    from yt import prerender as pr
    monkeypatch.setattr(pr, "FAILURES", tmp_path / "f.json")
    monkeypatch.setattr(pr, "ROOT", tmp_path)
    (tmp_path / "content/queue").mkdir(parents=True); (tmp_path / "content/queue/x.json").write_text("{}")
    found = tmp_path / "found"; (found / "a").mkdir(parents=True)
    (found / "a/x.fail.json").write_text(json.dumps({"id": "x", "reason": "duration 9.5s outside 18-45 s"}))
    for _ in range(3):
        db = pr.merge_failures(found, [])
    assert db["x"]["count"] == 3 and "duration" in db["x"]["reason"]
    assert pr.merge_failures(tmp_path / "none", ["x"]) == {}          # stored since: removed


def test_plan_skips_items_that_used_their_tries(tmp_path, monkeypatch):
    from yt import prerender as pr, readystore
    from growth import inventory
    q = tmp_path / "q.json"
    item = {"id": "011-butterflies-taste-feet", "kind": "short", "status": "Script Ready",
            "at": dt.datetime(2026, 12, 14, 0, 40, tzinfo=U)}
    monkeypatch.setattr(inventory, "build", lambda days, now=None: {"items": [item]})
    monkeypatch.setattr(readystore, "is_ready", lambda s: False)
    monkeypatch.setattr(pr, "FAILURES", q)
    # its own queue folder: the real 011 was published on 14 Dec and left content/queue
    (tmp_path / "content/queue").mkdir(parents=True)
    (tmp_path / "content/queue/011-butterflies-taste-feet.json").write_text("{}")
    monkeypatch.setattr(pr, "ROOT", tmp_path)
    q.write_text(json.dumps({"011-butterflies-taste-feet": {"count": 1}}))
    assert [i["id"] for i in pr.plan(5)] == ["011-butterflies-taste-feet"]
    q.write_text(json.dumps({"011-butterflies-taste-feet": {"count": pr.MAX_TRIES}}))
    assert pr.plan(5) == []


def test_batch_counts_ready_and_published(tmp_path, monkeypatch):
    from growth import inventory as inv
    root = tmp_path
    (root / "content/done").mkdir(parents=True); (root / "content/ready").mkdir()
    (root / "content/doc_shorts/05-planets").mkdir(parents=True)
    (root / "content/batch.json").write_text(json.dumps({
        "start": "2026-12-14T00:00:00Z", "end": "2027-01-13T00:00:00Z",
        "targets": {"short": 150, "documentary": 15, "doc-short": 45}, "documentaries": ["05-planets"]}))
    monkeypatch.setattr(inv, "ROOT", root); monkeypatch.setattr(inv, "DONE", root / "content/done")
    monkeypatch.setattr(inv, "READY", root / "content/ready")
    monkeypatch.setattr(inv, "DOCSHORTS", root / "content/doc_shorts")
    (root / "content/done/011-a.json").write_text(json.dumps({"id": "011-a", "published_at": "2026-12-14T00:41:00Z"}))
    (root / "content/done/010-b.json").write_text(json.dumps({"id": "010-b", "published_at": "2026-12-13T15:41:00Z"}))
    (root / "content/ready/012-c.json").write_text(json.dumps({"id": "012-c", "artifact": True}))
    for n in ("d05-1-moment-planets", "d05-2-fact-planets", "d05-3-teaser-planets"):
        (root / f"content/doc_shorts/05-planets/{n}.json").write_text("{}")
    (root / "content/ready/d05-1-moment-planets.json").write_text(json.dumps({"artifact": True}))
    at = lambda h: dt.datetime(2026, 12, 14, h, 40, tzinfo=U)
    items = [{"at": at(2), "kind": "short", "id": "012-c", "status": "Ready to Publish"},
             {"at": at(4), "kind": "short", "id": "013-d", "status": "Script Ready"},
             {"at": dt.datetime(2027, 1, 13, 0, 40, tzinfo=U), "kind": "short", "id": "x", "status": "Ready to Publish"},
             {"at": at(5), "kind": "documentary", "id": "05-planets", "status": "Script Ready"}]
    b = inv.batch({"items": items})
    assert b["done"] == {"short": 2, "documentary": 0, "doc-short": 1}    # 011 published + 012 stored; 010 before start
    assert b["remaining"] == {"short": 148, "documentary": 15, "doc-short": 44}
    assert "013-d" in b["not_ready"]["short"] and "x" not in b["not_ready"]["short"]


def test_failure_of_a_renamed_script_is_dropped(tmp_path, monkeypatch):
    """d05-2-teaser was renamed d05-2-fact (stored); its old failure must not stay in MONTH_READINESS."""
    from yt import prerender as pr
    monkeypatch.setattr(pr, "FAILURES", tmp_path / "f.json")
    monkeypatch.setattr(pr, "ROOT", tmp_path)
    (tmp_path / "content/doc_shorts/05-planets").mkdir(parents=True)
    (tmp_path / "content/doc_shorts/05-planets/d05-1-moment.json").write_text("{}")
    (tmp_path / "f.json").write_text(json.dumps({"d05-2-teaser": {"count": 1}, "d05-1-moment": {"count": 1}}))
    db = pr.merge_failures(tmp_path / "none", [])
    assert list(db) == ["d05-1-moment"]
