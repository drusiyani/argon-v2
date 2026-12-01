"""Probe only: past earnings dates + times from Yahoo (yfinance), for the mega-cap earnings test. Prints counts and samples."""
import yfinance as yf
for sym in ('AAPL', 'MSFT', 'NVDA', 'CSCO'):
    try:
        df = yf.Ticker(sym).get_earnings_dates(limit=100)
        idx = sorted(df.index)
        print(sym, len(idx), 'first', idx[0], 'last', idx[-1], 'sample', [str(x) for x in idx[:3]])
    except Exception as e:
        print(sym, 'error', type(e).__name__, str(e)[:300])
