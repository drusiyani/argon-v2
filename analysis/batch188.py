"""Batch 188 (analysis/BATCH188_PREREG.md): the day stop as it really works, and on the broker's server.
python analysis/batch188.py variants | arms | pick | stress | look (one era per process, ARGON_DATA) | jobs | speed | combine"""
import os, sys, csv, glob, json, bisect, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
from batch150 import ERAS
q.V += ',path=1'; H = ('full', 'half'); X2 = ('d_gR', 1.0, 1.0, 1.0)
g = lambda t=None, **k: dict(cl=1, halt=1, idle=2, x2=X2, **({'tguard': t} if t else {}), **k)
REC = {'F': ('base', .9, 'base', .7), 'R': ('q25', 1.1, 'q0', .9)}
DG = {'touch40': None, 'poll40': ('poll', .04, .0005), 'srv40': ('srv', .04, .001), 'srv45': ('srv', .045, .001), 'srv46': ('srv', .046, .001), 'srv47': ('srv', .047, .001), 'poll45': ('poll', .045, .0005), 'srv46 slip .3': ('srv', .046, .003), 'srv45 slip .3': ('srv', .045, .003)}
q.ARMS = {f'{r} {n}': REC[r] + (g(**({'dg': v} if v else {})),) for r in REC for n, v in DG.items()}; q.ARMS['T poll40'] = REC['F'] + (g(.085, dg=DG['poll40']),)
KEEP = q.KEEP + ('day_stop',)
def runner(era, tmp):
    """b183's runner with the minute-by-minute day records next to the usual ones."""
    import batch165 as b5, challenge as ch
    if not hasattr(b5, '_second0'): b5._second0 = b5.second
    cur = {}
    def load(day, suf):
        z = np.load(f'{ch.TMP}/path_{era}{suf}.npz'); n = len(day['d']); assert list(z['d'][-n:]) == list(day['d']); return dict(g=z['g'][-n:], nl=z['nl'][-n:], cr=z['cr'][-n:], R=z['R'][-n:])
    def second(day, era_, suf): b5._second0(day, era_, suf); day['pm'] = load(day, cur['s']); day['pm2'] = load(day, suf)
    b5.second = second; go0 = q.runner(era, tmp)
    def go(a, *k, **kw): cur['s'] = '_' + q.rec(q.ARMS[a][0], q.ARMS[a][1], 's', kw.get('x', '')); return go0(a, *k, **kw)
    return go
def load(): return {e: {a: v for r in ('F', 'R') for a, v in json.load(open(f'/tmp/b188_{e}_{r}.json')).items()} for e in ERAS}
def decide(J, cand='srv46'):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; out = {}
    for r in REC:
        p, c = f'{r} poll40', f'{r} {cand}'
        o = dict(score=sc(c, L) >= 1.05 * sc(p, L), era2=all(y(c, D, h) >= y(p, D, h) for h in H), accounts=all(y(c, e, h, 'accounts_bought') <= y(p, e, h, 'accounts_bought') + .1 for e in ERAS for h in H), speed=all(y(c, e, h, 'funded_3m_pct') >= y(p, e, h, 'funded_3m_pct') - 2 for e in ERAS for h in H),
                 neighbours=all(sc(f'{r} {n}', e) > sc(p, e) for n in ('srv45', 'srv47') for e in ERAS), slippage=sc(f'{r} {cand} slip .3', L) >= 1.03 * sc(p, L)); o = {k: bool(v) for k, v in o.items()}; o['ok'] = all(o.values()); out[r] = o
    return out, {a: {e: round(sc(a, e) / sc(a[:2] + 'poll40', e) - 1, 4) for e in ERAS} for a in J[ERAS[0]] if a[0] in REC}
