"""What everything on the account costs (26 Dec 2026; read-only, no orders): all symbols, commission, smallest size, swap, and the spread at the currency machine's minutes and a few others on the last normal trading days, from the account's own ticks. Spreads and contract terms only. Runs on the UK server. python analysis/specs2.py"""
import os, sys, json, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'prop')]; import flowticks as F
NY, LO, TK = ZoneInfo('America/New_York'), ZoneInfo('Europe/London'), ZoneInfo('Asia/Tokyo'); DAYS = ('2026-12-16', '2026-12-17', '2026-12-18', '2026-12-22')
T = {'NY 09:35': (NY, 9, 35), 'NY 10:58': (NY, 10, 58), 'NY 14:30': (NY, 14, 30), 'NY 16:02': (NY, 16, 2), 'London 08:00': (LO, 8, 0), 'London 15:58': (LO, 15, 58), 'London 20:00': (LO, 20, 0), 'London 21:02': (LO, 21, 2), 'London 00:00': (LO, 0, 0), 'Tokyo 09:55': (TK, 9, 55), 'Tokyo 14:59': (TK, 14, 59)}
def main():
    import ctrader as CT; c = CT.connect_from_env(); s = F.Src(c); ids = c.symbols(); names = sorted(ids); out = {}; r = c.call(CT.M.ProtoOASymbolByIdReq(ctidTraderAccountId=c.acc, symbolId=[ids[n] for n in names])); info = {q.symbolId: q for q in r.symbol}
    for n in names:
        q = info.get(ids[n]); d = {f.name: v for f, v in q.ListFields() if f.name in ('digits', 'minVolume', 'stepVolume', 'lotSize', 'commissionType', 'preciseTradingCommissionRate', 'swapLong', 'swapShort', 'swapCalculationType', 'tradingMode')} if q else {}; H = {}; px = None; mv = []
        for day in DAYS:
            y, m, dd = map(int, day.split('-'))
            for k, (z, h, mi) in T.items():
                ms = int(dt.datetime(y, m, dd, h, mi, tzinfo=z).timestamp() * 1000)
                try:
                    b, a = s.both(ids[n], ms - 45_000, ms + 5_000); b0, a0 = F.at(b, ms), F.at(a, ms)
                    if b0 and a0: H.setdefault(k, []).append(1e4 * (a0 / b0 - 1)); px = b0
                except Exception: pass
        out[n] = dict({k: (v if isinstance(v, (int, float, str, bool)) else str(v)) for k, v in d.items()}, price=px, spread_bp={k: round(sorted(v)[(len(v) - 1) // 2], 2) for k, v in H.items()}); print(n, out[n], flush=True)
    json.dump(out, open(f'{A}/goldticks_specs_all.json', 'w'), indent=0); c.close()
if __name__ == '__main__': main()
