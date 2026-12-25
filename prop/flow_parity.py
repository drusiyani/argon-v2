"""Does the bot's own code (prop/flows.py: push_of, usual, choose) on this account's own one-minute bars take the tickets of the test (batch 243, free bars of another broker)? Read-only, no orders; prints counts and returns only.
python prop/flow_parity.py <first day> <file with the test's tickets>"""
import os, sys, json, time, math, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import flows as F, bot as B
UTC = dt.timezone.utc
class Memory:
    """trendbars() out of bars read once"""
    def __init__(self, B_): self.B = B_
    def trendbars(self, sid, a, b, period='M1'): v = self.B[sid]; return [v[e] for e in range(int(math.ceil(a / 60000) * 60), int(b / 1000) + 1, 60) if e in v]
def read(c, sid, a, b, pause=.23):
    v = {}; t = a
    while t < b:
        e = min(b, t + dt.timedelta(days=3))
        for x in c.trendbars(sid, t.timestamp() * 1000, e.timestamp() * 1000): v[int(x[0])] = x
        t = e; time.sleep(pause)
    return v
def tt(v):
    if len(v) < 10: return (round(sum(v) / len(v), 2) if v else None, None, len(v))
    m = sum(v) / len(v); sd = (sum((x - m) ** 2 for x in v) / len(v)) ** .5; return (round(m, 2), round(m / sd * len(v) ** .5, 1), len(v))
def main(first, test, conn=None, today=None):
    import ctrader as CT
    c = (conn or CT.connect_from_env)(); by = {B.norm(n): i for n, i in c.symbols().items()}; ids = {s: by[s] for s in F.COST if s in by}; now = today or dt.datetime.now(UTC); d0 = dt.date.fromisoformat(first); a = dt.datetime.combine(d0 - dt.timedelta(days=33), dt.time(0), UTC); M = {}; t0 = time.time()
    for s, i in ids.items(): M[i] = read(c, i, a, now); print(s, 'minutes', len(M[i]), 'from', dt.datetime.fromtimestamp(min(M[i]), UTC).date() if M[i] else None, flush=True)
    c.close(); mem = Memory(M); T = {(int(q[0]) // 1000): (q[2].upper(), int(q[3]), float(q[5])) for q in json.load(open(test))['tickets']}; bot, seen = {}, 0; TB = F.table()
    d = d0
    while d < now.date():
        for kind in ('fx', 'gold'):
            for clock, hm, share in TB.get(str(d.year), {}).get(kind, []) if d.weekday() < 5 else []:
                t = F.when(d, clock, hm); e = int(t.timestamp()); Q = {}
                if t > now: continue
                for s in ((x for x in ids if x != 'XAUUSD') if kind == 'fx' else ('XAUUSD',)):
                    p = F.push_of(F.minutes_before(mem, ids[s], t), t)
                    if p is not None: Q[s] = dict(push=p, usual=F.usual(mem, ids[s], clock, hm, d, pause=0), spread=max(0.0, F.COST[s] - F.COMM[s] - F.SLIP))
                if not Q: continue
                seen += 1; s, x = F.choose(Q, share)
                if s and not any(abs(e - k) < 600 for k in bot): bot[e] = (s, -1 if Q[s]['push'] > 0 else 1)
        d += dt.timedelta(days=1)
    def made(e, s, side): v = M[ids[s]]; o, z = v.get(e), next((v[e + 60 * k] for k in (9, 8, 7) if e + 60 * k in v), None); return side * 1e4 * math.log(z[4] / o[1]) - F.COMM[s] - .1 if o and z else None
    T = {e: q for e, q in T.items() if d0 <= dt.datetime.fromtimestamp(e, UTC).date() and e < now.timestamp()}; both = [e for e in T if e in bot]; same = [e for e in both if bot[e] == T[e][:2]]; other = [e for e in both if e not in same]; res = lambda E, W: tt([x for x in (made(e, *W[e][:2]) for e in E) if x is not None])
    out = dict(days_from=first, minutes_checked=seen, test=len(T), bot=len(bot), same=len(same), same_minute_other_pair=len(other), only_test=len(T) - len(both), only_bot=len(bot) - len(both), made_bot=res(bot, bot), made_test=res(T, T), made_same=res(same, T), made_only_bot=res([e for e in bot if e not in T], bot), made_only_test=res([e for e in T if e not in bot], T)); [print(k, v) for k, v in out.items()]; print('minutes', round((time.time() - t0) / 60, 1)); return out
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
