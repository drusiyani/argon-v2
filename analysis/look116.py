"""Look 116 (28 Dec 2026): did the currency program see on its first day what another broker's prices say? For each minute it logged on 28 December: the five minutes before it, their usual size over the 20 weekdays before, and which of the 17 pairs moved at least twice that and 1.5 bp (free Dukascopy minutes, bid). A check before real orders, no test.
python analysis/look116.py   (RAW116 = folder with the files)"""
import os, sys, glob, json
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get('RAW116', '/tmp/fx116'); PAIRS = 'eurusd gbpusd usdjpy usdcad eurjpy audusd usdchf eurgbp nzdusd eurchf euraud gbpjpy cadjpy chfjpy gbpaud gbpcad eurcad'.split()
def main():
    L = [json.loads(q) for q in open(os.path.join(os.path.dirname(A), 'prop', 'flows_log.jsonl'))]; L = [q for q in L if str(q.get('t', '')).startswith('2026-12-28') and 'minute' in q]; V = {}
    for s in PAIRS:
        fs = sorted(glob.glob(f'{RAW}/{s}-m1-*.csv')); q = pd.concat([pd.read_csv(f) for f in fs]); q.columns = [c.lower() for c in q.columns]; q = q.drop_duplicates('timestamp').set_index(q.drop_duplicates('timestamp').timestamp // 60000); V[s] = q
    def push(s, m):
        q = V[s]; o = q.open.get(m - 5); c = next((q.close.get(m - k) for k in (1, 2, 3) if m - k in q.index), None); return 1e4 * np.log(c / o) if o and c else None
    ok = True
    for r in L:
        t = pd.Timestamp(r['t'], tz='UTC'); m = int(t.value // 6e10); big = {}; near = {}
        for s in PAIRS:
            p = push(s, m); U = []; d = t
            for _ in range(20):
                d -= pd.Timedelta(days=1)
                while d.dayofweek >= 5: d -= pd.Timedelta(days=1)
                x = push(s, int(d.value // 6e10)); x is not None and U.append(abs(x))
            if p is None or len(U) < 10: near[s] = 'no price'; continue
            u = float(np.mean(U)); near[s] = (round(p, 2), round(u, 2))
            if abs(p) >= 2 * u and abs(p) >= 1.5: big[s.upper()] = (round(p, 2), round(u, 2))
        bot = {k: (v['push'], v['usual']) for k, v in r.get('big', {}).items()}; print(r['minute'], '| bot:', bot, '| other prices:', big); print('     all pairs (push, usual):', near)
if __name__ == '__main__': main()
