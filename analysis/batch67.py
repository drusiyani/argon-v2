"""Batch 67: Bitcoin as a risk gauge for the core (rules: analysis/BATCH66_PREREG.md, committed before this ran)."""
import os, sys, json, bisect, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from b44_lib import base, sr, luck
ERA = os.environ.get('ARGON_DATA', 'databento')

def main():
    import yfinance as yf
    df = yf.download('BTC-USD', start='2014-01-01', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    btc = {i.strftime('%Y-%m-%d'): float(v) for i, v in df['Close'].items() if v == v and v > 0}; bk = sorted(btc)
    B = base(); days, sess, core, book, st = B['days'], B['sess'], B['core'], B['book'], B['stats']
    keep, new, on_n = [], [], 0
    for i, d in enumerate(days):
        p = sess[i]; j = bisect.bisect_left(bk, (dt.date.fromisoformat(p) - dt.timedelta(days=1)).isoformat() + 'z') - 1
        if j < 50: continue
        c = [btc[bk[t]] for t in range(j - 49, j + 1)]; on = c[-1] > sum(c) / 50 and btc[bk[j]] / btc[bk[j - 20]] - 1 > 0
        keep.append(book[i]); new.append(book[i] - (0.0 if on else core[i])); on_n += on
    if len(keep) < 250:
        out = dict(era=ERA, note='too few days with Bitcoin data', days=len(keep))
    else:
        sb, sw = st(keep), st(new); x = [b - a for a, b in zip(keep, new)]; lk = luck(keep, x); gain = round(sw['sharpe'] - sb['sharpe'], 3)
        out = dict(era=ERA, days=len(keep), core_on_share=round(on_n / len(keep), 3), idea=dict(book=sb, book_with_gauge=sw, sharpe_gain=gain, luck=lk,
                   clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10)))
    print(json.dumps(out)[:1200], flush=True)
    json.dump(out, open(f'{A}/batch67_{ERA}.json', 'w'), indent=1)

if __name__ == '__main__': main()
