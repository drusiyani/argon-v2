"""Batch 209 (analysis/BATCH209_PREREG.md): QuantLab on opens that break out of the night, on other markets. python analysis/xfer2.py run <market> -> /tmp/xfer2/<market>.json | combine -> analysis/batch209.json. Dukascopy one-minute bid bars from DK_DIR (Actions only)."""
import os, sys, json, collections, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import xfer as x1
from zoneinfo import ZoneInfo
SYD, HKG = ZoneInfo('Australia/Sydney'), ZoneInfo('Asia/Hong_Kong'); NYZ, LON, BER, TOK = x1.NYZ, x1.LON, x1.BER, x1.TOK; OUT = '/tmp/xfer2'
# market: (file symbol, time zone, open in local minutes, all-in cost in bp, price tick)
M = {'DAX': ('deuidxeur', BER, 540, 1.3, .5), 'FTSE': ('gbridxgbp', LON, 480, 1.6, .5), 'Nikkei': ('jpnidxjpy', TOK, 540, 2.8, 1.0), 'ASX': ('ausidxaud', SYD, 600, 2.1, .5), 'HangSeng': ('hkgidxhkd', HKG, 570, 3.3, 1.0), 'gold': ('xauusd', NYZ, 500, 2.1, .05), 'silver': ('xagusd', NYZ, 500, 4.3, .005), 'oil': ('lightcmdusd', NYZ, 540, 4.3, .01),
     'EURUSD': ('eurusd', LON, 480, .9, .00001), 'GBPUSD': ('gbpusd', LON, 480, 1.0, .00001), 'USDJPY': ('usdjpy', LON, 480, .9, .001), 'Dow': ('usa30idxusd', NYZ, 570, 1.3, 1.0), 'Russell': ('ussc2000idxusd', NYZ, 570, 2.3, .1)}
READ = ('Dow', 'Russell'); PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021'), '2021-26': ('2021', '2027'), '2015-26': ('2015-09', '2027')}
def load(k, c):
    """research/common's caches for market k on the shifted clock - all minutes this time (the night needs them), Sunday evenings included as in the futures' files."""
    sym, tz, op, _, tick = M[k]; x1.MKT[k] = (sym, tz, op, 0.0, tick); shift = 570 - op; T, O, H, L, C, mins, days, wd = [], [], [], [], [], [], [], []; off = {}; name = {}; D = collections.defaultdict(list); base = dt.date(1970, 1, 1).toordinal()
    for t, o, h, l, cl, _ in x1.minutes(k):
        hr = t // 3600
        if hr not in off: off[hr] = int(dt.datetime.fromtimestamp(t, x1.UTC).astimezone(tz).utcoffset().total_seconds())
        loc = t + off[hr] + shift * 60; m = loc % 86400 // 60; od = base + loc // 86400
        if od not in name: x = dt.date.fromordinal(od); name[od] = (x.isoformat(), x.weekday())
        d, w = name[od]
        if w == 5 or (w == 6 and m < 1080): continue
        T.append(t); O.append(o); H.append(h); L.append(l); C.append(cl); mins.append(m); days.append(d); wd.append(w)
        if 570 <= m < 960: D[d].append((m, o, h, l, cl, 1.0))
    out = {d: v for d, v in D.items() if len(v) >= 300 and v[0][0] == 570}
    c._P[k] = (T, O, H, L, C, len(T), mins, days, wd); c._NB[k] = (out, set()); c._ROLL[k] = set(); c.SL[k] = tick; c.COST[k] = 0.0
    cnt = collections.Counter(d for d, m in zip(days, mins) if 570 <= m < 960); med = sorted(v for v in cnt.values() if v > 300); c._BAD[k] = {d for d, n in cnt.items() if med and 300 < n < .9 * med[len(med) // 2]}   # (Hong Kong has a lunch break: 330 minutes are a full day there)
    return len(T), len(out)
def run(k):
    os.environ['ARGON_FULL'] = '1'; import common as c, ql_look as q
    bars, sess = load(k, c); days, TK = q.load(k); N = q.night(k); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days if r['d'] in N]; base = q.wf({v: [(r, w) for r in D0 for w in [q.walk(r, 0.0, *o)] if w] for v, o in enumerate(q.OLD)})[0]; rows = []
    for r, w in base: z = N[r['d']]; far = ((r['cl'] - z['hi']) if r['side'] == 1 else (z['lo'] - r['cl'])) / r['datr']; rows.append((r['d'], r['side'], round(w[0] / r['entry'] * 1e4, 3), round(far, 4), round(r['datr'] / r['entry'] * 1e4, 1), w[1], w[3]))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(rows=rows, bars=bars, sessions=sess, years=dict(sorted(collections.Counter(d[:4] for d in c._NB[k][0]).items()))), open(f'{OUT}/{k}.json', 'w')); print(k, 'minutes', bars, 'sessions', sess, 'trades', len(rows), 'on breakouts', sum(r[3] > 0 for r in rows), flush=True)
