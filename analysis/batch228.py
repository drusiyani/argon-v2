"""Batch 228 (analysis/BATCH228_PREREG.md): can the waiting version cope with bigger accounts? python analysis/batch228.py variants | dump (one era per process, ARGON_DATA: writes the days, checks plan.c against batch106.py) | cope"""
import os, sys, json, time
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L
hh, ERAS = L.hh, L.ERAS; T3 = 756; N = int(os.environ.get('B228_N', 5000)); NF = 4 * N; REP = {'H4': '50K', 'H5': '25K', 'W': 'W100', 'S': 'S100'}; SALE = ('25K', '50K', '100K', 'W50', 'W100', 'S50', 'S100', 'S200')
def dump(era):
    import batch225 as z, batch188 as p, batch183 as q, batch207 as z7, batch113 as b13, batch106 as b6, batch86 as b, challenge as ch
    L.dump(era, z7, p, q, 'ref'); b13._cfg0 = getattr(b13, '_cfg0', b13.cfg); full = z7.ARM['ref'][:5]; cs, cf = z7.ARM['ref'][5:]; nd = L.days(era, 'full')[0]
    OLD = np.array([[5000 * m, .05, .10, 0, 150, .8, 1., 1., .04, .046] for m in [1, 1.5, 2, 2.5, 3] + list(range(4, 60))]); ty = L.types(['5K'], {f: L.simple(f) for f in L.FAM}, L.table({f: L.simple(f) for f in L.FAM})[1]); ty[0, [0, 2, 3, 17]] = 45, 0, len(OLD) - 1, .7 * 35 / 45
    # 1. the same single histories, day by day
    K, T = 40, 504; idx = L.boot(nd, K, T, 5); TR = {}; n = [0]; go0 = p.runner(era, f'plan_tmpc_{era}'); b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk)
    def sim(day, c, ix, o):
        h = hh[n[0]]; n[0] += 1
        for i in range(K): TR[h, i] = tr = []; b6.campaign(day, c, idx[i:i + 1], dict(o, trace=tr), retry=False)
        return dict(ok=1)
    b.simulate = sim; q.ARMS['ref'] = full[:4] + (dict(full[4], renew=0, start=z.START),); go0('ref', q.CELLS[0], T=T); same = days_ = 0; bad = []; C = {c: i for i, c in enumerate(L.COLS)}
    for h in hh:
        o = L.run(era, h, ty, OLD, [0], [2], start=L.START, hz=tuple(range(1, T + 1)), idx=idx, paydays=0)
        for i in range(K):
            for t, a in enumerate(TR[h, i][:T]):
                m = o[i, t]; days_ += 1; ok = (m[C['ph']] == 0) if a['failed'] else (abs(m[C['x']] - a['eq_after']) <= 2e-4 and int(m[C['ph']]) == a['phase'])
                if not ok: bad.append((h, i, t, round(a['eq_after'], 5), a['phase'], a['failed'], round(float(m[C['x']]), 5), int(m[C['ph']]))); break
                if a['failed']: same += 1; break
            else: same += 1
    # 2. the averages, both programs on the very same histories
    ch.N_BOOT = N; avg = {h: {} for h in hh}
    for lng in (False, True):
        seen, n[0] = {}, 0
        def sim2(day, c, ix, o): seen[hh[n[0]]] = (ix, b6.campaign(day, c, ix, o) if lng else b6.campaign(day, c, ix, o, retry=False)); n[0] += 1; return dict(ok=1)
        b.simulate = sim2; q.ARMS['ref'] = full if lng else full[:4] + (dict(full[4], renew=0, start=z.START),); go0('ref', q.CELLS[0], T=T)
        for h in hh:
            ix, r = seen[h]; o = L.run(era, h, ty, OLD, [0], [1 if lng else 2], start=None if lng else L.START, hz=(T,), idx=ix[:, :T], paydays=0)[:, 0]; v = avg[h]; net = float(o[:, 0].mean())
            if lng: v.update(again=(r['net_per_year'], round(net / T * 252, 1)), accounts=(r['accounts_bought'], round(float(o[:, 3].mean()), 2)), unlucky=(r['net_p10'], round(float(np.percentile(o[:, 0], 10)))))
            else: v.update(one=(round(r['expected_net_usd'] + b.FEE, 1), round(net, 1)), middle=(round(r['net_median'], 1), round(float(np.median(o[:, 0])), 1)), funded=(r['funded_pct'], round(100 * float((o[:, 5] >= 0).mean()), 1)), alive=(r['alive_end_pct'], round(100 * float((o[:, 4] > 0).mean()), 1)))
    q.ARMS['ref'] = full
    json.dump(dict(histories=2 * K, same=same, days=days_, differences=bad[:10], averages=avg), open(f'/tmp/b228_check_{era}.json', 'w'), indent=1); print('CHECK', era, same, 'of', 2 * K, 'histories the same,', days_, 'days', bad[:6]); print(json.dumps(avg))
def money(fam, st, sets, era, h, sale=None, n=None, T=T3, full=False, **k):
    """Money a year over three years on one account that is bought again at list price whenever it is lost."""
    S = dict(sets, **{fam: st}); lv, rng = L.table(S); sale = sale or REP[fam]; kind = L.SALE[sale][1]; ty = L.types([sale], S, rng)
    if kind == 1: ty[0, 16] = st.get('days', 13)
    o = L.run(era, h, ty, lv, [0], [1], hz=(T,), N=n or N, **k); return o if full else float(o[:, 0, 0].mean()) / T * 252
