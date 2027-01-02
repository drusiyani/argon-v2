"""Batch 298 (analysis/BATCH298_PREREG.md): the changes all four blind picks of batch 295 agree on. python analysis/batch298.py save | variants | dump | legs (one era per process, ARGON_DATA) | main   (years21.yml)"""
import os, sys, json, ctypes, itertools, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; hh = ('full', 'half')
import batch295 as b, planlib as L, planlib2 as Q
b.ALL = [(1., 1., 1), (1., .5, 1), (0., 1., 1), (0., .5, 1)]; f8 = b.f8; N0, N1 = b.N0, b.N1; S4 = dict(b.S)
def mk(ql=0, at=0, cs=0, cf=0, eu=0): return (.5 if cs else 1., .75 if cf else 1., 1., 1., 0. if ql else 1., .5 if at else 1., .5 if at else 1., 1, 1, 1., 1., eu, .85, .8)
MIX = {'T': mk(), 'A': mk(1, 1), 'M': mk(1, 1, 1, 0, 1), 'M without the euro hour': mk(1, 1, 1, 0, 0), 'P': mk(1, 1, 1, 1, 1)}
S8 = {f'{i + 1}: {x} to {y}': ('all', x, y) for i, (x, y) in enumerate((('2005-10-01', '2008-02-01'), ('2008-02-01', '2010-06-05'), ('2010-07-01', '2013-02-01'), ('2013-02-01', '2015-09-01'), ('2015-09-01', '2018-05-01'), ('2018-05-01', '2021-01-01'), ('2021-01-01', '2023-12-01'), ('2023-12-01', '2026-11-01')))}
def join(eras):
    """the data sets one after the other, as one made of all days"""
    cat = lambda v: np.ascontiguousarray(np.concatenate(v))
    def part(D, key):
        P = [D[(e,) + key] for e in eras]; nu = max(p['nu'] for p in P); pad = lambda a: np.hstack([a, np.repeat(a[:, -1:], nu - a.shape[1], axis=1)]) if a.shape[1] < nu else a
        return dict(g=cat([p['g'] for p in P]), nu=nu, **{h: {k: f8(cat([pad(p[h][k]) if k in ('UA', 'UB') else p[h][k] for p in P])) for k in P[0][h]} for h in hh})
    for m in b.ALL: b.PS[('all',) + m] = part(b.PS, m); b.PF.setdefault(('all',) + m[1:], None) or b.PF.__setitem__(('all',) + m[1:], part(b.PF, m[1:]))
    off = np.cumsum([0] + [len(b.CO[e]['d']) for e in eras]); b.CO['all'] = dict(d=sum((b.CO[e]['d'] for e in eras), []), carry=b.CO[eras[0]]['carry'], **{h: {k: f8(cat([b.CO[e][h][k] for e in eras])) for k in b.CO[eras[0]][h]} for h in hh}); assert b.CO['all']['d'] == sorted(set(b.CO['all']['d'])) and len({round(b.CO[e]['carry'], 9) for e in eras}) == 1
    b.CL['all'] = dict(j=cat([b.CL[e]['j'] + o for e, o in zip(eras, off)]), a=b.CL[eras[0]]['a'], b=b.CL[eras[0]]['b'], **{k: cat([b.CL[e][k] for e in eras]) for k in ('lo', 'op', 'tot', 'st', 'side', 'O', 'C')})
    for k in [k for k in b.FX if k[0] == eras[0]]: b.FX[('all',) + k[1:]] = tuple(cat([b.FX[(e,) + k[1:]][i] for e in eras]) for i in range(4))
