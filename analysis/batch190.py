"""Batch 190 (analysis/BATCH190_PREREG.md): can the big days be told beforehand? python analysis/batch190.py variants | run (one era per process) | combine"""
import os, sys, csv, json, bisect, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path.insert(0, A)
import batch183 as q
q.V += ',dumptr=1'; q.ARMS = {'x': ('base', .9, 'q0', .9)}; ERAS = ('lockbox2010', 'databento')
NAMES = ('VXN / 1-year median', 'VIX / VIX3M', 'VIX change 5 days', 'yesterday range / ATR', 'yesterday body / range', 'yesterday move / ATR', 'overnight range / ATR', 'gap / ATR', 'first 5 minutes range / average', '20-day efficiency', '5 / 60-day volatility', 'rules R last 5 days', 'rules R last 20 days')
def series(f, col=1):
    out = {}
    for r in list(csv.reader(open(os.path.join(A, f))))[1:]:
        try: out[r[0]] = float(r[col])
        except (ValueError, IndexError): pass
    k = sorted(out); return k, [out[x] for x in k]
def before(S, d, back=1):
    i = bisect.bisect_left(S[0], d) - back; return S[1][i] if i >= 0 else None
def table(x, y, seed=1):
    ok = ~np.isnan(x); x, y = x[ok], y[ok]; n = len(x)
    if n < 200: return dict(n=n)
    rk = np.argsort(np.argsort(x, kind='stable'), kind='stable'); b = rk * 3 // n; m = [float(y[b == k].mean()) for k in range(3)]; diff = m[2] - m[0]; rng = np.random.default_rng(seed); a, c = b == 2, b == 0; Z = 0
    for _ in range(5000): p = rng.permutation(y); Z += abs(p[a].mean() - p[c].mean()) >= abs(diff)
    ry = np.argsort(np.argsort(y, kind='stable'), kind='stable'); return dict(n=n, thirds=[round(v, 3) for v in m], diff=round(diff, 3), p=round((Z + 1) / 5001, 4), rho=round(float(np.corrcoef(rk, ry)[0, 1]), 3))
def run():
    os.environ['ARGON_FULL'] = '1'; sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine')]; import common as c, challenge as ch
    era = c.DATA; T, O, H_, L_, C, n, mins, days, wd = c.prep('NQ'); D, dl, atr = c.daily('NQ'); R = collections.defaultdict(float); QL = collections.defaultdict(float)
    for nm, Z in (('q090f', R), ('base90s', QL)):
        for t in json.load(open(f'{ch.TMP}/tr_{era}_{nm}.json'))['sim']:
            if (t['strat'] == 'quantlab') == (nm == 'base90s'): Z[t['date']] += t['gross'] - t['cost']
    VX, VI, V3 = series('vxn.csv'), series('VIXCLS.csv'), series('VXVCLS.csv'); f5 = {}
    for d in dl:
        r = [i for i in D[d]['r'] if 570 <= mins[i] < 575]
        if r: f5[d] = (max(H_[i] for i in r) - min(L_[i] for i in r)) / D[d]['o']
    cl = np.array([D[d]['c'] for d in dl]); lr = np.r_[0.0, np.diff(np.log(cl))]; bad = c.bad_days('NQ'); roll = c.roll('NQ'); X = []; Y = []; Q = []; K = []; tr_days = []
    for k in range(65, len(dl)):
        d, p = dl[k], dl[k - 1]
        if d in c.FOMC or d in bad or d in roll or not c.allowed(d) or not atr.get(d): continue
        a = atr[d]; P = D[p]; o = D[d]['o']; i0, i1 = P['r'][-1] + 1, D[d]['r'][0]; vx = before(VX, d); j = bisect.bisect_left(VX[0], d); med = float(np.median(VX[1][max(0, j - 252):j])) if j > 100 else None
        v, v3, v5 = before(VI, d), before(V3, d), before(VI, d, 6); ff = [f5[x] for x in dl[k - 14:k] if x in f5]; ch20 = np.abs(np.diff(cl[k - 21:k])).sum()
        x = [vx / med if vx and med else np.nan, v / v3 if v and v3 else np.nan, v / v5 - 1 if v and v5 else np.nan, (P['h'] - P['l']) / a, abs(P['c'] - P['o']) / max(1e-9, P['h'] - P['l']), abs(P['c'] - D[dl[k - 2]]['c']) / a,
             (max(H_[i0:i1]) - min(L_[i0:i1])) / a if i1 > i0 + 60 and p not in roll else np.nan, abs(o - P['c']) / a if d not in roll else np.nan, f5[d] / (sum(ff) / len(ff)) if d in f5 and len(ff) > 9 else np.nan, abs(cl[k - 1] - cl[k - 21]) / max(1e-9, ch20),
             lr[k - 5:k].std() / max(1e-9, lr[k - 60:k].std()), sum(R.get(z, 0.0) for z in dl[k - 5:k]), sum(R.get(z, 0.0) for z in dl[k - 20:k])]
        X.append(x); Y.append(R.get(d, 0.0)); Q.append(QL.get(d, 0.0)); K.append(d)
    X, Y, Q, K = np.array(X, float), np.array(Y), np.array(Q), np.array(K); out = {}
    for nm, lo, hi in ((('2011-15', '2011-01-01', '2015-08-31'), ('2015-20', '2015-09-01', '2020-12-31')) if era == 'lockbox2010' else (('2021-26', '2021-01-01', '2027-01-01'),)):
        s = (K >= lo) & (K <= hi); out[nm] = dict(days=int(s.sum()), mean_R=round(float(Y[s].mean()), 3), rules={n_: table(X[s, i], Y[s]) for i, n_ in enumerate(NAMES)}, quantlab={n_: table(X[s, i], Q[s]) for i, n_ in enumerate(NAMES)})
    json.dump(out, open(f'/tmp/b190_{era}.json', 'w'))
def combine():
    J = {}; [J.update(json.load(open(f'/tmp/b190_{e}.json'))) for e in ERAS]; res = {}; sg = lambda x: (x > 0) - (x < 0)
    for n_ in NAMES:
        a, b, c_ = (J[k]['rules'][n_] for k in ('2015-20', '2021-26', '2011-15'))
        if not all('diff' in z for z in (a, b, c_)): res[n_] = dict(real=False, why='not enough data'); continue
        t = dict(same_sign=sg(a['diff']) == sg(b['diff']) == sg(c_['diff']), p1=a['p'] <= .01, p2=b['p'] <= .05, rho=sg(a['rho']) == sg(b['rho']) == sg(a['diff'])); res[n_] = dict(real=bool(all(t.values())), **{k: bool(v) for k, v in t.items()})
    real = sorted((n_ for n_ in NAMES if res[n_]['real']), key=lambda n_: J['2015-20']['rules'][n_]['p']); json.dump(dict(prereg='analysis/BATCH190_PREREG.md', table=J, check=res, real=real), open(f'{A}/batch190.json', 'w'), indent=1)
    for n_ in NAMES: print(f'{n_:33}', {k: (v['rules'][n_].get('thirds'), v['rules'][n_].get('p'), v['rules'][n_].get('rho')) for k, v in sorted(J.items())}, 'REAL' if res[n_]['real'] else '')
    print('QuantLab'); [print(f'{n_:33}', {k: (v['quantlab'][n_].get('thirds'), v['quantlab'][n_].get('p')) for k, v in sorted(J.items())}) for n_ in NAMES]; print('REAL:', real)
if __name__ == '__main__': dict(variants=lambda: print(q.variants(q.ARMS, [''])), run=run, combine=combine)[sys.argv[1]]()
