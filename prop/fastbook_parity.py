"""Proof that prop/fastbook.py gives exactly the trades the full official book gives, minute by minute, on past sessions.
For each day: the history is cut at 09:15 New York and the day's real 1-minute bars are fed in up to each test minute, once
to the old path (mirror/intraday.py, 300 days, what the bot has used since 12 Dec) and once to the fast one. Pass =
identical trades (ids, sides, prices, stops, sizes, open/closed, exits) and identical cost skips at every test minute.
Usage: python prop/fastbook_parity.py OUT.json DAY [DAY ...]      (needs the private data; prints no prices)"""
import os, sys, json, time, gzip, glob, shutil, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'engine')); sys.path.insert(0, os.path.join(ROOT, 'mirror'))
import fastbook as FB
MI = FB._mi(); MINS = (570, 574, 575, 579, 584, 599, 614, 629, 644, 689, 704, 719, 720, 779, 869, 929, 954)

def day_bars(sym, day):
    a = int(dt.datetime.combine(day, dt.time(9, 15), FB.NY).timestamp()); b = int(dt.datetime.combine(day, dt.time(16, 0), FB.NY).timestamp()); out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'databento', f'{sym}_*.csv.gz'))):
        with gzip.open(f, 'rt') as fh:
            for ln in fh:
                if ln[:10] != day.isoformat(): continue
                p = ln.split(','); t = int(dt.datetime.fromisoformat(p[0][:19]).replace(tzinfo=FB.UTC).timestamp())
                if a <= t < b: out[t] = (t, float(p[4]), float(p[5]), float(p[6]), float(p[7]), float(p[8] or 0))
    return [out[t] for t in sorted(out)]

def run(day):
    import live_view as LV
    cut = int(dt.datetime.combine(day, dt.time(9, 15), FB.NY).timestamp()); bars = {s: day_bars(s, day) for s in LV.YAHOO}; ev = []
    froot = MI.make_root(day, cut, keep=300); w = MI.Worker(froot); fb = FB.FastBook(None, ev.append); r = dict(day=day.isoformat(), minutes=0, trades=0, diffs=[])
    try:
        ok = fb.warm_up(day, cut); r['gate'] = ev[-1] if ev else None
        if not ok: r['diffs'].append(f'gate failed: {fb.why}'); return r
        tf = ts = 0.0
        for m in MINS:
            end = int(dt.datetime.combine(day, dt.time(m // 60, m % 60), FB.NY).timestamp()); feeds = {s: [b for b in v if b[0] <= end] for s, v in bars.items()}
            info = MI.write_feeds(froot, day, feeds); lr = info['NQ']['last_real']; lm = int(lr[11:13]) * 60 + int(lr[14:16])
            t0 = time.time(); full = w.ask(day, lm, 100000.0, timeout=900, ahead=1); tf += time.time() - t0
            t0 = time.time(); tr, sk, inf = fb.compute(day, end + 60, feeds=(feeds, {}, 0.0)); ts += time.time() - t0
            r['minutes'] += 1; r['trades'] = max(r['trades'], len(tr))
            if inf['last_min'] != lm or FB.norm_trades(tr) != FB.norm_trades(full['trades']) or sorted(sk) != sorted(full['skipped']):
                r['diffs'].append(dict(at=m, fast=[t['id'] for t in tr], full=[t['id'] for t in full['trades']]))
        r.update(full_s=round(tf / len(MINS), 2), fast_s=round(ts / len(MINS), 2)); return r
    finally: w.close(); shutil.rmtree(froot, ignore_errors=True); fb.close()

if __name__ == '__main__':
    out = []
    for d in sys.argv[2:]:
        try: r = run(dt.date.fromisoformat(d))
        except Exception as e: r = dict(day=d, diffs=[f'{type(e).__name__}: {e}'[:300]])
        out.append(r); print(json.dumps(r), flush=True); json.dump(out, open(sys.argv[1], 'w'), indent=1)
    bad = [r for r in out if r['diffs']]; print(f'{len(out) - len(bad)} of {len(out)} days identical, {sum(r.get("minutes", 0) for r in out)} minutes checked')
