"""Quick look (no trial, changes nothing): is there a link between the strategy's big days and anything known before
the open? Per-day P&L of the live Steps setup at unit size ($ on $5K: core 1x w + rules 0.9% x clip(1/w)), both eras
(lockbox2010 from 2015-09, databento 2021-26), g9 build. For each pre-open feature: quintile buckets with mean $,
share of big days (top 10% of the era) and share of big losers (bottom 10%), plus autocorrelation. Env none.
Writes analysis/day_links.json."""
import os, sys, json, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import challenge as ch

def era(name):
    d = ch.load(name, '_g9'); ds = d['d']; keep = np.array([x >= '2015-09-01' for x in ds])
    w, cr, R, n = d['w'][keep], d['cr'][keep], d['R'][keep], d['n'][keep]; ds = [x for x, k in zip(ds, keep) if k]
    on = d['on'][keep] if 'on' in d else np.zeros(len(ds))
    vx = (d['vxn'][keep] / np.maximum(d['vxn_expmed'][keep], 1e-6)) if 'vxn' in d else np.ones(len(ds))
    rv = np.clip(1 / np.maximum(w, 1e-6), 0.5, 2.0)
    core, rules = 5000 * w * cr, 5000 * 0.009 * rv * R; pnl = core + rules
    prev = np.r_[0, pnl[:-1]]; prev5 = np.array([np.abs(pnl[max(0, i - 5):i]).mean() if i else 0 for i in range(len(pnl))])
    big, bad = np.quantile(pnl, 0.9), np.quantile(pnl, 0.1)
    since = []; last = -99
    for i, p in enumerate(pnl): since.append(min(i - last, 30)); last = i if p >= big else last
    since = np.r_[30, np.array(since[:-1])]
    feats = {'yesterday $': prev, 'avg size of last 5 days $': prev5, 'VXN vs its 1y median': vx,
             'overnight gap % (abs)': 100 * np.abs(on), 'overnight gap % (signed)': 100 * on,
             'NQ move yesterday % (abs)': 100 * np.abs(np.r_[0, cr[:-1]]), 'days since last big day': since.astype(float),
             'core weight w (low = high vol)': w}
    out = dict(days=len(ds), first=ds[0], last=ds[-1], total_usd=round(float(pnl.sum())), big_day_cut=round(float(big)), bad_day_cut=round(float(bad)),
               share_of_profit_from_top10pct=round(float(pnl[pnl >= big].sum() / pnl.sum()), 2) if pnl.sum() > 0 else None,
               core_share_on_big_days=round(float(core[pnl >= big].sum() / pnl[pnl >= big].sum()), 2),
               autocorr_pnl=round(float(np.corrcoef(pnl[1:], pnl[:-1])[0, 1]), 3),
               autocorr_abs_pnl=round(float(np.corrcoef(np.abs(pnl[1:]), np.abs(pnl[:-1]))[0, 1]), 3), features={})
    for k, x in feats.items():
        qs = np.quantile(x, [0.2, 0.4, 0.6, 0.8]); b = np.searchsorted(qs, x, side='right'); rows = []
        for q in range(5):
            m = b == q
            if m.sum() < 20: continue
            se = pnl[m].std() / np.sqrt(m.sum())
            rows.append(dict(bucket=q + 1, range=[round(float(x[m].min()), 3), round(float(x[m].max()), 3)], days=int(m.sum()),
                             mean_usd=round(float(pnl[m].mean()), 1), t=round(float(pnl[m].mean() / se), 2) if se > 0 else None,
                             big_day_pct=round(100 * float((pnl[m] >= big).mean()), 1), bad_day_pct=round(100 * float((pnl[m] <= bad).mean()), 1)))
        out['features'][k] = rows
    gq = np.quantile(on, [0.2, 0.4, 0.6, 0.8]); gb = np.searchsorted(gq, on, side='right')   # 16 Dec follow-up: is the gap link
    out['gap_split'] = [dict(bucket=q + 1, days=int((gb == q).sum()),                           # only the core (held overnight
                             core_usd=round(float(core[gb == q].mean()), 1), rules_usd=round(float(rules[gb == q].mean()), 1),   # through the gap)?
                             rules_t=round(float(rules[gb == q].mean() / (rules[gb == q].std() / np.sqrt((gb == q).sum()))), 2),
                             rules_bad_pct=round(100 * float((rules[gb == q] <= np.quantile(rules, 0.1)).mean()), 1)) for q in range(5)]
    wd = {}
    for i, x in enumerate(ds):
        k = dt.date.fromisoformat(x).strftime('%a'); wd.setdefault(k, []).append(pnl[i])
    out['features']['weekday'] = [dict(bucket=k, days=len(v), mean_usd=round(float(np.mean(v)), 1),
                                       big_day_pct=round(100 * float((np.array(v) >= big).mean()), 1),
                                       bad_day_pct=round(100 * float((np.array(v) <= bad).mean()), 1)) for k, v in wd.items()]
    return out

res = {}
for e in ('lockbox2010', 'databento'):
    try: res[e] = era(e)
    except FileNotFoundError as ex: res[e] = dict(error=str(ex))
json.dump(res, open(os.path.join(A, 'day_links.json'), 'w'), indent=1); print(json.dumps(res, indent=1)[:6000])
