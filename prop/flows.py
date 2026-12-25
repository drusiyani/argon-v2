"""Currency tickets at the flow minutes (batches 239 to 243, 25 Dec 2026). First day: MODE = 'watch' (no orders).

At a few set minutes of the day (fixes, settlements, session ends) big orders push a currency pair further than the news does, and part of the push comes back within ten minutes.
A machine picks those minutes every 1 January from the five years before (analysis/walkmin.py -> prop/flow_minutes.json). At such a minute:
  the last five minutes moved a pair at least twice as far as usual (20 weekdays, the same five minutes) and at least 1.5 bp
  -> expected gain = the share that usually comes back x the push - everything it costs (commission, the spread right now, 0.1 bp for the first second)
  -> the ONE pair with the most, if that is more than 0.5 bp: against the push, server stop 30 bp, out after ten minutes.
Never two at once (The5ers: no several trades opened at the same time), never on a Gotobi day at the Tokyo fix (that leg trades then), none when the day is over for the account.

MODE: 'off' | 'watch' (no orders: writes down the real bid and ask and what the ticket would have made) | 'trade'.
python prop/flows.py <until: UTC HH:MM, or NYHH:MM>   - its own connection; runs beside the rules loop (their minutes) or alone (the night's). Log: prop/flows_log.jsonl. Never raises."""
import os, sys, json, math, time, select, traceback, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
from bot import is_flow, FLOW_LABEL as LABEL
MODE = 'watch'                                           # 'trade' (real orders, a third of the tested size) from Tuesday 29 Dec if Monday's log is right
LEV = {'step1': 1.0, 'step2': 1.0, 'funded': 1.0}        # times the account a ticket; the test is on 3.0 (batch 243). 1.0 = the first weeks, to see real fills
GOLD = 0.5; MAX_LEV = 3.0; STOP_BP = 30.0; HOLD_S = 600; TIMES = 2.0; MIN_PUSH = 1.5; MIN_EDGE = 0.5; DAYS = 20; MIN_DAYS = 10; DAY_SKIP = 0.025; MAX_SPREAD = 4.0; LEAD_S = 0.35; SLIP = 0.1
UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York'); ZONE = {'NY': NY, 'London': ZoneInfo('Europe/London'), 'Tokyo': ZoneInfo('Asia/Tokyo')}
LOG = os.path.join(HERE, 'flows_log.jsonl'); TABLE = os.path.join(HERE, 'flow_minutes.json'); RULES = os.path.join(HERE, 'rules_state.json')
COMM = dict(EURUSD=.36, GBPUSD=.31, USDJPY=.40, USDCAD=.40, EURJPY=.38, AUDUSD=.60, USDCHF=.40, EURGBP=.37, NZDUSD=.68, EURCHF=.37, EURAUD=.37, GBPJPY=.31, CADJPY=.56, CHFJPY=.33, GBPAUD=.31, GBPCAD=.31, EURCAD=.37, XAUUSD=.20)      # bp, both ways
COST = dict(EURUSD=.54, GBPUSD=.48, USDJPY=.62, USDCAD=.75, EURJPY=1.02, AUDUSD=1.04, USDCHF=1.00, EURGBP=1.06, NZDUSD=1.54, EURCHF=1.50, EURAUD=1.50, GBPJPY=1.55, CADJPY=.92, CHFJPY=1.17, GBPAUD=1.31, GBPCAD=1.23, EURCAD=1.46, XAUUSD=1.85)   # all in, as tested
SAMPLES = (0.3, 1.0, 2.0, 5.0, 60.0, 600.0)

NEWS = {'GBP': (('Europe/London', '07:00'), ('Europe/London', '12:00')), 'USD': (('America/New_York', '08:30'), ('America/New_York', '10:00'), ('America/New_York', '14:00')), 'EUR': (('Europe/Berlin', '11:00'), ('Europe/Berlin', '14:15')),
        'JPY': (('Asia/Tokyo', '08:30'), ('Asia/Tokyo', '08:50')), 'AUD': (('Australia/Sydney', '11:30'),), 'NZD': (('Pacific/Auckland', '10:45'),), 'CAD': (('America/New_York', '08:30'),), 'CHF': (('Europe/Zurich', '08:30'),)}
def near_news(sym, t):
    """Would the order in or the order out fall within two minutes of the time this currency's big numbers come out? (The5ers: no orders then; the day's calendar is not read, the time alone counts)"""
    for k in (sym[:3], sym[3:]):
        for z, hm in NEWS.get(k, ()):
            for e in (t, t + dt.timedelta(seconds=HOLD_S)):
                q = e.astimezone(ZoneInfo(z)); n = dt.datetime.combine(q.date(), dt.time.fromisoformat(hm), ZoneInfo(z))
                if abs((e - n).total_seconds()) <= 125: return True
    return False

