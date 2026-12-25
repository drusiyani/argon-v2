"""Read-only test (25 Dec 2026): is the limit of five history requests a second counted per connection or for both together? Two connections in two threads, each four requests a second for 25 seconds, the second one also while the first asks for quotes. No orders. python analysis/two_lines_rate.py"""
import os, sys, time, threading
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'prop'))
import ctrader as CT, bot as B
def main():
    a, b = CT.connect_from_env(), CT.connect_from_env(); ids = {B.norm(n): i for n, i in a.symbols().items()}; S = [ids[s] for s in ('EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'EURJPY', 'USDCAD') if s in ids]; now = time.time(); t0 = now - 2 * 86400; R = {}
    def ask(nm, c, pace, secs):
        ok, bad, ms, end, k = 0, [], [], time.time() + secs, 0
        while time.time() < end:
            q = time.time()
            try: c.trendbars(S[k % len(S)], (t0 + 60 * k) * 1000, (t0 + 60 * k + 300) * 1000); ok += 1
            except Exception as e: bad.append(''.join(ch for ch in str(e) if not ch.isdigit())[:90])
            ms.append(1000 * (time.time() - q)); k += 1; time.sleep(max(0., pace - (time.time() - q)))
        ms.sort(); R[nm] = dict(answers=ok, errors=len(bad), first_error=bad[:1], middle_ms=round(ms[len(ms) // 2], 1), slowest_ms=round(ms[-1]))
    for nm, pa, pb in (('one alone, 4 a second', .25, None), ('both, 4 a second each', .25, .25)):
        R.clear(); T = [threading.Thread(target=ask, args=('first', a, pa, 25))] + ([threading.Thread(target=ask, args=('second', b, pb, 25))] if pb else [])
        [t.start() for t in T]; [t.join() for t in T]; print(nm, dict(R), flush=True); time.sleep(3)
    a.close(); b.close()
if __name__ == '__main__': main()
