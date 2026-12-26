"""Batch 262 (analysis/BATCH262_PREREG.md): gold's 20-day break in the bot. python analysis/batch262.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B262_TMP', '/tmp/b250')
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B262_N', 20000)); END = os.environ.get('B262_END', '2026-11-01'); GC = 1.85
def tickets(late=0, stop=30., hold=120, k=20):
    """the gold trades like walkmin's tickets: day (18:00 New York on = the next session), start (minutes after 09:30, -1 before, 999 after 16:00), r and minute path in bp before costs"""
    import batch261 as g; T = g.tape('xauusd'); z = g.breaks(T, k, late); t, o, c, s, ny, day = T; cf = g.ff(c, 5); R = []
    for i, sd in zip(z.i.to_numpy() + 1 + late, z.s.to_numpy()):
        n = min(hold, int((1010 - ny[i]) % 1440))
        if n < 5: continue
        q = sd * (cf[i:i + n] - o[i]); q = np.where(np.isfinite(q), q, 0.); hit = np.flatnonzero(q <= -stop); r = min(q[hit[0]], -stop) if len(hit) else q[-1]; q = np.where(np.arange(n) < (hit[0] if len(hit) else n - 1), q, r); w = pd.Timestamp(int(t[i]) * 60, unit='s', tz='UTC').tz_convert('America/New_York'); m = w.hour * 60 + w.minute
        R.append(((w + pd.Timedelta(hours=6)).strftime('%Y-%m-%d'), 'gold', 'gold20', -1 if m < 570 or m >= 1080 else 999 if m >= 960 else m - 570, float(sd), float(r), q.astype(np.float32), w.year, 0., int(t[i]) * 60000, m, n))
    return pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path', 'year', 'exp', 'ms', 'nym', 'mins'])
def rec(d, x):
    x = np.asarray(x, float)
    if len(x) < 30: return (len(x), None, None)
    q = pd.Series(x).groupby(np.asarray(d)).agg(['sum', 'size']); m = x.mean(); return (len(x), round(float(m), 2), round(float(x.sum() / (((q['sum'] - m * q['size']) ** 2).sum()) ** .5), 2))