def log(rec):
    with open(LOG, 'a') as f: f.write(json.dumps(rec, default=str) + '\n')
    print('FLOW', json.dumps(rec, default=str)[:900], flush=True)
def when(day, clock, hm): return dt.datetime.combine(day, dt.time.fromisoformat(hm), ZONE[clock]).astimezone(UTC)
def table(): return json.load(open(TABLE))
def plan(now, until, T=None):
    """The flow minutes that can still be prepared (two minutes) and finished before `until`: [(time, clock, hm, share, symbols, day of that clock)]"""
    T = T or table(); out = []
    for k in range(-1, 3):
        for y, q in T.items():
            for kind in ('fx', 'gold'):
                for clock, hm, share in q.get(kind, []):
                    d = (now.astimezone(ZONE[clock]) + dt.timedelta(days=k)).date()
                    if d.weekday() >= 5 or str(d.year) != str(y): continue
                    t = when(d, clock, hm)
                    if dt.time(16, 45) <= t.astimezone(NY).time() < dt.time(19, 0): continue                    # wide spreads around the daily break; not in the test either
                    if now + dt.timedelta(seconds=120) <= t and t + dt.timedelta(seconds=HOLD_S + 40) <= until: out.append((t, clock, hm, float(share), ('XAUUSD',) if kind == 'gold' else tuple(s for s in COST if s != 'XAUUSD'), d))
    return sorted(set(out), key=lambda x: (x[0], x[4] == ('XAUUSD',)))
def push_of(bars, t):
    """The five minutes before t in bp from one-minute bars [(epoch s, o, h, l, c)]: the open of the first to the last close (at most three minutes old); None if a side is missing."""
    v = {int(b[0]): b for b in bars}; e = int(t.timestamp()); a = v.get(e - 300); z = next((v[e - 60 * k] for k in (1, 2, 3) if e - 60 * k in v), None)
    return 1e4 * math.log(z[4] / a[1]) if a and z else None
def minutes_before(c, sid, t): return c.trendbars(sid, (t.timestamp() - 300) * 1000, t.timestamp() * 1000)
def usual(c, sid, clock, hm, day, pause=0.26):
    """Mean size of the same five minutes over the last 20 weekdays (at least 10 of them with prices)."""
    v = []; d = day
    for _ in range(DAYS):
        d -= dt.timedelta(days=1)
        while d.weekday() >= 5: d -= dt.timedelta(days=1)
        x = push_of(minutes_before(c, sid, when(d, clock, hm)), when(d, clock, hm)); time.sleep(pause)
        if x is not None: v.append(abs(x))
    return sum(v) / len(v) if len(v) >= MIN_DAYS else None
def choose(R, share):
    """R: {symbol: dict(push, usual, spread)} -> (symbol, expected gain) or (None, best expected gain)"""
    best = (None, -9.0)
    for s, q in R.items():
        if q.get('push') is None or not q.get('usual') or q.get('spread') is None or q['spread'] > MAX_SPREAD: continue
        if abs(q['push']) < MIN_PUSH or abs(q['push']) < TIMES * q['usual']: continue
        e = share * abs(q['push']) - max(COST[s], COMM[s] + q['spread'] + SLIP); q['expected'] = round(e, 2)
        if e > best[1]: best = (s, e)
    return best if best[1] > MIN_EDGE else (None, best[1])

