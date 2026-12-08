"""Batch 82: Fed net liquidity and CFTC positioning as core switches (rules: analysis/BATCH82_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
ns = {'__file__': os.path.join(A, 'all_tests.py'), '__doc__': ''}
exec(open(os.path.join(A, 'all_tests.py')).read(), ns)
import batch72 as C72, batch42 as b42, batch66 as T66
from b44_lib import base
days, daily, risk, idx, stats, ERA = ns['days'], ns['daily'], ns['risk'], ns['idx'], ns['stats'], ns['ERA']
dl = sorted(idx); sess = [dl[dl.index(days[0]) - 1]] + days
cx = dict(zip(days, [a + b for a, b in zip(*[b42.on_sessions(C72.series(t), sess) for t in ('BTC-USD', 'ETH-USD')])]))
tr_all = [b42.on_sessions(T66.trend(rel), sess) for rel in T66.MKTS.values()]
tr = dict(zip(days, [sum(v) for v in zip(*tr_all)]))
B = base(); core = dict(zip(B['days'], B['core']))
def below(v):
    eq, lo = 1.0, 1.0
    for _, r in v: eq *= 1 + r; lo = min(lo, eq)
    return round(100 * (lo - 1), 1)
def window(v, a, b):
    eq = 1.0
    for d, r in v:
        if a <= d <= b: eq *= 1 + r
    return round(100 * (eq - 1), 1)
import csv, io, subprocess, bisect, datetime as _dt, urllib.request
from b44_lib import luck
def fred(sid):
    raw = subprocess.run(['curl', '-sfL', '--max-time', '120', '--retry', '3', f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}'], capture_output=True, text=True).stdout
    out = {}
    for r in list(csv.reader(raw.splitlines()))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    print('FRED', sid, len(out), flush=True); return out
def cftc():
    url = "https://publicreporting.cftc.gov/resource/gpe5-46if.json?cftc_contract_market_code=209742&$limit=5000"
    rows = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())
    if rows: print('CFTC keys', sorted(k for k in rows[0] if 'lev' in k)[:12], flush=True)
    out = {}
    for r in rows:
        try: out[r['report_date_as_yyyy_mm_dd'][:10]] = float(r['lev_money_positions_long']) - float(r['lev_money_positions_short'])
        except (KeyError, ValueError, TypeError): pass
    print('CFTC', len(out), min(out) if out else None, flush=True); return out
base_book = {d: 0.5 * risk * daily['today'].get(d, 0) + 2 * cx[d] + core.get(d, 0.0) + tr[d] for d in days}
def judge(off):
    keep = [d for d in days if d in off]
    bk = [base_book[d] for d in keep]; x = [-core.get(d, 0.0) if off[d] else 0.0 for d in keep]
    if len(keep) < 250: return dict(note='too few days', days=len(keep))
    sb = ns['stats'](list(zip(keep, bk))); sw = ns['stats'](list(zip(keep, [a + y for a, y in zip(bk, x)]))); lk = luck(bk, x)
    gain = round(sw['sharpe'] - sb['sharpe'], 3)
    return dict(days=len(keep), off_share=round(sum(off[d] for d in keep) / len(keep), 3), sharpe=sb['sharpe'], sharpe_with=sw['sharpe'], gain=gain,
                luck=lk['share_gain_le_0'], worst=sb['worst_drop_pct'], worst_with=sw['worst_drop_pct'], clean=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
out = {}
prev = dict(zip(days, [dl[dl.index(days[0]) - 1]] + days[:-1]))
try:
    W, T, R = fred('WALCL'), fred('WTREGEN'), fred('RRPONTSYD'); wk = sorted(d for d in W if d in T)
    rk = sorted(R)
    def rrp(d):
        j = bisect.bisect_right(rk, d) - 1
        return R[rk[j]] if j >= 0 else 0.0
    NL = {d: W[d] - T[d] - rrp(d) for d in wk}
    nk = sorted(NL); offA = {}
    for d in days:
        cut = (_dt.date.fromisoformat(prev[d]) - _dt.timedelta(days=7)).isoformat(); j = bisect.bisect_right(nk, cut) - 1
        if j >= 13: offA[d] = NL[nk[j]] - NL[nk[j - 13]] < 0
    out['A_net_liquidity'] = judge(offA)
except Exception as e: out['A_net_liquidity'] = f'failed: {e}'
try:
    C = cftc(); ck = sorted(C); offB = {}
    for d in days:
        cut = (_dt.date.fromisoformat(prev[d]) - _dt.timedelta(days=4)).isoformat(); j = bisect.bisect_right(ck, cut) - 1
        if j >= 156:
            hist = [C[ck[i]] for i in range(j - 156, j)]; offB[d] = sum(h < C[ck[j]] for h in hist) / 156 >= 0.9
    out['B_cftc_positioning'] = judge(offB)
except Exception as e: out['B_cftc_positioning'] = f'failed: {e}'
print('RESULT', ERA, days[0], days[-1], 'core days', len(core), json.dumps(out))
json.dump(dict(era=ERA, range=[days[0], days[-1]], results=out), open(os.path.join(A, f'batch82_{ERA}.json'), 'w'), indent=1)
