"""Batch 268's opening line on the account's OWN past prices (26 Dec 2026; read-only, no orders). From the broker's one-minute Nasdaq bars: the night's move, the push from 09:00 to 09:27, how far the price travelled in the night, each over its last 20 sessions -> the forecast, exactly as a bot would have it at 09:28. Then every strong morning is walked through the account's own bid and ask ticks:
bought at the ask / sold at the bid 0.3 to 60 seconds after 09:28, out 0 to 5 seconds after 09:40. How wide is the spread at those two moments, and what is left? Prints and saves returns only. Runs on the UK server. python analysis/openticks.py [first day of the bars]"""
import os, sys, json, time, math, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'prop')]; import flowticks as F
NY = ZoneInfo('America/New_York'); IN, OUT = (0, .3, 1, 2, 5, 60), (0, 1, 2, 5)
idx = lambda h, m: (h * 60 + m - 1080) % 1440                                          # minutes since 18:00
def at(d, h, m): return int(dt.datetime.combine(d, dt.time(h, m), NY).timestamp())
def inputs(v, px):
    """v: {minutes since 18:00: (o, h, l, c)} of one session up to 09:27, px: the last 15:59 close -> night, push (bp), path (bp); None if an end is missing"""
    def edge(m, back=15): return next((v[k] for k in range(m, m - back - 1, -1) if k in v), None)
    a, b, s = edge(idx(8, 59)), edge(idx(9, 27)), next((v[k] for k in range(idx(9, 0), idx(9, 5)) if k in v), None)
    if not (a and b and s and px): return None
    last, w, prev = None, 0., None
    for m in range(0, idx(9, 25)):
        if m in v: last = v[m][3]
        if m % 5 == 4:
            if last is not None and prev is not None: w += abs(math.log(last / prev)) * 1e4
            prev = last
    return math.log(a[3] / px) * 1e4, math.log(b[3] / s[0]) * 1e4, w
def forecast(today, hist, W):
    """hist: the inputs of the last 20 sessions (None = no good data), oldest first"""
    h = [x for x in hist[-20:] if x]
    if len(h) < 10 or not today: return None
    m = [sum(abs(x[i]) for x in h) / len(h) for i in range(3)]; c = lambda x, k: max(-k, min(k, x)); z, p, v = c(today[0] / m[0], 4), c(today[1] / m[1], 4), c(math.log(max(today[2] / m[2], .05)), 1.5); return W[0] * z + W[1] * p + W[2] * z * v + W[3] * p * v
