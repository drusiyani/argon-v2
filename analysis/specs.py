"""What metals, energies and crypto cost on the account (26 Dec 2026; read-only, no orders): names, smallest size, commission fields, swap, and the spread every hour of the last full trading days from the account's own ticks. Runs on the UK server. python analysis/specs.py"""
import os, sys, json, time, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'prop')]; import flowticks as F
NY = ZoneInfo('America/New_York'); DAYS = ('2026-12-16', '2026-12-17', '2026-12-18', '2026-12-21', '2026-12-22'); FX = {'USD', 'EUR', 'GBP', 'JPY', 'CHF', 'AUD', 'NZD', 'CAD'}
def main():
    import ctrader as CT; c = CT.connect_from_env(); s = F.Src(c); ids = c.symbols(); names = sorted(ids); print('all symbols', len(names), [n for n in names if not (len(n.replace('.', '')) >= 6 and n[:3] in FX and n[3:6] in FX)]); W = [n for n in names if any(k in n.upper() for k in ('XAU', 'XAG', 'XPT', 'XPD', 'OIL', 'BRENT', 'WTI', 'XTI', 'XBR', 'NGAS', 'XNG', 'NATGAS', 'COPPER', 'XCU', 'BTC', 'ETH', 'GOLD', 'SILVER'))]; out = {}
    r = c.call(CT.M.ProtoOASymbolByIdReq(ctidTraderAccountId=c.acc, symbolId=[ids[n] for n in W])); info = {q.symbolId: q for q in r.symbol}
    for n in W:
        q = info.get(ids[n]); d = {f.name: v for f, v in q.ListFields() if f.name in ('digits', 'pipPosition', 'minVolume', 'stepVolume', 'maxVolume', 'lotSize', 'commission', 'commissionType', 'minCommission', 'minCommissionType', 'preciseTradingCommissionRate', 'preciseMinCommission', 'swapLong', 'swapShort', 'leverageId', 'tradingMode', 'swapCalculationType', 'enableShortSelling')} if q else {}; H = {}; px = None
        for day in DAYS:
            y, m, dd = map(int, day.split('-'))
            for h in (3, 6, 9, 11, 13, 15, 20):
                ms = int(dt.datetime(y, m, dd, h, 7, tzinfo=NY).timestamp() * 1000)
                try: b, a = s.both(ids[n], ms - 60_000, ms); x = 1e4 * (F.at(a, ms) / F.at(b, ms) - 1); px = F.at(b, ms); H.setdefault(h, []).append(x)
                except Exception: pass
        out[n] = dict({k: (v if isinstance(v, (int, float, str, bool)) else str(v)) for k, v in d.items()}, price=px, spread_bp_by_NY_hour={h: round(sorted(v)[len(v) // 2], 2) for h, v in H.items()}); print(n, out[n], flush=True)
    json.dump(out, open(f'{A}/specs.json', 'w'), indent=0); c.close()
if __name__ == '__main__': main()
