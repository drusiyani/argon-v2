"""Look 94 (26 Dec 2026): what living with the strategy is like, day by day (information for Dru; nothing is decided by it). All parts added up in the steps' sizes, after costs, the night rule on, without the firm's limits (as look 86),
with the Tokyo trade out at 10:30 (as it runs) and at 11:25 (batch 278): how much of a year's money comes from its few best days, how often a week or a month loses, how long the waits for a new high are, and what missing days costs (a server that is off).
python analysis/look94.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b
ERAS, END, TMP = b.ERAS, b.END, b.TMP
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; out = {}
    for t in (b.BASE, b.BASE + '_t'):
        for e in ERAS:
            F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); fx, _ = Q.stream(e, t); core = F['se'] * (F['cr'] - float(F['markup'][0]) / 252); tick = F['sk'] * F['sR']; S = pd.DataFrame(dict(core=core, tickets=tick, tokyo=F['tk'], currencies=fx), index=pd.to_datetime([str(x) for x in F['d']])); r = S.sum(1); r = r[r.index < END]; S = S.loc[r.index]; Y = len(r) / 252; s = r.sort_values(ascending=False); o = {}
            o['a year, %'] = round(100 * r.sum() / Y, 1); o['sharpe'] = round(float(r.mean() / r.std() * 252 ** .5), 2); k = int(round(10 * Y)); by = r.groupby(r.index.year); o['ten best days of each year, share of the money'] = round(float(sum(g.nlargest(10).sum() for _, g in by if len(g) > 200) / sum(g.sum() for _, g in by if len(g) > 200)), 2)
            o['ten worst days of each year, share'] = round(float(sum(g.nsmallest(10).sum() for _, g in by if len(g) > 200) / sum(g.sum() for _, g in by if len(g) > 200)), 2); o['days up, %'] = round(100 * float((r > 0).mean()), 1); w = r.resample('W').sum(); m = r.resample('ME').sum(); o['weeks up, %'] = round(100 * float((w > 0).mean()), 1); o['months up, %'] = round(100 * float((m > 0).mean()), 1); o['losing months a year'] = round(12 * float((m <= 0).mean()), 1)
            o['worst month, %'] = round(100 * float(m.min()), 1); o['usual month, %'] = round(100 * float(m.median()), 1); c = r.cumsum(); hi = c.cummax(); under = (c < hi - 1e-12).to_numpy(); runs, n = [], 0
            for u in under:
                n = n + 1 if u else 0; runs.append(n)
            runs = np.array(runs); o['longest wait for a new high, trading days'] = int(runs.max()); o['share of days more than 20 days under the last high'] = round(float((runs > 20).mean()), 2); o['deepest drop, %'] = round(100 * float((c - hi).min()), 1); o['days worse than -3%, a year'] = round(float((r < -.03).sum() / Y), 1); o['days better than +3%, a year'] = round(float((r > .03).sum() / Y), 1)
            rng = np.random.default_rng(1); v = r.to_numpy(); lose = [v.sum() / Y - np.where(rng.random(len(v)) < 12 / 252, 0, v).sum() / Y for _ in range(4000)]; o['twelve random days a year missed: cost in % a year, average and one time in ten'] = (round(100 * float(np.mean(lose)), 1), round(100 * float(np.quantile(lose, .9)), 1))
            top = r.nlargest(int(10 * Y)).index; o['the best days: share from core, tickets, tokyo, currencies'] = [round(float(S.loc[top, q].sum() / r[top].sum()), 2) for q in S]; bad = r.nsmallest(int(10 * Y)).index; o['the worst days: the same'] = [round(float(S.loc[bad, q].sum() / r[bad].sum()), 2) for q in S]; o['tickets on the best days up / down market'] = round(float((S.loc[top, 'core'] > 0).mean()), 2)
            o['money by part, % a year'] = {q: round(100 * float(S[q].sum() / Y), 1) for q in S}; o['swing by part, % a year'] = {q: round(100 * float(S[q].std() * 252 ** .5), 1) for q in S}; o['correlations with the core'] = {q: round(float(S[q].corr(S['core'])), 2) for q in S if q != 'core'}; out[f'{e}{t}'] = o; print('\n==', e, 'Tokyo out at 11:25' if t.endswith('_t') else 'as from Monday'); [print('  ', q, x) for q, x in o.items()]
    json.dump(out, open(os.environ.get('J266', f'{A}/look94.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
