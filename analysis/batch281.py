"""Batch 281 (analysis/BATCH281_PREREG.md): the clock book - five small habits of the Nasdaq at fixed minutes, always at the size of the always-on Nasdaq. python analysis/batch281.py ask (step 1; ARGON_DATA=databento once, DK_DIR = another broker's CFD) | save | variants | dump | legs | main (step 3, account.yml)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]
NEW = {'six o\'clock': dict(a=0, b=360, x=450, sg=-1, th=1., night=True), 'half past one': dict(a=809, b=814, x=859, sg=1, th=2.), 'after the bell': dict(a=958, b=960, x=1005, sg=1, th=1., late=1)}
SPLIT = {'databento': '2024-01-01', 'lockbox2010': '2015-09-01'}
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1))
def habit(X, a, b, x, sg, th, night=False, late=0, more=0):
    """-> side by day (what the clock says; 0 = nothing), result by day in bp before costs in that direction. Minutes of the New York day; the push from a to b (or the whole night to b), in at b + late + more, out at x."""
    import daytens as DT
    k = DT.k_of; ok = X['ok'] & ~X['roll']; C, O, px = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4, np.log(X['px']) * 1e4; p = C[:, k(b) - 1] - (px if night else O[:, k(a)]); u = DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; e = k(b + late + more); side = np.where(ok & (np.abs(p) >= th * u), sg * np.sign(p), 0.); y = side * (C[:, k(x) - 1] - O[:, e]); g = (side != 0) & np.isfinite(y) & (np.abs(y) < 600); return np.where(g, side, 0.), np.where(g, y, np.nan)
def markets(era):
    import ql_look as Q, daytens as DT, look60 as L60
    c = Q.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); M = {}
    for n, s in (('Nasdaq', 'NQ'), ('S&P 500', 'ES'), ('Dow', 'YM'), ('Russell', 'RTY')):
        try: M[n] = DT.tens(c, s)
        except Exception as e: print(n, 'no data:', type(e).__name__, str(e)[:80])
    import look61 as L61, glob
    if glob.glob(f'{L61.DK}/usatechidxusd-m1-bid-*.csv'):
        X = M['Nasdaq']; O, C, V = L61.cfd('usatechidxusd', list(X['days'])); k = DT.k_of; ok = X['ok'] & ~X['roll'] & np.isfinite(C[:, k(567)]) & (np.isfinite(C).sum(1) > 800) & ((V[:, :k(568)] > 0).sum(1) > 300); M["another broker's Nasdaq"] = dict(X, O=O, C=C, H=np.fmax(O, C), L=np.fmin(O, C), px=np.r_[np.nan, C[:-1, k(959)]], ok=ok, roll=np.zeros(len(ok), bool), vol=V)
    return M
def ask():
    era = os.environ.get('ARGON_DATA', 'databento'); M = markets(era); out = dict(era=era, prereg='analysis/BATCH281_PREREG.md'); import daytens as DT; k = DT.k_of
    for h, q in NEW.items():
        o = out[h] = {}
        for m, X in M.items():
            sd, y = habit(X, **q); d = X['days']
            if h == 'after the bell' and 'vol' in X: real = (X['vol'][:, k(990):k(1005)] > 0).sum(1) >= 5; y = np.where(real, y, np.nan)
            z = o[m] = dict(all=st(y), first=st(y[d < SPLIT[era]]), second=st(y[d >= SPLIT[era]]), up=st(y[sd > 0]), down=st(y[sd < 0]), swing=round(float(np.nanstd(y)), 1), by_year={v: st(y[np.array([x[:4] == v for x in d])]) for v in sorted({x[:4] for x in d})}); print(h.ljust(16), m.ljust(26), {a: b for a, b in z.items() if a != 'by_year'}, {a: b[1] if len(b) == 3 else None for a, b in z['by_year'].items()}, flush=True)
        v = lambda x, i=1: x[i] if len(x) == 3 else -9.; N = o['Nasdaq']; oth = sum(v(o[m]['all']) > 1 for m in ('S&P 500', 'Dow', 'Russell') if m in o); cf = o.get("another broker's Nasdaq"); L = dict(nasdaq=v(N['all']) >= 2 and v(N['all'], 2) >= 1.5, both_halves=min(v(N['first']), v(N['second'])) > .8, others=oth >= 2, other_broker=bool(cf) and v(cf['all']) >= 1.5); o['lines'] = {a: bool(b) for a, b in L.items()}; o['HOLDS'] = bool(all(L.values())); print('BATCH 281 STEP 1', era, h.upper(), 'HOLDS' if o['HOLDS'] else 'DOES NOT HOLD', o['lines'], flush=True)
    json.dump(out, open(f'{A}/batch281_ask_{era}.json', 'w'), indent=0, default=float)
# ---- step 3: the account
def shorts(X, funded):
    """{day index: [(entry minute, exit minute) of the short rule tickets]} as from Monday: trend tickets only with the night's side; no QuantLab once funded"""
    import look55 as L5, daytens as DT
    k = DT.k_of; pos = {d: i for i, d in enumerate(X['days'])}; mid = (np.nanmax(X['H'][:, :k(570)], 1) + np.nanmin(X['L'][:, :k(570)], 1)) / 2; out = {}
    for q in L5.tickets('NQ'):
        i = pos.get(q[0])
        if i is None or q[4] != -1 or (funded and q[3] == 'QuantLab') or (q[3] == 'trend' and not X['C'][i, k(574)] < mid[i]): continue
        out.setdefault(i, []).append((q[1], q[6]))
    return out
