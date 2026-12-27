"""Timetable for the prop account's jobs, used by .github/workflows/prop-alarm.yml (a chain like the desk's alarm.yml:
GitHub's scheduler fires this repo's schedule: runs late or not at all since 21 Nov 2026, so the prop workflows have no
cron of their own - this chain starts them with workflow_dispatch). Stateless: each run works the next job out from
the clock. Every job here is DRY or read-only until Dru switches real orders on (that is a separate, explicit change).

Prints: <seconds to wait> <key: time|workflow file> <workflow file or "-"> [gh -f arguments]
Argument: the key of the job the last link started. 25 Dec 2026: a link that starts late (GitHub had no machine for some minutes) used to skip
whatever fell into the gap; now it starts what is at most CATCH minutes old at once.
"""
import os, sys, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
from run_days import trading, half_day
NY, UTC = ZoneInfo('America/New_York'), dt.timezone.utc
HOP = 345 * 60; CATCH = 8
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
    if trading(day) and not half_day(day) and switched_on('sixoclock.py'):                 # six o'clock New York (prop/sixoclock.py): in at 06:00, over at 07:30
        out.append((at('05:45', NY), 'prop-six.yml', '-f mode=trade' if L else ''))
    if trading(day):
        out.append((at('12:20' if half_day(day) else '14:00', NY), 'prop.yml', f'-f mode={"trade" if L else "dry"} -f timed=yes'))   # waits for its window
    if day.weekday() in (6, 0, 1, 2, 3):                                                   # just after server (Athens) midnight:
        out.append((at('22:05', UTC), 'prop.yml', '-f mode=guard'))                       # stamp the day's loss reference
    for t in flow_minutes(day):                                                            # ten minutes before each currency minute outside the session
        out.append((t - dt.timedelta(minutes=10), 'prop-flows.yml', f'-f until={(t + dt.timedelta(minutes=12)):%H:%M}'))
    return out

def switched_on(name):
    """ON = True in a program of this folder? (read from its text, so that this file needs nothing installed)"""
    import re
    try: return bool(re.search(r"^ON = True\b", open(os.path.join(HERE, name)).read(), re.M))
    except OSError: return False
def flow_minutes(day):
    """Currency tickets (prop/flows.py): the flow minutes outside the rules session, as [UTC time]. Nothing while they are switched off."""
    import json, re
    try: on = re.search(r"^MODE = '(\w+)'", open(os.path.join(HERE, 'flows.py')).read(), re.M).group(1) in ('watch', 'trade'); T = json.load(open(os.path.join(HERE, 'flow_minutes.json'))) if on else {}
    except Exception: return []
    Z = {'NY': NY, 'London': ZoneInfo('Europe/London'), 'Tokyo': ZoneInfo('Asia/Tokyo')}; out = set()
    for k in (-1, 0, 1):
        d = day + dt.timedelta(days=k)
        if d.weekday() >= 5: continue
        for q in [T.get(str(d.year), {}).get('fx', [])]:                                  # gold is off (flows.GOLD)
            for clock, hm, _ in q:
                t = dt.datetime.combine(d, dt.time.fromisoformat(hm), Z[clock]).astimezone(UTC); n = t.astimezone(NY); session = trading(n.date()) and not half_day(n.date()) and dt.time(8, 15) <= n.time() <= dt.time(16, 3)
                thin = (t.month, t.day) in ((12, 25), (12, 26), (1, 1)) or ((t.month, t.day) in ((12, 24), (12, 31)) and t.hour >= 17)      # as in flows.thin
                if t.date() == day and not session and not thin and not dt.time(16, 45) <= n.time() < dt.time(19, 0): out.add(t)
    return sorted(out)

def key(j): return f'{j[0]:%Y-%m-%dT%H:%M}|{j[1]}'
def next_job(now, after=None):
    """The next job after `now`; with the key of the last one started also those since then that nobody started, up to CATCH minutes old."""
    lo = (now, chr(127))
    try: t, wf = after.split('|'); t = dt.datetime.fromisoformat(t).replace(tzinfo=UTC); lo = min(lo, max((t, wf), (now - dt.timedelta(minutes=CATCH), '')))
    except (AttributeError, ValueError): pass
    c = [j for k in range(-1, 8) for j in jobs_on((now + dt.timedelta(days=k)).date()) if (j[0], j[1]) > lo]
    return min(c, key=lambda j: j[:2]) if c else None

if __name__ == '__main__':
    now = dt.datetime.now(UTC); j = next_job(now, sys.argv[1] if len(sys.argv) > 1 else None); wait = max(0, (j[0] - now).total_seconds())
    print(f'{int(wait)} {key(j)} {j[1]} {j[2]}'.rstrip() if wait <= HOP else f'{HOP} {now + dt.timedelta(seconds=HOP):%Y-%m-%dT%H:%M}|~ -')
