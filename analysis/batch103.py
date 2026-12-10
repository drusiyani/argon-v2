"""Batch 103: The5ers' real profitable-day rule, lock-in that waits for it, RSI(2) reversal tilt on the core, next-account
designs (rules: analysis/BATCH103_PREREG.md). Run once per era (ARGON_DATA picks it), then `python analysis/batch103.py combine`."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch101 as b1

C0 = b1.C0                                                     # core 1x w, rules 0.5% (funded: 0.5 / 0.25%, x1.5 below)
C_RO = b.H(c=0, k=.5, s=0, t=0, p=0, fund=b.H(c=0, k=.25, s=0, t=0, p=0))     # rules only (fallback if no core allowed)
N_OPT = b1.N_OPT                                               # guard, lock-in, Step 2 x0.6, vol brake, funded x1.5, VXN mult
def V(**kw): return dict(N_OPT, pd=0.005, **kw)                # pd: a step's day counts if equity x return >= 0.5%
SPRINT = dict(kx1=2.0, kx2=2.0, brake_funded_only=1)
T_CAMP = b1.T_CAMP; M = b1.M

CANDS = [('N old rule', C0, dict(N_OPT, pd=None)),
         ('N', C0, V()), ('R2', C0, V(kx1=2.0, kx2=2.0)), ('sprint', C0, V(**SPRINT)),
         ('N+LQ', C0, V(lq=1)), ('sprint+LQ', C0, V(lq=1, **SPRINT)),
         ('N+LQ REV1', C0, V(lq=1, rev='rev1')), ('N+LQ REV2', C0, V(lq=1, rev='rev2')),
         ('sprint+LQ REV1', C0, V(lq=1, rev='rev1', **SPRINT)), ('sprint+LQ REV2', C0, V(lq=1, rev='rev2', **SPRINT)),
         ('Classic 8%', C0, V(lq=1, t1=0.08, fee=49.0, refund=0.70 * 39.0, **SPRINT)),
         ('$10K New', C0, V(lq=1, size=10000, fee=80.0, refund=0.70 * 70.0, **SPRINT)),
         ('two $5K, 2nd a month later', C0, V(lq=1, pair=('stagger', 21), **SPRINT)),
         ('two $5K, N+LQ and sprint+LQ', C0, V(lq=1, pair=('mix', V(lq=1)), **SPRINT)),
         ('rules only x2', C_RO, V(lq=1, kx1=2.0, kx2=2.0)), ('rules only x3', C_RO, V(lq=1, kx1=3.0, kx2=3.0))]

def rsi2(r):
    """Wilder RSI(2) on daily returns, through each day's close."""
    out = np.full(len(r), 50.0); g = l = 0.0
    for k, x in enumerate(r):
        g = 0.5 * g + 0.5 * max(x, 0.0); l = 0.5 * l + 0.5 * max(-x, 0.0)
        out[k] = 50.0 if g + l == 0 else 100.0 * g / (g + l)
    return out

def tilts(cr):
    """Tilt for day k uses RSI(2) through day k-1's close (the core is set at that close)."""
    prev = np.concatenate([[50.0], rsi2(cr)[:-1]])
    rev1 = np.where(prev < 10, 1.5, 1.0); rev2 = np.where(prev < 10, 1.5, np.where(prev > 90, 0.5, 1.0))
    return prev, rev1, rev2

def core_sharpe(d, w, cr, tilt, lo, hi):
    k = np.array([lo <= x < hi for x in d])
    if k.sum() < 100: return None
    cost = b.MARKUP / 252 + 0.00006
    f = lambda t: w[k] * t[k] * (cr[k] - cost)
    s = lambda x: round(float(x.mean() / x.std() * np.sqrt(252)), 3)
    one = np.ones(len(cr))
    return dict(days=int(k.sum()), base=s(f(one)), tilted=s(f(tilt)), gain=round(s(f(tilt)) - s(f(one)), 3),
                share_tilt_days=round(float((tilt[k] != 1).mean()), 3))