def jobs():
    """Every distinct calendar day on which srv46 fires in the plain state: the minute, equity at its open, and % of the account per % of price."""
    import challenge as ch; f = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'); from zoneinfo import ZoneInfo; J = {}
    for e in ERAS:
        for r, (s, k, fs, fk) in REC.items():
            for st, x, K, c0 in (('steps', s, k, 1.0), ('funded', fs, fk, .75)):
                suf = '_' + q.rec(x, K, 's' if st == 'steps' else 'f'); z = np.load(f'{ch.TMP}/path_{e}{suf}.npz'); D = json.load(open(f'{ch.TMP}/days_{e}{suf}.json'))['rows']; w = np.array([v[1] for v in D[-len(z['d']):]]); assert [v[0] for v in D[-len(z['d']):]] == list(z['d'])
                kk = K / 100 * np.clip(1 / np.maximum(w, 1e-6), .5, 1.5); en = c0 * w; XL = en[:, None] * z['g'][:, :, 0] + kk[:, None] * z['g'][:, :, 2]; XO = en[:, None] * z['g'][:, :, 1] + kk[:, None] * z['g'][:, :, 3]; T = np.where(np.isnan(XL), 1, XL) <= -.046
                for i in np.flatnonzero(T.any(axis=1)):
                    if str(z['d'][i]) < '2015-09-01': continue
                    m = int(T[i].argmax()); lo = z['g'][i, m, 0]; op = z['g'][i, m, 1]; J[f"{z['d'][i]}|{570 + m}|{e[:4]} {r} {st}"] = (float(XO[i, m]), float(XL[i, m]))
    json.dump(J, open('/tmp/b188_jobs.json', 'w')); mins = sorted({tuple(k.split('|')[:2]) for k in J})
    for d, m in mins: t = dt.datetime.combine(dt.date.fromisoformat(d), dt.time(int(m) // 60, int(m) % 60), ZoneInfo('America/New_York')).timestamp(); print(f'{d}_{m}', f(t - 5), f(t + 95))
def speed():
    from zoneinfo import ZoneInfo; J = json.load(open('/tmp/b188_jobs.json')); TK = {}; R = {}; miss = 0
    for k, (xo, xl) in J.items():
        d, m, who = k.split('|'); key = f'{d}_{m}'
        if key not in TK:
            T = []
            for f in glob.glob(f'/tmp/dks/{key}/*.csv'):
                with open(f) as fh:
                    r = csv.reader(fh); h = [x.strip().lower() for x in next(r, [])]
                    if 'askprice' in h: ia, ib = h.index('askprice'), h.index('bidprice'); T += [(int(float(x[0])) / 1000, (float(x[ia]) + float(x[ib])) / 2) for x in r if len(x) > max(ia, ib)]
            TK[key] = sorted(T)
        T = TK[key]; t0 = dt.datetime.combine(dt.date.fromisoformat(d), dt.time(int(m) // 60, int(m) % 60), ZoneInfo('America/New_York')).timestamp(); ts = [x[0] for x in T]; i0 = bisect.bisect_left(ts, t0); i1 = bisect.bisect_left(ts, t0 + 60)
        if i1 - i0 < 10: miss += 1; continue
        p0 = T[i0][1]; P = [x[1] / p0 - 1 for x in T[i0:i1 + 40]]; lo, hi = min(P[:i1 - i0]), max(P[:i1 - i0]); lng = abs(lo) >= hi if abs(xl - xo) > 0 else True   # the account loses the way the minute went
        ext = lo if lng else hi
        if ext == 0: miss += 1; continue
        E = (xl - xo) / ext; X = [xo + E * x for x in P]; j = next((n for n, x in enumerate(X) if x <= -.046), None)
        if j is None: miss += 1; continue
        at = lambda s: X[max(j, min(len(X) - 1, bisect.bisect_right(ts, T[i0 + j][0] + s) - 1 - i0))]
        R[k] = dict(first=X[j], s03=at(.3), s1=at(1.0), size=abs(E), before=X[j - 1] if j else xo)
    out = dict(stops=len(J), measured=len(R), no_ticks=miss)
    for s in ('first', 's03', 's1'):
        v = np.array([100 * x[s] for x in R.values()]) if R else np.zeros(1); out[s] = dict(average=round(float(v.mean()), 3), worst_10_pct=round(float(np.quantile(v, .1)), 3), worst_1_pct=round(float(np.quantile(v, .01)), 3), worst=round(float(v.min()), 3), beyond_5_pct=round(100 * float((v <= -5).mean()), 2))
    out['size_x_median'] = round(float(np.median([x['size'] for x in R.values()])), 2) if R else None; out['worst_five'] = sorted(((k, round(100 * x['s03'], 2)) for k, x in R.items()), key=lambda x: x[1])[:5]; json.dump(out, open('/tmp/b188_speed.json', 'w'), indent=1); print(json.dumps(out)[:1500])
def combine():
    J = load(); dec, lift = decide(J); X = {e: {c: {a: v for r in REC for a, v in json.load(open(f'/tmp/b188s_{e}_{r}.json'))[c].items()} for c in q.CELLS} for e in ERAS}; ch_ = {r: {f'{e[:4]} {c}': round(X[e][c][f'{r} srv46'] / X[e][c][f'{r} poll40'] - 1, 4) for e in ERAS for c in X[e]} for r in REC}; sp = json.load(open('/tmp/b188_speed.json')) if os.path.exists('/tmp/b188_speed.json') else {}
    st = {r: bool(sum(v > 0 for v in x.values()) >= 20 and min(x.values()) >= -.03) for r, x in ch_.items()}; tick = sp.get('s03', {}).get('beyond_5_pct', 99) <= 1; ok = all(dec[r]['ok'] and st[r] for r in REC) and tick; d45, _ = decide(J, 'srv45')
    json.dump(dict(prereg='analysis/BATCH188_PREREG.md', arms=J, score_against_poll40=lift, decision=dec, decision_if_srv45=d45, stress=ch_, stress_ok=st, speed=sp, ticks_ok=bool(tick), passed=bool(ok), look={'2026': json.load(open('/tmp/b188_look.json'))} if os.path.exists('/tmp/b188_look.json') else None), open(f'{A}/batch188.json', 'w'), indent=1)
    for a in J[ERAS[0]]: print(f'{a:16}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift.get(a), {e[:4]: J[e][a]['full'].get('day_stop') for e in ERAS})
    print('DECISION', dec); print('STRESS', {r: (sum(v > 0 for v in x.values()), min(x.values()), max(x.values())) for r, x in ch_.items()}, st, 'ticks ok', tick); print('PASSED' if ok else 'NOT PASSED')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'jobs': jobs()
    elif m == 'speed': speed()
    elif m == 'combine': combine()
    elif m == 'pick': print('so far', *decide(load()), sep='\n')
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); wh = sys.argv[2] if len(sys.argv) > 2 else 'L'; go = runner(era, f'batch188_tmp{wh}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in q.ARMS if a[0] == wh or (a[0] == 'T' and wh == 'F') for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b188_{era}_{wh}.json', 'w'))
        elif m == 'stress':
            import batch86 as b, batch106 as b6; n = [0]
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one; json.dump({c: {a: go(a, c)['edge']['net_per_year'] for a in (f'{wh} poll40', f'{wh} srv46')} for c in q.CELLS}, open(f'/tmp/b188s_{era}_{wh}.json', 'w'))
        elif m == 'look':
            import batch86 as b, batch106 as b6; out = {}
            for a in ('T poll40', 'F poll40', 'F srv46', 'R poll40', 'R srv46'):
                got = {}
                def sim(day, c, idx, o):
                    if not got:
                        ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-01')
                        for i in [i for i in range(i0, len(ds)) if ds[i] <= '2026-11-20']:
                            tr = []; r = b6.campaign(day, c, np.array([list(range(i, len(ds)))]), dict(o, trace=tr)); got[ds[i]] = dict(steps=r['steps_passed'], lost=r['failures'], eq=round(5000 * r['final_eq']), net=r.get('net_median'))
                            if i == i0: got['path'] = [(ds[x['j']][5:], round(100 * x['ret'], 2), round(5000 * x['eq_after']), x['phase'], 'pass' if x['passed'] else 'LOST' if x['failed'] else 'stop' if x['guard'] else '') for x in tr]
                    return b6.campaign(day, c, idx[:20], o)
                b.simulate = sim; go(a, q.CELLS[0]); out[a] = dict(got)
            json.dump(out, open('/tmp/b188_look.json', 'w'), indent=0)