def st(v):
    v = np.array(v, float); n = len(v)
    return dict(n=n) if n < 20 else dict(n=n, mean=round(float(v.mean()), 3), t=round(float(v.mean() / v.std() * n ** .5), 2), won=round(100 * float((v > 0).mean()), 1), total=round(float(v.sum()), 1))
def combine():
    J = {k: json.load(open(f'{OUT}/{k}.json')) for k in M if os.path.exists(f'{OUT}/{k}.json')}; T = {}; dec = {}; inp = lambda d, p: PER[p][0] <= d < PER[p][1]
    for k, j in J.items():
        co = M[k][3]; T[k] = {g: {p: st([r[2] - x * co for r in j['rows'] if inp(r[0], p) and f(r)]) for p in PER} for g, f, x in (('breakout', lambda r: r[3] > 0, 1), ('breakout at 1.5x cost', lambda r: r[3] > 0, 1.5), ('the other days', lambda r: r[3] <= 0, 1), ('0.05 beyond', lambda r: r[3] > .05, 1), ('0.05 short', lambda r: r[3] > -.05, 1), ('long', lambda r: r[3] > 0 and r[1] == 1, 1), ('short', lambda r: r[3] > 0 and r[1] == -1, 1))}
    eleven = [k for k in J if k not in READ]; unit = lambda r, k, x=1: (r[2] - x * M[k][3]) / r[4]      # in average daily ranges
    B = {g: {p: st([unit(r, k) for k in eleven for r in J[k]['rows'] if inp(r[0], p) and f(r)]) for p in PER} for g, f in (('breakout', lambda r: r[3] > 0), ('the other days', lambda r: r[3] <= 0))}; m = lambda g, p: B[g][p].get('mean', -9)
    day = collections.defaultdict(float)
    for k in eleven:
        for r in J[k]['rows']:
            if inp(r[0], '2015-26') and r[3] > 0: day[r[0]] += unit(r, k)
    v = np.array(list(day.values())); tday = float(v.mean() / v.std() * len(v) ** .5) if len(v) else 0.0; holds = bool(m('breakout', '2015-20') > 0 and m('breakout', '2021-26') > 0 and all(m('breakout', p) > m('the other days', p) for p in ('2015-20', '2021-26')) and tday >= 2)
    for k in J:
        g = T[k]; e = ('2015-20', '2021-26'); o = dict(both_eras=all(g['breakout'][p].get('mean', -9) > 0 for p in e), dearer=all(g['breakout at 1.5x cost'][p].get('mean', -9) > 0 for p in e), t=g['breakout']['2015-26'].get('t', -9) >= (2.0 if holds else 2.6), enough=all(g['breakout'][p]['n'] >= 60 for p in e)); dec[k] = dict(o, passed=all(o.values()) and k not in READ)
    json.dump(dict(prereg='analysis/BATCH209_PREREG.md', missing=[k for k in M if k not in J], markets=T, together=B, together_t_by_day=round(tday, 2), idea_holds=holds, decision=dec, passed=[k for k, o in dec.items() if o['passed']], sessions={k: j['years'] for k, j in J.items()}), open(f'{A}/batch209.json', 'w'), indent=1)
    print('IDEA HOLDS', holds, 't by day', round(tday, 2), {g: {p: (x.get('mean'), x.get('t')) for p, x in B[g].items()} for g in B}); print('PASSED', [k for k, o in dec.items() if o['passed']])
    for k in T: print(f'{k:9}', ' | '.join(f"{p} {T[k]['breakout'][p].get('mean')} (t{T[k]['breakout'][p].get('t')} n{T[k]['breakout'][p]['n']}) v {T[k]['the other days'][p].get('mean')}" for p in PER))
if __name__ == '__main__': run(sys.argv[2]) if sys.argv[1] == 'run' else combine()