def none(D, h='half'): return {k: 2 * D['half'][k] - D['full'][k] if k in ('R', 'sr', 'cr', 'UA', 'UB', 'tk', 'sc') else D['full'][k] for k in D['full']}
def paths(e, h, mix, idx, start=b.START, hz=(63, 126, 252, 504), fx=None):
    """batch 295's cell() on given days -> histories x horizons x planlib.COLS. h 'none': no edge anywhere"""
    b.LIB = b.LIB or b.lib(); M = dict(zip(b.K, mix)); c = b.CO[e]; ps, pf = b.PS[(e, M['quantlab'], M['atr_steps'], M['expiry_sp'])], b.PF[(e, M['atr_funded'], M['expiry_sp'])]; pick = (lambda D: none(D)) if h == 'none' else (lambda D: D[h]); fs, ss, cc = dict(pick(pf)), pick(ps), pick(c); g1 = pf['g']
    if M['closing']: a1, b1, d1, g1 = b.closing(e, M['atr_funded'], M['expiry_sp'], M['core_funded'] / M['tickets_funded']); fs.update(R=a1 if h == 'full' else b1 if h == 'half' else 2 * b1 - a1, sr=pf['full']['sr'] if h == 'full' else d1 if h == 'half' else 2 * d1 - pf['full']['sr'])
    ty, lv, _ = Q.rows({'5K': dict(Q.SMALL, cs=M['core_steps'], ks=M['tickets_steps'], ls=1., ts=M['tokyo'], cf=M['core_funded'], kf=M['tickets_funded'], lf=1., tf=M['tokyo'], stop=M['day_stop'])}); ty[:, 13] = M['step2']; f0, g0, f1, gx = b.FX[(e, h) + ((fx,) if fx else ())]; cu, eu = M['currency'], M['euro_hour']; f = f8(cu * f0 + eu * f1); gf = np.ascontiguousarray(cu * g0 + eu * gx, np.float32)
    dd = [ss[k] for k in ('e', 'k', 'R', 'sr', 'UA', 'UB')] + [fs[k] for k in ('e', 'k', 'R', 'sr', 'UA', 'UB')] + [ss['cr'], fs['cr']] + [cc[k] for k in ('tk', 'hs', 'nl', 'sc', 'wt')] + [ss['flat'], fs['flat']]; dd = [f8(v) for v in dd]; gg = [ps['g'], np.ascontiguousarray(g1, np.float32)]; idx = np.ascontiguousarray(idx, np.int32); n, T = idx.shape; hz = np.array(sorted({min(x, T) for x in hz} | {T}), np.int32); out = np.empty((n, len(hz), len(L.COLS))); P, d = L.P, ctypes.c_double; x0, n0 = start or (0., 0); nu = np.array([ps['nu'], pf['nu']], np.int32); ty, lv = np.ascontiguousarray(ty), np.ascontiguousarray(lv); od, ow = np.zeros(1, np.int32), np.array([2], np.int32)
    b.LIB.plans(n, T, P(idx), P(f), P(gf), (ctypes.c_void_p * len(dd))(*[v.ctypes.data for v in dd]), (ctypes.c_void_p * 2)(*[v.ctypes.data for v in gg]), P(nu), d(c['carry']), d(L.SPREAD), P(ty), P(lv), len(lv), 1, P(od), P(ow), d(1.), d(0.), 0, d(x0), n0, d(.95), 3, 10, 10, 0, d(.965), d(0.), d(0.), len(hz), P(hz), P(out)); return out, hz
C = {k: i for i, k in enumerate(L.COLS)}
def tell(out, hz):
    z = out[:, -1]; fu = lambda i: 100 * float((out[:, i, C['funded']] > 0).mean()); t = z[z[:, C['t_fund']] >= 0, C['t_fund']]; at = lambda x: list(hz).index(x) if x in hz else -1
    return dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(out[:, at(252), 0].mean()), nothing=100 * float((z[:, 0] <= 0).mean()), funded=fu(-1), in_3m=fu(at(63)), in_6m=fu(at(126)), months=float(np.median(t) + 1) / 21 if len(t) else None, alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()), lost=100 * float((z[:, C['ph']] == 0).mean()) if False else None)
