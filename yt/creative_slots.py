"""Which Short slots belong to the creative engine (studio/creative.py).

schedule.json:
  "creative": {"enabled": true, "activate_at": "2026-12-14T04:40Z", "slots_utc": ["04:40", "12:40"]}

From activate_at on, a Short slot whose UTC time is in slots_utc takes the next script from
content/creative/; every other slot stays a real-footage Short. Nothing is backfilled: slots
before activate_at are untouched. If the creative engine cannot deliver (no script, render or
QC failure), the slot falls back to the real-footage Short, so a slot is never left empty.
"""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CREATIVE = ROOT / "content" / "creative"
DONE = ROOT / "content" / "done"


def _parse(s):
    t = dt.datetime.fromisoformat(str(s).strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def config(sc=None):
    if sc is None:
        try:
            sc = json.loads((ROOT / "schedule.json").read_text())
        except (OSError, ValueError):
            return {}
    return sc.get("creative") or {}


def is_creative(t, sc=None) -> bool:
    """True when the Short slot at UTC datetime t is a creative slot."""
    c = config(sc)
    if not c.get("enabled") or not c.get("activate_at"):
        return False
    try:
        if t < _parse(c["activate_at"]):
            return False
    except ValueError:
        return False
    return f"{t:%H:%M}" in c.get("slots_utc", [])


def slot_is_creative(slot_at: str, sc=None) -> bool:
    """Same, from the SLOT_AT string the slot clock passes to the job."""
    try:
        return is_creative(_parse(slot_at), sc)
    except (ValueError, TypeError):
        return False


def queue():
    """Creative scripts not yet published, in file order."""
    out = []
    for f in sorted(CREATIVE.glob("*.json")):
        if (DONE / f.name).exists():
            continue
        try:
            out.append((f, json.loads(f.read_text())))
        except ValueError:
            continue
    return out
