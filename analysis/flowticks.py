"""The account's OWN past quotes at the flow minutes (25 Dec 2026; read-only, no orders): cTrader keeps bid and ask ticks. For every ticket the machine of batch 242 would have taken (analysis/batch242_tickets.json, newest first, as far back as the server goes) the real bid and ask from five minutes before to ten minutes after:
does this feed show the same push, how wide is the spread at the minute, and what would the ticket have made filled at the real ask or bid 0.3, 1 and 2 seconds after the minute and closed ten minutes later, commission taken off? Then the spreads of every currency pair of the account at the minutes chosen for 2027.
Prints and saves sums and returns only. Runs on the UK server (the account is never read from GitHub's machines). python analysis/flowticks.py [max tickets]"""
import os, sys, json, time, math, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'prop'))
OFF = (0, .3, 1, 2, 5, 60, 600); COMM = dict(eurusd=.36, gbpusd=.31, usdjpy=.40, usdcad=.40, eurjpy=.38, xauusd=.20, audusd=.60, usdchf=.40, eurgbp=.37, nzdusd=.68, eurchf=.37, euraud=.37, gbpjpy=.31, cadjpy=.56, chfjpy=.33, gbpaud=.31, gbpcad=.31, eurcad=.37); LIST = os.environ.get('FT_LIST', 'batch242'); LON = {'London': 'Europe/London', 'NY': 'America/New_York', 'Tokyo': 'Asia/Tokyo'}
def unpack(t):
    """newest first; the first tick absolute, the others as differences (time always; price when it is too small to be a price)"""
    out = []; T = P = 0
    for i, q in enumerate(t):
        if i == 0: T, P = q.timestamp, q.tick
        else: T = T - abs(q.timestamp) if q.timestamp < 10 ** 11 else q.timestamp; P = P + q.tick if abs(q.tick) < P / 2 else q.tick
        out.append((T, P / 1e5))
    return out[::-1]
class Src:
    def __init__(self, c): import ctrader as CT; self.c, self.M, self.MM, self.n, self.t = c, CT.M, CT.MM, 0, 0.0
    def side(self, sid, kind, a, b):
        out = []; end = int(b)
        for _ in range(12):
            w = .24 - (time.time() - self.t)                                          # at most about four history calls a second
            if w > 0: time.sleep(w)
            self.t = time.time(); self.n += 1; r = self.c.call(self.M.ProtoOAGetTickDataReq(ctidTraderAccountId=self.c.acc, symbolId=sid, type=getattr(self.MM, kind), fromTimestamp=int(a), toTimestamp=end)); q = unpack(r.tickData); out = q + out
            if not r.hasMore or not q: break
            end = q[0][0] - 1
        return out
    def both(self, sid, a, b): return self.side(sid, 'BID', a, b), self.side(sid, 'ASK', a, b)
def at(q, t):
    import bisect
    i = bisect.bisect_right(q, (t, 9e9)) - 1; return q[i][1] if i >= 0 else None
def one(s, sid, ms, side):
    b, a = s.both(sid, ms - 390_000, ms + 602_000)
    if len(b) < 5 or len(a) < 5: return None
    if at(b, ms - 300_000) is None or at(a, ms - 300_000) is None: return None
    B, K = {o: at(b, ms + int(o * 1000)) for o in OFF}, {o: at(a, ms + int(o * 1000)) for o in OFF}; mid = lambda o: (B[o] + K[o]) / 2; push = 1e4 * math.log(mid(0) / ((at(b, ms - 300_000) + at(a, ms - 300_000)) / 2)); r = {}
    for o in (0, .3, 1, 2, 5): e, x = (K[o], B[600]) if side > 0 else (B[o], K[600]); r[o] = side * 1e4 * math.log(x / e)
    return dict(push=push, mid=side * 1e4 * math.log(mid(600) / mid(0)), paid=r, spread={o: 1e4 * (K[o] / B[o] - 1) for o in OFF})
def mean(v): return round(sum(v) / len(v), 2) if v else None
def tt(v):
    if len(v) < 10: return (mean(v), None, len(v))
    m = sum(v) / len(v); sd = (sum((x - m) ** 2 for x in v) / len(v)) ** .5; return (round(m, 2), round(m / sd * len(v) ** .5, 1) if sd else None, len(v))
