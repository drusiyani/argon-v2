"""Batch 146 (main session, 22 Dec): checks that try to break b144's pass (analysis/BATCH146_PREREG.md)."""
import os, sys, json, collections
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path.insert(0, A); G = dict(kx=1.8, brake_funded_only=1)
FIRST = {'lockbox2010': '2015-09-01', 'databento': '2021-01-01'}
NB = {'er0.35': dict(er=.35), 'er0.45': dict(er=.45), 'brk6': dict(brk=6), 'brk10': dict(brk=10), 'ema12': dict(ema=12), 'ema20': dict(ema=20), 'slope2': dict(slope=2), 'slope4': dict(slope=4),
      'look10': dict(look=10), 'look20': dict(look=20), 'band0.75': dict(mult=.75), 'band1.25': dict(mult=1.25), 'stop1.5': dict(stopk=1.5), 'stop2.5': dict(stopk=2.5)}

def report():
    sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine')]
    import common as c, noisetrend as NT, noisetrend_check as CK
    from portfolio import CONFIG
    f = FIRST[c.DATA]; net = lambda t: t['gross'] - t['cost']; out = dict(second=CK.compare(c, first=f), lookahead=CK.lookahead(c, first=f))
    def own(**kw):
        sk = kw.pop('stopk', 2.0); return [t for t in (NT.one(c, 'NQ', *x, stopk=sk) for x in NT.signals(c, 'NQ', **kw) if x[0] >= f) if t and t['cost'] <= 0.10]
    st = lambda ts: dict(n=len(ts), netR=round(sum(map(net, ts)), 1), mean=round(sum(map(net, ts)) / max(1, len(ts)), 4))
    base = own(); out['base'] = st(base); out['neighbours'] = {k: st(own(**dict(v))) for k, v in NB.items()}
    rs = sorted(map(net, base)); out['without_best_10'] = round(sum(rs[:-10]), 1); eq = pk = dd = 0.0; run = worst = 0
    for t in base:
        r = net(t); eq += r; pk = max(pk, eq); dd = min(dd, eq - pk); run = run + 1 if r < 0 else 0; worst = max(worst, run)
    KW = CONFIG['strategies']; oth = c.walkforward(c.quantlab('NQ', **KW['quantlab']), 1.0) + c.atrband('NQ', **KW['atrband']) + c.walkforward(c.noiseband('NQ', **KW['noiseband']), 1.0)
    dn = collections.defaultdict(float); do = collections.defaultdict(float); ds = collections.defaultdict(set)
    for t in base: dn[t['date']] += net(t)
    for t in oth: do[t['date']] += net(t); ds[t['date']].add(t['side'])
    days = [d for d in c.daily('NQ')[1] if d >= f]; x = [dn.get(d, 0.0) for d in days]; y = [do.get(d, 0.0) for d in days]; mx, my = sum(x) / len(x), sum(y) / len(y)
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y)); out['daily_corr_with_other_rules'] = round(cov / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5, 3)
    out.update(worst_drawdown_R=round(dd, 1), worst_losing_streak=worst, same_direction_days_pct=round(100 * sum(t['side'] in ds.get(t['date'], ()) for t in base) / max(1, len(base)), 1))
    json.dump(out, open(f'{A}/batch146_checks_{c.DATA}.json', 'w'), indent=1); print(c.DATA, json.dumps(out, indent=1))

def combine():
    L, D = 'lockbox2010', 'databento'; ck = {e: json.load(open(f'{A}/batch146_checks_{e}.json')) for e in (L, D)}; tab = {}
    def camp(tag):
        R = {e: {n: json.load(open(f'{A}/batch146{tag}{s}_{e}.json'))['results'][n] for n, s in (('ref', '_r'), ('nt', '_n'))} for e in (L, D)}
        c_ = lambda e, n, h='edge': R[e][n][h]['campaign']; net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
        fl = all(c_(e, 'nt')['funded_survive_12m_pct'] >= c_(e, 'ref')['funded_survive_12m_pct'] - 1 and c_(e, 'nt')['accounts_bought'] <= c_(e, 'ref')['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, 'nt') >= 1.03 * net(L, 'ref') and net(L, 'nt', 'edge') >= net(L, 'ref', 'edge') and net(D, 'nt', 'edge') >= 0.9 * net(D, 'ref', 'edge')
        spd = all(c_(e, 'nt')['funded_3m_pct'] >= c_(e, 'ref')['funded_3m_pct'] + 3 for e in (L, D)) and net(L, 'nt') >= 0.99 * net(L, 'ref') and net(D, 'nt', 'edge') >= 0.95 * net(D, 'ref', 'edge')
        tab[tag] = {n: {e: dict(net=net(e, n, 'edge'), half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct']) for e in (L, D)} for n in ('ref', 'nt')}
        return bool(fl and (netp or spd))
    pos = [k for k in NB if all(ck[e]['neighbours'][k]['mean'] > 0 for e in (L, D))]
    best = all(ck[e]['base']['mean'] >= max(v['mean'] for v in ck[e]['neighbours'].values()) for e in (L, D))
    dec = {'1 second implementation': all(ck[e]['second']['pct'] >= 99 for e in (L, D)), '2 no look-ahead': all(ck[e]['lookahead']['changed'] == 0 for e in (L, D)),
           '3 slow fills': camp('slow'), '4 double spread': camp('spread'), '5 plateau': len(pos) >= 12 and not best, '6 not a few days': all(ck[e]['without_best_10'] > 0 for e in (L, D))}
    dec['confirmed'] = all(dec.values()); dec['neighbours positive in both eras'] = f'{len(pos)} of {len(NB)}'
    json.dump(dict(prereg='analysis/BATCH146_PREREG.md', decision=dec, table=tab, checks=ck), open(f'{A}/batch146.json', 'w'), indent=1); print('TABLE', json.dumps(tab, indent=1)); print('DECISION', json.dumps(dec, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['report']: report()
    else:                                                                     # batch146.py slow | spread
        import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
        b.simulate = b6.evaluate; tag = sys.argv[1]; sys.argv = sys.argv[:1]
        for n, s, sx in (('ref', '_r', f'_{tag}r'), ('nt', '_n', f'_{tag}n')): b.RUNS = [k3.S(n, **G)]; b.run_era(f'batch146{tag}{s}', k1.hook, suffix=sx)
