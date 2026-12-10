"""Batch 101: faster to funded, judged as a campaign with restarts (rules: analysis/BATCH101_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b

H = b.H; C0 = H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=.5, k=.25, s=0, t=0, p=0))
N_OPT = dict(guard=1, lockin=1, step2=0.6, volt=0.01, fund_x=1.5, rules_vxn=(0.5, 2.0))
def V(**kw): return dict(N_OPT, **kw)
CANDS = [('N', V()),
         ('R1.5', V(kx1=1.5, kx2=1.5)), ('R2', V(kx1=2.0, kx2=2.0)),
         ('S1 R2', V(kx1=2.0)), ('S1 R3', V(kx1=3.0)), ('S1 R2.5 C1.5', V(kx1=2.5, cx1=1.5)),
         ('R2 full step2', dict(V(kx1=2.0, kx2=2.0), step2=None)), ('R2 C1.5', V(kx1=2.0, kx2=2.0, cx1=1.5, cx2=1.5)),
         ('R2 brake funded only', V(kx1=2.0, kx2=2.0, brake_funded_only=1)),
         ('S1 R2 full step2 lock90', dict(V(kx1=2.0, lock_at=0.9), step2=None))]
T_CAMP = 504; M = 21                                     # 24 months of attempts; 21 sessions a month

def campaign(day, cfg, idx, opt, retry=True):
    import challenge as ch
    N, TT = idx.shape; fu_cfg = cfg['fund']; T1, T2 = b.T1, b.T2
    ph = np.ones(N, np.int64); eq = np.ones(N); prof = np.zeros(N, np.int64); macc = np.ones(N); cum = np.zeros(N)
    ewv = np.full(N, opt.get('volt', 0.01) ** 2); nacc = np.ones(N); fails = np.zeros(N, np.int64)
    t_fund = np.full(N, -1); t_pay = np.full(N, -1); fdays = np.zeros(N, np.int64); paid = np.zeros(N); npay = np.zeros(N, np.int64); lost = np.zeros(N, bool)
    for t in range(TT):
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; f3 = ph == 3
        pick = lambda key: np.where(f3, fu_cfg[key], cfg[key]).astype(float)
        m = np.ones(N); la = opt.get('lock_at', 0.75)
        if opt.get('lockin'): m *= np.where(((ph == 1) & (eq >= 1 + la * T1)) | ((ph == 2) & (eq >= 1 + la * T2)), 0.3, 1.0)
        if opt.get('step2'): m *= np.where(ph == 2, opt['step2'], 1.0)
        if opt.get('volt'):
            br_ = np.clip(opt['volt'] / np.sqrt(ewv), 0.5, 1.0)
            m *= np.where(f3, br_, 1.0) if opt.get('brake_funded_only') else br_
        if opt.get('fund_x'): m *= np.where(f3, opt['fund_x'], 1.0)
        kx = np.where(ph == 1, opt.get('kx1', 1.0), np.where(ph == 2, opt.get('kx2', 1.0), 1.0))
        cx = np.where(ph == 1, opt.get('cx1', 1.0), np.where(ph == 2, opt.get('cx2', 1.0), 1.0))
        e = m * cx * pick('c') * day['w'][j]
        if opt.get('tom'): e = e * np.where(day['tom'][j], opt['tom'][0], opt['tom'][1])      # batch 102: turn-of-month tilt
        rv = np.clip(1.0 / np.maximum(day['w'][j], 1e-6), *opt['rules_vxn']) if opt.get('rules_vxn') else 1.0
        kk = m * kx * rv * pick('k') / 100
        if opt.get('core_on'):                                       # batch 102: core only overnight (close -> 9:30 open)
            carry = e * (b.MARKUP / 252 + ch.SPREAD + opt.get('on_cost', 0.0001))
            ret = e * day['on'][j] + kk * day['R'][j] - carry
            worst = np.minimum((e[:, None] * day['OA'][j] + kk[:, None] * day['OB'][j]).min(axis=1) - carry, ret)
        else:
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
        if retry:                                         # buy the next $5K account; it starts next session
            again = cb & (t + 1 < T_CAMP); fails[cb] += 1; nacc[again] += 1
            ph[again] = 1; eq[again] = 1.0; prof[again] = 0; ph[cb & ~again] = 4
        else: ph[cb] = 4; fails[cb] += 1
        ok = act & ~br
        eq = np.where(ok, eq * (1 + ret), eq); prof = np.where(ok & (ret > 0), prof + 1, prof)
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
    fu = t_fund >= 0; got = npay > 0
    net = paid + np.where(got, b.REFUND_CASH, 0.0) - b.FEE * nacc
    r1 = lambda x: round(float(x), 1)
    tf = np.where(fu, t_fund, 10 ** 9)
    out = dict(funded_pct=r1(100 * fu.mean()),
               median_months_to_funded=r1(np.median(tf) / M) if fu.mean() >= 0.5 else None,
               funded_3m_pct=r1(100 * (fu & (t_fund <= 3 * M)).mean()), funded_6m_pct=r1(100 * (fu & (t_fund <= 6 * M)).mean()),
               funded_12m_pct=r1(100 * (fu & (t_fund <= 12 * M)).mean()),
               paid_3m_pct=r1(100 * ((t_pay > 0) & (t_pay <= 3 * M)).mean()), paid_4m_pct=r1(100 * ((t_pay > 0) & (t_pay <= 4 * M)).mean()),
               paid_6m_pct=r1(100 * ((t_pay > 0) & (t_pay <= 6 * M)).mean()),
               accounts_bought=r1(nacc.mean()), fees_usd=r1(b.FEE * nacc.mean()),
               funded_survive_12m_pct=r1(100 * (fu & ~lost).sum() / max(1, fu.sum())),
               expected_net_usd=r1(net.mean()))
    if N == 1: out.update(final_step=int(ph[0]) if ph[0] in (1, 2) else ('funded' if ph[0] == 3 else int(ph[0])), final_eq=round(float(eq[0]), 4),
                          failures=int(fails[0]), steps_passed=int(2 if t_fund[0] >= 0 else (1 if ph[0] == 2 else 0)))
    return out

def score(nov): return (nov['steps_passed'], -nov['failures'], nov['final_eq'])

def evaluate(day, cfg, idx, opt):
    """Called by batch86.run_era for the full-edge and the half-edge histories."""
    single = campaign(day, cfg, idx, opt, retry=False)
    camp = campaign(day, cfg, idx, opt, retry=True)
    ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-02') if ds[-1] >= '2026-11-02' else None
    nov = campaign(day, cfg, np.array([list(range(i0, len(ds)))]), opt, retry=True) if i0 is not None else None
    return dict(single_funded_pct=single['funded_pct'], campaign=camp, november=nov, nov_days=[ds[i0], ds[-1]] if i0 is not None else None)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch101_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        nov = R['databento']['N']['edge']['november']
        def ok(n):
            why = []
            for e in R:
                c, cn = R[e][n]['edge']['campaign'], R[e]['N']['edge']['campaign']
                if c['median_months_to_funded'] is None or cn['median_months_to_funded'] is None or c['median_months_to_funded'] > 0.75 * cn['median_months_to_funded']: why.append(f'{e}: not 25% faster')
                if R[e][n]['edge']['single_funded_pct'] < R[e]['N']['edge']['single_funded_pct'] - 10: why.append(f'{e}: single-attempt pass rate >10 pts lower')
                if c['fees_usd'] > 135: why.append(f'{e}: fees > $135')
                if R[e][n]['half_edge']['campaign']['expected_net_usd'] < 0.8 * R[e]['N']['half_edge']['campaign']['expected_net_usd']: why.append(f'{e}: half-edge net < 80% of N')
            nv = R['databento'][n]['edge']['november']
            if nv and nov and score(nv) < score(nov): why.append('November replay worse than N')
            return why
        checks = {n: ok(n) for n in R['databento'] if n != 'N'}
        elig = [n for n, w in checks.items() if not w]
        pick = min(elig, key=lambda n: R['databento'][n]['edge']['campaign']['median_months_to_funded']) if elig else 'N (no change)'
        json.dump(dict(prereg='analysis/BATCH101_PREREG.md', results=R, failed_checks=checks, eligible=elig, decision=pick), open(f'{A}/batch101.json', 'w'), indent=1)
        print('DECISION', pick, '| eligible', elig); [print('CHECK', n, w) for n, w in checks.items()]
    else:
        b.simulate = evaluate
        b.RUNS = [(n, C0, o) for n, o in CANDS]
        b.run_era('batch101_qd1nf', None, suffix='_qd1nf')
