"""Portfolio tests (rules: analysis/PORTFOLIO_PREREG.md).
Steps in GitHub Actions:  crash (public data + the private GC/ZN file)  ;  addons (once per private era, after
challenge.py build)  ;  sim.  Private-data day series stay in /tmp; only summary numbers are saved."""
import os, sys, json, math, bisect, collections, datetime as dt, statistics as stt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
TMP = os.environ.get('CHAL_TMP', '/tmp/chal'); os.makedirs(TMP, exist_ok=True)
QQQ_FEE = 0.0020; END0 = '2010-12-31'


# ------------------------------------------------------------------ Test 1: the sleeve on 2001-2010
def yahoo(t, start):
    import yfinance as yf
    df = yf.download(t, start=start, auto_adjust=True, actions=False, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    out = {}
    for idx, row in df.iterrows():
        try: v = dict(o=float(row['Open']), l=float(row['Low']), c=float(row['Close']))
        except (TypeError, ValueError, KeyError): continue
        if all(x == x and x > 0 for x in v.values()): out[idx.strftime('%Y-%m-%d')] = v
    print(t, len(out), min(out) if out else None, max(out) if out else None, flush=True); return out

def crash():
    import era0 as E, batch42 as b42
    real = {s: b42.sleeve_market(s)[0] for s in ('GC', 'ZN')}                   # private file, 2010 on
    Q = yahoo('QQQ', '1999-03-01'); V = {d: v['c'] for d, v in yahoo('^VXN', '2000-01-01').items()}
    I = {d: v['c'] for d, v in yahoo('^IRX', '1999-01-01').items()}
    YH = {'GC': yahoo('GC=F', '2000-01-01'), 'ZN': yahoo('ZN=F', '2000-01-01')}
    b42.load = lambda sym: {d: (v['c'], '1') for d, v in YH[sym].items()}       # Yahoo: one instrument id, no roll flags
    yh = {s: b42.sleeve_market(s)[0] for s in ('GC', 'ZN')}
    qk = sorted(Q); vk = sorted(V); ik = sorted(I)
    rf = lambda d: (E.lastbefore(I, ik, d)[0] or 0.0) / 100 / 252

    # proxy check: the Yahoo sleeve against the real one, on the real file's dates from 2011
    ks = sorted(d for d in set(real['GC']) & set(yh['GC']) & set(real['ZN']) & set(yh['ZN']) if d >= '2011-01-01')
    a = [real['GC'][d] + real['ZN'][d] for d in ks]; b = [yh['GC'][d] + yh['ZN'][d] for d in ks]
    ma, mb = stt.mean(a), stt.mean(b)
    cor = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    ga = (np.prod([1 + x for x in a]) ** (252 / len(a)) - 1) * 100; gb = (np.prod([1 + x for x in b]) ** (252 / len(b)) - 1) * 100
    pc = dict(days=len(ks), daily_corr=round(cor, 3), real_cagr_pct=round(ga, 2), yahoo_cagr_pct=round(gb, 2), gap_pts=round(gb - ga, 2),
              passes=bool(cor >= 0.90 and abs(gb - ga) <= 1.0))

    first = next(d for d in qk if bisect.bisect_left(vk, d) > 0)
    def run(start, end):
        ix = [k for k in range(1, len(qk)) if start <= qk[k] <= end and qk[k - 1] >= first]
        sess = [qk[ix[0] - 1]] + [qk[k] for k in ix]; days = sess[1:]
        sl = [g + z for g, z in zip(b42.on_sessions(yh['GC'], sess), b42.on_sessions(yh['ZN'], sess))]
        core, rfs = [], []
        for k in ix:
            p, d = qk[k - 1], qk[k]; r = Q[d]['c'] / Q[p]['c'] - 1
            if abs(r) > 0.15: r = (Q[d]['c'] - Q[d]['o']) / Q[p]['c']
            core.append(E.weight(V, vk, p) * (r - rf(d) + QQQ_FEE / 252)); rfs.append(rf(d))
        arms = {'core': core, 'core_plus_sleeve': [x + y for x, y in zip(core, sl)], 'sleeve_alone': sl}
        return {n: dict(E.summary(days, x, rfs), by_year=E.by_year(days, x, rfs)) for n, x in arms.items()}

    out = dict(prereg='analysis/PORTFOLIO_PREREG.md (test 1)', proxy_check=pc,
               era0=run(first, END0), dotcom_leg=run(first, '2002-10-09'), crash_2008=run('2007-10-31', '2009-03-09'),
               since_2011=run('2011-01-03', qk[-1]))
    e, l1, l2 = out['era0'], out['dotcom_leg'], out['crash_2008']
    ok = (e['core_plus_sleeve']['worst_drop_pct'] >= e['core']['worst_drop_pct'] + 5 and e['core_plus_sleeve']['sharpe_excess'] > e['core']['sharpe_excess']
          and all(L['core_plus_sleeve']['total_pct'] > L['core']['total_pct'] for L in (l1, l2)))
    out['verdict'] = ('Cushions crashes' if ok else 'Does not cushion crashes (by the pre-registered bar)') + ('' if pc['passes'] else ' - proxy NOT trusted')
    json.dump(out, open(os.path.join(A, 'portfolio_crash.json'), 'w'), indent=1); print(out['verdict'], json.dumps(pc))


# ------------------------------------------------------------------ the add-ons per private era
def addons():
    import batch57 as b, batch57b as bb, batch42 as b42
    from challenge import SPREAD
    c = b.c; T, O, H, L, C, n, mins, dys, wd = c.prep('NQ'); P = (O, H, L, C, mins)
    idx = collections.defaultdict(list)
    for i in range(n): idx[dys[i]].append(i)
    D, dl, atr = c.daily('NQ'); R = c.roll('NQ'); dpos = {d: k for k, d in enumerate(dl)}
    earn = set()
    try:
        for t, ts in bb.yahoo_times(b.ERA_LIST[b.ERA]).items():
            for s in ts:
                d0, hh, mm = s[:10], int(s[11:13]), int(s[14:16])
                if hh >= 16: k = bisect.bisect_right(dl, d0)
                elif hh * 60 + mm < 570: k = bisect.bisect_left(dl, d0)
                else: continue
                if k < len(dl): earn.add(dl[k])
    except Exception as ex: print('::warning::earnings dates unavailable:', ex)
    def net(r, pc):                                          # (gross - futures cost - CFD spread) in R
        g, k = r; risk = b.COSTPTS / k; return g - k - SPREAD * pc / risk
    out = {}
    for d in dl[1:]:
        if d in R or dpos[d] == 0: continue
        ids = idx.get(d, []); p = dl[dpos[d] - 1]; pc = D[p]['c']; ar = er = 0.0; an = en = 0
        if not ids: continue
        if d in earn:                                         # batch 57b, unchanged
            op = [i for i in ids if 570 <= mins[i] < 600]
            if len(op) > 20:
                gap = O[op[0]] / pc - 1
                if abs(gap) >= 0.003:
                    s = 1 if gap > 0 else -1
                    if s * (C[op[-1]] - pc) > 0:
                        stop = min(L[i] for i in op) if s == 1 else max(H[i] for i in op)
                        r = b.walk(P, ids, 600, s, stop, 955)
                        if r: er, en = net(r, pc), 1
        if d in atr:                                          # batch 57 Asia reversal, unchanged
            prev_cal = (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
            ev = [i for i in idx.get(prev_cal, []) if mins[i] >= 1080] + [i for i in ids if mins[i] < 180]
            at3 = [i for i in ids if mins[i] >= 180]
            if len(ev) > 300 and at3:
                mv = O[at3[0]] - pc
                if abs(mv) >= 0.5 * atr[d]:
                    s = -1 if mv > 0 else 1; stop = max(H[i] for i in ev) if s == -1 else min(L[i] for i in ev)
                    r = b.walk(P, ids, 180, s, stop, 565)
                    if r: ar, an = net(r, pc), 1
        if an or en: out[d] = [ar + er, an + en]
    sl = {s: b42.sleeve_market(s)[0] for s in ('GC', 'ZN')}
    sv = [g + z for g, z in zip(b42.on_sessions(sl['GC'], dl), b42.on_sessions(sl['ZN'], dl))]
    J = dict(era=c.DATA, trades={d: v for d, v in out.items()}, sleeve=dict(zip(dl[1:], sv)),
             counts=dict(asia_or_earn_days=len(out), earnings_dates=len(earn)))
    json.dump(J, open(f'{TMP}/addons_{c.DATA}.json', 'w')); print(c.DATA, J['counts'], 'trades', sum(v[1] for v in out.values()))


# ------------------------------------------------------------------ Tests 2 and 3: the simulator
CONFIGS = {
    'book_as_is': dict(c=1.0, k=0.5, s=0.0, ka=0.0),
    'full_then_half': dict(c=1.0, k=0.5, s=0.0, ka=0.0, fund=dict(c=0.5, k=0.25, s=0.0, ka=0.0)),
    'portfolio': dict(c=1.0, k=0.5, s=1.0, ka=0.5),
    'portfolio_full_then_half': dict(c=1.0, k=0.5, s=1.0, ka=0.5, fund=dict(c=0.5, k=0.25, s=0.5, ka=0.25)),
}

def simulate(day, cfg, idx):
    import challenge as ch
    N, TT = idx.shape; fu_cfg = cfg.get('fund', cfg)
    ph = np.ones(N, np.int64); eq = np.ones(N); nd = np.zeros(N, np.int64)
    t_fund = np.full(N, -1); fdays = np.zeros(N, np.int64); payout = np.zeros(N); paid = np.zeros(N, bool)
    kind = np.zeros(N, np.int64); fphase = np.zeros(N, np.int64); lost = np.zeros(N, bool)
    for t in range(TT):
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; f3 = ph == 3
        pick = lambda key: np.where(f3, fu_cfg[key], cfg[key])
        e = pick('c') * day['w'][j]; kk = pick('k') / 100; ss = pick('s'); ka = pick('ka') / 100
        carry = e * (ch.MARKUP / 252 + ch.SPREAD)
        ret = e * day['cr'][j] + kk * day['R'][j] + ss * day['sl'][j] + ka * day['aR'][j] - carry
        worst = (e[:, None] * day['HA'][j] + kk[:, None] * day['HB'][j]).min(axis=1) - carry + ss * np.minimum(0.0, day['sl'][j]) - ka * day['an'][j]
        worst = np.minimum(worst, ret)
        bd = eq * worst < -ch.DAILY; bm = eq * (1 + worst) < 1 - ch.MAXLOSS; br = act & (bd | bm)
        kind[br] = np.where(bd[br], 1, 2); fphase[br] = ph[br]
        lost |= br & f3; ph[br] = np.where(f3[br], 5, 4)
        ok = act & ~br
        eq = np.where(ok, eq * (1 + ret), eq); nd = np.where(ok, nd + 1, nd)
        f = ok & (ph == 3); fdays[f] += 1; pay = f & (fdays % 21 == 0) & (eq > 1.0)
        payout[pay] += ch.SPLIT * (eq[pay] - 1); paid |= pay; eq[pay] = 1.0
        ph[f & (fdays >= ch.T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + ch.T1) & (nd >= ch.MIN_DAYS); p2 = ok & (ph == 2) & (eq >= 1 + ch.T2) & (nd >= ch.MIN_DAYS)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2] = t + 1; rs = p1 | p2; eq[rs] = 1.0; nd[rs] = 0
        if t + 1 == ch.T_CH: ph[(ph == 1) | (ph == 2)] = 0
    fu = t_fund >= 0; fails = ph == 4; fee = ch.FEE_EUR * ch.EURUSD; tf = t_fund[fu]
    o = dict(funded_pct=round(100 * fu.mean(), 1), failed_pct=round(100 * fails.mean(), 1), unfinished_pct=round(100 * (ph == 0).mean(), 1),
             months_to_funded=round(float(np.median(tf)) / 21, 1) if fu.any() else None,
             funded_survive_12m_pct=round(100 * (fu & ~lost).sum() / max(1, fu.sum()), 1),
             payout_per_funded_usd=round(float(ch.SIZE * payout[fu].mean())) if fu.any() else 0,
             expected_usd_per_attempt=round(float(np.mean(ch.SIZE * payout + np.where(paid, fee, 0.0)) - fee)))
    return o

def series_stats(r):
    eq = np.cumprod(1 + r); pk = np.maximum.accumulate(eq)
    return dict(cagr_pct=round(100 * (eq[-1] ** (252 / len(r)) - 1), 1), sharpe=round(float(r.mean() / r.std() * math.sqrt(252)), 2),
                worst_drop_pct=round(float(100 * (eq / pk - 1).min()), 1))

def sim():
    import challenge as ch
    rng = np.random.default_rng(20261207); out = dict(prereg='analysis/PORTFOLIO_PREREG.md (tests 2 and 3)', configs=CONFIGS, eras={})
    for era in ch.ERAS:
        day = ch.load(era); J = json.load(open(f'{TMP}/addons_{era}.json')); ds = day['d']
        day['sl'] = np.array([J['sleeve'].get(d, 0.0) for d in ds]); day['aR'] = np.array([J['trades'].get(d, [0, 0])[0] for d in ds])
        day['an'] = np.array([J['trades'].get(d, [0, 0])[1] for d in ds], float)
        n = len(ds); bi = ch.boot_idx(n, ch.N_BOOT, ch.T_CH + ch.T_FUND, rng)
        muR = float(day['R'].sum() / max(1, day['n'].sum())); mucr = float(day['cr'].mean())
        muA = float(day['aR'].sum() / max(1, day['an'].sum())); musl = float(day['sl'].mean())
        dh = dict(day, R=day['R'] - 0.5 * muR * day['n'], cr=day['cr'] - 0.5 * mucr, HA=day['HA'] - 0.5 * mucr,
                  HB=day['HB'] - 0.5 * muR * day['n'][:, None], aR=day['aR'] - 0.5 * muA * day['an'], sl=day['sl'] - 0.5 * musl)
        book = day['w'] * day['cr'] + 0.005 * day['Rn']
        port = book + day['sl'] + 0.005 * day['aR']
        E = dict(days=[ds[0], ds[-1]], book_series=series_stats(book), portfolio_series=series_stats(port),
                 addon_trades=int(day['an'].sum()), addon_avg_R=round(muA, 3), corr_sleeve_vs_book=round(float(np.corrcoef(day['sl'], book)[0, 1]), 3),
                 results={})
        for name, cfg in CONFIGS.items():
            E['results'][name] = dict(edge=simulate(day, cfg, bi), half_edge=simulate(dh, cfg, bi))
            print(era, name, E['results'][name]['edge'], flush=True)
        out['eras'][era] = E
    ref = 'book_as_is'; out['verdicts'] = {}
    for name in CONFIGS:
        if name == ref: continue
        better = all(out['eras'][e]['results'][name][k]['expected_usd_per_attempt'] > out['eras'][e]['results'][ref][k]['expected_usd_per_attempt']
                     for e in ch.ERAS for k in ('edge', 'half_edge'))
        out['verdicts'][name] = 'Beneficial' if better else 'Not beneficial (by the pre-registered bar)'
    json.dump(out, open(os.path.join(A, 'portfolio_sim.json'), 'w'), indent=1); print(json.dumps(out['verdicts']))

if __name__ == '__main__':
    dict(crash=crash, addons=addons, sim=sim)[sys.argv[1]]()
