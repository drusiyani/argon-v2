"""A look, no test (31 Dec 2026): what the live rules would have done while the prop bot had no prices, 30 Dec from 12:47 New York and 31 Dec. Read only."""
import os, sys, warnings
os.environ['CONFIRM'] = '1'; os.environ['ARGON_FULL'] = '1'
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(A, '..', 'engine')]
import datetime as dt, shutil, live_view as LV
_r, _i = LV.make_root(dt.date(2026, 12, 31)); print('MISS prices added from Yahoo', _i['NQ']); shutil.copy(f'{_r}/data/databento/NQ_zyahoo.csv.gz', os.path.join(A, '..', 'data', 'databento', 'NQ_zyahoo.csv.gz'))
import ql_look as Q, noisetrend as NTR
import portfolio as PF
c = Q.c; kw = PF.CONFIG['strategies']; DAYS = ('2026-12-29', '2026-12-30', '2026-12-31'); PICK = sys.argv[1] if len(sys.argv) > 1 else None
q, _ = Q.load('NQ'); N = Q.night('NQ')
for d in DAYS:
    r = next((x for x in q if x['d'] == d), None); n = N.get(d)
    if not r or not n: print('MISS', d, 'no futures data'); continue
    p = (r['cl'] - n['lo']) / (n['hi'] - n['lo']); print('MISS', d, 'opening candle closes at', round(p, 2), 'of the night, beyond it:', r['cl'] > n['hi'] or r['cl'] < n['lo'])
    for name, T in (('noise trend', NTR.trades(c, 'NQ')), ('ATR band', c.atrband('NQ', **kw['atrband'])), ('QuantLab', [t for t in c.quantlab('NQ', **kw['quantlab']) if t['variant'] == 5])):
        for t in T:
            if t['date'] == d: print('MISS   ', name, t.get('variant', ''), 'long' if t['side'] == 1 else 'short', 'in', divmod(t['entry_min'], 60), 'out', divmod(t['exit_min'], 60), 'R after costs', round(t['gross'] - t['cost'], 2), 'stop pts', round(t['risk_pts']), 'cost', round(t['cost'], 3), 'with the night' if (p >= .5) == (t['side'] == 1) else 'against the night')
