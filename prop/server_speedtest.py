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
t = time.time(); R.MI.warm_up(day, 100000.0); print(f'warm-up {time.time() - t:.1f}s  (min available {low["avail"]} MB, swap used {low["swap"]} MB)', flush=True)
for hhmm in ('10:30', '12:00', '15:00'):
    ep = int(dt.datetime.combine(day, dt.time.fromisoformat(hhmm), NY).timestamp()); t = time.time()
    trades, skipped, info = R.MI.compute(day, ep, None, 100000.0, ahead=1)
    print(f'check as of {hhmm}: {time.time() - t:.1f}s, {len(trades)} trades, fast={info.get("fast")}, worker {info.get("worker_s")}s '
          f'(min available {low["avail"]} MB, swap used {low["swap"]} MB)', flush=True)
R.MI.close_roots(); sess.drop()
