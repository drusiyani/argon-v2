"""Look 47 (25 Dec 2026): the machine's tickets of batch 243 turned over once more, before anybody relies on them. What do the best days carry, how long and deep are the bad stretches, does it matter that the Tokyo minute is left to the Gotobi leg on its days, are they tied to the Nasdaq, what if some pairs, years or minutes are taken away, how do they fall on weekdays? Seen numbers, nothing is chosen here.
python analysis/look47.py (caches m1o, m1p)"""
import os, sys, json, calendar, warnings, datetime as dt
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import walkmin as W, batch243 as b
def gotobi(y0, y1):
    import holidays
    JP = set(holidays.Japan(years=range(y0, y1 + 1))) | {dt.date(y, *q) for y in range(y0, y1 + 1) for q in ((12, 31), (1, 2), (1, 3))}; out = set()
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            for k in [5, 10, 15, 20, 25] + ([30] if m != 2 else [calendar.monthrange(y, 2)[1]]):
                d = dt.date(y, m, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                out.add(d.isoformat())
    return out
def daily(D, a, b_, cost=0.0):
    u = (D.day >= a) & (D.day < b_); r = (D.net[u] - cost).groupby(D.day[u]).sum(); return r.reindex([d.strftime('%Y-%m-%d') for d in pd.bdate_range(a, b_)[:-1]], fill_value=0.0)
def main():
    D, Y = W.walk(W.mats(W.PAIRS), W.mats(('xauusd',)), S=b.ALL, cost=b.COST2); D['net'] = D.r - D.sym.map(b.COST2); out = {}; say = lambda k, v: (out.__setitem__(k, v), print(k, v))
    for e, (a, z) in dict(b.ER, all=('2010-01-01', b.E_)).items():
        x = daily(D, a, z); s = x.sort_values(ascending=False); yr = len(x) / 261; eq = x.cumsum(); dd = eq - eq.cummax(); under = (dd < 0).astype(int); run = under.groupby((under == 0).cumsum()).sum().max(); t = lambda v: round(float(v.mean() / v.std() * len(v) ** .5), 2); cut = x.clip(-15, 15)
        say(e, dict(bp_year=round(x.sum() / yr), t=t(x), without_best_5_days=round((x.sum() - s[:5].sum()) / yr), without_best_1pct=round((x.sum() - s[:max(1, len(x) // 100)].sum()) / yr), days_cut_at_15bp=(round(cut.sum() / yr), t(cut)), best_days=[(d, round(float(v), 1)) for d, v in s[:4].items()], worst_days=[(d, round(float(v), 1)) for d, v in s[-4:].items()], sd_day=round(float(x.std()), 1), up_tickets=round(float((D.net[(D.day >= a) & (D.day < z)] > 0).mean()), 3), median_ticket=round(float(D.net[(D.day >= a) & (D.day < z)].median()), 2), deepest_bp=round(float(dd.min())), when=str(dd.idxmin()), longest_under_water_days=int(run)))
    G = gotobi(2010, 2026); g = ((D.flow == 'Tokyo 09:55') & D.day.isin(G)).to_numpy(); say('tickets at the Tokyo fix on Gotobi days', int(g.sum())); say('without them (as the bot would trade)', {k: b.rec(D[~g], *v) for k, v in b.ER.items()}); H = D[~g]
    say('one more basis point dearer', {k: b.rec(H, *v, extra=1.0)['bp_year'] for k, v in b.ER.items()}); say('by weekday 2021-26', {n: round(float(H.net[(H.day >= b.B1) & (pd.to_datetime(H.day).dt.dayofweek == i)].mean()), 2) for i, n in enumerate('Mon Tue Wed Thu Fri'.split())}); say('by half year', {f'{y}{q}': round(float(H.net[(H.year == y) & ((H.day.str[5:7] <= '06') == (q == 'a'))].sum())) for y in range(2015, 2027) for q in 'ab'})
    say('one pair left out, bp a year', {s: [b.rec(W.walk(P0, G0, S=tuple(x for x in b.ALL if x != s), cost=b.COST2)[0], *b.ER[k])['bp_year'] for k in b.TWO] for P0, G0 in [(W.mats(W.PAIRS), W.mats(('xauusd',)))] for s in b.ALL})
    big = pd.cut(H.exp, [.5, .75, 1, 1.5, 2.5, 99]); say('by expected gain, 2015-26: net made, trades', {str(k): (round(float(v.mean()), 2), len(v)) for k, v in H.net[H.day >= b.B0].groupby(big[H.day >= b.B0])}); json.dump(out, open(f'{A}/look47.json', 'w'), indent=0, default=str)
if __name__ == '__main__': main()
