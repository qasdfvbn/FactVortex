"""tools/save_state.sh must save even when another job changed the generated reports at the same
moment (the prerender run of 13 Dec failed: MONTH_READINESS.md stayed unstaged and every retry
stopped at "cannot pull with rebase")."""
import json, os, shutil, subprocess, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAKE_INV = '''import uuid, pathlib
for f in ("CONTENT_CALENDAR.md", "MONTH_READINESS.md", "content/inventory.json"):
    pathlib.Path(f).write_text(uuid.uuid4().hex + "\\n")
'''
FAKE_SYNC = '''import sys, json
a, b, out = sys.argv[1:4]
m = json.load(open(b)); m["videos"].update(json.load(open(a))["videos"]); json.dump(m, open(out, "w"))
'''


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def clone(origin, dest):
    git(dest.parent, "clone", "-q", str(origin), dest.name)
    git(dest, "config", "user.name", "t"); git(dest, "config", "user.email", "t@t")


def test_save_survives_concurrent_report_changes(tmp_path):
    seed = tmp_path / "seed"; seed.mkdir()
    git(seed, "init", "-q", "-b", "main")
    git(seed, "config", "user.name", "t"); git(seed, "config", "user.email", "t@t")
    for d in ("growth", "yt", "content", "tools"):
        (seed / d).mkdir()
    (seed / "growth/__init__.py").write_text(""); (seed / "yt/__init__.py").write_text("")
    (seed / "growth/inventory.py").write_text(FAKE_INV)
    (seed / "yt/sync_state.py").write_text(FAKE_SYNC)
    shutil.copy(ROOT / "tools/save_state.sh", seed / "tools/save_state.sh")
    (seed / "content/publish_state.json").write_text('{"videos": {}}')
    for f in ("CONTENT_CALENDAR.md", "MONTH_READINESS.md", "content/inventory.json"):
        (seed / f).write_text("base\n")
    git(seed, "add", "-A"); git(seed, "commit", "-qm", "seed")
    origin = tmp_path / "origin.git"
    git(tmp_path, "clone", "-q", "--bare", str(seed), str(origin))

    job = tmp_path / "job"; clone(origin, job)          # the prerender job checks out main
    other = tmp_path / "other"; clone(origin, other)    # meanwhile another save lands on main
    (other / "content/publish_state.json").write_text(json.dumps({"videos": {"a": {"youtube": "x"}}}))
    for f in ("CONTENT_CALENDAR.md", "MONTH_READINESS.md", "content/inventory.json"):
        (other / f).write_text("other " + uuid.uuid4().hex + "\n")
    git(other, "add", "-A"); git(other, "commit", "-qm", "other"); git(other, "push", "-q")

    (job / "content/new.json").write_text("{}")
    (job / "content/publish_state.json").write_text(json.dumps({"videos": {"b": {"youtube": "y"}}}))
    env = dict(os.environ, PYTHONPATH=str(job))
    r = subprocess.run(["bash", "tools/save_state.sh", "job save"], cwd=job, env=env,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    check = tmp_path / "check"; clone(origin, check)
    assert (check / "content/new.json").exists()
    state = json.loads((check / "content/publish_state.json").read_text())["videos"]
    assert set(state) == {"a", "b"}                     # both records kept
    assert "<<<<<<<" not in (check / "MONTH_READINESS.md").read_text()
