"""Quick look (no trial): 2026 so far for the book, the crypto trend sleeve and both, plus one real FTMO path from 2 Jan 2026."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from b44_lib import base, on_sessions
import batch72 as C72
def main():
    B = base(); days = B['days']; sess = [B['sess'][0]] + days
    cx = [a + b for a, b in zip(*[on_sessions(C72.series(t), sess) for t in ('BTC-USD', 'ETH-USD')])]
    ix = [i for i, d in enumerate(days) if d >= '2026-01-01']
    def tot(x): 
        e = 1.0
        for i in ix: e *= 1 + x[i]
        return round(100 * (e - 1), 1)
    book = B['book']; both = [a + b for a, b in zip(book, cx)]
    mon = {}
    for i in ix:
        m = mon.setdefault(days[i][:7], [1.0, 1.0]); m[0] *= 1 + book[i]; m[1] *= 1 + both[i]
    out = dict(first=days[ix[0]], last=days[ix[-1]], book_pct=tot(book), crypto_pct=tot(cx), both_pct=tot(both), with_tbill_note='no T-bill interest, no pre-FOMC leg',
               months={k: [round(100 * (v[0] - 1), 1), round(100 * (v[1] - 1), 1)] for k, v in mon.items()})
    eq, ph, nd, log = 1.0, 1, 0, []
    for i in ix:                                           # daily closes only: a rough FTMO path (no intraday check)
        eq *= 1 + both[i]; nd += 1
        if eq < 0.90: log.append((days[i], f'phase {ph} failed (max loss)')); eq, nd = 1.0, 0; ph = 1; continue
        if ph == 1 and eq >= 1.10 and nd >= 4: log.append((days[i], 'phase 1 passed')); ph, eq, nd = 2, 1.0, 0
        elif ph == 2 and eq >= 1.05 and nd >= 4: log.append((days[i], 'FUNDED')); ph, eq, nd = 1, 1.0, 0
    out['ftmo_path_full_size_back_to_back'] = log
    print(json.dumps(out, indent=1))
if __name__ == '__main__': main()