def med(v): v = sorted(v); return round(v[len(v) // 2], 3) if v else None
def main(most=900, conn=None):
    from zoneinfo import ZoneInfo
    import ctrader as CT, bot as B
    J = json.load(open(f'{A}/{LIST}_tickets.json')); c = (conn or CT.connect_from_env)(); s = Src(c); ids = {B.norm(n).lower(): i for n, i in c.symbols().items()}; T = sorted(J['tickets'], reverse=True)[:most]; R = []; miss = 0; t0 = time.time()
    for ms, flow, sym, side, ex, bar in T:
        if sym not in ids or time.time() - t0 > 1500: continue
        try: q = one(s, ids[sym], ms, side)
        except Exception as e: print('   ', sym, type(e).__name__, ''.join(ch for ch in str(e) if not ch.isdigit())[:80]); q = None
        if q is None: miss += 1; R.append(None); continue
        R.append(dict(q, ms=ms, flow=flow, sym=sym, side=side, bar=bar))
        if miss > 60 and not any(R[-60:]): break                                      # the server's ticks end here
    G = [r for r in R if r]; first = dt.datetime.fromtimestamp(min(r['ms'] for r in G) / 1000, dt.timezone.utc).date().isoformat() if G else None; out = dict(tickets=len(T), read=len(G), missing=miss, first=first, calls=s.n)
    out['same push'] = round(100 * sum((r['push'] > 0) == (r['side'] < 0) for r in G) / max(1, len(G)), 1); out['bars say'] = tt([r['bar'] for r in G]); out['middle, ten minutes'] = tt([r['mid'] for r in G]); out['spread at the minute, median and mean'] = {o: (med([r['spread'][o] for r in G]), mean([r['spread'][o] for r in G])) for o in OFF}
    out['paid, after commission'] = {f'filled at {o:g} s': tt([r['paid'][o] - COMM[r['sym']] for r in G]) for o in (0, .3, 1, 2, 5)}; out['by year, at 1 s'] = {y: tt([r['paid'][1] - COMM[r['sym']] for r in G if dt.datetime.fromtimestamp(r['ms'] / 1000, dt.timezone.utc).year == y]) for y in (2023, 2024, 2025, 2026)}
    out['by symbol'] = {k: dict(net_at_1s=tt([r['paid'][1] - COMM[k] for r in G if r['sym'] == k]), spread=(med([r['spread'][0] for r in G if r['sym'] == k]), mean([r['spread'][0] for r in G if r['sym'] == k])), bars=tt([r['bar'] for r in G if r['sym'] == k])) for k in COMM}; out['by minute'] = {f: dict(net_at_1s=tt([r['paid'][1] - COMM[r['sym']] for r in G if r['flow'] == f]), spread=(med([r['spread'][0] for r in G if r['flow'] == f]), mean([r['spread'][0] for r in G if r['flow'] == f]))) for f in sorted({r['flow'] for r in G})}
    [print(k, v) for k, v in out.items()]
    pairs = [k for k in ids if len(k) == 6 and k[:3] in FX3 and k[3:] in FX3] + [k for k in ('xauusd', 'xagusd') if k in ids]; day = dt.datetime.now(dt.timezone.utc).date(); W = {}; n = 0
    for back in (range(1, 40) if LIST == 'batch242' else ()):
        d = day - dt.timedelta(days=back)
        if d.weekday() >= 5 or n >= 8 or (d.month, d.day) in ((12, 24), (12, 25)) or time.time() - t0 > 2700: continue
        n += 1
        for ck, hm, *_ in J['picks']['2027']['fx']:
            h, m = map(int, hm.split(':')); ms = int(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=ZoneInfo(LON[ck])).timestamp() * 1000)
            for k in pairs:
                try: b, a = s.both(ids[k], ms - 20_000, ms + 6_000); x = [1e4 * (at(a, ms + o) / at(b, ms + o) - 1) for o in (0, 1000, 5000) if at(a, ms + o) and at(b, ms + o)]
                except Exception: x = []
                if x: W.setdefault(k, {}).setdefault(f'{ck} {hm}', []).append(sum(x) / len(x))
    out['spread of every pair at the 2027 minutes, median bp'] = {k: {f: med(v) for f, v in q.items()} for k, q in sorted(W.items())}; [print('  ', k, v) for k, v in out['spread of every pair at the 2027 minutes, median bp'].items()]; out['calls'] = s.n; out['list'] = [(r['ms'], r['flow'], r['sym'], r['side'], round(r['bar'], 2), round(r['mid'], 2), round(r['paid'][1], 2), round(r['spread'][0], 3)) for r in G]; json.dump(out, open(f"{A}/flowticks{'' if LIST == 'batch242' else '_' + LIST}.json", 'w'), indent=0); c.close(); print('calls', s.n, 'minutes', round((time.time() - t0) / 60, 1))
FX3 = ('eur', 'usd', 'gbp', 'jpy', 'aud', 'cad', 'chf', 'nzd')
if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 900)
