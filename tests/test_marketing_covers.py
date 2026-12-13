"""Marketing packages (proposal only, never applied) and the vertical cover."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _s(**kw):
    s = {"id": "c901-x", "title": "Every Rainbow Is Actually a Circle", "tags": ["physics", "light"],
         "beats": [{"text": "Every rainbow is a circle.", "keyword": "A"},
                   {"text": "Light bends at 42 degrees in each raindrop.", "keyword": "B"},
                   {"text": "So why an arc? The ground hides the rest. Follow for one strange fact a day.", "keyword": "C"}],
         "description": "Red light leaves raindrops at about 42 degrees.", "sources": ["Encyclopaedia Britannica, Rainbow"]}
    s.update(kw)
    return s


def test_package_keeps_original_and_is_not_applied():
    from growth.marketing import package
    p = package(_s())
    assert p["applied"] is False and p["pinned_comment"]["status"] == "pending"
    assert p["original"]["title"] == "Every Rainbow Is Actually a Circle"
    assert "instagram" in p["original"] and "facebook" in p["optimized"]
    assert 1 <= len(p["optimized"]["hashtags"]["instagram"]) <= 5
    assert "Britannica" in p["pinned_comment"]["text"]


def test_optimized_title_never_uses_fragments_or_clickbait():
    from growth.marketing import optimized_title
    # imperative fragment without a number: the original title stays
    s = _s(title="If Earth Were a Basketball, the Space Station Would Be Under a Centimetre Up and Fast",
           beats=[{"text": "Shrink Earth to a basketball. The station is close.", "keyword": "A"}])
    assert optimized_title(s) == s["title"]
    # a complete, sourced numeric hook may replace a vague title
    s = _s(title="The Hottest Place on Earth",
           beats=[{"text": "Death Valley once hit 56.7 degrees Celsius.", "keyword": "A"}],
           description="Death Valley reached 56.7 °C in 1913.")
    assert optimized_title(s) == "Death Valley once hit 56.7 degrees Celsius"
    # an unsourced number is never promoted into the title
    s["description"] = "Death Valley is very hot."
    assert optimized_title(s) == "The Hottest Place on Earth"


def test_qa_flags_clickbait_and_unsourced_numbers():
    from growth.marketing import qa
    checks = {c["check"]: c["ok"] for c in qa(_s(), "You Won't Believe 99 Rainbows", "x")}
    assert checks["no_clickbait"] is False and checks["numbers_sourced"] is False


def test_vertical_cover_is_readable(tmp_path):
    pytest.importorskip("PIL")
    import subprocess
    from studio.covers import vertical
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:d=3", "-pix_fmt",
                    "yuv420p", str(tmp_path / "video.mp4")], check=True)
    rep = vertical(tmp_path, {"thumbnail_text": ["SEEING", "WITH SOUND"]})
    assert rep["ok"], rep
    assert (tmp_path / "cover.png").exists() and json.loads((tmp_path / "cover.json").read_text())["thumb_offset_ms"] > 0
