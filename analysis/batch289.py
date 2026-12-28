"""Batch 289 (analysis/BATCH289_PREREG.md): the live Nasdaq trades and the shelf on 2005 to June 2010. ARGON_DATA=<folder> python analysis/batch289.py one <NQ|ES|RTY> | control | exam"""
import os, sys, json, collections, warnings
os.environ['CONFIRM'] = '1'; os.environ['ARGON_FULL'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); TMP = os.environ.get('B289_TMP', '/tmp/b289'); os.makedirs(TMP, exist_ok=True)
FED = ('2005-02-02 2005-03-22 2005-05-03 2005-06-30 2005-08-09 2005-09-20 2005-11-01 2005-12-13 2006-01-31 2006-03-28 2006-05-10 2006-06-29 2006-08-08 2006-09-20 2006-10-25 2006-12-12 2007-01-31 2007-03-21 2007-05-09 2007-06-28 2007-08-07 2007-09-18 2007-10-31 2007-12-11 '
       '2008-01-22 2008-01-30 2008-03-18 2008-04-30 2008-06-25 2008-08-05 2008-09-16 2008-10-08 2008-10-29 2008-12-16 2009-01-28 2009-03-18 2009-04-29 2009-06-24 2009-08-12 2009-09-23 2009-11-04 2009-12-16 2010-01-27 2010-03-16 2010-04-28').split()