def book(X, late=0, which=('six o\'clock', 'opening line', 'half past one', 'closing push'), down_only=False):
    """[(name, side by day, first minute, last minute (not held any more), stages)]"""
    import batch280 as b0, batch235 as x5
    L = []
    for h in which:
        if h in NEW: q = {a: v for a, v in NEW[h].items()}; sd, _ = habit(X, **q, more=late); m0, m1, stg = q['b'] + q.get('late', 0) + late, q['x'], 'sf'
        elif h == 'opening line': sd, m0, m1, stg = np.where(X['ok'] & ~X['roll'], b0.line(X)['side'], 0.), 568 + late, 580, 'sf'
        else: sd, m0, m1, stg = x5.ticket(X)['side'], 951 + late, 960, 's'
        sd = np.nan_to_num(np.asarray(sd, float)); L.append((h, np.where(sd < 0, sd, 0.) if down_only else sd, m0, m1, stg))
    return L
def add_clock(era, tag, X, legs, ref, cost=1.0, edge=1.0, size=1.0):
    """Every leg at the size of the always-on Nasdaq of that day and stage: up = one more ticket of that size, stop at half the 14-day average range; down = the always-on Nasdaq steps out. Nothing while a short rule ticket is open; over when one opens. The half-edge day keeps half of each leg's average before costs."""
    import daytens as DT, planlib as PL
    k = DT.k_of; T = PL.TMP; pos = {d: i for i, d in enumerate(X['days'])}; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); rec = {pos[str(d)]: j for j, d in enumerate(F['d']) if str(d) in pos}; c = cost / 1e4; info = []; st_ = .5 * X['atr'] / X['px']; O, Hi, Lo, C = (X[q] for q in 'OHLC')
    for s in 'sf':
        SH = shorts(X, s == 'f'); G = F[s + 'g']; kk, e_ = np.asarray(F[s + 'k'], float), np.asarray(F[s + 'e'], float) * size
        for h, side, m0, m1, stg in legs:
            if s not in stg: continue
            rows = []; skipped = cut = stops = 0
            for i in np.flatnonzero(side):
                j = rec.get(i)
                if j is None or e_[j] <= 0 or not np.isfinite(st_[i]): continue
                sh = SH.get(i, [])
                if any(a < m0 <= b for a, b in sh): skipped += 1; continue
                nxt = min([a for a, b in sh if m0 <= a < m1], default=m1); cut += nxt < m1
                if nxt <= m0: continue
                a, b = k(m0), k(nxt); p0 = O[i, a]
                if not (np.isfinite(p0) and np.isfinite(C[i, b - 1])): continue
                u = side[i] > 0; op = side[i] * (O[i, a:b] / p0 - 1); lo = (Lo[i, a:b] / p0 - 1) if u else -(Hi[i, a:b] / p0 - 1); fin = side[i] * (C[i, b - 1] / p0 - 1); end = b - a
                if u and (lo <= -st_[i]).any(): end = int((lo <= -st_[i]).argmax()); fin = min(-st_[i], op[end]); stops += 1
                rows.append((j, a, end, op, lo, fin))
            if not rows: info.append(dict(leg=h, stage=s, n=0)); continue
            jj = np.array([r[0] for r in rows]); g_ = float(np.mean([r[5] * e_[r[0]] for r in rows])); w = (1 - edge) * g_; k0 = k(570)
            for j, a, end, op, lo, fin in rows:
                x = e_[j] / kk[j]; q = (fin - c) * x - w / kk[j]; t0, t1 = a - k0, a - k0 + end; g = G[j]; w_ = w / kk[j]
                for n, v in ((2, lo), (3, op)):
                    y = (v[:end] - c) * x - w_; z = max(0, -t0)
                    if t1 > 0: g[t0 + z:t1, n] += y[z:].astype(np.float32)
                    g[max(0, t1):, n] += np.float32(q)
                F[s + 'R'][j] += q; H[s + 'R'][j] += q - .5 * edge * g_ / kk[j]; H[s + 'sr'][j] -= .5 * edge * g_ / kk[j]
            net = np.array([(r[5] - c) * e_[r[0]] - w for r in rows]); yrs = len(F['d']) / 252; info.append(dict(leg=h, stage=s, n=len(rows), up=int(sum(side[i] > 0 for i in np.flatnonzero(side) if i in rec)), skipped=skipped, cut=cut, stops=stops, bp=round(1e4 * float(np.mean([r[5] for r in rows])), 2), pct_a_year=round(100 * float(net.sum()) / yrs, 2), swing=round(100 * float(net.std()) * (len(net) / yrs) ** .5, 2)))
        F[s + 'g'] = G
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H); return info
ALL = ("six o'clock", 'opening line', 'half past one', 'closing push'); ARMS = {'(a) the whole book': '_k', "(b) without six o'clock": '_kb', '(c) only the stepping aside': '_kc'}; COST = float(os.environ.get('COST281', 1.1))                                                    # step 2: .85 spread + .2 slippage (openticks_clock.json)
VAR = {'1 bp dearer a trip': '_v1', 'a minute late': '_v2', 'two thirds of the edge': '_v3', "without six o'clock": '_kb', 'without the opening line': '_v5', 'without half past one': '_v6', 'without the closing push': '_v7'}
def legs(era):
    import ql_look as Q_, daytens as DT, batch278 as b8
    B = b8.BASE + '_t'; b8.legs(era); X = DT.tens(Q_.c, 'NQ'); out = {}; go = lambda t, L, **o: out.__setitem__(t, add_clock(era, B + t, X, L, B, **{'cost': COST, **o})); L0 = book(X); no = lambda n: [q for q in L0 if q[0] != n]
    go('_k', L0); go('_kb', no("six o'clock")); go('_kc', book(X, down_only=True)); go('_v1', L0, cost=COST + 1); go('_v2', book(X, late=1)); go('_v3', L0, edge=2 / 3); go('_v5', no('opening line')); go('_v6', no('half past one')); go('_v7', no('closing push'))
    for t, v in out.items(): [print(era, t, q) for q in (v if t in ('_k', '_kc', '_v2') else [])]
    json.dump(out, open(f'/tmp/plan/legs281_{era}.json', 'w'), default=float)
