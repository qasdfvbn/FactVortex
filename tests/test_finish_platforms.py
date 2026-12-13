import json

import pytest

from yt import run


@pytest.fixture
def setup(tmp_path, monkeypatch):
    done = tmp_path / "done"
    done.mkdir()
    script = tmp_path / "d01-2-fact-x.json"
    script.write_text(json.dumps({"id": "d01-2-fact-x", "title": "X"}))
    (done / script.name).write_text(script.read_text())
    monkeypatch.setattr(run, "DONE", done)
    state = tmp_path / "state.json"
    import social.state as ss
    monkeypatch.setattr(ss, "PATH", state)
    made = []

    def fake_make(path, require_real=True):
        made.append(path)
        raise SystemExit("rendered")
    monkeypatch.setattr(run, "make", fake_make)
    return script, state, made


def write_state(state, ig):
    state.write_text(json.dumps({"videos": {"d01-2-fact-x": {"platforms": {
        "youtube": {"status": "published"}, "facebook": {"status": "published"}, "instagram": {"status": ig}}}}}))


def test_published_script_with_youtube_is_never_redone(setup):
    script, state, made = setup
    write_state(state, "blocked")
    run.run_script(script, ["youtube", "instagram", "facebook"], True, True, False)
    assert made == []


def test_only_the_missing_platform_is_finished(setup):
    script, state, made = setup
    write_state(state, "blocked")
    assert run.missing_platforms("d01-2-fact-x", ["instagram", "facebook"]) == ["instagram"]
    with pytest.raises(SystemExit, match="rendered"):
        run.run_script(script, ["instagram", "facebook"], True, False, False)
    assert made == [script]


def test_nothing_left_means_nothing_done(setup):
    script, state, made = setup
    write_state(state, "published")
    run.run_script(script, ["instagram", "facebook"], True, False, False)
    assert made == []