class Feed:
    """Live quotes of several symbols on one connection, read without ever waiting past a moment."""
    def __init__(self, c, ids): self.c, self.ids, self.q, self.beat = c, dict(ids), {}, 0.0; self.by = {v: k for k, v in self.ids.items()}
    def start(self):
        import ctrader as CT
        self.c.call(CT.M.ProtoOASubscribeSpotsReq(ctidTraderAccountId=self.c.acc, symbolId=list(self.ids.values()))); self.old()
    def stop(self):
        import ctrader as CT
        try: self.c.call(CT.M.ProtoOAUnsubscribeSpotsReq(ctidTraderAccountId=self.c.acc, symbolId=list(self.ids.values())))
        except Exception: pass
    def take(self, env):
        import ctrader as CT
        if env.payloadType == CT.HEARTBEAT: self.c.ping(); return
        if env.payloadType != CT.SPOT_EVENT: self.c.events.append(env); return
        s = CT.M.ProtoOASpotEvent(); s.ParseFromString(env.payload); k = self.by.get(s.symbolId)
        if k is None: return
        b, a, _ = self.q.get(k, (None, None, 0)); b = s.bid / 1e5 if s.HasField('bid') and s.bid > 0 else b; a = s.ask / 1e5 if s.HasField('ask') and s.ask > 0 else a; self.q[k] = (b, a, time.time())
    def old(self):
        import ctrader as CT
        E = [e for e in self.c.events if e.payloadType == CT.SPOT_EVENT]; self.c.events = [e for e in self.c.events if e.payloadType != CT.SPOT_EVENT]; [self.take(e) for e in E]
    def pump(self, until, now=time.time):
        """read whatever arrives until that moment (epoch s)"""
        self.old()
        while True:
            left = until - now()
            if left <= 0: return
            if now() - self.beat > 10: self.beat = now(); self.c.ping()                 # the server drops a silent client
            if self.c.sock.pending() or select.select([self.c.sock], [], [], min(left, 0.25))[0]: self.take(self.c._read())
    def get(self, k): b, a, _ = self.q.get(k, (None, None, 0)); return (b, a) if b and a and a >= b else None
def spread_bp(q): return 1e4 * (q[1] / q[0] - 1) if q else None
def usd_per_unit(sym, feed):
    """What one unit of the pair's first currency is worth in dollars (for the size); None if the quote is not there."""
    b = sym[:3]
    if b == 'USD': return 1.0
    q = feed.get(b + 'USD')
    if q: return sum(q) / 2
    q = feed.get('USD' + b); return 2 / sum(q) if q else None

def account(c, bst):
    """-> (equity, why not) - reads only; the guard itself stays with the rules loop and the night jobs"""
    import bot as B
    eq, bal = c.equity(); start = bst['start_balance']; day = bst.get('day', {}).get(dt.datetime.now(B.SERVER).date().isoformat(), {}); ref = day.get('ref', max(eq, bal)); ph = B.phase_of(bst); worst = LEV[ph] * STOP_BP / 1e4 * eq
    if day.get('halted'): return eq, 'the day is over for this account (guard)'
    if eq <= ref - DAY_SKIP * start: return eq, f'equity {eq:.2f} is already {DAY_SKIP:.1%} under the day reference'
    if eq - 1.5 * worst <= B.limits(bst)['floor'] * start: return eq, 'too close to the total loss limit for another stop'
    return eq, None
def rules_say(now):
    """The rules loop's word for today: halted or the target reached -> nothing new."""
    import bot as B
    if os.path.exists(B.STOP): return 'prop/STOP exists'
    try: s = json.load(open(RULES))
    except Exception: return None
    if s.get('date') != now.astimezone(NY).date().isoformat(): return None
    return 'the rules loop stopped for today' if s.get('halted') else 'target reached: everything flat' if s.get('target_flat') else None
def born(p):
    """UTC minute a ticket was opened for, from its comment 'flow 2026-12-28 21:02'"""
    try: return dt.datetime.strptime((p.get('comment') or '')[5:21], '%Y-%m-%d %H:%M').replace(tzinfo=UTC)
    except ValueError: return None
def sweep(c, now=None, pos=None, late=100):
    """Close every currency ticket that is over (also used by the rules loop as a net under this program). -> how many"""
    now = now or dt.datetime.now(UTC); n = 0
    for p in (c.positions() if pos is None else pos):
        if is_flow(p) and (born(p) is None or now >= born(p) + dt.timedelta(seconds=HOLD_S + late)): c.close_position(p['id'], p['volume']); n += 1
    return n

