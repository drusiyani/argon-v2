"""Batch 136 (3-hourly lab, 17 Dec): got_be15 (Gotobi breakeven at 01:15), s2_got_full (Gotobi exempt from Step 2 x0.85),
rebuy_cool (buy the next Steps account only once VXN has calmed) on ref G (analysis/BATCH136_PREREG.md).
batch106.py is not edited: its campaign() is patched in memory here."""
import os, sys, json, inspect, datetime as dt, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import numpy as np
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
def S(n, **kw): return k3.S(n, **{**G, **kw})
k1.MAP.update(gR15='u3015', gB='u30be', gB15='u30be15')
RUNS = [S('ref: G'), S('got_be15', x2=('d_gB', 1.0, 1.0, 0.75)),
        S('ref: G (1.5x cost)', x2=('d_gR15', 1.0, 1.0, 0.75)), S('got_be15 (1.5x cost)', x2=('d_gB15', 1.0, 1.0, 0.75)),
        S('s2_got_full', x2=('d_gR', 1.0, 1.0 / 0.85, 0.75)),
        S('rebuy_cool', cool=0.85), S('rebuy_cool 0.75 (diagnostic)', cool=0.75), S('rebuy_cool 1.0 (diagnostic)', cool=1.0)]

def patch_campaign():
    src = inspect.getsource(b6.campaign)
    rep = [("        if not act.any(): break\n",
            "        if not (act.any() or (ph == 6).any()): break\n"),
           ("        act = (ph == 1) | (ph == 2) | (ph == 3)\n",
            "        if opt.get('cool'):                                                            # batch 136: waiting accounts are bought\n"
            "            wt_ = ph == 6                                                              # once the core weight w >= cool\n"
            "            if wt_.any():\n"
            "                go = wt_ & (day['w'][idx[:, t]] >= opt['cool']); ph[go] = 1; nacc[go] += 1\n"
            "        act = (ph == 1) | (ph == 2) | (ph == 3)\n"),
           ("            if opt.get('ewv_reset'): ewv[again] = opt['volt'] ** 2",
            "            if opt.get('cool'): ph[again] = 6; nacc[again] -= 1                       # batch 136: not bought yet\n"
            "            if opt.get('ewv_reset'): ewv[again] = opt['volt'] ** 2"),
           ("ph[(ph == 1) | (ph == 2)] = 0", "ph[(ph == 1) | (ph == 2) | (ph == 6)] = 0")]
    for o, n in rep:
        assert src.count(o) == 1, o
        src = src.replace(o, n)
    ns = vars(b6); exec(compile(src, os.path.join(A, 'batch106.py'), 'exec'), ns)

def flows():
    """Adds u30be / u30be15 (leg B + breakeven from 01:15) to /tmp/flows5.json; writes analysis/batch136_flows.json."""
    src = open(os.path.join(A, 'flows5.py')).read().split('res = collections.defaultdict(dict)')[0]
    ns = {'__file__': os.path.join(A, 'flows5.py'), '__name__': 'f5'}; exec(compile(src, 'flows5.py', 'exec'), ns)
    UTC, first = ns['UTC'], ns['first']; M1 = dt.timedelta(minutes=1)
    res = json.load(open('/tmp/flows5.json'))
    U = ns['load']('usdjpy', lambda t: t.hour == 0 or t.hour == 1 and t.minute <= 35); W = U[0]
    def last(t, span=10):
        for k in range(span):
            x = W.get(t - k * M1)
            if x: return x
        return None
    def trade(d, be, cost=0.01):
        t0 = dt.datetime(d.year, d.month, d.day, 0, 55, tzinfo=UTC); t1 = t0.replace(hour=1, minute=30); tc = t0.replace(hour=1, minute=15)
        ti, b0 = first(W, t0); a = U[1].get(d)
        if b0 is None or not a: return None
        ent = b0[0]; risk = 0.25 * a; stop = ent + risk; worst = 0.0; t = ti; chk = False; moved = False
        while t < t1:
            if be and not chk and t >= tc:
                chk = True; p = last(tc - M1)
                if p and p[3] < ent: stop = ent; moved = True
            x = W.get(t)
            if x:
                worst = min(worst, (ent - x[1]) / risk)
                if x[1] >= stop: R = 0.0 if moved else -1.0; break
            t += M1
        else:
            _, b1 = first(W, t1)
            if b1 is None: return None
            R = (ent - b1[0]) / risk
        return {cn: (round(R - k * cost / risk, 4), round(min(worst, R) - k * cost / risk, 4)) for cn, k in (('', 1.0), ('15', 1.5))}, moved
    same = diff = nmove = 0
    for ds_, v in res.items():
        if 'u30' not in v: continue
        d = dt.date.fromisoformat(ds_); r0 = trade(d, False); r1 = trade(d, True)
        if not r0 or not r1: continue
        if abs(r0[0][''][0] - v['u30']) < 1e-3: same += 1
        else: diff += 1
        nmove += r1[1]
        for cn, (R, w) in r1[0].items(): v['u30be' + cn] = R; v['wu30be' + cn] = w
    json.dump(res, open('/tmp/flows5.json', 'w'))
    def stat(key, ys):
        xs = [v[key] for dd, v in res.items() if int(dd[:4]) in ys and key in v]
        if len(xs) < 6: return None
        return dict(n=len(xs), R=round(sum(xs), 1), t=round(stt.mean(xs) / (stt.pstdev(xs) / len(xs) ** .5), 2), hit=round(100 * sum(x > 0 for x in xs) / len(xs), 1))
    summ = dict(replica_matches_u30=same, replica_differs=diff, breakeven_moved=nmove)
    for lab, ys in (('2010-14', range(2010, 2015)), ('2015-20', range(2015, 2021)), ('2010-20', range(2010, 2021)), ('2021-26', range(2021, 2027))):
        for k in ('u30', 'u30be', 'u3015', 'u30be15'): summ[f'{k} {lab}'] = stat(k, ys)
    json.dump(summ, open(f'{A}/batch136_flows.json', 'w'), indent=1); print(json.dumps(summ, indent=1))

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch136_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref: G'
    def ok(n):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        wide = any((c_(e, n)['realized'][r] or 0) > (c_(e, r0)['realized'][r] or 0) + 0.15 for e in (L, D) for r in ('core_ratio', 'rule_ratio'))
        d = dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), ratio_widens=bool(wide))
        if n == 'got_be15': d['cost_15_ok'] = bool(net(L, 'got_be15 (1.5x cost)') >= net(L, 'ref: G (1.5x cost)'))
        d['passed'] = bool(fl and (netp or spd) and d.get('cost_15_ok', True))
        return d
    dec = {n: ok(n) for n in ('got_be15', 's2_got_full', 'rebuy_cool')}
    fj = f'{A}/batch136_flows.json'
    json.dump(dict(prereg='analysis/BATCH136_PREREG.md', results=R, decision=dec, flows=json.load(open(fj)) if os.path.exists(fj) else None),
              open(f'{A}/batch136.json', 'w'), indent=1); print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['flows']: flows()
    else:
        b.simulate = b6.evaluate; patch_campaign(); b.RUNS = RUNS; b.run_era('batch136', k1.hook, suffix='_g9')