def fit(fam, sets):
    E = ERAS[0]; sc = lambda s: sum(money(fam, s, sets, E, h) for h in hh) / 2; s = L.simple(fam); r = L.FAM[fam][0] / .05; best = sc(s); log = [('simple rule', round(best))]
    def look(name, grid):
        nonlocal s, best
        R = [(sc(dict(s, **g)), g) for g in grid]; v, g = max(R, key=lambda x: x[0])
        if v > best: s, best = dict(s, **g), v
        log.append((name, round(best), g))
    V = (.25, .35, .5, .6, .7, .85, 1., 1.15); W = (.4, .5, .6, .7, .85, 1., 1.15); d = L.FAM[fam][0]
    look('funded', [dict(cf=a, kf=c) for a in V for c in V]); look('steps', [dict(cs=a, ks=c) for a in W for c in W]); look('own stop', [dict(stop=round(z * d, 4)) for z in (.6, .7, .8, .85)])
    look('left in', [dict(days=z) for z in (0, 8, 13)] if fam == 'W' else [dict(buf1=a, buf2=c) for a in (0., .2) for c in (0., .04, .08, .2)]); look('cushion', [dict(cush=z) for z in (0., .5, 1.)])
    look('funded again', [dict(cf=a, kf=c) for a in V for c in V]); look('steps again', [dict(cs=a, ks=c) for a in W for c in W]); return s, log
def cope():
    chk = {e: json.load(open(f'/tmp/b228_check_{e}.json')) for e in ERAS}; near = lambda a, tol: abs(a[1] / a[0] - 1) <= tol; ok = all(c['same'] == c['histories'] and all(near(v['one'], .03) and near(v['again'], .05) for v in c['averages'].values()) for c in chk.values()); print('CHECK ok', ok)
    sets = {f: L.simple(f) for f in L.FAM}; F, dec = {}, {}
    for f in ('H4', 'H5', 'W', 'S'):
        t0 = time.time(); s, log = fit(f, sets); base = L.simple(f); m = {n: {e: {h: round(money(f, z, sets, e, h, n=NF)) for h in hh} for e in ERAS} for n, z in (('simple', base), ('fitted', s))}; a, c = m['simple'], m['fitted']; E1, E2 = ERAS
        gain = (c[E1]['full'] + c[E1]['half']) / (a[E1]['full'] + a[E1]['half']) - 1; take = gain >= .05 and all(c[E2][h] >= (1. if f == 'H5' else .97) * a[E2][h] for h in hh); F[f] = dict(fitted=s, log=log, money=m, gain_2015=round(gain, 3), taken='fitted' if take else 'simple rule'); sets[f] = s if take else base
        print(f, F[f]['taken'], round(gain, 3), s, m, round(time.time() - t0), 's', flush=True)
    R = {}; K5 = {e: {h: money('H5', sets['H5'], sets, e, h, sale='5K', n=NF) for h in hh} for e in ERAS}
    for who in ('as it is', 'simple', 'taken'):
        S = {f: (dict(L.ASIS) if who == 'as it is' else L.simple(f)) if who != 'taken' else sets[f] for f in L.FAM}
        for a in ('5K',) + SALE:
            kind, z = L.SALE[a][1:]; f = L.fam_of(kind, z); R.setdefault(a, {})[who] = c = {}
            for e in ERAS:
                for h in hh + (('none',) if who == 'taken' else ()):
                    o = money(f, S[f], S, e, h, sale=a, n=NF, full=True); x = o[:, 0]; y = float(x[:, 0].mean()) / T3 * 252; first = x[:, 5]; wins = float(x[:, 12].sum() / x[:, 3].sum()); c[f'{e[:4]} {h}'] = dict(per_year=round(y), middle_3y=round(float(np.median(x[:, 0]))), unlucky_3y=round(float(np.percentile(x[:, 0], 10))), funded_share=round(wins, 3), months_to_first=round(float(np.median(first[first >= 0]) + 1) / 21, 1) if (first >= 0).any() else None, bought=round(float(x[:, 3].mean()), 1), size_end_avg=round(float(x[:, 4].mean())), size_end_mid=round(float(np.median(x[:, 4]))), own_most=round(float(-x[:, 1].mean())), times_5k=round(y / K5[e][h], 2) if h in hh else None)
    copes = {a: {w: bool(all(v['funded_share'] >= .40 and v['per_year'] > 0 and (a == '5K' or v['times_5k'] >= 1.5) for k, v in R[a][w].items() if 'none' not in k)) for w in R[a]} for a in R}
    json.dump(dict(prereg='analysis/BATCH228_PREREG.md', check=chk, check_ok=bool(ok), families=F, sets=sets, accounts=R, copes=copes, histories=NF), open(f'{A}/batch228.json', 'w'), indent=1)
    for a in R:
        for w in R[a]: print(f'{a:5}', f'{w:9}', 'COPES' if copes[a][w] else '-', {k: (v['per_year'], v['middle_3y'], v['funded_share'], v['months_to_first'], v['bought'], v['size_end_mid'], v['times_5k']) for k, v in R[a][w].items()})
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': import batch225 as z; print(z.q.variants(['ref'], ['']))
    elif m == 'dump': dump(os.environ.get('ARGON_DATA', 'databento'))
    else: cope()
