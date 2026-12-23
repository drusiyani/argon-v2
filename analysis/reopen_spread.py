"""Read-only (main session, 23 Dec): what does the Nasdaq CFD's spread look like when the market reopens at 18:00 New York? Needed before a core
that steps out over the break (batch 150) could ever go live. Quotes only, no orders. Appends one line to analysis/reopen_spread.jsonl."""
import os, sys, json, time, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'prop')); NY = ZoneInfo('America/New_York')
def main():
    import ctrader
    d = dt.datetime.now(NY).date(); at = lambda h, m, s=0: dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=NY)
    T = [at(17, 59, 30)] + [at(18, 0, 5) + dt.timedelta(seconds=30 * k) for k in range(41)] + [at(18, 30), at(18, 45), at(19, 0)]; out = dict(day=d.isoformat(), nas=[], spx=[]); c = None
    for t in T:
        s = (t - dt.datetime.now(NY)).total_seconds()
        if s < -5: continue
        while s > 0:
            time.sleep(min(s, 10)); s = (t - dt.datetime.now(NY)).total_seconds()
            if c is not None and s > 10:
                try: c.ping()
                except Exception: c = None
        for key, name in (('nas', 'NAS100'), ('spx', 'SP500')):
            try:
                if c is None: c = ctrader.connect_from_env(); sy = c.symbols()
                c.timeout = 8; b, a = c.quote(sy[name]); out[key].append([t.strftime('%H:%M:%S'), round(1e4 * (a - b) / ((a + b) / 2), 3)])
            except Exception as e:
                out[key].append([t.strftime('%H:%M:%S'), f'{type(e).__name__}: {e}'[:80]])
                if 'no quote' not in str(e): c = None
    with open(f'{A}/reopen_spread.jsonl', 'a') as f: f.write(json.dumps(out) + '\n')
    print(json.dumps(out))
if __name__ == '__main__': main()
