"""Read-only (main session, 24 Dec 2026): does the broker's own Nasdaq CFD show the same overnight breakouts as the futures the test used (batches 204-205)? Bars only, no orders. For each of the last 45
sessions: one-minute bars from 18:00 New York the evening before to 09:35; is the 09:30-09:34 candle's close above the night's high, below its low, or inside? The futures: Yahoo's five-minute NQ=F bars (60 days)."""
import os, sys, json, time, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'prop')); NY = ZoneInfo('America/New_York'); at = lambda d, h, m: int(dt.datetime.combine(d, dt.time(h, m), NY).timestamp())
def view(bars, a, b, e):
    """bars: [(epoch, high, low, close)]"""
    n = [x for x in bars if a <= x[0] < b]; k = [x for x in bars if b <= x[0] < e]
    if not n or not k: return None
    hi, lo, cl = max(x[1] for x in n), min(x[2] for x in n), k[-1][3]; return dict(bars=len(n), hi=round(hi, 2), lo=round(lo, 2), close=round(cl, 2), out='up' if cl > hi else 'down' if cl < lo else 'inside', past=round(max(cl - hi, lo - cl), 2), width=round(hi - lo, 1))
def main():
    import ctrader, yfinance as yf
    df = yf.Ticker('NQ=F').history(period='60d', interval='5m', prepost=True, auto_adjust=False); fut = [(int(t.timestamp()), float(r.High), float(r.Low), float(r.Close)) for t, r in df.iterrows()]; print('futures bars', len(fut))
    today = dt.datetime.now(NY).date(); days = [d for d in (today - dt.timedelta(days=k) for k in range(1, 66)) if d.weekday() < 5][:45]; c = ctrader.connect_from_env(); out = []
    try:
        sid = c.symbols()['NAS100']
        for d in sorted(days):
            a, b, e = at(d - dt.timedelta(days=1), 18, 0), at(d, 9, 30), at(d, 9, 35)
            try: cfd = view([(t, h, l, cl) for t, o, h, l, cl in c.trendbars(sid, a * 1000, (e - 1) * 1000)], a, b, e)
            except Exception as x: cfd = None; print(d, 'failed', type(x).__name__, str(x)[:100])
            out.append(dict(day=d.isoformat(), cfd=cfd, fut=view(fut, a, b, e))); time.sleep(.35)
    finally: c.close()
    both = [x for x in out if x['cfd'] and x['fut'] and x['cfd']['bars'] >= 600]; same = sum(x['cfd']['out'] == x['fut']['out'] for x in both); json.dump(dict(days=out, compared=len(both), same=same), open(f'{A}/night_check.json', 'w'), indent=0)
    print('compared', len(both), 'same answer', same, '| breakouts: broker', sum(x['cfd']['out'] != 'inside' for x in both), 'futures', sum(x['fut']['out'] != 'inside' for x in both), '| fewest night bars', min([x['cfd']['bars'] for x in out if x['cfd']] or [0]))
    for x in both:
        if x['cfd']['out'] != x['fut']['out']: print(x)
if __name__ == '__main__': main()
