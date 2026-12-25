"""The currency program on the real line, right now, whatever the date (25 Dec 2026): the one part a rehearsal on past minutes cannot touch - subscribing, quotes as they come in, the server's time on them, heartbeats, the pace of the history requests - from forty seconds before a made-up minute to its end. WATCH mode: no order is ever sent (market() is taken off the connection).
On a day without currency prices the pair is chosen by hand so that every line of the program runs; Bitcoin is subscribed too, because it trades every day and shows how old the quotes are. Prints times and counts only. python prop/flow_live.py"""
import os, sys, json, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import flows as F, bot as B, ctrader as CT
UTC = dt.timezone.utc
def main():
    now = dt.datetime.now(UTC); t = (now + dt.timedelta(minutes=4 if now.second < 20 else 5)).replace(second=0, microsecond=0); lon = t.astimezone(F.ZONE['London']); F.LOG = '/tmp/flow_live.jsonl'; os.path.exists(F.LOG) and os.remove(F.LOG); F.thin = lambda x: False; F.near_news = lambda s, x: False; F.DAYS = 3; F.MIN_DAYS = 1; F.HOLD_S = 120; F.SAMPLES = (0.3, 1.0, 2.0, 5.0, 60.0, 120.0)
    F.table = lambda: {str(lon.year): dict(fx=[['London', lon.strftime('%H:%M'), .2]], gold=[]), str(lon.year + 1): dict(fx=[], gold=[])}; F.COST['BTCUSD'] = 5.0; F.COMM['BTCUSD'] = 0.0; H = []; st = {}
    def conn():
        c = CT.connect_from_env(); real = c.trendbars; c.market = c.close_position = c.set_stop = None                       # watching only, twice over
        def bars(sid, a, b, period='M1'): H.append(time.time()); v = real(sid, a, b, period); return v or ([(int(a / 1000), 1.0, 1.0, 1.0, 1.0)] if b / 1000 >= t.timestamp() - 400 else [])
        c.trendbars = bars; return c
    pick = F.choose; seen = {}
    def choose(Q, share): seen.update(minute=len(Q), best=pick(Q, share)[0]); return ('EURUSD' if 'EURUSD' in Q else next(iter(Q)), 1.0) if Q else (None, -9.)
    F.choose = choose; Fd = F.Feed; stop = Fd.stop
    def bye(self): st.update(symbols_quoted=len(self.q), lags=[round(x, 3) for x in sorted(self.lags)[::max(1, len(self.lags) // 6)]], events_with_time=len(self.lags)); stop(self)
    Fd.stop = bye; r = F.run(t + dt.timedelta(seconds=F.HOLD_S + 60), 'watch', connect=conn); q = r[0] if r else {}; g = sorted(b - a for a, b in zip(H, H[1:]) if b > t.timestamp() - 21 and a > t.timestamp() - 21)
    print('LIVE LINE minute', t.isoformat(), 'answer', q.get('answer'), '| seen', seen, '| pairs without a usual size', len(q.get('no_usual', []))); print('   quotes', st, '| lag as the program sees it', q.get('lag_s')); print('   history requests before the minute', len(g) + 1 if g else 0, 'closest together', round(g[0], 3) if g else None, 's; the first', round(min((h for h in H if h > t.timestamp() - 21), default=0) - t.timestamp(), 2), 's, the last', round(max((h for h in H if h < t.timestamp()), default=0) - t.timestamp(), 2), 's before it')
    print('   sampled', {k: bool(v) for k, v in (q.get('quotes') or {}).items()}, '| errors', q.get('errors'), [json.loads(x).get('error') for x in open(F.LOG) if '"error"' in x] if os.path.exists(F.LOG) else [], '| ended', round(time.time() - t.timestamp(), 1), 's after the minute')
if __name__ == '__main__': main()
