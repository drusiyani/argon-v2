"""Read-only (main session, 24 Dec 2026): what closed the core between 20:56 and 22:05 UTC on 23 December? Lists the account's orders and deals since a given hour: time, side, size, price, order type, label, closing or not, stop-out or not. No order is
sent; no account number is printed. Usage: python analysis/last_deals.py [hours back, default 48]"""
import os, sys, time, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'prop')); NY = ZoneInfo('America/New_York')
def main(h=48):
    import ctrader as CT
    from ctrader_open_api.messages import OpenApiMessages_pb2 as M, OpenApiModelMessages_pb2 as MM
    c = CT.connect_from_env(); now = int(time.time() * 1000); a = now - h * 3600 * 1000; at = lambda ms: dt.datetime.fromtimestamp(ms / 1000, NY).strftime('%m-%d %H:%M:%S NY'); nm = {v: k for k, v in c.symbols().items()}; side = lambda x: 'BUY' if x == 1 else 'SELL'; typ = lambda x: MM.ProtoOAOrderType.Name(x); sta = lambda x: MM.ProtoOAOrderStatus.Name(x)
    try:
        for o in sorted(c.call(M.ProtoOAOrderListReq(ctidTraderAccountId=c.acc, fromTimestamp=a, toTimestamp=now)).order, key=lambda o: o.utcLastUpdateTimestamp):
            t = o.tradeData; print('ORDER', at(o.utcLastUpdateTimestamp), nm.get(t.symbolId, t.symbolId), side(t.tradeSide), t.volume / 100, typ(o.orderType), sta(o.orderStatus), 'closing' if o.closingOrder else 'opening', 'STOP-OUT' if o.isStopOut else '', f'at {o.executionPrice}' if o.HasField('executionPrice') else '', f'label={t.label!r} comment={t.comment[:40]!r}', f'position {o.positionId}')
        for d in c.call(M.ProtoOADealListReq(ctidTraderAccountId=c.acc, fromTimestamp=a, toTimestamp=now, maxRows=200)).deal:
            x = d.closePositionDetail if d.HasField('closePositionDetail') else None; print('DEAL ', at(d.executionTimestamp), nm.get(d.symbolId, d.symbolId), side(d.tradeSide), d.filledVolume / 100, d.executionPrice, f'closes position {d.positionId}: gross {x.grossProfit / 10 ** (x.moneyDigits or 2):.2f} swap {x.swap / 10 ** (x.moneyDigits or 2):.2f}' if x else f'opens position {d.positionId}')
        print('OPEN NOW', [(nm.get(p['symbol']), p['side'], p['volume'] / 100, p['label']) for p in c.positions()]); print('equity, balance', c.equity())
    finally: c.close()
if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 48)
