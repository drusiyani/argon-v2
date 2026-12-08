"""Batch 85: The5ers High Stakes $5K in the challenge simulator (rules: analysis/BATCH85_PREREG.md)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import challenge as ch, batch42 as b42, batch81 as b81

SIZE = 5000; DAILY = 0.05; MAXLOSS = 0.10; MIN_PROF = 3; SPLIT = 0.80; PAY_EVERY = 10; MIN_PAY = 150.0
REFUND = 0.70; SCALE_AT = 0.10; T_CH = 504; T_FUND = 252
PLANS = {'classic': dict(t1=0.08, t2=0.05, fee=39.0), 'new': dict(t1=0.10, t2=0.05, fee=35.0)}
CARRY = {'carry_2.5pct': 0.025, 'carry_6pct': 0.06}
CONFIGS = {'book_then_half': dict(c=1.0, k=0.5, s=0.0, fund=dict(c=0.5, k=0.25, s=0.0)),
           'crypto1_then_half': dict(c=1.0, k=0.5, s=1.0, fund=dict(c=0.5, k=0.25, s=0.5)),
           'crypto1_full': dict(c=1.0, k=0.5, s=1.0)}

def simulate(day, cfg, idx, plan, markup):
    N, TT = idx.shape; fu_cfg = cfg.get('fund', cfg); T1, T2, FEE = plan['t1'], plan['t2'], plan['fee']
    ph = np.ones(N, np.int64); eq = np.ones(N); prof = np.zeros(N, np.int64); m = np.ones(N); cum = np.zeros(N)
    t_fund = np.full(N, -1); fdays = np.zeros(N, np.int64); paid_usd = np.zeros(N); npay = np.zeros(N, np.int64)
    lost = np.zeros(N, bool); scaled = np.zeros(N, np.int64)
    for t in range(TT):
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; f3 = ph == 3
        pick = lambda key: np.where(f3, fu_cfg[key], cfg[key])
        e = pick('c') * day['w'][j]; kk = pick('k') / 100; ss = pick('s')
        carry = e * (markup / 252 + ch.SPREAD)
        ret = e * day['cr'][j] + kk * day['R'][j] + ss * day['sl'][j] - carry
        worst = (e[:, None] * day['HA'][j] + kk[:, None] * day['HB'][j]).min(axis=1) - carry + ss * np.minimum(0.0, day['sl'][j])
        worst = np.minimum(worst, ret)
        br = act & ((eq * worst < -DAILY) | (eq * (1 + worst) < 1 - MAXLOSS))
        lost |= br & f3; ph[br] = np.where(f3[br], 5, 4)
        ok = act & ~br
        eq = np.where(ok, eq * (1 + ret), eq); prof = np.where(ok & (ret > 0), prof + 1, prof)
        f = ok & (ph == 3); fdays[f] += 1
        share = SPLIT * (eq - 1) * SIZE * m
        pay = f & (fdays % PAY_EVERY == 0) & (share >= MIN_PAY)
        paid_usd[pay] += share[pay]; npay[pay] += 1; cum[pay] += eq[pay] - 1; eq[pay] = 1.0
        sc = pay & (cum >= SCALE_AT); m[sc] *= 2; cum[sc] = 0.0; scaled[sc] += 1
        ph[f & (fdays >= T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + T1) & (prof >= MIN_PROF); p2 = ok & (ph == 2) & (eq >= 1 + T2) & (prof >= MIN_PROF)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2] = t + 1; rs = p1 | p2; eq[rs] = 1.0; prof[rs] = 0
        if t + 1 == T_CH: ph[(ph == 1) | (ph == 2)] = 0
    fu = t_fund >= 0; got = npay > 0
    net = paid_usd + np.where(got, REFUND * FEE, 0.0) - FEE
    return dict(funded_pct=round(100 * fu.mean(), 1), failed_pct=round(100 * (ph == 4).mean(), 1),
                months_to_funded=round(float(np.median(t_fund[fu])) / 21, 1) if fu.any() else None,
                funded_survive_12m_pct=round(100 * (fu & ~lost).sum() / max(1, fu.sum()), 1),
                any_payout_pct=round(100 * got.mean(), 1),
                paid_per_funded_usd=round(float(paid_usd[fu].mean())) if fu.any() else 0,
                median_paid_per_funded_usd=round(float(np.median(paid_usd[fu]))) if fu.any() else 0,
                scaled_at_least_once_pct_of_funded=round(100 * (scaled[fu] > 0).mean(), 1) if fu.any() else 0,
                expected_usd_per_attempt=round(float(net.mean()), 1))

def main():
    tr = {t: b81.cseries(t) for t in ('BTC-USD', 'ETH-USD')}
    rng = np.random.default_rng(20261208); out = dict(prereg='analysis/BATCH85_PREREG.md', eras={})
    for era in ch.ERAS:
        day = ch.load(era); keep = np.array([d >= '2015-09-01' for d in day['d']])
        for kk in ('w', 'cr', 'gp', 'Rn', 'R', 'n', 'HA', 'HB'): day[kk] = day[kk][keep]
        day['d'] = [d for d, k in zip(day['d'], keep) if k]; ds = day['d']
        keys = sorted(set().union(*[set(s) for s in tr.values()])); allp = {d: sum(s.get(d, 0.0) for s in tr.values()) for d in keys}
        i0 = bisect.bisect_left(keys, ds[0]); first = keys[i0 - 1] if i0 > 0 else ds[0]
        day['sl'] = np.array(b42.on_sessions(allp, [first] + ds))
        bi = ch.boot_idx(len(ds), ch.N_BOOT, T_CH + T_FUND, rng)
        muR = float(day['R'].sum() / max(1, day['n'].sum())); mucr = float(day['cr'].mean()); musl = float(day['sl'].mean())
        dh = dict(day, R=day['R'] - 0.5 * muR * day['n'], cr=day['cr'] - 0.5 * mucr, HA=day['HA'] - 0.5 * mucr,
                  HB=day['HB'] - 0.5 * muR * day['n'][:, None], sl=day['sl'] - 0.5 * musl)
        E = dict(days=[ds[0], ds[-1]], results={})
        for pn, plan in PLANS.items():
            for cn, mk in CARRY.items():
                for name, cfg in CONFIGS.items():
                    key = f'{pn}|{cn}|{name}'
                    E['results'][key] = dict(edge=simulate(day, cfg, bi, plan, mk), half_edge=simulate(dh, cfg, bi, plan, mk))
                    print(era, key, E['results'][key], flush=True)
        out['eras'][era] = E
    out['verdicts'] = {}
    for pn in PLANS:
        for name in CONFIGS:
            k = f'{pn}|carry_6pct|{name}'
            ok = all(out['eras'][e]['results'][k]['half_edge']['expected_usd_per_attempt'] > 0 for e in ch.ERAS)
            out['verdicts'][f'{pn}|{name}'] = 'Worth the fee' if ok else 'Not worth the fee (by the pre-registered bar)'
    print(json.dumps(out['verdicts'], indent=1)); json.dump(out, open(f'{A}/batch85.json', 'w'), indent=1)

if __name__ == '__main__': main()