def one(c, conn, item, need, sinfo, bst, mode, clock_=time.time, say=log):
    """One flow minute: from about 40 seconds before it to just after its exit. -> (client, record)"""
    import bot as B, rules as R
    t, clock, hm, share, syms, day = item; syms = tuple(q for q in syms if not near_news(q, t)); T = t.timestamp(); ids = {s: sid for s, sid in need['ids'].items()}; rec = dict(t=t.strftime('%Y-%m-%d %H:%M'), minute=f'{clock} {hm}', mode=mode); feed = Feed(c, ids); tid = f"flow {rec['t']}"
    why = rules_say(t); eq = None
    if why is None:
        try: eq, why = account(c, bst)
        except Exception as e: why = f'account not read: {type(e).__name__}'
    if why is None and any(is_flow(p) for p in c.positions()): why = 'another currency ticket is still open'
    feed.start()
    try:
        feed.pump(T - 20, clock_); P0 = {}
        for s in syms:
            if s in ids and need['usual'].get((clock, hm, s)):
                try: b = {int(x[0]): x for x in c.trendbars(ids[s], (T - 300) * 1000, (T - 230) * 1000)}.get(int(T) - 300); P0[s] = b[1] if b else None                  # the open of the first of the five minutes
                except Exception as e: rec.setdefault('errors', []).append(f'{s}: {type(e).__name__}')
        feed.pump(T - LEAD_S, clock_); Q = {}
        for s, o in P0.items():
            q = feed.get(s)
            if q and o: Q[s] = dict(push=round(1e4 * math.log(q[0] / o), 2), usual=round(need['usual'][clock, hm, s], 2), spread=round(spread_bp(q), 3))
        sym, e = choose(Q, share); rec.update(seen=len(Q), big={s: q for s, q in Q.items() if abs(q['push']) >= TIMES * q['usual'] and abs(q['push']) >= MIN_PUSH}, pick=sym, expected=round(e, 2) if sym else None)
        if sym is None: rec['answer'] = 'nothing worth it'; say(rec); return c, rec
        side = -1 if Q[sym]['push'] > 0 else 1; b, a = feed.get(sym); px = (b + a) / 2; dist = STOP_BP / 1e4 * px; inf = sinfo[ids[sym]]; rec.update(side=side, at_decision=(b, a))
        if why: rec['answer'] = why; mode = 'watch'
        ph = B.phase_of(bst); lev = min(MAX_LEV, LEV[ph]) * (GOLD if sym == 'XAUUSD' else 1.0) * B.SIZE_ALL; usd = usd_per_unit(sym, feed) if sym != 'XAUUSD' else px; vol, note = B.to_volume(lev * eq / usd, inf) if eq and usd else (0, 'no price for the size'); rec.update(lev=round(lev, 2), volume=vol, note=note); pos = None
        if mode == 'trade' and vol > 0:
            t0 = clock_()
            try: r = c.market(ids[sym], 'BUY' if side == 1 else 'SELL', vol, label=LABEL, comment=tid, rel_stop=R.rel_stop(dist, inf['digits']))
            except Exception as x:
                r, why2 = R.recover_order(c, dict(id=ids[sym]), dict(side=side), vol, tid, px - side * dist, inf, x, label=LABEL); rec['order_note'] = why2[:200]
                if r is None: rec['answer'] = 'order refused'; say(rec); return c, rec
            pos = r.get('position'); rec.update(answer='opened' if pos else 'order without a position', fill=r.get('fill'), sent_s=round(t0 - T, 3), answered_s=round(clock_() - T, 3))
            if r.get('fill'): rec['slip_bp'] = round(side * 1e4 * math.log(r['fill'] / (a if side == 1 else b)), 3)
        elif mode == 'trade': rec['answer'] = note or 'size under the minimum'; mode = 'watch'
        else: rec.setdefault('answer', 'watched')
        S = {}
        for k in SAMPLES:
            feed.pump(T + k - (LEAD_S if k == HOLD_S else 0), clock_); q = feed.get(sym); S[k] = q
        rec['quotes'] = {str(k): q for k, q in S.items()}; out = S[600.0]
        paper = {str(k): round(side * 1e4 * math.log((out[0] / S[k][1]) if side == 1 else (out[1] / S[k][0])) * 1.0 - COMM[sym], 2) for k in SAMPLES[:4] if S[k] and out}; rec['paper_bp'] = paper                    # real ask or bid in, real bid or ask out, commission off
        if pos:
            for i in range(4):
                try:
                    c.close_position(pos, vol); rec.update(exit_fill=c.last_fill, closed_s=round(clock_() - T, 2)); break
                except Exception as x:
                    rec.setdefault('close_errors', []).append(f'{type(x).__name__}: {x}'[:120])
                    try:
                        if not any(p['id'] == pos for p in c.positions()): rec['gone'] = 'stopped out on the server, or closed elsewhere'; break
                    except Exception:
                        try: c.close()
                        except Exception: pass
                        c = conn(); feed.c = c
                    time.sleep(1)
            if rec.get('fill') and rec.get('exit_fill'): rec['made_bp'] = round(side * 1e4 * math.log(rec['exit_fill'] / rec['fill']) - COMM[sym], 2)
        say(rec); return c, rec
    finally: feed.stop()