def main():
    import batch286 as b6; from batch243 import COST2
    Q.COST = COST2; T0 = pd.read_pickle(f'{b.TMP}/tickets.pkl'); H1 = b6.hour().reindex(columns=T0.columns); DEAD = H1.assign(r=H1.r - H1.r.mean()); eras = [e for e in b.ERAS3 if os.path.exists(f'{L.TMP}/close_{e}.npz')]
    for e in eras:
        b.load(e)
        for h, ed in (('full', 1.), ('half', .5), ('none', 0.)):
            for nm, D2, e2 in ((None, H1, ed), ('euro dead', DEAD, 1.)):
                r = []
                for D, x in ((T0, ed), (D2, e2)): Q.D = D; Q._F.clear(); r += list(Q.stream(e, '_m000', edge=x))
                b.FX[(e, h) + ((nm,) if nm else ())] = tuple(r)
    join(eras); d = b.CO['all']['d']; out = dict(prereg='analysis/BATCH298_PREREG.md', start=b.START, mixes={k: dict(zip(b.K, v)) for k, v in MIX.items()}, days=(d[0], d[-1], len(d))); av = lambda R, k: float(np.mean([R[h][k] for h in hh])); pc = lambda x, y: round(100 * (x / y - 1), 1)
    # 1. real days, real order
    a0 = next(i for i, x in enumerate(d) if x >= '2005-10-01'); z0 = next((i for i, x in enumerate(d) if x >= '2026-11-01'), len(d)); st = np.arange(a0, z0 - 504 + 1, 5); idx = st[:, None] + np.arange(504)[None, :]; R1 = {m: {h: tell(*paths('all', h, MIX[m], idx)) for h in hh} for m in MIX}; out['real_order'] = dict(starts=len(st), **R1)
    for m in MIX: print('REAL ORDER', m, {h: {k: round(v, 1) for k, v in R1[m][h].items() if v is not None} for h in hh}, '| money against today', pc(av(R1[m], 'avg'), av(R1['T'], 'avg')), 'funded', round(av(R1[m], 'funded') - av(R1['T'], 'funded'), 1), flush=True)
    W1 = dict(funded_T=av(R1['M'], 'funded') >= av(R1['T'], 'funded') + 3, funded_A=av(R1['M'], 'funded') >= av(R1['A'], 'funded'), money_T=av(R1['M'], 'avg') >= av(R1['T'], 'avg'), money_A=av(R1['M'], 'avg') >= .97 * av(R1['A'], 'avg')); print('lines 1', W1)
    by = {}
    for m in ('T', 'A', 'M'):
        o, _ = paths('all', 'full', MIX[m], idx); y = np.array([d[i][:4] for i in st]); by[m] = {q: (round(100 * float((o[y == q, -1, C['funded']] > 0).mean())), round(float(o[y == q, -1, 0].mean()))) for q in sorted(set(y))}
    out['real_order']['by_start_year_funded_money'] = by; [print('   by the year of the start', m, by[m]) for m in by]
    # 2. eight exams
    b.S = S8; b.HAVE = list(S8); combos = {c: mk(*c) for c in itertools.product((0, 1), repeat=5)}; E1 = {c: b.ev(x) for c, x in combos.items()}; usd, mean, m_ = b.usd, b.mean, b.m; T = (0,) * 5; fin = dict(n=N1, seed=11); J = {}
    for nm, ok in (('all five changes', lambda c: True), ("batch 292's two", lambda c: not any(c[2:]))):
        q = {}
        for s in S8:
            tr = [x for x in S8 if x != s]; can = [c for c in combos if ok(c) and mean(E1[c], tr, 'funded') >= mean(E1[T], tr, 'funded')]; p = max(can, key=lambda c: usd(E1[c], tr)); P, B = b.ev(combos[p], **fin), b.ev(combos[T], **fin); q[s] = dict(pick=p, seen=pc(usd(E1[p], tr), usd(E1[T], tr)), unseen=pc(m_(P, s), m_(B, s)), dollars=(round(m_(P, s)), round(m_(B, s))), funded=round(m_(P, s, 'funded') - m_(B, s, 'funded'), 1))
        J[nm] = dict(blocks=q, dollars=float(np.mean([v['dollars'][0] for v in q.values()])), today=float(np.mean([v['dollars'][1] for v in q.values()])), funded=round(float(np.mean([v['funded'] for v in q.values()])), 2)); J[nm]['gain'] = pc(J[nm]['dollars'], J[nm]['today']); print('EIGHT EXAMS', nm, 'unseen money', J[nm]['gain'], 'funded', J[nm]['funded'], {s[:1]: (v['pick'], v['seen'], v['unseen'], v['funded']) for s, v in q.items()}, flush=True)
    F = {k: b.ev(MIX[k], **fin) for k in MIX}; out['eight_exams'] = dict(machines=J, fixed_mixes={k: dict(money={s[:1]: pc(m_(F[k], s), m_(F['T'], s)) for s in S8}, dollars=pc(usd(F[k], S8), usd(F['T'], S8)), funded=round(mean(F[k], S8, 'funded') - mean(F['T'], S8, 'funded'), 2)) for k in MIX}); [print('   fixed', k, v) for k, v in out['eight_exams']['fixed_mixes'].items()]
    X = J['all five changes']; W2 = dict(gain=X['gain'] >= 5, behind=sum(v['unseen'] < -5 for v in X['blocks'].values()) <= 2, fair=X['dollars'] >= J["batch 292's two"]['dollars']); print('lines 2', W2)
    # 3. the new part worth nothing; nothing worth anything
    H = [s for s in S4 if S4[s][0] in eras]; b.S = S4; D3 = {}
    for fx, h2 in ((None, hh), ('euro dead', hh), (None, ('none',))):
        for k in MIX: D3[(fx or ('as tested' if h2 == hh else 'no edge at all'), k)] = {s: {h: tell(*paths(S4[s][0], h, MIX[k], b.ix(s, 504, N0, 1, 21), fx=fx)) for h in h2} for s in H}
    dol = lambda R: float(np.mean([v['avg'] for s in R.values() for v in s.values()])); fu = lambda R, k='funded': float(np.mean([v[k] for s in R.values() for v in s.values()])); T3 = {}
    for q in dict.fromkeys(k[0] for k in D3): T3[q] = {k: dict(dollars=round(dol(D3[(q, k)])), against_today=pc(dol(D3[(q, k)]), dol(D3[(q, 'T')])) if dol(D3[(q, 'T')]) > 0 else None, funded=round(fu(D3[(q, k)]), 1), in_3m=round(fu(D3[(q, k)], 'in_3m'), 1), in_6m=round(fu(D3[(q, k)], 'in_6m'), 1), first_year=round(fu(D3[(q, k)], 'first_year')), alive=round(fu(D3[(q, k)], 'alive'), 1), nothing=round(fu(D3[(q, k)], 'nothing'), 1)) for k in MIX}; [print(q, '|', k, v) for k, v in T3[q].items()]
    out['worst_cases'] = T3; Z = T3['euro dead']; W3 = dict(funded=Z['M']['funded'] >= Z['T']['funded'], money=Z['M']['dollars'] >= Z['T']['dollars']); print('lines 3', W3)
    # read only: since 2 November 2026
    if 'databento' in eras:
        e = 'databento'; de = b.CO[e]['d']; i0 = next(i for i, x in enumerate(de) if x >= '2026-11-02'); NV = {}
        for k in ('T', 'A', 'M', 'M without the euro hour'):
            M = dict(zip(b.K, MIX[k])); ps = b.PS[(e, M['quantlab'], M['atr_steps'], 1)]['full']; c = b.CO[e]['full']; f0, _, f1, _ = b.FX[(e, 'full')]; day = (M['core_steps'] * ps['e'] * (ps['cr'] - b.CO[e]['carry']) + ps['k'] * ps['R'] + c['tk'] + f0 + M['euro_hour'] * f1)[i0:]; one, hz = paths(e, 'full', MIX[k], np.arange(i0, len(de))[None, :], start=None, hz=()); o = one[0, -1]; many = []
            for s in range(i0, len(de) - 3): w, _ = paths(e, 'full', MIX[k], np.arange(s, len(de))[None, :], start=None, hz=()); many.append((float(w[0, -1, C['funded']]), float(w[0, -1, C['ph']]), float(w[0, -1, C['x']])))
            NV[k] = dict(sum_pct=round(100 * float(day.sum()), 1), worst_day=round(100 * float(day.min()), 1), stage=int(o[C['ph']]), level=round(float(o[C['x']]), 3), starts=len(many), lost=sum(x[2] == 0 for x in many), in_step_2_or_better=sum(x[1] >= 2 or x[0] > 0 for x in many)); print('since 2 Nov 2026', k, NV[k])
        out['since_2_nov'] = NV
    W = {'1': W1, '2': W2, '3': W3}; out['lines'] = {k: {q: bool(v) for q, v in w.items()} for k, w in W.items()}; out['holds'] = bool(all(all(w.values()) for w in W.values())); print('BATCH 298', 'ALL THREE HOLD: M is the offer' if out['holds'] else "DOES NOT HOLD: batch 292's mix stays the offer", out['lines'])
    json.dump(out, open(os.environ.get('J298', f'{A}/batch298.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as z; z.save()
    elif CMD == 'variants': b.variants()
    elif CMD == 'dump': b.dump(era)
    elif CMD == 'legs': b.legs(era)
    else: main()
