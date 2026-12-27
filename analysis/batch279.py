"""Batch 279 (analysis/BATCH279_PREREG.md): the ATR band and QuantLab trimmed by pairs of old finds, the closing minute as a clock. python analysis/batch279.py ask (step 1: ARGON_DATA=databento, once; lockbox2010 repeats what the looks saw) | save | variants | dump | legs | main (step 2, the account)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; END = os.environ.get('B279_END', '2026-12-24')
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 12 or v.std() == 0 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def diff(rows, f, q='R'):
    """kept minus left out, several markets in one line: each market's own mean taken off, days as clusters -> difference, t"""
    D, Y, G = [], [], []
    for s in {r['s'] for r in rows}:
        z = [r for r in rows if r['s'] == s and np.isfinite(r[q])]; d = np.array([float(f(r)) for r in z]); y = np.array([r[q] for r in z])
        if len(z) > 20 and 0 < d.mean() < 1: D += list(d - d.mean()); Y += list(y - y.mean()); G += [r['d'] for r in z]
    if len(D) < 20: return 0., 0.
    D, Y = np.array(D), np.array(Y); b = float(D @ Y / (D @ D)); e = D * (Y - b * D); cl = {}
    for g, x in zip(G, e): cl[g] = cl.get(g, 0.) + x
    return round(b, 3), round(b / (sum(x * x for x in cl.values()) ** .5 / float(D @ D)), 2)
