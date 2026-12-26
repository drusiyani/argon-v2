"""Look 55 (26 Dec 2026, 2010-2020 only): what do the day's earlier tickets say about the next one? Every ticket of the Nasdaq rules (noise trend, ATR band, QuantLab's breakout days, expiry) in the order of the day: is it the first, did an earlier one lose or win already, is one still open the same way, and is that one ahead or behind? Then day rules a trader would use (stop after one loss, no second ticket next to a losing one, ...) on the day's total. The S&P 500's own tickets as a second look.
python analysis/look55.py"""
import os, sys, json, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, noisetrend as NTR, daytens as DT
c = Q.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('CONFIRM'); k = DT.k_of; PER = (('2010-15', '2010', '2015-09'), ('2015-20', '2015-09', '2021')) if c.DATA == 'lockbox2010' else (('2021-23', '2021', '2024'), ('2024-26', '2024', '2027'))
def st(v): v = np.asarray(v, float); return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 3), round(float(v.std()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def tickets(s):
    net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; L = [(t['date'], t['entry_min'], 1, 'trend', t['side'], net(t), t['exit_min'], t['entry'], t['risk_pts']) for t in NTR.trades(c, s) if t['cost'] <= .1]
    L += [(t['date'], t['entry_min'], 2, 'ATR', t['side'], net(t), t['exit_min'], t['entry'], t['risk_pts']) for t in c.atrband(s) if t['cost'] <= .1 and t['date'] not in c.FOMC]; L += [(t['date'], t['entry_min'], 3, 'expiry', t['side'], net(t), t['exit_min'], t['entry'], t['risk_pts']) for t in c.opex(s) if t['cost'] <= .1 and t['date'] not in c.FOMC]
    q, _ = Q.load(s); N = Q.night(s); six = {v: [(r, w) for r in q for w in [Q.walk(r, _, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, _p = Q.wf(six); L += [(r['d'], 575, 0, 'QuantLab', r['side'], w[0] / w[2] - (Q.COST + Q.SPREAD * r['entry']) / w[2], w[1], r['entry'], w[2]) for r, w in ql if r['d'] in N and (r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo'])]
    return sorted(L)
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; O = X['O']; L = tickets(s); D = collections.defaultdict(list); rows = []
        for t in L: D[t[0]].append(t)
        for d, T in D.items():
            i = pos.get(d)
            if i is None: continue
            for j, t in enumerate(T):
                e = t[1]; px = O[i, k(e)]; done = [p for p in T[:j] if p[6] < e]; live = [p for p in T[:j] if p[6] >= e]; op = lambda p: p[4] * (px - p[7]) / p[8]; same = [p for p in live if p[4] == t[4]]; oth = [p for p in live if p[4] != t[4]]; tot = sum(p[5] for p in done) + sum(op(p) for p in live)
                rows.append(dict(d=d, rule=t[3], R=t[5], first=j == 0, lost=any(p[5] < -.5 for p in done), lost_same=any(p[5] < -.5 and p[4] == t[4] for p in done), lost_other=any(p[5] < -.5 and p[4] != t[4] for p in done), won=any(p[5] > 0 for p in done), open_ahead=bool(same) and max(op(p) for p in same) > .5, open_behind=bool(same) and max(op(p) for p in same) <= 0, open_level=bool(same) and 0 < max(op(p) for p in same) <= .5, against_open=bool(oth), day=tot, two_losses=sum(p[5] < -.5 for p in done) >= 2))
        F = {'all': lambda r: True, 'first of the day': lambda r: r['first'], 'one lost already': lambda r: r['lost'], 'lost already, the same side': lambda r: r['lost_same'], 'lost already, the other side': lambda r: r['lost_other'], 'none lost, not the first': lambda r: not r['lost'] and not r['first'], 'one won already': lambda r: r['won'], 'one open the same way, over +0.5R': lambda r: r['open_ahead'], 'one open the same way, 0 to +0.5R': lambda r: r['open_level'], 'one open the same way, losing': lambda r: r['open_behind'], 'one open the other way': lambda r: r['against_open'], 'day so far under -0.5R': lambda r: not r['first'] and r['day'] < -.5, 'day so far over +0.5R': lambda r: r['day'] > .5}
        for u in ('trend', 'ATR', 'expiry', 'every rule'):
            o = out[f'{s} {u}'] = {nm: {p[0]: st([r['R'] for r in rows if (u == 'every rule' or r['rule'] == u) and p[1] <= r['d'] < p[2] and f(r)]) for p in PER} for nm, f in F.items()}; print('\n==', s, u); [print('  ', nm, z) for nm, z in o.items()]
        KEEP = {'every ticket': lambda r: True, 'stop after one loss': lambda r: not r['lost'], 'stop after two losses': lambda r: not r['two_losses'], 'no ticket the same way after a loss that way': lambda r: not r['lost_same'], 'no second next to a losing one': lambda r: not r['open_behind'], 'second only next to one at +0.5R or alone': lambda r: not (r['open_behind'] or r['open_level']), 'not against an open one': lambda r: not r['against_open'], 'nothing more when the day is under -0.5R': lambda r: r['first'] or r['day'] >= -.5, 'no ATR band after a loss': lambda r: not (r['rule'] == 'ATR' and r['lost']), 'ATR band only next to one ahead or alone': lambda r: not (r['rule'] == 'ATR' and (r['open_behind'] or r['lost'])), 'no first ATR band of the day': lambda r: not (r['rule'] == 'ATR' and r['first'])}
        alld = [d for d, g in zip(X['days'], X['ok']) if g]
        for nm, f in KEEP.items():
            z = {}
            for p in PER:
                b = collections.defaultdict(float); n = 0
                for r in rows:
                    if p[1] <= r['d'] < p[2] and f(r): b[r['d']] += r['R']; n += 1
                v = np.array([b.get(d, 0.) for d in alld if p[1] <= d < p[2]]); z[p[0]] = dict(n=n, a_year=round(float(v.mean() * 252), 1), sd=round(float(v.std()), 3), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2), worst20=round(float(min(np.convolve(v, np.ones(20), 'valid'))), 1)) if len(v) > 60 else {}
            out.setdefault(f'{s} day rules', {})[nm] = z; print('  DAY RULE', s, nm, z)
    json.dump(out, open(f'{A}/look55_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