def hook(day):
    _, day['rev1'], day['rev2'] = tilts(day['cr'])
    import challenge as ch
    era = os.environ.get('ARGON_DATA', 'databento'); full = ch.load(era, '_qd1nf')          # unfiltered rows, for 2010-15
    _, r1, r2 = tilts(full['cr']); d = full['d']
    rep = {}
    for lo, hi in (('2010-01-01', '2015-09-01'), ('2015-09-01', '2021-01-01'), ('2021-01-01', '2027-01-01')):
        rep[f'{lo[:4]}-{hi[:4]}'] = dict(REV1=core_sharpe(d, full['w'], full['cr'], r1, lo, hi), REV2=core_sharpe(d, full['w'], full['cr'], r2, lo, hi))
    json.dump(dict(era=era, core_only=rep), open(f'{A}/batch103_core_{era}.json', 'w'), indent=1)
    print('core-only Sharpe with RSI(2) tilts', json.dumps(rep), flush=True)

def campaign(day, cfg, idx, opt, retry=True, raw=False):
    """batch101.campaign plus: the real profitable-day rule (opt pd), lock-in after 3 profitable days (lq), core tilt
    (rev), Step 1 target (t1), account size / fee / refund (size, fee, refund)."""
    import challenge as ch
    N, TT = idx.shape; fu_cfg = cfg['fund']; T1, T2 = opt.get('t1', b.T1), b.T2
    SIZE, FEE, REFUND = opt.get('size', b.SIZE), opt.get('fee', b.FEE), opt.get('refund', b.REFUND_CASH); pdm = opt.get('pd')
    ph = np.ones(N, np.int64); eq = np.ones(N); prof = np.zeros(N, np.int64); macc = np.ones(N); cum = np.zeros(N)
    ewv = np.full(N, opt.get('volt', 0.01) ** 2); nacc = np.ones(N); fails = np.zeros(N, np.int64)
    t_fund = np.full(N, -1); t_pay = np.full(N, -1); fdays = np.zeros(N, np.int64); paid = np.zeros(N); npay = np.zeros(N, np.int64); lost = np.zeros(N, bool)
    for t in range(TT):
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; f3 = ph == 3
        pick = lambda key: np.where(f3, fu_cfg[key], cfg[key]).astype(float)
        m = np.ones(N); la = opt.get('lock_at', 0.75)
        if opt.get('lockin'):
            lc = ((ph == 1) & (eq >= 1 + la * T1)) | ((ph == 2) & (eq >= 1 + la * T2))
            if opt.get('lq'): lc &= prof >= b.MIN_PROF
            m *= np.where(lc, 0.3, 1.0)
        if opt.get('step2'): m *= np.where(ph == 2, opt['step2'], 1.0)
        if opt.get('volt'):
            br_ = np.clip(opt['volt'] / np.sqrt(ewv), 0.5, 1.0)
            m *= np.where(f3, br_, 1.0) if opt.get('brake_funded_only') else br_
        if opt.get('fund_x'): m *= np.where(f3, opt['fund_x'], 1.0)
        kx = np.where(ph == 1, opt.get('kx1', 1.0), np.where(ph == 2, opt.get('kx2', 1.0), 1.0))
        cx = np.where(ph == 1, opt.get('cx1', 1.0), np.where(ph == 2, opt.get('cx2', 1.0), 1.0))
        e = m * cx * pick('c') * day['w'][j]
        if opt.get('rev'): e = e * day[opt['rev']][j]
        rv = np.clip(1.0 / np.maximum(day['w'][j], 1e-6), *opt['rules_vxn']) if opt.get('rules_vxn') else 1.0
        kk = m * kx * rv * pick('k') / 100
        carry = e * (b.MARKUP / 252 + ch.SPREAD)
        ret = e * day['cr'][j] + kk * day['R'][j] - carry
        worst = np.minimum((e[:, None] * day['HA'][j] + kk[:, None] * day['HB'][j]).min(axis=1) - carry, ret)
        if opt.get('guard'):
            hit = act & (eq * worst < -b.GUARD)
            ret = np.where(hit, -(b.GUARD + b.GUARD_SLIP) / eq, ret); worst = np.where(hit, ret, worst)
        br = act & ((eq * worst < -b.DAILY) | (eq * (1 + worst) < 1 - b.MAXLOSS))
        ewv = np.where(act, 0.94 * ewv + 0.06 * ret ** 2, ewv)
        fb = br & f3; lost |= fb; ph[fb] = 5
        cb = br & ~f3
        if retry:
            again = cb & (t + 1 < T_CAMP); fails[cb] += 1; nacc[again] += 1
            ph[again] = 1; eq[again] = 1.0; prof[again] = 0; ph[cb & ~again] = 4
        else: ph[cb] = 4; fails[cb] += 1
        ok = act & ~br
        good = (ret > 0) if pdm is None else (eq * ret >= pdm)             # profit in units of the step's start balance
        eq = np.where(ok, eq * (1 + ret), eq); prof = np.where(ok & good, prof + 1, prof)
        f = ok & (ph == 3); fdays[f] += 1
        share = b.SPLIT * (eq - 1) * SIZE * macc
        pay = f & (fdays % b.PAY_EVERY == 0) & (share >= b.MIN_PAY)
        t_pay[pay & (t_pay < 0)] = t + 1
        paid[pay] += share[pay] * (1 - b.WFEE); npay[pay] += 1; cum[pay] += eq[pay] - 1; eq[pay] = 1.0
        sc = pay & (cum >= b.SCALE_AT); macc[sc] += b.SCALE_STEP; cum[sc] = 0.0
        ph[f & (fdays >= b.T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + T1) & (prof >= b.MIN_PROF); p2 = ok & (ph == 2) & (eq >= 1 + T2) & (prof >= b.MIN_PROF)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2] = t + 1; rs = p1 | p2; eq[rs] = 1.0; prof[rs] = 0
        if t + 1 == T_CAMP: ph[(ph == 1) | (ph == 2)] = 0
    got = npay > 0
    net = paid + np.where(got, REFUND, 0.0) - FEE * nacc
    if raw: return dict(t_fund=t_fund, t_pay=t_pay, net=net, fees=FEE * nacc, nacc=nacc, lost=lost)
    out = summary(t_fund, t_pay, net, FEE * nacc, nacc, lost)
    if N == 1: out.update(final_step=int(ph[0]) if ph[0] in (1, 2) else ('funded' if ph[0] == 3 else int(ph[0])), final_eq=round(float(eq[0]), 4),
                          failures=int(fails[0]), steps_passed=int(2 if t_fund[0] >= 0 else (1 if ph[0] == 2 else 0)), profitable_days=int(prof[0]))
    return out

