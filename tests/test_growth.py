"""Phase 1 tests: encrypted store, snapshot scheduling, collection, insight fallbacks."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from growth import collect, store
from growth.meta_source import insights
from social.graph import Graph

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)


def test_encrypt_roundtrip_and_wrong_key():
    blob = store.encrypt({"a": 1, "retention": [[0, 1]]}, "correct horse battery")
    assert "retention" not in json.dumps(blob)
    assert store.decrypt(blob, "correct horse battery") == {"a": 1, "retention": [[0, 1]]}
    with pytest.raises(Exception):
        store.decrypt(blob, "wrong passphrase!!")


def test_store_without_key_keeps_public_only(tmp_path):
    s = store.Store(tmp_path, passphrase="")
    s.save({"videos": {"x": {"views": 5, "retention": [1], "geography": [2]}}, "channel": []})
    data = json.loads((tmp_path / "analytics-public.json").read_text())
    assert data["videos"]["x"] == {"views": 5}
    assert not (tmp_path / "analytics.enc").exists()


def test_store_with_key_is_encrypted(tmp_path):
    s = store.Store(tmp_path, passphrase="a long enough key")
    s.save({"videos": {"x": {"views": 5, "geography": ["US"]}}})
    raw = (tmp_path / "analytics.enc").read_text()
    assert "geography" not in raw and "videos" not in raw
    assert s.load()["videos"]["x"]["geography"] == ["US"]


def pr(hours_ago, taken=()):
    return {"published_at": collect.iso(NOW - timedelta(hours=hours_ago)), "post_id": "p",
            "snapshots": [{"label": l} for l in taken]}


def test_due_labels():
    assert collect.due(pr(0.5), NOW) == (None, [])
    assert collect.due(pr(1.2), NOW) == ("1h", [])
    assert collect.due(pr(7, ["1h"]), NOW) == ("6h", [])
    assert collect.due(pr(30, ["1h"]), NOW) == ("24h", ["6h"])        # late run: 6h is missed, not invented
    assert collect.due(pr(200, ["1h", "6h", "24h", "48h", "7d"]), NOW) == (None, [])


def test_collect_records_real_age_and_unavailable():
    db = {"videos": {"v": {"platforms": {"instagram": pr(25, ["1h", "6h"])}}}, "channel": []}
    src = {"instagram": lambda p, r: ({"likes": 3}, {"saves": "permission code 10: needs instagram_manage_insights"})}
    n = collect.collect(db, src, NOW, log=lambda *a: None)
    snap = db["videos"]["v"]["platforms"]["instagram"]["snapshots"][-1]
    assert n == 1 and snap["label"] == "24h" and snap["age_h"] == 25.0
    assert snap["metrics"] == {"likes": 3} and "saves" in snap["unavailable"]
    assert collect.collect(db, src, NOW, log=lambda *a: None) == 0      # nothing due twice


def test_source_error_is_recorded_not_invented():
    db = {"videos": {"v": {"platforms": {"facebook": pr(2)}}}, "channel": []}
    def boom(p, r):
        raise RuntimeError("api down")
    collect.collect(db, {"facebook": boom}, NOW, log=lambda *a: None)
    snap = db["videos"]["v"]["platforms"]["facebook"]["snapshots"][-1]
    assert snap["metrics"] == {} and "api down" in snap["unavailable"]["error"]


def test_register_from_publish_state(tmp_path):
    st = tmp_path / "s.json"
    st.write_text(json.dumps({"videos": {"004-honey-never-spoils": {"title": "Honey", "platforms": {
        "instagram": {"status": "published", "post_id": "1", "url": "u", "updated": "2026-12-11T20:55:12Z"},
        "facebook": {"status": "failed"}}}}}))
    db = collect.register(store.empty(), st)
    rec = db["videos"]["004-honey-never-spoils"]
    assert list(rec["platforms"]) == ["instagram"] and rec["features"]["cinematic"]
    assert rec["features"]["hook"].startswith("Archaeologists")


def fake_graph(handler):
    def transport(method, url, headers, body, timeout):
        status, data = handler(url)
        return status, json.dumps(data).encode()
    return Graph(token="EAAx" + "y" * 30, transport=transport, sleep=lambda s: None)


def test_insights_permission_error_marks_all_unavailable():
    g = fake_graph(lambda url: (400, {"error": {"code": 10, "message": "needs instagram_manage_insights"}}))
    got, miss = insights(g, "1/insights", ["reach", "saved"])
    assert got == {} and set(miss) == {"reach", "saved"} and "manage_insights" in miss["reach"]


def test_insights_bad_metric_falls_back_one_by_one():
    def h(url):
        if "reach%2Csaved" in url or "reach,saved" in url:
            return 400, {"error": {"code": 100, "message": "invalid metric saved"}}
        if "metric=reach" in url:
            return 200, {"data": [{"name": "reach", "values": [{"value": 42}]}]}
        return 400, {"error": {"code": 100, "message": "invalid metric"}}
    got, miss = insights(fake_graph(h), "1/insights", ["reach", "saved"])
    assert got == {"reach": 42} and "saved" in miss
