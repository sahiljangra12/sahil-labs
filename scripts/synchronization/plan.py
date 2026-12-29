"""Decides what a scheduled run does, by the date in New York. Prints tasks=... for GitHub Actions."""
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
WEEK = {0: "weekly-directory", 2: "corrections", 4: "quality", 6: "health-report"}
def plan(asked, cron, when):
    if asked: return ["morning"] if asked == "morning" else ["site", asked]
    d = when.astimezone(ZoneInfo("America/New_York"))
    if cron.startswith("41 4"): return ["morning"]
    return ["site", "evening"] + ([WEEK[d.weekday()]] if d.weekday() in WEEK else []) + (["monthly"] if d.day == 1 else [])
if __name__ == "__main__": print("tasks=" + " ".join(plan(sys.argv[1], sys.argv[2], datetime.now(ZoneInfo("UTC")))))
