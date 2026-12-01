"""Price check ONLY (downloads nothing): what would NQ tick data (every trade, with buyer/seller side) cost on
Databento, per year, June 2010 to end of last month? For an order-flow test. Writes data/databento_cost_ticks.json."""
import os, sys, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_databento as fd
if not fd.KEY: print('No DATABENTO_API_KEY'); sys.exit(0)
end = dt.date.today().replace(day=1); rows = []; tot = {}
for schema in ('trades', 'tbbo'):
    for y in range(2010, end.year + 1):
        a = '2010-06-07' if y == 2010 else f'{y}-01-01'; b = min(f'{y + 1}-01-01', end.isoformat())
        try: c = float(fd.call('metadata.get_cost', dict(fd.params('NQ.v.0', a, b), schema=schema)))
        except Exception as e: c = None; print(schema, y, 'error', e)
        rows.append(dict(schema=schema, year=y, usd=c)); tot[schema] = tot.get(schema, 0) + (c or 0); print(schema, y, c, flush=True)
out = dict(checked=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), symbol='NQ.v.0', dataset='GLBX.MDP3',
           total_usd={k: round(v, 2) for k, v in tot.items()}, rows=rows)
json.dump(out, open(os.path.join(fd.ROOT, 'data', 'databento_cost_ticks.json'), 'w'), indent=1); print(out['total_usd'])
