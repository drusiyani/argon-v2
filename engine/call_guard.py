"""Helper for .github/workflows/call-guard.yml, the backup path to the morning call.

  python engine/call_guard.py wait    -> prints seconds to sleep until 9:12 New York, or "skip" (weekend, holiday, too late)
  python engine/call_guard.py needed  -> exit 0 if the guard should make the call, exit 1 if not

The guard stays out of the desk's way: it does nothing if today's call is already saved, or if the desk has saved
something in the last 12 minutes (then the desk is alive inside the 8:45-9:25 window and makes the call itself).
"""
import os, sys, json, subprocess, datetime as dt
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'engine'))
from calendar_us import HOLIDAYS
NY = ZoneInfo('America/New_York'); OUT = os.path.join(ROOT, 'data', 'daytype.jsonl')
AT, LAST = dt.time(9, 12), dt.time(9, 20)       # check at 9:12; no point starting after 9:20 (cutoff is 9:25)


def call_day(d): return d.weekday() < 5 and d.isoformat() not in HOLIDAYS


def done_today(today):
    if not os.path.exists(OUT): return False
    for ln in open(OUT):
        try:
            if json.loads(ln).get('date') == today.isoformat(): return True
        except Exception: pass
    return False


def desk_alive(minutes=12):
    """True if the newest 'desk:' commit is under `minutes` old."""
    try:
        out = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%ct', '--grep=^desk:'], capture_output=True, text=True).stdout.strip()
        return bool(out) and dt.datetime.now(dt.timezone.utc).timestamp() - int(out) < minutes * 60
    except Exception: return False


if __name__ == '__main__':
    now = dt.datetime.now(NY); today = now.date()
    if sys.argv[1:] == ['wait']:
        if not call_day(today) or now.time() > LAST: print('skip')
        else: print(max(0, int((dt.datetime.combine(today, AT, NY) - now).total_seconds())))
    elif sys.argv[1:] == ['needed']:
        if not call_day(today) or now.time() > LAST: sys.exit(1)
        if done_today(today): print('already saved today'); sys.exit(1)
        if desk_alive(): print('desk is running'); sys.exit(1)
        sys.exit(0)
    else: print(__doc__); sys.exit(2)
