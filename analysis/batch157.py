"""Batch 157 (analysis/BATCH157_PREREG.md): the opening-candle side and the later exit, own-R replication and campaign.
  python analysis/batch157.py own            (one era per process: ARGON_DATA)
  python analysis/batch157.py run <arm>:<financing> ...   |   combine"""
import os, sys, json, random, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
ARMS = ('n', 'late', 'oc', 'oct', 'oclate'); MK = {'6': 0.06, 'live': 0.0073}; ERAS = ('lockbox2010', 'databento'); SPLIT = '2015-09-01'
era = lambda d: '2010-15' if d < SPLIT else '2015-20' if d < '2021-01-01' else '2021-26'
summ = lambda xs: dict(n=len(xs), sum=round(sum(xs), 1), mean=round(st.mean(xs), 4), t=round(st.mean(xs) / max(1e-9, st.pstdev(xs) / len(xs) ** .5), 2)) if len(xs) > 2 else dict(n=len(xs))
def own():
    os.environ['ARGON_FULL'] = '1'
    import common as c, noisetrend as NT
    c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); out = dict(cells={}, raw=[])
    def side_of(s):
        b5, E, _, _ = c.bars5(s, 12); P = c.prep(s); return {P[7][b[1]]: (1 if b[6] > E[j] else -1) for j, b in enumerate(b5) if P[6][b[1]] == 570}
    jobs = [('atrband', 'NQ'), ('atrband', 'ES'), ('noisetrend', 'NQ'), ('noisetrend', 'ES')] + ([('noisetrend', 'YM'), ('noisetrend', 'RTY')] if c.DATA == 'databento' else [])
    for k, s in jobs:
        try: OC = side_of(s); T = [t for t in (c.atrband(s) if k == 'atrband' else NT.trades(c, s)) if t['cost'] <= .1 and t['date'] in OC]
        except Exception as e: out['cells'][f'{k} {s}'] = dict(error=f'{type(e).__name__}: {e}'[:200]); print(k, s, 'ERROR', e); continue
        for x in sorted({era(t['date']) for t in T}):
            r = {f: [t['gross'] - t['cost'] for t in T if era(t['date']) == x and (OC[t['date']] == t['side']) == f] for f in (True, False)}
            out['cells'][f'{k} {s} {x}'] = dict(same=summ(r[True]), against=summ(r[False]))
        if k == 'noisetrend' and s in ('NQ', 'ES'): out['raw'] += [(t['date'], round(t['gross'] - t['cost'], 4), OC[t['date']] == t['side'], s) for t in T if t['date'] >= SPLIT]
        print(k, s, {q: v for q, v in out['cells'].items() if q.startswith(f'{k} {s}')}, flush=True)
    json.dump(out, open(f'/tmp/b157_own_{c.DATA}.json', 'w'))
def combine():
    from batch150 import row, cmp
    O = [json.load(open(f'/tmp/b157_own_{e}.json')) for e in ERAS]; cells = {**O[0]['cells'], **O[1]['cells']}; raw = [tuple(x) for o in O for x in o['raw']]
    fresh = [k for k in ('atrband NQ 2015-20', 'atrband NQ 2021-26', 'atrband ES 2015-20', 'atrband ES 2021-26', 'noisetrend YM 2021-26', 'noisetrend RTY 2021-26')]
    good = {k: bool(cells.get(k, {}).get('same', {}).get('mean', -9) > cells.get(k, {}).get('against', {}).get('mean', 9)) for k in fresh}
    diff = lambda lab: st.mean(x[1] for x, q in zip(raw, lab) if q) - st.mean(x[1] for x, q in zip(raw, lab) if not q)
    # shuffle whole (day, market) labels; days keep both markets' labels together
    ds = sorted({x[0] for x in raw}); lab = {}
    for d, r, f, s in raw: lab.setdefault(d, {})[s] = f
    real = diff([x[2] for x in raw]); rnd = random.Random(7); ge = 0; keys = {tuple(sorted(lab[d])): [] for d in ds}
    for d in ds: keys[tuple(sorted(lab[d]))].append(d)
    for _ in range(10000):
        m = {}
        for k, dd in keys.items(): q = dd[:]; rnd.shuffle(q); m.update(zip(dd, (lab[z] for z in q)))
        ge += diff([m[x[0]][x[3]] for x in raw]) >= real
    step1 = dict(cells=good, n_good=sum(good.values()), diff=round(real, 4), p=ge / 10000, passed=bool(sum(good.values()) >= 5 and ge / 10000 < .05 / 7))
    T = {k: {a: {e: row(json.load(open(f'{A}/batch157_{a}_{k}_{e}.json'))['results']['x']) for e in ERAS} for a in ARMS} for k in MK}; dec = {}
    for a in ARMS[1:]:
        q = {k: cmp(T[k][a], T[k]['n'], 1.05) for k in MK}
        for k in MK:
            q[k]['size_ratio'] = bool(all(T[k][a][e]['rule_ratio'] <= T[k]['n'][e]['rule_ratio'] + .02 and T[k][a][e]['core_ratio'] <= T[k]['n'][e]['core_ratio'] + .02 for e in ERAS)); q[k]['ok'] = bool(q[k]['ok'] and q[k]['size_ratio'])
        q['passed'] = bool(all(q[k]['ok'] for k in MK) and (a == 'late' or step1['passed'])); dec[a] = q
    diag = {f'{a} {e}': json.load(open(f'{A}/batch157_diag_{e}_{a}.json')) for a in ARMS for e in ERAS if os.path.exists(f'{A}/batch157_diag_{e}_{a}.json')}
    json.dump(dict(prereg='analysis/BATCH157_PREREG.md', step1=step1, own=cells, table=T, decision=dec, trades=diag), open(f'{A}/batch157.json', 'w'), indent=1)
    print('STEP 1', json.dumps(step1, indent=1))
    for k in T:
        for a in T[k]: print(k, a, T[k][a])
    print('DECISION', json.dumps(dec, indent=1))
if __name__ == '__main__':
    if sys.argv[1:] == ['own']: own()
    elif sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        from batch150 import G
        b.simulate = b6.evaluate; b.RUNS = [('x', b13.cfg(1.0, .75, .5), k3.S('x', **G)[2])]
        for a in sys.argv[2:]: arm, k = a.split(':'); b.MARKUP = MK[k]; b.run_era(f'batch157_{arm}_{k}', k1.hook, suffix='_' + arm)
