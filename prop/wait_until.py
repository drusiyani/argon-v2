"""Wait until a clock time (default New York), then exit: python prop/wait_until.py 08:25 [America/New_York].
Exits at once if the time has passed today. Used only to time the read-only spreads samples around the rules loops."""
import sys, time, datetime as dt
from zoneinfo import ZoneInfo
if __name__ == '__main__':
    hh, mm = map(int, sys.argv[1].split(':')); tz = ZoneInfo(sys.argv[2] if len(sys.argv) > 2 else 'America/New_York')
    while True:
        n = dt.datetime.now(tz)
        if n.hour * 60 + n.minute >= hh * 60 + mm: break
        time.sleep(20)
