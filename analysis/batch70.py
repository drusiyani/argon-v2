"""Batch 70: the batch 66 trend portfolio on 2001-2010 from Yahoo futures (rules: analysis/BATCH68_PREREG.md)."""
import os, sys, json, math, bisect, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch66 as T66, era0 as E, batch42 as b42

def yahoo(t, start):
    import yfinance as yf
    df = yf.download(t, start=start, auto_adjust=True, actions=False, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    out = {}
    for idx, row in df.iterrows():
        try: v = dict(o=float(row['Open']), l=float(row['Low']), c=float(row['Close']))
        except (TypeError, ValueError, KeyError): continue
        if all(x == x and x > 0 for x in v.values()): out[idx.strftime('%Y-%m-%d')] = v
    print(t, len(out), flush=True); return out
QQQ_FEE = 0.0020
def main():
    real = {m: T66.trend(rel) for m, rel in T66.MKTS.items()}
    YH = {m: yahoo(f'{m}=F', '1999-01-01') for m in T66.MKTS}
    T66.load = lambda rel: {d: (v['c'], '1') for d, v in YH[rel].items()}
    yh = {m: T66.trend(m) for m in T66.MKTS if len(YH[m]) > 600}
    port = lambda S: {d: sum(s.get(d, 0.0) for s in S.values()) for d in sorted(set().union(*[set(s) for s in S.values()]))}
    PR, PY = port(real), port(yh)
    ks = [d for d in sorted(set(PR) & set(PY)) if d >= '2012-01-01']
    a = [PR[d] for d in ks]; b = [PY[d] for d in ks]; ma, mb = stt.mean(a), stt.mean(b)
    cor = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    g = lambda r: (math.prod(1 + x for x in r) ** (252 / len(r)) - 1) * 100
    pc = dict(days=len(ks), daily_corr=round(cor, 3), real_cagr=round(g(a), 2), yahoo_cagr=round(g(b), 2), markets_yahoo=sorted(yh), passes=bool(cor >= 0.80 and abs(g(a) - g(b)) <= 2))
    Q = yahoo('QQQ', '1999-03-01'); V = {d: v['c'] for d, v in yahoo('^VXN', '2000-01-01').items()}; I = {d: v['c'] for d, v in yahoo('^IRX', '1999-01-01').items()}
    qk, vk, ik = sorted(Q), sorted(V), sorted(I); rf = lambda d: (E.lastbefore(I, ik, d)[0] or 0.0) / 100 / 252
    first = next(d for d in qk if bisect.bisect_left(vk, d) > 0)
    def run(start, end):
        ix = [k for k in range(1, len(qk)) if start <= qk[k] <= end and qk[k - 1] >= first]
        sess = [qk[ix[0] - 1]] + [qk[k] for k in ix]; days = sess[1:]; tr = b42.on_sessions(PY, sess); core, rfs = [], []
        for k in ix:
            p, d = qk[k - 1], qk[k]; r = Q[d]['c'] / Q[p]['c'] - 1
            if abs(r) > 0.15: r = (Q[d]['c'] - Q[d]['o']) / Q[p]['c']
            core.append(E.weight(V, vk, p) * (r - rf(d) + QQQ_FEE / 252)); rfs.append(rf(d))
        arms = {'core': core, 'core_plus_trend': [x + y for x, y in zip(core, tr)], 'trend_alone': tr}
        return {n: dict(E.summary(days, x, rfs), by_year=E.by_year(days, x, rfs)) for n, x in arms.items()}
    out = dict(proxy_check=pc, era0=run(first, '2010-12-31'), dotcom_leg=run(first, '2002-10-09'), crash_2008=run('2007-10-31', '2009-03-09'))
    e, l1, l2 = out['era0'], out['dotcom_leg'], out['crash_2008']
    ok = (e['core_plus_trend']['worst_drop_pct'] >= e['core']['worst_drop_pct'] + 5 and e['core_plus_trend']['sharpe_excess'] > e['core']['sharpe_excess']
          and all(L['core_plus_trend']['total_pct'] > L['core']['total_pct'] for L in (l1, l2)))
    out['verdict'] = ('Cushions crashes' if ok else 'Does not cushion crashes (by the pre-registered bar)') + ('' if pc['passes'] else ' - proxy NOT trusted')
    print(out['verdict'], json.dumps(pc), flush=True); json.dump(out, open(f'{A}/batch70.json', 'w'), indent=1)
if __name__ == '__main__': main()
