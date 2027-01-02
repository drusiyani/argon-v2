"""Batches 296 and 297 (analysis/BATCH296_PREREG.md, BATCH297_PREREG.md): the trend ticket's last hour; the trend ticket and month-end rebalancing. ARGON_DATA=<data> python analysis/batch296.py (ARCHIVE = folder of the public archive's oanda prices, for 2005-10)"""
import os, sys, json, glob, warnings
os.environ['CONFIRM'] = '1'; os.environ['ARGON_FULL'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import ql_look as Q, noisetrend as NTR, batch289 as b9
c = Q.c; ERA = c.DATA; net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']
PER = {'oanda2005': {'2005-10': ('2005', '2010-06-05')}, 'lockbox2010': {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')}, 'databento': {'2021-26': ('2021', '2026-11'), '2021-22': ('2021', '2023'), '2023-26': ('2023', '2026-11')}}[ERA.replace('2005f', '2005')]
def st(v): v = np.asarray(v, float); return dict(n=len(v)) if len(v) < 15 else dict(n=len(v), mean=round(float(v.mean()), 3), sd=round(float(v.std()), 2), t=round(float(v.mean() / v.std() * len(v) ** .5), 2))
def closes():
    """SPY and IEF (or the archive's S&P 500 and 10-year note) at the close, total return"""
    if 'oanda' in ERA:
        def s(i): x = pd.concat([pd.read_csv(f, usecols=['time', 'close']) for f in sorted(glob.glob(f"{os.environ['ARCHIVE']}/{i}/20*/*.csv"))]); t = pd.to_datetime(x['time'], utc=True).dt.tz_convert('America/New_York'); x = pd.Series(x['close'].to_numpy(float), pd.DatetimeIndex(t)).sort_index(); x = x[(x.index.hour >= 9) & (x.index.hour < 16)]; return x.groupby(x.index.strftime('%Y-%m-%d')).last()
        return pd.concat([s('SPX500_USD').rename('S'), s('USB10Y_USD').rename('B')], axis=1).dropna()
    import yfinance as yf
    x = yf.download(['SPY', 'IEF'], start='2009-12-01', auto_adjust=True, progress=False)['Close']; x.index = pd.DatetimeIndex(x.index).strftime('%Y-%m-%d'); return x.rename(columns={'SPY': 'S', 'IEF': 'B'})[['S', 'B']].dropna()
def gap(X):
    """for each day of the list: month-to-date return of stocks less bonds up to the day before (none on a month's first session), and how many sessions of the month are left with this one"""
    d = list(X.index); S, B = X['S'].to_numpy(float), X['B'].to_numpy(float); out = {}; m = [x[:7] for x in d]; last = {}
    for i, q in enumerate(m): last[q] = i
    base = None
    for i in range(1, len(d)):
        if m[i] != m[i - 1]: base = i - 1; continue
        if base is None: continue
        out[d[i]] = ((S[i - 1] / S[base] - 1) - (B[i - 1] / B[base] - 1), last[m[i]] - i + 1)
    return out
def tickets(s):
    c.FOMC |= set(b9.FED) if 'oanda' in ERA else set(); q, _ = Q.load(s); N = Q.night(s); P = {r['d']: (r['cl'] - N[r['d']]['lo']) / (N[r['d']]['hi'] - N[r['d']]['lo']) for r in q if r['d'] in N and N[r['d']]['hi'] > N[r['d']]['lo']}; out = []
    for x in NTR.signals(c, s):
        t = NTR.one(c, s, *x)
        if not t or t['cost'] > .1 or t['date'] not in P: continue
        out.append(dict(d=t['date'], side=t['side'], night=(P[t['date']] >= .5) == (t['side'] == 1), R=net(t), m1=t['exit_min'], **{f'R{f}': net(NTR.one(c, s, *x, flat=f - 1)) if t['entry_min'] < f - 5 else net(t) for f in (900, 930)}))
    return out
def main():
    out = dict(plans=['analysis/BATCH296_PREREG.md', 'analysis/BATCH297_PREREG.md'], data=ERA); T = {s: tickets(s) for s in ('NQ', 'ES')}
    for s in T:
        for nm, f in (("the night's side", lambda t: t['night']), ('all', lambda t: True)):
            for p, (a, b) in PER.items():
                X = [t for t in T[s] if f(t) and a <= t['d'] < b]; z = dict(tickets=st([t['R'] for t in X]))
                for m in (900, 930): O = [t for t in X if t['m1'] >= m]; z[f'from {m // 60}:{m % 60:02d} to 15:55, tickets still open'] = st([t['R'] - t[f'R{m}'] for t in O]); z[f'out at {m // 60}:{m % 60:02d}'] = st([t[f'R{m}'] for t in X])
                out[f'296 {s} {nm} {p}'] = z; print('296', s, nm, p, z, flush=True)
    if ERA != 'databento' or os.environ.get('STEP2') == '1':
        g = gap(closes()); X = [t for t in T['NQ'] if t['night'] and t['d'] in g and g[t['d']][0] != 0]; w = lambda t: (t['side'] == 1) == (g[t['d']][0] < 0); print('297 tickets with a gap', len(X), 'of', sum(t['night'] for t in T['NQ']))
        for nm, f in (('all mornings', lambda t: True), ('gap of 2% or more', lambda t: abs(g[t['d']][0]) >= .02), ("a month's last five sessions", lambda t: g[t['d']][1] <= 5)):
            for p, (a, b) in PER.items():
                u, v = ([t['R'] for t in X if f(t) and a <= t['d'] < b and w(t) == k] for k in (True, False)); d = float(np.mean(u) - np.mean(v)) if u and v else float('nan'); se = (np.var(u) / max(1, len(u)) + np.var(v) / max(1, len(v))) ** .5 if u and v else float('nan'); out[f'297 {nm} {p}'] = dict(with_the_flow=st(u), against=st(v), difference=round(d, 3), t=round(float(d / se), 2), se=round(float(se), 4)); print('297', nm, p, out[f'297 {nm} {p}'], flush=True)
        A_ = []
        for t in c.atrband('NQ'):
            if t['cost'] <= .1 and t['date'] in g and t['date'] not in c.FOMC and g[t['date']][0] != 0: A_.append((t['date'], (t['side'] == 1) == (g[t['date']][0] < 0), net(t)))
        for p, (a, b) in PER.items(): out[f'297 ATR band {p}'] = dict(with_the_flow=st([r for d, k, r in A_ if k and a <= d < b]), against=st([r for d, k, r in A_ if not k and a <= d < b])); print('297 ATR band', p, out[f'297 ATR band {p}'])
    json.dump(out, open(f'{A}/batch296_{ERA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