def main():
    import planlib as L, planlib2 as Q, batch278 as b8; from batch243 import COST2
    ERAS, hh, key, CELLS, N, END = b8.ERAS, b8.hh, b8.key, b8.CELLS, b8.N, b8.END; BASE = b8.BASE + '_t'; Q.D = pd.read_pickle(f'{b8.TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; I = {}; S = dict(Q.SMALL, ls=1., lf=1.); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}
    def ix(e, T, n, seed=1, block=21, skip=''):
        q = (e, T, n, seed, block, skip)
        if q not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; good = np.array([i for i, x in enumerate(d) if x < END and not (skip and x[:4] == skip)]); I[q] = good[L.boot(len(good), n, T, seed, block)]
        return I[q]
    def full(tag, seed=1, block=21, quick=False, T=504, skip=''):
        out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 126, 252, T), idx=ix(e, T, N, seed, block, skip)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean()); out[key(e, h)] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
            if not quick: r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=tag, hz=(756,), idx=ix(e, 756, N, seed, block, skip))[:, 0]; l = Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=tag, start=L.START, hz=(756,), idx=ix(e, 756, N // 2, seed, block, skip), cover=2.0)[:, 0, 0]; out[key(e, h)].update(replaced_a_year=float(r[:, 0].mean()) / 3, ladder=float(np.median(l)))
        L._C.clear(); Q._F.clear(); return out
    pc = lambda a, b: 100 * (a / b - 1); show = lambda P, B: {q: f"{P[q]['avg']:.0f} ({pc(P[q]['avg'], B[q]['avg']):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, 6m {P[q]['in_6m'] - B[q]['in_6m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}" + (f", first year {pc(P[q]['first_year'], B[q]['first_year']):+.1f}%, again {pc(P[q]['replaced_a_year'], B[q]['replaced_a_year']):+.1f}%, ladder {pc(P[q]['ladder'], B[q]['ladder']):+.1f}%" if 'ladder' in P[q] else '') for q in B}
    def lines(P, B): d = dict(money=all(P[q]['avg'] >= B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), in_3m=all(P[q]['in_3m'] >= B[q]['in_3m'] - 1 for q in B), alive=all(P[q]['alive'] >= B[q]['alive'] - .5 for q in B)); mean = float(np.mean([pc(P[q]['avg'], B[q]['avg']) for q in B])); return {**{k: bool(v) for k, v in d.items()}, 'average': round(mean, 1), 'PASSES': bool(all(d.values()) and mean >= 4)}
    B = full(BASE); R, W, V = {}, {}, {}; print('reference (from Monday, Tokyo out at 11:25)', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True)
    for a, t in ARMS.items(): R[a] = full(BASE + t); W[a] = lines(R[a], B); print(a, show(R[a], B), W[a], flush=True)
    print('BATCH 281', 'PASSES' if W['(a) the whole book']['PASSES'] else 'NOT PASSED')
    for a, t in VAR.items(): P = full(BASE + t, quick=True); V[a] = lines(P, B); print('   attack:', a, show(P, B), V[a], flush=True)
    for a, k in {'2020 left out': dict(skip='2020'), 'other draws': dict(seed=7), 'blocks of 5 days': dict(block=5), 'blocks of 63 days': dict(block=63), 'three years': dict(T=756)}.items(): P, B2 = full(BASE + '_k', quick=True, **k), full(BASE, quick=True, **k); V[a] = lines(P, B2); print('   attack:', a, show(P, B2), V[a], flush=True)
    Y = {}
    for e in ERAS:
        for t in (BASE, *(BASE + x for x in ARMS.values())):
            F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); fx, _ = Q.stream(e, t); tot = {'steps': F['se'] * (F['cr'] - float(F['markup'][0]) / 252) + F['sk'] * F['sR'] + F['tk'] + fx, 'funded': F['fe'] * (F['cr'] - float(F['markup'][0]) / 252) + F['fk'] * F['fR'] + F['tk'] + fx}; Y[f'{e} {t}'] = {q: (round(float(v.mean() * 25200), 1), round(float(v.std() * 252 ** .5 * 100), 1), round(float(v.mean() / v.std() * 252 ** .5), 3)) for q, v in tot.items()}
    print('all parts added up (% a year, swing, Sharpe)', Y); json.dump(dict(prereg='analysis/BATCH281_PREREG.md', histories=N, cost_bp=COST, base=B, arms=R, lines=W, attack=V, sums=Y, legs={e: json.load(open(f'/tmp/plan/legs281_{e}.json')) for e in ERAS if os.path.exists(f'/tmp/plan/legs281_{e}.json')}), open(os.environ.get('J266', f'{A}/batch281.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'ask': ask()
    elif CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
