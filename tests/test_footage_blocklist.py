import json
from yt import realmedia as rm


def test_reviewed_out_clip_is_skipped(monkeypatch, tmp_path):
    (tmp_path / "content").mkdir()
    (tmp_path / "content" / "footage_blocklist.json").write_text(json.dumps(
        {"pixabay": {"111": "wrong animal"}, "urls": {"https://x/bad.jpg": "logo"}}))
    monkeypatch.setattr(rm, "ROOT", tmp_path)
    vid = {"url": "https://cdn/x.mp4", "height": 2160, "size": 5e6}
    hit = lambda i: {"id": i, "type": "film", "tags": "cheetah, wild cat, predator", "duration": 12,
                     "pageURL": f"https://pixabay.com/{i}", "user": "u", "videos": {"large": vid}}
    monkeypatch.setattr(rm, "_pixabay_search", lambda q, portrait=False: [hit(111), hit(222)])
    got = rm.pixabay("cheetah", portrait=True)
    assert [g["page"] for g in got] == ["https://pixabay.com/222"]
    assert rm._download({"url": "https://x/bad.jpg"}, tmp_path / "a.jpg") is False


def test_repo_blocklist_parses():
    ids, urls = rm.blocked_clips()
    assert "129988" in ids