PER = {'2005-11': ('2005', '2012'), '2012-18': ('2012', '2019'), '2019-26': ('2019', '2027'), 'since 2 Nov 2026': ('2026-11-02', '2027')}
def save():
    import batch250 as b; b.save() if os.path.exists(os.environ.get('M1P', '/tmp/m1p') + '/eurusd.npz') and not os.environ.get('B262_DRY') else None; import batch261 as g; os.makedirs(TMP, exist_ok=True); Z = g.breaks(g.tape('xauusd'))
    for h in (60, 120):
        q = Z[np.isfinite(Z[h])]; v = {p: rec(*(lambda x: (x.day, x[h] - GC))(q[(q.when.dt.strftime('%Y-%m-%d') >= a) & (q.when.dt.strftime('%Y-%m-%d') < b_)].sort_values(h).iloc[:-10])) for p, (a, b_) in list(PER.items())[:3]}; print('WITHOUT THE TEN BEST (counted right), no stop,', h, 'minutes', v)
    for n, o in dict(gold={}, gold_late=dict(late=2)).items(): G = tickets(**o); G.to_pickle(f'{TMP}/{n}.pkl')
    G = pd.read_pickle(f'{TMP}/gold.pkl'); W = (G.nym >= 480) & (G.nym < 890)
    for nm, q in (('all day', G), ('08:00 to 14:50', G[W]), ('the rest', G[~W])):
        print('GOLD TICKETS', nm, {p: rec(x.day, x.r - GC) + (round(100 * float((x.r > GC).mean())) if len(x) else 0, round(float((x.r - GC).sum()))) for p, (a, b_) in PER.items() for x in [q[(q.day >= a) & (q.day < b_)]]}, 'years above 0', sum(float((x.r - GC).sum()) > 0 for _, x in q.groupby('year')), 'of', q.year.nunique(), 'bp by year', {int(y): round(float((x.r - GC).sum())) for y, x in q.groupby('year')}, 'stopped', round(100 * float((q.r <= -30).mean())), '%', flush=True)
        eq = (q.r - GC).cumsum(); print('   deepest hole at 1x, bp', round(float((eq.cummax() - eq).max())), 'worst trade', round(float(q.r.min())), 'without ten best', {p: rec(x.day, x.r - GC) for p, (a, b_) in list(PER.items())[:3] for x in [q[(q.day >= a) & (q.day < b_)].sort_values('r').iloc[:-10]]})
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    FXT = pd.read_pickle(f'{TMP}/tickets.pkl'); C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; I = {}; fx = Q.D
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def load(g, lev, extra=0., zero=None, late=False, day=False):
        """currency tickets at lev, gold at g times the account"""
        a = FXT.assign(w=1.); G = pd.read_pickle(f'{TMP}/{"gold_late" if late else "gold"}.pkl'); G = G[(G.nym >= 480) & (G.nym < 890)] if day else G
        if zero is not None: k = float((G.r - GC).mean()) - (0. if zero == 'nothing' else -GC); G = G.assign(r=G.r - k)
        Q.D = pd.concat([a, G.assign(w=g / lev)[list(a.columns)]], ignore_index=True) if g else a; Q.COST = dict(COST2, gold20=GC + extra); Q._F.clear()
    def score(lev, e, h, quick=False):
        S = dict(Q.SMALL, ls=lev, lf=lev); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8 * lev, cush=0., buf2=0.)}; o = Q.run(e, h, {'5K': S}, ['5K'], [2], start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N)); x = o[:, -1]; r = Q.run(e, h, {'5K': S}, ['5K'], [1], hz=(756,), idx=ix(e, 756, N))[:, 0]
        l = None if quick else Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
        return dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float(((x[:, C['ph']] == 3) & (x[:, C['x']] > 0)).mean()), replaced_a_year=float(r[:, 0].mean()) / 3, ladder=None if quick else float(np.median(l)))
    def full(g, lev, quick=False, **k): load(g, lev, **k); return {key(e, h): score(lev, e, h, quick) for e, h in CELLS}
    def show(a, P, B): print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} against {B[q]['mid']:.0f}, funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, bought again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%" + (f", ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" if P[q]['ladder'] else '') for q in B}, flush=True)
    B = full(0, 1.); B3 = full(0, 3.); print('REFERENCE currencies 1x', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}); out = dict(reference=B, reference_3x=B3); dec = {}
    for a, d in (('round the clock', False), ('08:00 to 14:50', True)):
        P = full(1., 1., day=d); X = [full(1., 1., quick=True, day=d, extra=1.), full(1., 1., quick=True, day=d, late=True)]; c = list(B)
        dec[a] = {k: bool(v) for k, v in dict(money=all(m(P, e) >= 1.03 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in c), funded=all(P[q]['funded'] >= B[q]['funded'] - 1 for q in c), alive=all(P[q]['alive'] >= B[q]['alive'] - 1 for q in c), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(P[q]['ladder'] >= B[q]['ladder'] for q in c) >= 3, stress=all(m(x, e) > m(B, e) for x in X for e in ERAS)).items()}
        show(f'GOLD 1x {a}', P, B); show('   1 bp dearer', X[0], B); show('   two minutes late', X[1], B); W = {z: full(1., 1., quick=True, day=d, zero=z) for z in ('nothing', 'costs')}; [show(f'   if it earns {"nothing" if z == "nothing" else "nothing and still costs"}', p, B) for z, p in W.items()]; P3 = full(1., 3., quick=True, day=d); show('   on top of currencies at 3x', P3, B3); print('BATCH 262', a, 'PASSES' if all(dec[a].values()) else 'NOT PASSED: ' + ', '.join(k for k, v in dec[a].items() if not v)); out[a] = dict(arm=P, dearer=X[0], late=X[1], wrong=W, on_3x=P3)
    P2 = full(2., 1., quick=True); show('INFO gold 2x round the clock', P2, B); load(1., 1.); f, _ = Q.stream(ERAS[1], '_c'); load(0, 1.); f0, _ = Q.stream(ERAS[1], '_c'); F = np.load(f'{L.TMP}/days_{ERAS[1]}_c_full.npz'); g = f - f0; nq = F['fk'] * F['fR'] + F['fe'] * F['cr']; print('GOLD day against the Nasdaq day', round(float(np.corrcoef(g, nq)[0, 1]), 3), 'against the currency day', round(float(np.corrcoef(g, f0)[0, 1]), 3), 'worst gold day %', round(100 * float(g.min()), 2))
    json.dump(dict(prereg='analysis/BATCH262_PREREG.md', histories=N, results=out, lines=dec, passed=[a for a in dec if all(dec[a].values())], two=P2), open(os.environ.get('J262', f'{A}/batch262.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    import batch250 as b
    if CMD == 'save': save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
