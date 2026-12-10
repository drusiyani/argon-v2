"""Batch 104: the funded stage's core / rules mix (rules: analysis/BATCH104_PREREG.md). Run once per era, then `combine`."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch101 as b1, batch103 as b3

H = b.H
def cfg(fc, fk): return H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=fc, k=fk, s=0, t=0, p=0))   # fund: final sizes (fund_x = 1)
FUNDED = [('F0', cfg(.75, .375), {}), ('F1', cfg(.5, .5), {}), ('F2', cfg(.25, .75), {}), ('F3', cfg(0, .75), {}),
          ('F4', cfg(0, 1.0), {}), ('F5', cfg(.5, .75), {}), ('B0', cfg(.75, .375), dict(fboost=1.5)), ('B3', cfg(0, .75), dict(fboost=1.5))]
STEPS = [('N+LQ', dict(b1.N_OPT, pd=0.005, lq=1, fund_x=1.0)), ('R2+LQ', dict(b1.N_OPT, pd=0.005, lq=1, fund_x=1.0, kx1=2.0, kx2=2.0))]
CANDS = [(f'{s} {f}', c, dict(o, **x)) for s, o in STEPS for f, c, x in FUNDED]

_orig = b3.campaign
def campaign(day, cfg_, idx, opt, retry=True, raw=False):
    """batch103.campaign, plus fboost: funded size x this until the account's first payout (in _boosted)."""
    return _boosted(day, cfg_, idx, opt, retry, raw) if opt.get('fboost') else _orig(day, cfg_, idx, opt, retry, raw)

def _boosted(day, cfg, idx, opt, retry, raw):
    import challenge as ch
    N, TT = idx.shape; fu_cfg = cfg['fund']; T1, T2 = opt.get('t1', b.T1), b.T2; pdm = opt.get('pd')
    ph = np.ones(N, np.int64); eq = np.ones(N); prof = np.zeros(N, np.int64); macc = np.ones(N); cum = np.zeros(N)
    ewv = np.full(N, opt.get('volt', 0.01) ** 2); nacc = np.ones(N); fails = np.zeros(N, np.int64)
    t_fund = np.full(N, -1); t_pay = np.full(N, -1); fdays = np.zeros(N, np.int64); paid = np.zeros(N); npay = np.zeros(N, np.int64); lost = np.zeros(N, bool)
    T_CAMP = b1.T_CAMP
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
        m *= np.where(f3 & (npay == 0), opt['fboost'], 1.0)                         # the only difference from batch 103
        kx = np.where(ph == 1, opt.get('kx1', 1.0), np.where(ph == 2, opt.get('kx2', 1.0), 1.0))
        cx = np.where(ph == 1, opt.get('cx1', 1.0), np.where(ph == 2, opt.get('cx2', 1.0), 1.0))
        e = m * cx * pick('c') * day['w'][j]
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
        good = (ret > 0) if pdm is None else (eq * ret >= pdm)
        eq = np.where(ok, eq * (1 + ret), eq); prof = np.where(ok & good, prof + 1, prof)
        f = ok & (ph == 3); fdays[f] += 1
        share = b.SPLIT * (eq - 1) * b.SIZE * macc
        pay = f & (fdays % b.PAY_EVERY == 0) & (share >= b.MIN_PAY)
        t_pay[pay & (t_pay < 0)] = t + 1
        paid[pay] += share[pay] * (1 - b.WFEE); npay[pay] += 1; cum[pay] += eq[pay] - 1; eq[pay] = 1.0
        sc = pay & (cum >= b.SCALE_AT); macc[sc] += b.SCALE_STEP; cum[sc] = 0.0
        ph[f & (fdays >= b.T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + T1) & (prof >= b.MIN_PROF); p2 = ok & (ph == 2) & (eq >= 1 + T2) & (prof >= b.MIN_PROF)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2] = t + 1; rs = p1 | p2; eq[rs] = 1.0; prof[rs] = 0
        if t + 1 == T_CAMP: ph[(ph == 1) | (ph == 2)] = 0
    got = npay > 0
    net = paid + np.where(got, b.REFUND_CASH, 0.0) - b.FEE * nacc
    if raw: return dict(t_fund=t_fund, t_pay=t_pay, net=net, fees=b.FEE * nacc, nacc=nacc, lost=lost)
    out = b3.summary(t_fund, t_pay, net, b.FEE * nacc, nacc, lost)
    if N == 1: out.update(final_step=int(ph[0]) if ph[0] in (1, 2) else ('funded' if ph[0] == 3 else int(ph[0])), final_eq=round(float(eq[0]), 4),
                          failures=int(fails[0]), steps_passed=int(2 if t_fund[0] >= 0 else (1 if ph[0] == 2 else 0)), profitable_days=int(prof[0]))
    return out

def evaluate(day, cfg_, idx, opt):
    single = campaign(day, cfg_, idx, opt, retry=False); camp = campaign(day, cfg_, idx, opt, retry=True)
    return dict(single_funded_pct=single['funded_pct'], campaign=camp)

def eligible(R, s, f):
    why = []
    for e in R:
        c, c0 = R[e][f'{s} {f}'], R[e][f'{s} F0']
        if c['half_edge']['campaign']['expected_net_usd'] < c0['half_edge']['campaign']['expected_net_usd']: why.append(f'{e}: less half-edge net')
        m, m0 = c['edge']['campaign']['median_months_to_first_payout'], c0['edge']['campaign']['median_months_to_first_payout']
        if m is None or m0 is None:
            if c['edge']['campaign']['paid_6m_pct'] < c0['edge']['campaign']['paid_6m_pct']: why.append(f'{e}: fewer paid within 6 months')
        elif m > m0: why.append(f'{e}: slower first payout')
    return why

if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch104_{e}.json'))['results'] for e in ch.ERAS}
        out = dict(prereg='analysis/BATCH104_PREREG.md', results=R, checks={}, decision={})
        for s, _ in STEPS:
            chk = {f: eligible(R, s, f) for f, _, _ in FUNDED if f != 'F0'}; out['checks'][s] = chk
            el = [f for f, w in chk.items() if not w]
            out['decision'][s] = max(el, key=lambda f: R['databento'][f'{s} {f}']['half_edge']['campaign']['expected_net_usd']) if el else 'F0 (no change)'
        json.dump(out, open(f'{A}/batch104.json', 'w'), indent=1)
        print('DECISION', out['decision']); [print('CHECK', s, f, w) for s, d in out['checks'].items() for f, w in d.items()]
    else:
        b.simulate = evaluate
        b.RUNS = CANDS
        b.run_era('batch104', None, suffix='_qd1nf')