def main(first):
    import ctrader as CT, goldticks as G; J = json.load(open(f'{A}/batch268_line.json')); W, L = J['weights'], J['lines']; c = CT.connect_from_env(); s = F.Src(c); sid = c.symbols()['NAS100']; M = G.bars(c, sid, first); D = {}
    for t, o, h, l, cl in M:
        x = dt.datetime.fromtimestamp(t, NY); m = x.hour * 60 + x.minute; d = x.date() + dt.timedelta(days=1) if m >= 1080 else x.date()
        if m >= 1080 or m < 1020: D.setdefault(d, {})[(m - 1080) % 1440] = (o, h, l, cl)
    days = sorted(d for d in D if d.weekday() < 5); full = [d for d in days if sum(idx(9, 30) <= k < idx(16, 0) for k in D[d]) > 300 and sum(k < idx(9, 28) for k in D[d]) > 600]; print('bars', len(M), 'sessions', len(days), 'full', len(full), days[0], days[-1]); px, H, R = None, [], []; miss = 0; t0 = time.time()
    for d in days:
        v = D[d]; q = inputs({k: x for k, x in v.items() if k < idx(9, 28)}, px) if d in full else None; f = forecast(q, H, W)
        if f is not None and idx(9, 28) in v and idx(9, 39) in v: R.append(dict(d=d.isoformat(), f=round(f, 4), side=1 if f > 0 else -1, night=round(q[0], 1), push=round(q[1], 1), bars=round((1 if f > 0 else -1) * math.log(v[idx(9, 39)][3] / v[idx(9, 28)][0]) * 1e4, 2)))
        H.append(q); y = [k for k in v if k < idx(16, 0)]
        if y and max(y) >= idx(12, 30): px = v[max(y)][3]
    S = [r for r in R if abs(r['f']) >= L['third']]
    for r in sorted(S, key=lambda r: r['d'], reverse=True):
        d = dt.date.fromisoformat(r['d']); a, b = at(d, 9, 28) * 1000, at(d, 9, 40) * 1000
        if miss > 12 or time.time() - t0 > 2700: break
        try: B, K = s.both(sid, a - 30_000, a + 62_000); B2, K2 = s.both(sid, b - 30_000, b + 6_000)
        except Exception as e: print('ticks', type(e).__name__); miss += 1; continue
        if min(len(B), len(K), len(B2), len(K2)) < 3: miss += 1; continue
        r['spread_in'] = {o: round(1e4 * (F.at(K, a + int(o * 1000)) / F.at(B, a + int(o * 1000)) - 1), 2) for o in IN if F.at(K, a + int(o * 1000)) and F.at(B, a + int(o * 1000))}; r['spread_out'] = {o: round(1e4 * (F.at(K2, b + int(o * 1000)) / F.at(B2, b + int(o * 1000)) - 1), 2) for o in OUT if F.at(K2, b + int(o * 1000)) and F.at(B2, b + int(o * 1000))}; r['paid'] = {}
        for i in IN:
            for o in OUT:
                e, x = (F.at(K, a + int(i * 1000)), F.at(B2, b + int(o * 1000))) if r['side'] > 0 else (F.at(B, a + int(i * 1000)), F.at(K2, b + int(o * 1000)))
                if e and x: r['paid'][f'{i} / {o}'] = round(r['side'] * 1e4 * math.log(x / e), 2)
    G_ = [r for r in S if r.get('paid')]; med = lambda v: round(sorted(v)[len(v) // 2], 2) if v else None; worst = lambda v: round(sorted(v)[int(.9 * len(v))], 2) if v else None; out = dict(sessions=len(R), strong=len(S), on_ticks=len(G_), first=R[0]['d'] if R else None, every_day_bars=F.tt([r['bars'] for r in R]), strong_bars=F.tt([r['bars'] for r in S]), fifth_bars=F.tt([r['bars'] for r in R if abs(r['f']) >= L['fifth']]), strong_bars_on_ticks_days=F.tt([r['bars'] for r in G_]))
    out['spread at 09:28 + s (middle, worst tenth)'] = {o: (med([r['spread_in'][o] for r in G_ if o in r['spread_in']]), worst([r['spread_in'][o] for r in G_ if o in r['spread_in']])) for o in IN}; out['spread at 09:40 + s'] = {o: (med([r['spread_out'][o] for r in G_ if o in r['spread_out']]), worst([r['spread_out'][o] for r in G_ if o in r['spread_out']])) for o in OUT}
    out['after the real spread, in s / out s'] = {f'{i} / {o}': F.tt([r['paid'][f'{i} / {o}'] for r in G_ if f'{i} / {o}' in r['paid']]) for i in IN for o in OUT}; out['by half year, 1 / 1'] = {h: F.tt([r['paid']['1 / 1'] for r in G_ if '1 / 1' in r['paid'] and (r['d'][:4] + ('a' if r['d'][5:7] < '07' else 'b')) == h]) for h in sorted({r['d'][:4] + ('a' if r['d'][5:7] < '07' else 'b') for r in G_})}; out['since 2 Nov 2026'] = [(r['d'], r['side'], r['f'], r['bars'], r.get('paid', {}).get('1 / 1')) for r in S if r['d'] >= '2026-11-02']
    [print(k, v) for k, v in out.items()]; out['days'] = R; json.dump(out, open(f'{A}/openticks.json', 'w'), indent=0); c.close(); print('minutes', round((time.time() - t0) / 60, 1), 'calls', s.n)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '2025-05-15')
