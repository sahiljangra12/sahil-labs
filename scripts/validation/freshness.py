"""Warns when a check has quietly stopped running. python -m scripts.validation.freshness"""
import sys
from datetime import date
from ..common import CONTENT, DATA, load
LIMIT = 45
def old(today=None):
    t = today or date.today(); f = {"division status": load(DATA / "snapshots/divisions.json")["checked"], "evidence record": load(DATA / "approved/evidence.json")["verified"], "calendar": load(CONTENT / "calendar/events.json")["checked"]}
    return [f"{k} was last confirmed {v}" for k, v in f.items() if (t - date.fromisoformat(v)).days > (LIMIT if k != "calendar" else 120)]
if __name__ == "__main__": o = old(); print("\n".join(o) or "All records are recent"); sys.exit(bool(o))
