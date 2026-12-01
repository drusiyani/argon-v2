"""Batch 57: Fed-day drift, mega-cap earnings reaction, Asia overnight reversal (rules: analysis/BATCH57_PREREG.md)."""
import os, sys, json, time, urllib.error, datetime as dt, statistics as stt, urllib.request, collections
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from zoneinfo import ZoneInfo
from b44_lib import base, sr, luck
ERA = c.DATA; RISK = 0.5; COSTPTS = 1.1; CAP = 0.10; NY = ZoneInfo('America/New_York')
CIKS = {'AAPL': [320193], 'MSFT': [789019], 'GOOG': [1288776, 1652044], 'GOOGL': [1288776, 1652044], 'ORCL': [1341439],
        'QCOM': [804328], 'INTC': [50863], 'CSCO': [858877], 'AMZN': [1018724], 'TSLA': [1318605], 'META': [1326801],
        'NVDA': [1045810], 'PYPL': [1633917]}
ERA_LIST = {'lockbox2010': ['AAPL', 'MSFT', 'GOOG', 'ORCL', 'QCOM', 'INTC', 'CSCO', 'AMZN'],
            'databento': ['AAPL', 'MSFT', 'AMZN', 'TSLA', 'GOOGL', 'META', 'NVDA', 'PYPL']}
UA = {'User-Agent': 'ArgonResearch argon-bot@users.noreply.github.com', 'Accept-Encoding': 'gzip, deflate', 'Host': 'data.sec.gov'}
CACHE = os.path.join(ROOT, 'data', 'putcall', 'sec_202.json')     # private folder, like the put/call data


def sec_202():
    """{cik: [acceptance datetimes of 8-K filings with item 2.02]} from EDGAR (cached)."""
    if os.path.exists(CACHE): return json.load(open(CACHE))
    out = {}
    def get(u):
        time.sleep(0.15)
        import gzip
        for k in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r:
                    b = r.read(); return json.loads(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
            except urllib.error.HTTPError as e:
                print('SEC', e.code, u, flush=True)
                if e.code != 403 or k == 3: raise
                time.sleep(5 * (k + 1))
    for cik in sorted({x for v in CIKS.values() for x in v}):
        j = get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json'); blocks = [j['filings']['recent']]
        for f in j['filings'].get('files', []): blocks.append(get('https://data.sec.gov/submissions/' + f['name']))
        acc = []
        for b in blocks:
            for form, items, t in zip(b['form'], b.get('items', [''] * len(b['form'])), b['acceptanceDateTime']):
                if form == '8-K' and '2.02' in (items or ''): acc.append(t)
        out[str(cik)] = sorted(acc); print('SEC', cik, len(acc), flush=True)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True); json.dump(out, open(CACHE, 'w')); return out


def walk(P, ids, start, side, stop, exit_min):
    """Market entry at the first minute >= start; stop or exit at exit_min. Returns (gross R, cost R) or None."""
    O, H, L, C, mins = P; e = None; risk = None
    for i in ids:
        m = mins[i]
        if m < start: continue
        if e is None:
            if m >= exit_min: return None
            e = O[i]; risk = side * (e - stop)
            if risk <= 0: return None
            if COSTPTS / risk > CAP: return None
        if m >= exit_min: return side * (O[i] - e) / risk, COSTPTS / risk
        if (side == 1 and L[i] <= stop) or (side == -1 and H[i] >= stop): return (stop - e) * side / risk, COSTPTS / risk
    return None


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']
    T, O, H, L, C, n, mins, dys, wd = c.prep('NQ'); P = (O, H, L, C, mins)
    idx = collections.defaultdict(list)
    for i in range(n): idx[dys[i]].append(i)
    D, dl, atr = c.daily('NQ'); R = c.roll('NQ'); dpos = {d: k for k, d in enumerate(dl)}
    # earnings days for this era's fixed list
    try: sec = sec_202()
    except Exception as e: print('SEC unavailable, earnings idea skipped:', e); sec = {}
    earn_days = set()
    ciks = {x for t in ERA_LIST[ERA] for x in CIKS[t]}
    for cik in ciks:
        for t in sec.get(str(cik), []):
            w = dt.datetime.fromisoformat(t.replace('Z', '+00:00')).astimezone(NY); d0 = w.date().isoformat()
            if w.hour >= 16: k = __import__('bisect').bisect_right(dl, d0)
            elif (w.hour, w.minute) < (9, 30): k = __import__('bisect').bisect_left(dl, d0)
            else: continue
            if k < len(dl): earn_days.add(dl[k])
    names = ['Fed-day afternoon drift', 'Mega-cap earnings reaction', 'Asia overnight reversal']
    res = {k: {} for k in names}
    for d in days:
        if d in R or d not in dpos or dpos[d] == 0: continue
        ids = idx.get(d, []); p = dl[dpos[d] - 1]
        if not ids: continue
        pc = D[p]['c']
        # 1. Fed
        if d in c.FOMC:
            a = c.fexit(d) + 5; pre = [i for i in ids if mins[i] < a]; post = [i for i in ids if a <= mins[i] < a + 30]
            if pre and post:
                mv = C[post[-1]] - C[pre[-1]]
                if mv:
                    s = 1 if mv > 0 else -1; stop = min(L[i] for i in post) if s == 1 else max(H[i] for i in post)
                    r = walk(P, ids, a + 30, s, stop, 955)
                    if r: res[names[0]][d] = r
        # 2. earnings
        if d in earn_days:
            op = [i for i in ids if 570 <= mins[i] < 600]
            if len(op) > 20:
                gap = O[op[0]] / pc - 1
                if abs(gap) >= 0.003:
                    s = 1 if gap > 0 else -1
                    if s * (C[op[-1]] - pc) > 0:
                        stop = min(L[i] for i in op) if s == 1 else max(H[i] for i in op)
                        r = walk(P, ids, 600, s, stop, 955)
                        if r: res[names[1]][d] = r
        # 3. Asia overnight (18:00 previous evening to 03:00)
        if d in atr:
            prev_cal = (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
            ev = [i for i in idx.get(prev_cal, []) if mins[i] >= 1080] + [i for i in ids if mins[i] < 180]
            at3 = [i for i in ids if mins[i] >= 180]
            if len(ev) > 300 and at3:
                mv = O[at3[0]] - pc
                if abs(mv) >= 0.5 * atr[d]:
                    s = -1 if mv > 0 else 1; stop = max(H[i] for i in ev) if s == -1 else min(L[i] for i in ev)
                    r = walk(P, ids, 180, s, stop, 565)
                    if r: res[names[2]][d] = r
    sb = st(book); out = dict(era=ERA, period=[days[0], days[-1]], book=sb, earnings_days=len(earn_days), ideas={})
    for nm in names:
        t = [g - k for g, k in res[nm].values()]; x = [RISK * (res[nm][d][0] - res[nm][d][1]) / 100 if d in res[nm] else 0.0 for d in days]
        sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
        avg = round(stt.mean(t), 3) if t else None
        out['ideas'][nm] = dict(trades=len(t), win_rate=round(sum(v > 0 for v in t) / len(t), 3) if t else None, avg_R=avg,
            total_R=round(sum(t), 1), own_sharpe=round(sr(x), 3) if any(x) else 0, book_with_it=sw, sharpe_gain=gain, luck=lk,
            clean_this_era=bool(avg is not None and avg > 0 and gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
        print(nm, json.dumps(out['ideas'][nm]), flush=True)
    json.dump(out, open(f'{A}/batch57_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
