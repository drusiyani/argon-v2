"""Timetable for the prop account's jobs, used by .github/workflows/prop-alarm.yml (a chain like the desk's alarm.yml:
GitHub's scheduler fires this repo's schedule: runs late or not at all since 21 Nov 2026, so the prop workflows have no
cron of their own - this chain starts them with workflow_dispatch). Stateless: each run works the next job out from
the clock. Every job here is DRY or read-only until Dru switches real orders on (that is a separate, explicit change).

Prints: <seconds to wait> <workflow file or "-"> [gh -f arguments]
"""
import os, sys, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
from run_days import trading, half_day
NY, UTC = ZoneInfo('America/New_York'), dt.timezone.utc
HOP = 345 * 60
LIVE_FROM = '2026-12-17'    # ISO date: from this day on (UTC date for Gotobi, New York date for the rest) the jobs place REAL orders.
                    # None = everything dry. Set only on Dru's explicit go (he said Thursday 17 Dec, if Wednesday's dry run is clean).
def live(day): return LIVE_FROM is not None and day >= dt.date.fromisoformat(LIVE_FROM)

def jobs_on(day):
    """(time, workflow, args) for one calendar day; times are built in the zone each job is defined in."""
    out = []
    at = lambda hm, tz: dt.datetime.combine(day, dt.time.fromisoformat(hm), tz).astimezone(UTC)
    L = live(day)
    if day.weekday() < 5: out.append((at('00:40', UTC), 'prop-gotobi.yml', '-f mode=trade' if L else ''))   # exits at once on non-Gotobi days
    if trading(day) and not half_day(day):
        out.append((at('08:00', NY), 'prop-rules.yml', '-f dry=no' if L else ''))          # waits for 09:31 NY itself
    if trading(day):
        out.append((at('12:20' if half_day(day) else '14:00', NY), 'prop.yml', f'-f mode={"trade" if L else "dry"} -f timed=yes'))   # waits for its window
    if day.weekday() in (6, 0, 1, 2, 3):                                                   # just after server (Athens) midnight:
        out.append((at('22:05', UTC), 'prop.yml', '-f mode=guard'))                       # stamp the day's loss reference
    return out

def next_job(now):
    c = [j for k in range(-1, 8) for j in jobs_on((now + dt.timedelta(days=k)).date()) if j[0] > now]
    return min(c, key=lambda j: j[0]) if c else None

if __name__ == '__main__':
    now = dt.datetime.now(UTC); t, wf, args = next_job(now); wait = (t - now).total_seconds()
    print(f'{int(wait)} {wf} {args}'.rstrip() if wait <= HOP else f'{HOP} -')
