"""Speed + parity test for the prop bot's mirror (2026-12-12). For past sessions: the official book on the full
temporary root vs roots holding only the last KEEP days. Pass = identical trades (id, side, entry/exit minute, entry,
stop, risk, contracts, state) on every day. Also times a book run (second ask, history already parsed) and the Yahoo
fetch, sequential vs parallel. Output (no prices): mirror/speedtest.json."""
import os, sys, json, time, shutil, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
import intraday as I
DAYS = ['2026-02-02', '2026-03-02', '2026-03-20', '2026-04-01', '2026-05-01', '2026-06-01', '2026-06-17', '2026-07-01', '2026-07-17',
        '2026-08-03', '2026-09-01', '2026-09-18', '2026-10-01', '2026-10-16', '2026-11-02', '2026-11-20', '2026-12-01', '2026-12-04']
KEEPS = (270, 200)
F = ('id', 'side', 'entry_min', 'exit_min', 'entry', 'stop', 'risk_pts', 'contracts', 'state')
def run(day, keep):
    cut = int(dt.datetime.combine(day, dt.time(16, 1), I.NY).timestamp()); t0 = time.time()
    tmp = I.make_root(day, cut, keep=keep); t_root = time.time() - t0; w = I.Worker(tmp)
    try:
        I.write_feeds(tmp, day, {}); t1 = time.time(); w.ask(day, 959, 100000.0, timeout=900); t_first = time.time() - t1
        t2 = time.time(); r = w.ask(day, 959, 100000.0, timeout=900); t_book = time.time() - t2
        tr = sorted(tuple(t.get(k) for k in F) for t in r['trades'])
        return tr, dict(root_s=round(t_root, 1), first_s=round(t_first, 1), book_s=round(t_book, 1))
    finally: w.close(); shutil.rmtree(tmp, ignore_errors=True)
out = dict(days={}, keeps=KEEPS)
for d in DAYS:
    day = dt.date.fromisoformat(d)
    try:
        full, tf = run(day, 0); row = dict(trades=len(full), full=tf)
        for k in KEEPS:
            sh, ts = run(day, k); row[f'keep{k}'] = dict(ts, same=sh == full, diff=len(set(sh) ^ set(full)))
    except Exception as e: row = dict(error=f'{type(e).__name__}: {e}'[:300])
    out['days'][d] = row; print(d, row, flush=True)
import live_view as LV
t = time.time(); [LV.yahoo_1m(s) for s in LV.YAHOO]; seq = time.time() - t
from concurrent.futures import ThreadPoolExecutor
t = time.time()
with ThreadPoolExecutor(4) as ex: list(ex.map(LV.yahoo_1m, LV.YAHOO))
out['yahoo'] = dict(sequential_s=round(seq, 2), parallel_s=round(time.time() - t, 2))
ok = [r for r in out['days'].values() if 'error' not in r and r['trades']]
out['summary'] = {f'keep{k}': dict(days=len(ok), identical=sum(r[f'keep{k}']['same'] for r in ok),
                                   book_s_full=round(sum(r['full']['book_s'] for r in ok) / max(1, len(ok)), 1),
                                   book_s=round(sum(r[f'keep{k}']['book_s'] for r in ok) / max(1, len(ok)), 1)) for k in KEEPS}
print(out['yahoo'], out['summary'])
json.dump(out, open(os.path.join(HERE, 'speedtest.json'), 'w'), indent=1)