SIZE = {'QuantLab': (.9, 2.5), 'trend': (.9, 8.), 'ATR': (.9, 8.), 'expiry': (.9, 8.)}       # corrected 28 Dec, after the first run: in the steps every ticket risks .9% (.7% is the funded size, not the ATR band's)
if os.environ.get('SURPRISE') != '1': FED = [d for d in FED if d not in ('2008-01-22', '2008-10-08')]      # corrected too: nobody knew of these two Fed days the evening before, the bot would have traded them
def one(s):
    import ql_look as Q, noisetrend as NTR, daytens as DT, batch281 as b1, batch280 as b0, batch235 as b5
    c = Q.c; c.FOMC |= set(FED); c.SL.update(RTY=.1); c.COST.update(RTY=.3); era = c.DATA; sp = lambda e, r: Q.SPREAD * e / r; net = lambda t: t['gross'] - t['cost'] - sp(t['entry'], t['risk_pts'])
    q, TK = Q.load(s); N = Q.night(s); P = {r['d']: (r['cl'] - N[r['d']]['lo']) / (N[r['d']]['hi'] - N[r['d']]['lo']) for r in q if r['d'] in N and N[r['d']]['hi'] > N[r['d']]['lo']}; L = []
    for t in NTR.trades(c, s):
        if t['cost'] <= .1 and t['date'] in P: L.append((t['date'], 'trend', bool((P[t['date']] >= .5) == (t['side'] == 1)), t['side'], net(t), t['risk_pts'] / t['entry']))
    for nm, f in (('ATR', c.atrband), ('expiry', c.opex)):
        for t in f(s):
            if t['cost'] <= .1 and t['date'] not in c.FOMC: L.append((t['date'], nm, True, t['side'], net(t), t['risk_pts'] / t['entry']))
    six = {v: [(r, w) for r in q for w in [Q.walk(r, TK, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, pick = Q.wf(six)
    for r, w in ql:
        if r['d'] in N and Q.COST / w[2] <= .1: L.append((r['d'], 'QuantLab', bool(r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo']), r['side'], (w[0] - Q.COST - Q.SPREAD * r['entry']) / w[2], w[2] / r['entry']))
    X = DT.tens(c, s); days = [str(d) for d in X['days']]; H = {}; k = DT.k_of; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; ok = X['ok'] & ~X['roll']
    for h, o in b1.NEW.items(): sd, y = b1.habit(X, **o); H[h] = [(days[i], float(sd[i]), float(y[i])) for i in np.flatnonzero(np.isfinite(y))]
    import look53 as V53, look63 as L63, batch267 as B7
    B7.LINE = f'{A}/batch268_line.json'; J = json.load(open(B7.LINE)); f, LN = B7.forecast(X, L63.busy(X, V53.vol(s, days)), vol=b0.BUSY); y = C[:, k(579)] - O[:, k(568)]; g = ok & np.isfinite(y) & (np.abs(f) >= LN['third']); H['opening line'] = [(days[i], float(np.sign(f[i])), float(np.sign(f[i]) * y[i])) for i in np.flatnonzero(g)]
    sd = b5.ticket(X)['side']; y = C[:, k(959)] - O[:, k(951)]; g = ok & np.isfinite(y) & (np.nan_to_num(sd) != 0); H['closing push'] = [(days[i], float(sd[i]), float(sd[i] * y[i])) for i in np.flatnonzero(g)]
    D, dl, _ = c.daily(s); json.dump(dict(era=era, sym=s, days=[d for d, g in zip(days, X['ok']) if g and d not in c.FOMC], tickets=L, habits=H, close={d: D[d]['c'] for d in dl}, picks={k_: int(v) for k_, v in pick.items()}), open(f'{TMP}/{era}_{s}.json', 'w')); print(era, s, 'days', len(days), 'usable', int(X['ok'].sum()), 'tickets', collections.Counter((t[1], t[2]) for t in L), flush=True)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), None, None) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def pct(t): r, cap = SIZE[t[1]]; return min(r / 100 / t[5], cap) * t[5] * t[4] * 100                                                             # % of the account
def daily(J, f=lambda t: t[2], a='0', b='9'):
    d = [x for x in J['days'] if a <= x < b]; z = collections.defaultdict(float)
    for t in J['tickets']:
        if f(t): z[t[0]] += pct(t)
    return d, np.array([z.get(x, 0.) for x in d])
def control():
    F, G = (json.load(open(f'{TMP}/{e}_NQ.json')) for e in ('lockbox2010', 'oanda2010')); both = sorted(set(F['days']) & set(G['days'])); out = dict(days=len(both)); a, b = (dict(zip(*daily(J))) for J in (F, G)); x, y = np.array([a[d] for d in both]), np.array([b[d] for d in both]); out['all tickets as live'] = dict(correlation=round(float(np.corrcoef(x, y)[0, 1]), 3), futures=st(x), archive=st(y))
    for nm, f in {'QuantLab beyond the night': lambda t: t[1] == 'QuantLab' and t[2], 'QuantLab inside': lambda t: t[1] == 'QuantLab' and not t[2], 'trend with the night': lambda t: t[1] == 'trend' and t[2], 'trend against': lambda t: t[1] == 'trend' and not t[2], 'ATR band': lambda t: t[1] == 'ATR', 'expiry': lambda t: t[1] == 'expiry'}.items():
        s = set(both); out[nm] = dict(futures_R=st([t[4] for t in F['tickets'] if f(t) and t[0] in s]), archive_R=st([t[4] for t in G['tickets'] if f(t) and t[0] in s]))
    out['habits, bp before cost'] = {h: dict(futures=st([q[2] for q in F['habits'][h] if q[0] in set(both)]), archive=st([q[2] for q in G['habits'][h] if q[0] in set(both)])) for h in F['habits']}
    q = out['all tickets as live']; m, n = q['futures'][1], q['archive'][1]; T = out['trend with the night']; out['usable'] = bool(q['correlation'] >= .8 and abs(n - m) <= abs(m) / 3 and np.sign(T['futures_R'][1]) == np.sign(T['archive_R'][1])); [print(k, v) for k, v in out.items()]; json.dump(out, open(os.environ.get('J289C', f'{A}/batch289_control.json'), 'w'), indent=0)
def exam(era='oanda2005'):
    import datetime as dt, csv
    M = {s: json.load(open(f'{TMP}/{era}_{s}.json')) for s in ('NQ', 'ES', 'RTY')}; J = M['NQ']; out = dict(prereg='analysis/BATCH289_PREREG.md'); d, v = daily(J); yr = np.array([x[:4] for x in d]); hole = lambda z: round(float((np.maximum.accumulate(np.r_[0, np.cumsum(z)]) - np.r_[0, np.cumsum(z)]).max()), 1); sh = lambda z: round(float(z.mean() / z.std() * 252 ** .5), 2)
    o = out['A all tickets as live, % of the account a day'] = dict(all=st(v), a_year=round(float(v.mean() * 252), 1), sharpe=sh(v), worst_day=round(float(v.min()), 2), deepest_hole=hole(v), years={y: round(float(v[yr == y].sum()), 1) for y in sorted(set(yr))}); o['verdict'] = 'WARNS' if o['all'][1] <= 0 else 'HOLDS' if o['all'][2] >= 1.65 else 'silent'; print('A', o)
    R = lambda S, nm, w: [t[4] for t in M[S]['tickets'] if t[1] == nm and t[2] == w]; out['rules, R a trade'] = {f'{S} {nm} {tx}': st(R(S, nm, w)) for S in M for nm, w, tx in (('QuantLab', True, 'beyond the night'), ('QuantLab', False, 'inside'), ('trend', True, 'with the night'), ('trend', False, 'against'), ('ATR', True, ''), ('expiry', True, ''))}; [print('  ', a, b) for a, b in out['rules, R a trade'].items()]
    a, b = np.array(R('NQ', 'trend', True)), np.array(R('NQ', 'trend', False)); df = float(a.mean() - b.mean()); t = df / (a.var() / len(a) + b.var() / len(b)) ** .5; out['B night rule'] = dict(difference_R=round(df, 3), t=round(float(t), 2), verdict='WARNS' if df <= 0 else 'HOLDS' if t >= 1.65 else 'silent'); print('B', out['B night rule'])
    out['by year, R'] = {f'{nm} {w}': {y: round(float(sum(t[4] for t in J['tickets'] if t[1] == nm and t[2] == w and t[0][:4] == y)), 1) for y in sorted(set(yr))} for nm, w in (('QuantLab', True), ('trend', True), ('trend', False), ('ATR', True))}; print('  by year, R', out['by year, R'])
    H = out['C the shelf, bp'] = {}
    for h in J['habits']:
        z = {s: [q[2] for q in M[s]['habits'][h]] for s in M}; x = np.array(z['NQ']); n = st(x - 1.1); H[h] = dict(before={s: st(z[s]) for s in z}, after=n, years={y: st([q[2] - 1.1 for q in J['habits'][h] if q[0][:4] == y])[1] for y in sorted(set(yr))}, holds=bool(n[1] is not None and n[1] > 0 and n[2] >= 2 and max(st(z['ES'])[1] or -9, st(z['RTY'])[1] or -9) > 0)); print('C', h, H[h])
    # read only: the always-on Nasdaq (price change less the three-month bill and the account's mark-up) and the whole mix
    V = {r[0]: float(r[1]) for r in csv.reader(open(os.environ['VXN_OLD'])) if len(r) > 1 and r[1].replace('.', '').isdigit()}; B = {r[0]: float(r[1]) for r in csv.reader(open(os.environ['TB_OLD'])) if len(r) > 1 and r[1].replace('.', '').replace('-', '').isdigit()}; vk, bk = sorted(V), sorted(B); import bisect
    def weight(p):                                                                      # engine/core.py: the year's middle VXN over the last one before the previous session, at most 1.5
        i = bisect.bisect_left(vk, p) - 1; h = sorted(V[x] for x in vk[max(0, i - 251):i + 1]); return min(1.5, h[len(h) // 2] / V[vk[i]])
    cl = J['close']; dl = sorted(cl); core = {}; MARK = .06                                      # the lab's mark-up a year (batch 86)
    for p, q in zip(dl, dl[1:]):
        n = (dt.date.fromisoformat(q) - dt.date.fromisoformat(p)).days; w = weight(p); i = bisect.bisect_left(bk, q) - 1; core[q] = (w * 100 * (cl[q] / cl[p] - 1 - n / 360 * B[bk[i]] / 100 - MARK / 252), 100 * (cl[q] / cl[p] - 1), w)
    c = np.array([core.get(x, (0., 0., 0.))[0] for x in d]); tot = c + v; out['read only'] = {nm: dict(a_year=round(float(z.mean() * 252), 1), swing=round(float(z.std() * 252 ** .5), 1), sharpe=sh(z), worst_day=round(float(z.min()), 2), deepest_hole=hole(z), years={y: round(float(z[yr == y].sum()), 1) for y in sorted(set(yr))}) for nm, z in (('always-on Nasdaq, VXN weight', c), ('all together', tot))}; out['read only']['correlation of core and tickets'] = round(float(np.corrcoef(c, v)[0, 1]), 2); [print('  ', a_, b_) for a_, b_ in out['read only'].items()]
    json.dump(out, open(os.environ.get('J289', f'{A}/batch289.json'), 'w'), indent=0)
if __name__ == '__main__': one(sys.argv[2]) if sys.argv[1] == 'one' else control() if sys.argv[1] == 'control' else exam(*sys.argv[2:])
