"""The frame check's decision rule (the CLIP model itself is tested in shotcheck-test.yml)."""
from yt import shotcheck


def _fake(monkeypatch, frames):
    monkeypatch.setattr(shotcheck, "load", lambda: None)
    it = iter(frames)
    monkeypatch.setattr(shotcheck, "frame_scores", lambda img, subject: next(it))


def test_every_frame_must_show_the_animal(monkeypatch):
    _fake(monkeypatch, [{"a crocodile": 0.41, "a fish": 0.2}, {"a crocodile": 0.13, "a fish": 0.37},
                        {"a crocodile": 0.83}])
    ok, note = shotcheck.check([1, 2, 3], "crocodile")
    assert ok is False and "fish" in note


def test_clean_clip_passes(monkeypatch):
    _fake(monkeypatch, [{"a cheetah": 0.5, "a leopard": 0.3}] * 3)
    assert shotcheck.check([1, 2, 3], "cheetah")[0] is True


def test_unavailable_model_never_blocks(monkeypatch):
    def boom():
        raise OSError("offline")
    monkeypatch.setattr(shotcheck, "load", boom)
    ok, note = shotcheck.check([1], "lion")
    assert ok is None and "unavailable" in note


def test_only_animals_are_checked():
    from yt.realmedia import checkable_subject
    assert checkable_subject("cheetah hunting") == "cheetah"
    assert checkable_subject("lions feeding") == "lion"
    assert checkable_subject("volcano eruption") is None
    assert checkable_subject("nasa:jupiter") is None


def test_generic_label_inside_the_name_does_not_compete():
    from yt import shotcheck
    labels = shotcheck.labels_for("bottlenose dolphin")
    assert "a bottlenose dolphin" in labels and "a dolphin" not in labels and "a shark" in labels
    assert "a bird" not in shotcheck.labels_for("peregrine falcon")
    assert "a dolphin" in shotcheck.labels_for("cheetah")
