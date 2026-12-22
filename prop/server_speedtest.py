"""Server speed test (read-only): the rules loop's real book calculation on today's data, timed, with memory watched.
Same code path as prop/rules.py (fast worker: warm-up, then checks). No orders, no state written."""
import os, sys, time, threading, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['MIRROR_FAST'] = '1'
import rules as R, ctrader
NY = R.NY; low = dict(avail=10 ** 9, swap=0)
def watch():
    while True:
        m = {l.split(':')[0]: int(l.split()[1]) // 1024 for l in open('/proc/meminfo')}
        low['avail'] = min(low['avail'], m['MemAvailable']); low['swap'] = max(low['swap'], m['SwapTotal'] - m['SwapFree']); time.sleep(2)
threading.Thread(target=watch, daemon=True).start()
day = dt.datetime.now(NY).date() - dt.timedelta(days=0 if dt.datetime.now(NY).hour >= 16 else 1)
while day.weekday() >= 5: day -= dt.timedelta(days=1)
sess = R.Session(ctrader.connect_from_env); c = sess(); ids = {R.EPIC[k]: v['id'] for k, v in R.rule_symbols(c.symbols()).items()}
R.MI.cfd_bars = lambda _c, epic, d, upto: R.ct_bars(sess, ids, epic, d, upto)
print('day', day, 'symbols', ids, flush=True)
# 22 Dec: the fast path (prop/fastbook.py) - morning check, minute checks, afternoon restart, and the same trades as the full book
import fastbook
fb = fastbook.FastBook(lambda epic, d, upto: R.ct_bars(sess, ids, epic, d, upto), lambda r: print('EVENT', r, flush=True))
t = time.time(); print('fast warm-up ok:', fb.warm_up(day), fb.why, f'{time.time() - t:.1f}s (min available {low["avail"]} MB, swap used {low["swap"]} MB)', flush=True)
sess.drop()                                                             # the same order as prop/rules.loop: fast check first, then the full book
t = time.time(); R.MI.warm_up(day, 100000.0); print(f'warm-up {time.time() - t:.1f}s  (min available {low["avail"]} MB, swap used {low["swap"]} MB)', flush=True)
for hhmm in ('15:00',):
    ep = int(dt.datetime.combine(day, dt.time.fromisoformat(hhmm), NY).timestamp()); t = time.time()
    trades, skipped, info = R.MI.compute(day, ep, None, 100000.0, ahead=1)
    print(f'check as of {hhmm}: {time.time() - t:.1f}s, {len(trades)} trades, fast={info.get("fast")}, worker {info.get("worker_s")}s '
          f'(min available {low["avail"]} MB, swap used {low["swap"]} MB)', flush=True)
if fb.ok:
    for _ in range(4):
        ep = int(dt.datetime.combine(day, dt.time(15, 55), NY).timestamp()); fb.prefetch(); time.sleep(6); t = time.time(); tr, sk, info = fb.compute(day, ep + 1)
        print(f'fast check: {time.time() - t:.2f}s in all, book {info.get("book_s")}s, {len(tr)} trades', flush=True)
    full = R.MI.compute_fast(day, fb.last_feeds[0], {}, None, 100000.0, 1)[0]; print('same trades as the full book:', fastbook.norm_trades(tr) == fastbook.norm_trades(full), flush=True)
    p_ = fb.picks; t = time.time(); print('afternoon restart ok:', fb.resume(day, p_), f'{time.time() - t:.1f}s (min available {low["avail"]} MB, swap used {low["swap"]} MB)', flush=True); sess.drop()
    fb.nt = True; t = time.time(); tr2 = fb.compute(day, int(dt.datetime.combine(day, dt.time(15, 55), NY).timestamp()) + 1)[0]      # the live setup from 23 Dec
    rest = lambda x: fastbook.norm_trades([q for q in x if q['strategy'] not in ('noiseband', 'noisetrend')])
    print(f'with the noise-trend rule: {time.time() - t:.2f}s, other rules unchanged: {rest(tr2) == rest(tr)}, today:', [(q['id'], q['state'], q['exit_min']) for q in tr2 if q['strategy'] == 'noisetrend'], flush=True)
    t = time.time(); c = sess(); c.positions(); c.equity(); print(f'guard reads: {time.time() - t:.2f}s', flush=True)
fb.close(); R.MI.close_roots(); sess.drop()