def atr_rows(s, F, c, SPREAD):
    k = __import__('daytens').k_of; T = []
    for t in c.atrband(s):
        d = t['date']; i = F['pos'].get(d)
        if t['cost'] > .1 or d in c.FOMC or i is None or not F['ok'][i] or d >= END: continue
        p = F['C'][i, k(574)]; T.append(dict(s=s, d=d, R=t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts'], pl=t['side'] * (p - F['mid'][i]) / F['half'][i], v=F['v0'][i, 0], rel=F['v0'][i, 0] / F['v0'][i, 1], y=t['side'] * F['yday'][i], m5=t['side'] * F['mom'][5][i]))
    return T
def ask():
    import look98 as L98, look96 as L96, look55 as L5, ql_look as Q, daytens as DT, look87 as W
    v = lambda x: x[1] if len(x) == 3 else 0.; c = Q.c; k = DT.k_of; PER = L96.PER; out = {}; MK = ['NQ', 'ES', 'YM', 'RTY'] if c.DATA == 'databento' and not os.environ.get('LOOK_DRY') else ['NQ', 'ES']; F = {s: L98.frame(s) for s in MK}; H = lambda rows, q, f=lambda r: True: {**{p[0]: st([r[q] for r in rows if p[1] <= r['d'] < p[2] and f(r)]) for p in PER}, 'all': st([r[q] for r in rows if f(r)])}
    keep = lambda r: r['pl'] > 0 and r['rel'] >= 1; T = {s: atr_rows(s, F[s], c, Q.SPREAD) for s in MK}; allT = [r for s in MK for r in T[s]]
    a = out['A'] = {s: dict(kept=H(T[s], 'R', keep), left_out=H(T[s], 'R', lambda r: not keep(r)), difference={p[0]: diff([r for r in T[s] if p[1] <= r['d'] < p[2]], keep) for p in PER}, all_years=diff(T[s], keep)) for s in MK}; a['four markets'] = diff(allT, keep); a['by year NQ (kept, left out; sum of R)'] = {y: (round(sum(r['R'] for r in T['NQ'] if r['d'][:4] == y and keep(r)), 1), round(sum(r['R'] for r in T['NQ'] if r['d'][:4] == y and not keep(r)), 1)) for y in sorted({r['d'][:4] for r in T['NQ']})}
    a['read only'] = {n: {s: (H(T[s], 'R', f)['all'], H(T[s], 'R', lambda r, f=f: not f(r))['all']) for s in MK} for n, f in {"the night's side alone": lambda r: r['pl'] > 0, 'VXN over its median alone': lambda r: r['rel'] >= 1, 'side and VXN over 20': lambda r: r['pl'] > 0 and r['v'] >= 20, 'kept, and not the way of both yesterday and the last 5 days': lambda r: keep(r) and not (r['y'] > 0 and r['m5'] > 0), 'side and VXN over .9 of its median': lambda r: r['pl'] > 0 and r['rel'] >= .9, 'side and VXN over 1.1 of its median': lambda r: r['pl'] > 0 and r['rel'] >= 1.1}.items()}
    n = a['NQ']; ds = [n['difference'][p[0]][0] for p in PER]; A_ok = bool(n['all_years'][0] >= .05 and min(ds) > 0 and v(n['left_out']['all']) <= .04 and a['four markets'][0] > 0 and a['four markets'][1] >= 1.5)
    R = {s: [r for r in L98.ql(s, F[s]) if r['d'] < END] for s in ('NQ', 'ES')}; ins = lambda r: r['y1'] <= 0; b = out['B'] = {s: {q: dict(inside=H(R[s], q, ins), past=H(R[s], q, lambda r: not ins(r))) for q in ('p0', 'R0', 'p10', 'R10')} for s in R}; med = float(np.nanmedian(F['NQ']['eff'][20])); b['read only, inside and the last month trended'] = {s: H(R[s], 'p0', lambda r: ins(r) and r['e20'] >= med) for s in R}; b['every breakout, 09:35 and 09:45'] = {s: (H(R[s], 'p0'), H(R[s], 'p10')) for s in R}
    m = b['NQ']['p0']; B_ok = bool(all(v(m['inside'][p[0]]) < v(m['past'][p[0]]) for p in PER) and v(m['inside']['all']) <= .02 and v(b['ES']['p0']['inside']['all']) < v(b['ES']['p0']['past']['all']))
    cc = out['C'] = {}
    for s in ('NQ', 'ES'):
        X = F[s]['X']; ok = F[s]['ok'] & (X['days'] < END); lo, lc = F[s]['O'], F[s]['C']; psh = lc[:, k(950)] - lo[:, k(950)]; u = DT.lag_mean(np.where(F[s]['ok'], np.abs(psh), np.nan)[:, None], 20)[:, 0]; L = [t for t in L5.tickets(s) if t[6] >= 955 and t[0] < END and (t[3] != 'trend' or t[4] * (lc[F[s]['pos'][t[0]], k(574)] - F[s]['mid'][F[s]['pos'][t[0]]]) > 0)]; rows = []
        for t in L:
            i = F[s]['pos'].get(t[0])
            if i is not None and ok[i] and np.isfinite(u[i]): rows.append(dict(d=t[0], y=t[4] * (lc[i, k(959)] - lc[i, k(955)]), w=t[4] * psh[i] / u[i]))
        cc[s] = {'tickets, push their way': H(rows, 'y', lambda r: r['w'] >= 1), 'tickets, no such push': H(rows, 'y', lambda r: r['w'] < 1), 'tickets, push against': H(rows, 'y', lambda r: r['w'] <= -1)}; dn = ok & (psh <= -u) & (psh <= -6.5); core = [dict(d=X['days'][i], a=-(lc[i, k(959)] - lo[i, k(951)]) - .72, b=-(lc[i, k(959)] - lc[i, k(955)])) for i in np.flatnonzero(dn)]; cc[s]['core out 15:51 to 16:00, strong push down, after its round trip'] = H(core, 'a'); cc[s]['15:56 to 16:00 on those days (back later after shorts)'] = H(core, 'b')
    q = cc['NQ']['tickets, push their way']; z = cc['NQ']['core out 15:51 to 16:00, strong push down, after its round trip']; C1 = bool(v(q['all']) >= 1 and len(q['all']) == 3 and q['all'][2] >= 1.3 and min(v(q[p[0]]) for p in PER) > 0 and v(cc['ES']['tickets, push their way']['all']) > 0); C2 = bool(min(v(z[p[0]]) for p in PER) > 0); out['verdict'] = dict(A=A_ok, B=B_ok, C1=C1, C2=C2)
    for part in 'ABC':
        print('\n==', part)
        for a_, b_ in out[part].items():
            print('  ', a_, b_ if not isinstance(b_, dict) else '')
            if isinstance(b_, dict): [print('       ', x, y) for x, y in b_.items()]
    print('\nVERDICT', out['verdict']); json.dump(out, open(f'{A}/batch279_ask_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': globals()[CMD]()
