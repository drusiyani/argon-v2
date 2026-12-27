"""Batch 281, step 2: two of the clock book's habits on the account's OWN past prices (27 Dec 2026; read-only, no orders). From the broker's one-minute Nasdaq bars the signals exactly as a bot would have them: the night so far at 06:00 New York against its last 20 sessions (faded to 07:30), the push from 13:29 to 13:34 against twice its last 20 (followed to 14:19).
Then every signal day is walked through the account's own bid and ask ticks: bought at the ask / sold at the bid 0.3 to 60 seconds after the minute, out 0 to 5 seconds after the last one. How wide is the spread at those four moments, and what is left? Prints and saves returns only. Runs on the UK server. python analysis/openticks_clock.py [first day of the bars]"""
import os, sys, json, time, math, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'prop')]; import flowticks as F, openticks as OT
from openticks import NY, IN, OUT, idx, at
HAB = {'six o\'clock': dict(frm=None, to=(6, 0), out=(7, 30), sg=-1, th=1.), 'half past one': dict(frm=(13, 29), to=(13, 34), out=(14, 19), sg=1, th=2.)}
def close(v, m, back=15): return next((v[k][3] for k in range(m, m - back - 1, -1) if k in v), None)
def push(v, px, h):
    """the push a habit looks at, in bp; None if an end is missing"""
    b = close(v, idx(*h['to']) - 1); a = px if h['frm'] is None else next((v[k][0] for k in range(idx(*h['frm']), idx(*h['frm']) + 3) if k in v), None); return math.log(b / a) * 1e4 if a and b else None
def main(first):
    import ctrader as CT, goldticks as G; c = CT.connect_from_env(); s = F.Src(c); sid = c.symbols()['NAS100']; M = G.bars(c, sid, first); D = {}; t0 = time.time()
    for t, o, h, l, cl in M:
        x = dt.datetime.fromtimestamp(t, NY); m = x.hour * 60 + x.minute; d = x.date() + dt.timedelta(days=1) if m >= 1080 else x.date()
        if m >= 1080 or m < 1020: D.setdefault(d, {})[(m - 1080) % 1440] = (o, h, l, cl)
    days = sorted(d for d in D if d.weekday() < 5); full = {d for d in days if sum(idx(9, 30) <= k < idx(16, 0) for k in D[d]) > 300 and sum(k < idx(9, 28) for k in D[d]) > 600}; print('bars', len(M), 'sessions', len(days), 'full', len(full), days[0], days[-1]); px, H, R = None, {n: [] for n in HAB}, []; miss = 0
    for d in days:
        v = D[d]
        for n, h in HAB.items():
            p = push(v, px, h) if d in full else None; z = [abs(q) for q in H[n][-20:] if q is not None]; H[n].append(p); e, x = idx(*h['to']), idx(*h['out']) - 1
            if p is None or len(z) < 10 or not (e in v and close(v, x, 3)) or abs(p) < h['th'] * sum(z) / len(z): continue
            sd = h['sg'] * (1 if p > 0 else -1); R.append(dict(h=n, d=d.isoformat(), side=sd, push=round(p, 1), bars=round(sd * math.log(close(v, x, 3) / v[e][0]) * 1e4, 2)))
        y = [k for k in v if k < idx(16, 0)]
        if y and max(y) >= idx(12, 30): px = v[max(y)][3]
    order = sorted(R, key=lambda r: (r['h'] == "six o'clock", -int(r['d'].replace('-', ''))))     # the rare habit first, newest first
    for r in order:
        h = HAB[r['h']]; d = dt.date.fromisoformat(r['d']); a, b = at(d, *h['to']) * 1000, at(d, *h['out']) * 1000
        if miss > 15 or time.time() - t0 > 3000: break
        try: B, K = s.both(sid, a - 30_000, a + 62_000); B2, K2 = s.both(sid, b - 30_000, b + 6_000)
        except Exception as e: print('ticks', type(e).__name__); miss += 1; continue
        if min(len(B), len(K), len(B2), len(K2)) < 3: miss += 1; continue
        w = lambda BB, KK, t, off: {o: round(1e4 * (F.at(KK, t + int(o * 1000)) / F.at(BB, t + int(o * 1000)) - 1), 2) for o in off if F.at(KK, t + int(o * 1000)) and F.at(BB, t + int(o * 1000))}; r['spread_in'], r['spread_out'], r['paid'] = w(B, K, a, IN), w(B2, K2, b, OUT), {}
        for i in IN:
            for o in OUT:
                e, x = (F.at(K, a + int(i * 1000)), F.at(B2, b + int(o * 1000))) if r['side'] > 0 else (F.at(B, a + int(i * 1000)), F.at(K2, b + int(o * 1000)))
                if e and x: r['paid'][f'{i} / {o}'] = round(r['side'] * 1e4 * math.log(x / e), 2)
    med = lambda v: round(sorted(v)[len(v) // 2], 2) if v else None; worst = lambda v: round(sorted(v)[int(.9 * len(v))], 2) if v else None; out = {}
    for n in HAB:
        S = [r for r in R if r['h'] == n]; G_ = [r for r in S if r.get('paid')]; hy = lambda r: r['d'][:4] + ('a' if r['d'][5:7] < '07' else 'b'); o = out[n] = dict(signals=len(S), on_ticks=len(G_), first=S[0]['d'] if S else None, bars=F.tt([r['bars'] for r in S]), bars_on_ticks_days=F.tt([r['bars'] for r in G_]))
        o['spread in, s after (middle, worst tenth)'] = {i: (med([r['spread_in'][i] for r in G_ if i in r['spread_in']]), worst([r['spread_in'][i] for r in G_ if i in r['spread_in']])) for i in IN}; o['spread out'] = {i: (med([r['spread_out'][i] for r in G_ if i in r['spread_out']]), worst([r['spread_out'][i] for r in G_ if i in r['spread_out']])) for i in OUT}
        o['after the real spread, in s / out s'] = {f'{i} / {x}': F.tt([r['paid'][f'{i} / {x}'] for r in G_ if f'{i} / {x}' in r['paid']]) for i in IN for x in OUT}; o['by half year, 1 / 1'] = {q: F.tt([r['paid']['1 / 1'] for r in G_ if '1 / 1' in r['paid'] and hy(r) == q]) for q in sorted({hy(r) for r in G_})}; o['up / down, 1 / 1'] = [F.tt([r['paid']['1 / 1'] for r in G_ if '1 / 1' in r['paid'] and r['side'] == q]) for q in (1, -1)]; o['since 2 Nov 2026'] = [(r['d'], r['side'], r['push'], r['bars'], r.get('paid', {}).get('1 / 1')) for r in S if r['d'] >= '2026-11-02']; print('\n' + n); [print('  ', k, v) for k, v in o.items()]
    out['days'] = R; json.dump(out, open(f'{A}/openticks_clock.json', 'w'), indent=0); c.close(); print('minutes', round((time.time() - t0) / 60, 1), 'calls', s.n)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '2025-05-15')