def summary(t_fund, t_pay, net, fees, nacc, lost):
    r1 = lambda x: round(float(x), 1); fu = t_fund >= 0
    tf = np.where(fu, t_fund, 10 ** 9); tp = np.where(t_pay > 0, t_pay, 10 ** 9)
    return dict(funded_pct=r1(100 * fu.mean()),
                median_months_to_funded=r1(np.median(tf) / M) if fu.mean() >= 0.5 else None,
                median_months_to_first_payout=r1(np.median(tp) / M) if (t_pay > 0).mean() >= 0.5 else None,
                funded_3m_pct=r1(100 * (fu & (t_fund <= 3 * M)).mean()), funded_6m_pct=r1(100 * (fu & (t_fund <= 6 * M)).mean()),
                funded_12m_pct=r1(100 * (fu & (t_fund <= 12 * M)).mean()),
                paid_2m_pct=r1(100 * (tp <= 2 * M).mean()), paid_3m_pct=r1(100 * (tp <= 3 * M).mean()),
                paid_4m_pct=r1(100 * (tp <= 4 * M).mean()), paid_6m_pct=r1(100 * (tp <= 6 * M).mean()),
                accounts_bought=r1(nacc.mean()), fees_usd=r1(fees.mean()),
                funded_survive_12m_pct=r1(100 * (fu & ~lost).sum() / max(1, fu.sum())),
                expected_net_usd=r1(net.mean()))

