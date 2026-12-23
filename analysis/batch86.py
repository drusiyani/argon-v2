"""Batch 86: every idea so far on Dru's real The5ers $5K High Stakes 10% account, plus challenge-aware sizing.
Rules: analysis/BATCH86_PREREG.md. Run once per era (ARGON_DATA picks it), then `python analysis/batch86.py combine`."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)

SIZE = 5000; DAILY = 0.05; MAXLOSS = 0.10; MIN_PROF = 3; SPLIT = 0.80; PAY_EVERY = 10; MIN_PAY = 150.0; WFEE = 0.035
FEE = 45.0; REFUND_CASH = 0.70 * 35.0; SCALE_AT = 0.10; SCALE_STEP = 0.5; T1, T2 = 0.10, 0.05; T_CH = 504; T_FUND = 252
MARKUP = 0.06; GUARD = 0.04; GUARD_SLIP = 0.003
def H(**kw): return kw
CONFIGS = {
 'A book':                 H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=.5, k=.25, s=0, t=0, p=0)),
 'B crypto1 (plan)':       H(c=1, k=.5, s=1, t=0, p=0, fund=H(c=.5, k=.25, s=.5, t=0, p=0)),
 'C crypto2':              H(c=1, k=.5, s=2, t=0, p=0, fund=H(c=.5, k=.25, s=1, t=0, p=0)),
 'D crypto1+trend':        H(c=1, k=.5, s=1, t=1, p=0, fund=H(c=.5, k=.25, s=.5, t=.5, p=0)),
 'E crypto2+trend (race)': H(c=1, k=.5, s=2, t=1, p=0, fund=H(c=.5, k=.25, s=1, t=.5, p=0)),
 'F riskparity+crypto1':   H(c=0, k=0, s=1, t=0, p=1, fund=H(c=0, k=0, s=.5, t=0, p=.5)),
 'G bot as built (no rules)': H(c=1, k=0, s=1, t=0, p=0, fund=H(c=.5, k=0, s=.5, t=0, p=0)),
}
RUNS = [(n, cfg, {}) for n, cfg in CONFIGS.items()] + [
 ('B + guard  <- PLAN', CONFIGS['B crypto1 (plan)'], dict(guard=1)),
 ('C + guard', CONFIGS['C crypto2'], dict(guard=1)),
 ('E + guard', CONFIGS['E crypto2+trend (race)'], dict(guard=1)),
 ('B + guard + throttle', CONFIGS['B crypto1 (plan)'], dict(guard=1, throttle=1)),
 ('B + guard + lock-in', CONFIGS['B crypto1 (plan)'], dict(guard=1, lockin=1)),
 ('B + guard + throttle + lock-in', CONFIGS['B crypto1 (plan)'], dict(guard=1, throttle=1, lockin=1)),
 ('E + guard + throttle + lock-in', CONFIGS['E crypto2+trend (race)'], dict(guard=1, throttle=1, lockin=1)),
]
PLAN = 'B + guard  <- PLAN'

def simulate(day, cfg, idx, opt):
    import challenge as ch
    N, TT = idx.shape; fu_cfg = cfg['fund']
    ph = np.ones(N, np.int64); eq = np.ones(N); prof = np.zeros(N, np.int64); macc = np.ones(N); cum = np.zeros(N)
    ewv = np.full(N, opt.get('volt', 0.01) ** 2); pk = np.ones(N)
    t_fund = np.full(N, -1); fdays = np.zeros(N, np.int64); paid = np.zeros(N); npay = np.zeros(N, np.int64); lost = np.zeros(N, bool)
    for t in range(TT):
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; f3 = ph == 3
        pick = lambda key: np.where(f3, fu_cfg[key], cfg[key]).astype(float)
        m = np.ones(N)
        if opt.get('throttle'): m *= np.clip(0.25 + 0.75 * (eq - (1 - MAXLOSS)) / MAXLOSS, 0.25, 1.0)
        la = opt.get('lock_at', 0.75)
        if opt.get('lockin'): m *= np.where(((ph == 1) & (eq >= 1 + la * T1)) | ((ph == 2) & (eq >= 1 + la * T2)), 0.3, 1.0)
        if opt.get('step2'): m *= np.where(ph == 2, opt['step2'], 1.0)
        if opt.get('volt'): m *= np.clip(opt['volt'] / np.sqrt(ewv), 0.5, opt.get('volt_cap', 1.0))   # batch 91 (cap > 1: batch 93)
        if opt.get('fund_x'): m *= np.where(f3, opt['fund_x'], 1.0)                                    # batch 93: funded size x
        if opt.get('peak'): m *= np.where(eq < pk * (1 - opt['peak']), 0.5, 1.0)                       # batch 93: half after a 3% drop from the peak
        e = m * pick('c') * day['w'][j]
        rv = np.clip(1.0 / np.maximum(day['w'][j], 1e-6), *opt['rules_vxn']) if opt.get('rules_vxn') else 1.0   # batch 96
        if 'trend_core' in opt: e = e * np.where(day['up'][j] > 0, 1.0, opt['trend_core'])           # batch 94: core under its 200-day average
        if opt.get('weekend') and 'wk' in day: e = e * np.where(day['wk'][j], opt['weekend'], 1.0)
        kk = m * rv * pick('k') / 100 * np.where(ph < 3, opt.get('kx', 1.0), 1.0); ss = m * pick('s'); tt = m * pick('t'); pp = m * pick('p')
        carry = e * (MARKUP / 252 + ch.SPREAD)
        ret = e * day['cr'][j] + kk * day['R'][j] + ss * day['sl'][j] + tt * day['tl'][j] + pp * day['rp'][j] - carry
        worst = ((e[:, None] * day['HA'][j] + kk[:, None] * day['HB'][j]).min(axis=1) - carry
                 + ss * np.minimum(0, (day['slw'] if 'slw' in day else day['sl'])[j]) + tt * np.minimum(0, day['tl'][j]) + pp * np.minimum(0, day['rp'][j]))
        worst = np.minimum(worst, ret)
        if opt.get('guard'):
            gl = opt.get('guard_level', GUARD); hit = act & (eq * worst < -gl)
            ret = np.where(hit, -(gl + GUARD_SLIP) / eq, ret); worst = np.where(hit, ret, worst)
        br = act & ((eq * worst < -DAILY) | (eq * (1 + worst) < 1 - MAXLOSS))
        lost |= br & f3; ph[br] = np.where(f3[br], 5, 4)
        ok = act & ~br
        ewv = np.where(ok, 0.94 * ewv + 0.06 * ret ** 2, ewv)
        eq = np.where(ok, eq * (1 + ret), eq); pk = np.maximum(pk, eq); prof = np.where(ok & (ret > 0), prof + 1, prof)
        f = ok & (ph == 3); fdays[f] += 1
        share = SPLIT * (eq - 1) * SIZE * macc
        pay = f & (fdays % opt.get('pay_every', PAY_EVERY) == 0) & (share >= MIN_PAY)
        paid[pay] += share[pay] * (1 - WFEE); npay[pay] += 1; cum[pay] += eq[pay] - 1; eq[pay] = 1.0; pk[pay] = 1.0
        sc = pay & (cum >= SCALE_AT); macc[sc] += SCALE_STEP; cum[sc] = 0.0
        ph[f & (fdays >= T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + T1) & (prof >= MIN_PROF); p2 = ok & (ph == 2) & (eq >= 1 + T2) & (prof >= MIN_PROF)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2] = t + 1; rs = p1 | p2; eq[rs] = 1.0; prof[rs] = 0; pk[rs] = 1.0
        if t + 1 == T_CH: ph[(ph == 1) | (ph == 2)] = 0
    fu = t_fund >= 0; got = npay > 0
    net = paid + np.where(got, REFUND_CASH, 0.0) - FEE
    r1 = lambda x: round(float(x), 1)
    return dict(funded_pct=r1(100 * fu.mean()), months_to_funded=r1(np.median(t_fund[fu]) / 21) if fu.any() else None,
                funded_survive_12m_pct=r1(100 * (fu & ~lost).sum() / max(1, fu.sum())), any_payout_pct=r1(100 * got.mean()),
                paid_per_funded_usd=round(float(paid[fu].mean())) if fu.any() else 0,
                median_paid_per_funded_usd=round(float(np.median(paid[fu]))) if fu.any() else 0,
                scaled_pct_of_funded=r1(100 * (macc[fu] > 1).mean()) if fu.any() else 0.0,
                expected_usd_per_attempt=r1(net.mean()))

_NS = {}
def run_era(prefix='batch86', hook=None, suffix=''):
    import challenge as ch, bisect
    if not _NS:                                     # the slow part (all tests, sleeves, downloads): once per process
        _NS.update({'__file__': os.path.join(A, 'batch83.py'), '__name__': 'b83prefix'})
        src = open(os.path.join(A, 'batch83.py')).read().split("out = {}\ntry:")[0]
        exec(compile(src, os.path.join(A, 'batch83.py'), 'exec'), _NS)
    ns = _NS
    cx, tr, daily, risk, ERA = ns['cx'], ns['tr'], ns['daily'], ns['risk'], ns['ERA']
    rpd = {d: risk * daily['T4 parity'].get(d, 0.0) for d in ns['days']}
    day = ch.load(ERA, suffix); keep = np.array([d >= '2015-09-01' for d in day['d']])
    for kk in ('w', 'cr', 'gp', 'Rn', 'R', 'n', 'HA', 'HB', 'up', 'on', 'OA', 'OB'):
        if kk in day: day[kk] = day[kk][keep]
    ds = [d for d, k in zip(day['d'], keep) if k]; day['d'] = ds
    miss = {n: sum(d not in s for d in ds) for n, s in (('crypto', cx), ('trend', tr), ('parity', rpd))}
    day['sl'] = np.array([cx.get(d, 0.0) for d in ds]); day['tl'] = np.array([tr.get(d, 0.0) for d in ds]); day['rp'] = np.array([rpd.get(d, 0.0) for d in ds])
    if hook: hook(day)
    rng = np.random.default_rng(20261209); bi = ch.boot_idx(len(ds), ch.N_BOOT, T_CH + T_FUND, rng)
    muR = float(day['R'].sum() / max(1, day['n'].sum())); mucr = float(day['cr'].mean())
    dh = dict(day, R=day['R'] - 0.5 * muR * day['n'], cr=day['cr'] - 0.5 * mucr, HA=day['HA'] - 0.5 * mucr,
              HB=day['HB'] - 0.5 * muR * day['n'][:, None], sl=day['sl'] - 0.5 * day['sl'].mean(),
              tl=day['tl'] - 0.5 * day['tl'].mean(), rp=day['rp'] - 0.5 * day['rp'].mean())
    if 'slw' in day: dh['slw'] = day['slw'] - 0.5 * day['sl'].mean()
    if 'HA_fa' in day:                                                  # batch 113 (Gemini audit): the flat-core hull and every
        dh['HA_fa'] = day['HA_fa'] - 0.5 * mucr; dh['HB_fa'] = day['HB_fa'] - 0.5 * muR * day['n'][:, None]   # core-return change
    if 'R2' in day:                                                     # batch 165: the funded stage's own day records, half edge too
        s2 = 0.5 * float(day['R2'].sum() / max(1, day['n2'].sum())) * day['n2']; dh['R2'] = day['R2'] - s2
        for kk in ('HB_fa2', 'UB_fa2'): dh[kk] = day[kk] - s2[:, None]
        for kk in ('HA_fa2', 'UA_fa2'): dh[kk] = day[kk] - 0.5 * mucr
    if 'UA_fa' in day:                                                  # batch 119: the best-point hull, half edge too
        dh['UA_fa'] = day['UA_fa'] - 0.5 * mucr; dh['UB_fa'] = day['UB_fa'] - 0.5 * muR * day['n'][:, None]
    for kk in [k for k in day if k.startswith('d_') and isinstance(day[k], np.ndarray)]:   # ('d_...') get the half edge too
        if kk.startswith('d_g'):                                       # batch 122: a sleeve's half edge on its own trade days only
            nz = day[kk] != 0; dh[kk] = np.where(nz, day[kk] - 0.5 * float(day[kk][nz].mean()), 0.0) if nz.any() else day[kk]
        else: dh[kk] = day[kk] - 0.5 * float(day[kk].mean())
    if 'on' in day:                                                     # batch 102: overnight-only core, half edge
        muon = float(day['on'].mean()); dh['on'] = day['on'] - 0.5 * muon; dh['OA'] = day['OA'] - 0.5 * muon
    E = dict(era=ERA, days=[ds[0], ds[-1]], missing_days=miss, results={})
    for name, cfg, opt in RUNS:
        E['results'][name] = dict(edge=simulate(day, cfg, bi, opt), half_edge=simulate(dh, cfg, bi, opt))
        print(ERA, name, E['results'][name], flush=True)
    json.dump(E, open(f'{A}/{prefix}_{ERA}.json', 'w'), indent=1)

def combine():
    import challenge as ch
    E = {e: json.load(open(f'{A}/batch86_{e}.json')) for e in ch.ERAS if os.path.exists(f'{A}/batch86_{e}.json')}
    out = dict(prereg='analysis/BATCH86_PREREG.md', eras=E, verdicts={})
    if len(E) == 2:
        for name, _, _ in RUNS:
            if name == PLAN: continue
            ok = all(E[e]['results'][name]['half_edge']['expected_usd_per_attempt'] > E[e]['results'][PLAN]['half_edge']['expected_usd_per_attempt']
                     and E[e]['results'][name]['half_edge']['funded_pct'] >= E[e]['results'][PLAN]['half_edge']['funded_pct'] - 2 for e in E)
            out['verdicts'][name] = 'Better than the plan' if ok else 'Not better (by the pre-registered bar)'
    json.dump(out, open(f'{A}/batch86.json', 'w'), indent=1); print(json.dumps(out['verdicts'], indent=1))

if __name__ == '__main__':
    combine() if sys.argv[1:] == ['combine'] else run_era()