def finish(c, conn, now, sleep, tries=8):
    """Whatever happened above: a currency ticket that is still open is held to the end of its ten minutes and closed, over a new connection if need be. -> (client, how many)"""
    n = 0
    for k in range(tries):
        try:
            left = [p for p in c.positions() if is_flow(p)]
            if not left: return c, n
            end = max([born(p) + dt.timedelta(seconds=HOLD_S) for p in left if born(p)], default=now()); end = min(end, now() + dt.timedelta(seconds=HOLD_S))
            while now() < end: sleep(min(5, max(0.2, (end - now()).total_seconds()))); _ping(c)
            for p in left: c.close_position(p['id'], p['volume']); n += 1
        except Exception as e:
            log(dict(error=f'closing what is left, try {k + 1}: {type(e).__name__}: {e}'[:200])); sleep(min(20, 2 * (k + 1)))
            try: c.close()
            except Exception: pass
            try: c = conn()
            except Exception as e2: log(dict(error=f'reconnect: {type(e2).__name__}'))
    return c, n

def run(until, mode=None, connect=None, now=lambda: dt.datetime.now(UTC), sleep=time.sleep, clock_=time.time):
    import ctrader as CT, bot as B
    mode = mode or MODE
    if mode not in ('watch', 'trade'): print('currency tickets are switched off'); return []
    todo = plan(now(), until); done = []
    if not todo: print('no flow minute before', until.isoformat()); return []
    conn = connect or CT.connect_from_env; c = conn(); bst = B.load_state()
    try:
        t = c.trader(); B.safety(c, bst, t, c.asset_name(t['deposit_asset']))
        if t.get('account_type') != 'HEDGED': raise B.Refuse('hedging accounts only')
        by = {B.norm(n): i for n, i in c.symbols().items()}; ids = {s: by[s] for s in COST if s in by}; sinfo = c.symbol_info(list(ids.values())); U = {}
        if mode == 'trade': c, n0 = finish(c, conn, now, sleep); n0 and log(dict(answer=f'{n0} ticket(s) of an earlier run closed'))
        for item in todo:                                                            # the usual sizes, all minutes, before the first one if there is time
            _, clock, hm, _, syms, day = item
            for s in syms:
                if s in ids and now() < item[0] - dt.timedelta(seconds=75):
                    try: U[clock, hm, s] = usual(c, ids[s], clock, hm, day)
                    except Exception as e: print('usual size', s, type(e).__name__)
        last = None
        for item in todo:
            if last and item[0] < last + dt.timedelta(seconds=HOLD_S + 20): continue                 # never two at once
            if item[1] == 'Tokyo' and item[2] == '09:55' and _gotobi(item[5]): log(dict(t=item[0].isoformat(), minute='Tokyo 09:55', answer='Gotobi day: the USDJPY leg trades now')); continue
            while (item[0] - now()).total_seconds() > 40: sleep(min(20, (item[0] - now()).total_seconds() - 40)); _ping(c)
            try: c, r = one(c, conn, item, dict(ids=ids, usual=U), sinfo, bst, mode, clock_); done.append(r)
            except Exception as e:
                traceback.print_exc(); log(dict(t=item[0].isoformat(), minute=f'{item[1]} {item[2]}', error=f'{type(e).__name__}: {e}'[:300])); r = dict(pick='unknown')
                try: c.close()
                except Exception: pass
                for k in range(5):
                    try: c = conn(); break
                    except Exception as e2: log(dict(error=f'reconnect: {type(e2).__name__}')); sleep(5 * (k + 1))
            if r.get('pick'): last = item[0]
            if mode == 'trade':
                c, n = finish(c, conn, now, sleep)
                if n: log(dict(t=item[0].isoformat(), answer=f'{n} ticket(s) were still open: held to the end and closed'))
        return done
    except B.Refuse as e: log(dict(error=f'refused: {e}'[:300])); return done
    finally:
        try: c.close()
        except Exception: pass
def _ping(c):
    try: c.ping()
    except Exception: pass
def _gotobi(day):
    try: import gotobi as G; return G.is_gotobi(day)
    except Exception: return False
def until_of(a, now=None):
    """'01:10' = the next 01:10 UTC; 'NY16:13' = 16:13 New York today"""
    now = now or dt.datetime.now(UTC)
    if a.startswith('NY'): return dt.datetime.combine(now.astimezone(NY).date(), dt.time.fromisoformat(a[2:]), NY).astimezone(UTC)
    u = dt.datetime.combine(now.date(), dt.time.fromisoformat(a), UTC); return u + dt.timedelta(days=1) if u <= now else u
if __name__ == '__main__':
    try: run(until_of(sys.argv[1]))
    except Exception as e_: traceback.print_exc(); log(dict(error=f'{type(e_).__name__}: {e_}'[:300]))