def pair(day, cfg, idx, opt):
    kind, arg = opt['pair']; oa = {k: v for k, v in opt.items() if k != 'pair'}
    a = campaign(day, cfg, idx, oa, raw=True)
    if kind == 'stagger':
        bb = campaign(day, cfg, idx[:, arg:], oa, raw=True); off = arg
    else:
        bb = campaign(day, cfg, idx, arg, raw=True); off = 0
    sh = lambda t: np.where(t >= 0, t + off, -1)
    first = lambda x, y: np.where((x >= 0) & ((y < 0) | (x <= y)), x, y)
    return summary(first(a['t_fund'], sh(bb['t_fund'])), first(a['t_pay'], sh(bb['t_pay'])), a['net'] + bb['net'],
                   a['fees'] + bb['fees'], a['nacc'] + bb['nacc'], a['lost'] & bb['lost'])

def evaluate(day, cfg, idx, opt):
    if 'pair' in opt: return dict(campaign=pair(day, cfg, idx, opt))
    single = campaign(day, cfg, idx, opt, retry=False)
    camp = campaign(day, cfg, idx, opt, retry=True)
    ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-02') if ds[-1] >= '2026-11-02' else None
    nov = campaign(day, cfg, np.array([list(range(i0, len(ds)))]), opt, retry=True) if i0 is not None else None
    return dict(single_funded_pct=single['funded_pct'], campaign=camp, november=nov, nov_days=[ds[i0], ds[-1]] if i0 is not None else None)

def checks(R, n, base, extra=()):
    why = []
    for e in R:
        c, cb = R[e][n]['edge'], R[e][base]['edge']
        mc, mb = c['campaign']['median_months_to_funded'], cb['campaign']['median_months_to_funded']
        if mc is None or (mb is not None and mc > mb): why.append(f'{e}: slower')
        if R[e][n]['half_edge']['campaign']['expected_net_usd'] < R[e][base]['half_edge']['campaign']['expected_net_usd']: why.append(f'{e}: less half-edge net')
        if c['single_funded_pct'] < cb['single_funded_pct'] - 3: why.append(f'{e}: single pass rate >3 pts lower')
    nv, nb = R['databento'][n]['edge'].get('november'), R['databento'][base]['edge'].get('november')
    if nv and nb and b1.score(nv) < b1.score(nb): why.append('November replay worse')
    return why + list(extra)

if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch103_{e}.json'))['results'] for e in ch.ERAS}
        core = {e: json.load(open(f'{A}/batch103_core_{e}.json'))['core_only'] for e in ch.ERAS if os.path.exists(f'{A}/batch103_core_{e}.json')}
        out = dict(prereg='analysis/BATCH103_PREREG.md', results=R, core_only=core, checks={})
        lq = {n: checks(R, n, base) for n, base in (('N+LQ', 'N'), ('sprint+LQ', 'sprint'))}
        out['checks'].update(lq)
        base_c = 'sprint+LQ' if not lq['sprint+LQ'] else ('N+LQ' if not lq['N+LQ'] else 'N')
        pre = 'sprint+LQ' if base_c == 'sprint+LQ' else 'N+LQ'
        early = core.get('lockbox2010', {}).get('2010-2015', {})
        rev = {}
        for v in ('REV1', 'REV2'):
            n = f'{pre} {v}'; g = (early.get(v) or {}).get('gain')
            rev[n] = checks(R, n, pre, [] if (g is not None and g > 0) else [f'2010-15 core Sharpe gain {g} not > 0'])
        out['checks'].update(rev)
        ok_rev = [n for n, w in rev.items() if not w]
        out['decision'] = dict(lock_in=[n for n, w in lq.items() if not w] or 'no change',
                               reversal=max(ok_rev, key=lambda n: R['databento'][n]['half_edge']['campaign']['expected_net_usd']) if ok_rev else 'no change')
        json.dump(out, open(f'{A}/batch103.json', 'w'), indent=1)
        print('DECISION', out['decision']); [print('CHECK', n, w) for n, w in out['checks'].items()]
    else:
        b.simulate = evaluate
        b.RUNS = CANDS
        b.run_era('batch103', hook, suffix='_qd1nf')
