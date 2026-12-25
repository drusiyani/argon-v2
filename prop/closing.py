"""The closing ticket, once the account is funded (batches 231, 235 and 237, 25 Dec 2026). ON from the load of 28 Dec 2026.

At 15:50:00 New York the exchanges publish the first imbalances of the closing auction. When that first minute moves the Nasdaq by at least its usual size
(the average of the last 20 sessions' first minutes) and by at least 6.5 basis points (five times what a round trip costs), the move carries on into the close:
+5.4 bp in 2010-20 and +3.8 bp in 2021-26 before costs, every year since 2020 above zero; of the 380 minutes of the day no other does this in both halves.

  15:30  the 20 sessions' usual first minute and the 14-day daily range, from the broker's own bars (once; read only)
  15:51  the finished 15:50 bar decides. One direction at a time (The5ers: no opposing positions): an open rule ticket the other way is closed now instead of 15:55,
         tickets the same way count towards the size, for a short the long core steps out. Only the rest is sent, with its stop: 0.2 of the daily range
  16:00  out; then the daily legs are re-set (the core comes back)
Size: the funded ticket risk (prop/bot.py SIZES, x VXN, x the same multipliers) at the stop, at most 2.5x equity. Never a third Nasdaq ticket, never above the 8x cap.
In the simulator, as the bot does it: one account over two years +16.5% / +14.0% money (2015-20 / 2021-26; +5.9% / +7.1% with every edge halved), the share of accounts funded unchanged."""
import math, time, datetime as dt
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York')
ON = True                                               # acts only once the account is funded (STAGES)
STAGES = ('funded',)                                    # in the steps it cost funded accounts at half edge (batch 235)
MIN_BP = 6.5; TIMES_USUAL = 1.0; DAYS = 20; MIN_DAYS = 10
STOP_RANGE = 0.2; RANGE_DAYS = 14; MAX_X = 2.5; LEAST = 0.1
PREP_MIN, PUSH_MIN, ENTRY_MIN, LATE, EXIT_MIN = 930, 950, 951, 1, 960
PREP_TRIES = 3; BAR_TRIES = 4; PAUSE = 0.25             # cTrader allows five history requests a second

def epoch(day, m): return int(dt.datetime.combine(day, dt.time(m // 60, m % 60), NY).timestamp())
def push_bp(o, c): return 1e4 * math.log(c / o)
def decide(x, usual):
    """1 / -1 = go with the push, 0 = not worth it."""
    return (1 if x > 0 else -1) if abs(x) >= MIN_BP and abs(x) >= TIMES_USUAL * usual else 0
def usual_push(c, sid, day, pause=PAUSE):
    """Average size (bp) of the first minute from 15:50 on the last 20 sessions that had one."""
    v = []; d = day
    for _ in range(45):
        d -= dt.timedelta(days=1)
        if d.weekday() >= 5: continue
        t = epoch(d, PUSH_MIN); b = [x for x in c.trendbars(sid, t * 1000, (t + 60) * 1000) if x[0] == t]
        if b and b[0][1] > 0 and b[0][4] > 0: v.append(abs(push_bp(b[0][1], b[0][4])))
        if len(v) >= DAYS: break
        time.sleep(pause)
    return (sum(v) / len(v), len(v)) if len(v) >= MIN_DAYS else (None, len(v))
def daily_range(c, sid, day):
    """Average true range of the last 14 full regular sessions (09:30-16:00), in points of the CFD, as research/common.daily does it."""
    a = epoch(day - dt.timedelta(days=30), 0); S = {}
    for t, o, h, l, cl in c.trendbars(sid, a * 1000, epoch(day, 0) * 1000, period='M30'):
        n = dt.datetime.fromtimestamp(t, NY); m = n.hour * 60 + n.minute
        if 570 <= m < 960: S.setdefault(n.date(), []).append((m, h, l, cl))
    F = [(max(x[1] for x in v), min(x[2] for x in v), sorted(v)[-1][3]) for d, v in sorted(S.items()) if len(v) == 13]                       # 13 half-hours = a full day
    if len(F) < RANGE_DAYS + 1: return None
    return sum(max(h - l, abs(h - F[i - 1][2]), abs(l - F[i - 1][2])) for i, (h, l, _) in list(enumerate(F))[-RANGE_DAYS:]) / RANGE_DAYS

def wanted(bst):
    import bot as B
    return ON and B.phase_of(bst) in STAGES
def prepare(c, state, bst, now_min, day, syms, event):
    """15:30 to 15:49, at the end of a check: what 15:51 needs. Never raises, never trades."""
    p = state.get('closing') or {}
    if not wanted(bst) or not PREP_MIN <= now_min < PUSH_MIN or 'NQ' not in syms or (p.get('day') == day.isoformat() and (p.get('usual') or p.get('tries', 0) >= PREP_TRIES)): return
    p = p if p.get('day') == day.isoformat() else dict(day=day.isoformat(), tries=0); p['tries'] += 1; state['closing'] = p
    try:
        sid = syms['NQ']['id']; u, n = usual_push(c, sid, day); r = daily_range(c, sid, day)
        if u and r: p.update(usual=round(u, 3), sessions=n, range=round(r, 2)); event(dict(kind='closing_ready', **p))
        else: event(dict(kind='closing_ready', ok=False, why=f'{n} sessions, range {r}'))
    except Exception as e: event(dict(kind='closing_ready', ok=False, why=f'{type(e).__name__}: {e}'[:200]))

def first_minute(c, sid, day):
    """The finished 15:50 bar's push in bp, asked for again for two seconds if it is not there yet."""
    t = epoch(day, PUSH_MIN)
    for i in range(BAR_TRIES):
        b = [x for x in c.trendbars(sid, t * 1000, (t + 60) * 1000) if x[0] == t]
        if b: return push_bp(b[0][1], b[0][4])
        time.sleep(0.5)
    return None
def is_open(state): return [k for k, v in state.get('trades', {}).items() if v.get('closing') and v.get('status') in ('open', 'close_failed')]

def enter(c, state, bst, now_min, day, syms, sinfo, place):
    """15:51 (or 15:52 if that check was missed): decide once and send. Returns the number of changes."""
    import bot as B, rules as R
    p = state.get('closing') or {}
    if not wanted(bst) or now_min < ENTRY_MIN or now_min >= EXIT_MIN or p.get('day') != day.isoformat() or p.get('answer'): return 0
    def say(why, **k): p.update(answer=why, **k); state['closing'] = p; R.event(dict(kind='closing', **p)); return 0
    if now_min > ENTRY_MIN + LATE: return say('too late')
    if not p.get('usual'): return say('the usual size is not known')
    if state.get('target_flat') or state.get('halted'): return say('the day is over for this account')
    sym = syms['NQ']; inf = sinfo[sym['id']]; x = first_minute(c, sym['id'], day)
    if x is None: return say('no 15:50 bar')
    s = decide(x, p['usual']); p['push_bp'] = round(x, 2)
    if not s: return say('the push is not worth it')
    tid = f'closing-{day.isoformat()}'; n = 0; act = ('open',) if place else ('open', 'would_open'); pos = c.positions(); live = {q['id']: q for q in pos}; ids_ = {syms[k]['id'] for k in R.FLAT_CORE_SYMS if syms.get(k)}
    if any(not B.is_mine(q) and q['symbol'] in ids_ and (q['side'] == 'BUY') != (s == 1) for q in pos): return say('a hand-placed Nasdaq/S&P trade is open the other way (The5ers: no opposing positions)')
    for k, v in list(state['trades'].items()):                                    # the other way: out now
        if v.get('status') in act + ('close_failed',) and v.get('sym') in ('NQ', 'ES') and v.get('side') == -s:
            if place: R.close_one(c, k, v, live, now_min, 'the closing push goes the other way (b237)')
            else: v.update(status='would_closed', closed_at=R.hm(now_min), close_reason='the closing push goes the other way (b237)')
            n += 1
    if any(v.get('status') in act + ('close_failed',) and v.get('sym') in ('NQ', 'ES') and v.get('side') == -s for v in state['trades'].values()): say('a ticket the other way could not be closed'); return n
    same = [v for v in state['trades'].values() if v.get('status') in act and v.get('sym') == 'NQ' and v.get('side') == s]
    if place and any(B.is_rule(q) and not B.is_flow(q) and q['symbol'] in ids_ and (q['side'] == 'BUY') != (s == 1) for q in c.positions()): say('a ticket the other way is still on the account'); return n
    if len(same) >= R.MAX_OPEN_NQ: say(f'{len(same)} Nasdaq tickets are open the same way already'); return n
    eq, _ = c.equity(); mlt, notes = B.size_mult(bst, eq); bid, ask = c.quote(sym['id']); px = (bid + ask) / 2; dist = STOP_RANGE * p['range']; k = B.SIZES[B.phase_of(bst)]['K'] * state.get('vxn_mult', 1.0)
    lev = min(MAX_X, k * px / dist) * mlt; held = sum(v.get('volume', 0) / 100 * px for v in same); want = lev * eq - held; p.update(size_x=round(lev, 3), held_x=round(held / eq, 3), stop_points=round(dist, 2))
    if want < LEAST * lev * eq: say('the open ticket the same way is big enough'); return n
    if dist < R.MIN_STOP_SPREADS * (ask - bid): say(f'stop only {dist:.1f} points away with a {ask - bid:.1f}-point spread'); return n
    pos = c.positions(); notional = 0.0
    for q in pos:
        if B.is_flow(q): continue
        if s == -1 and q['symbol'] == sym['id'] and B.is_core(q) and q['side'] == 'BUY': continue                      # the core goes out for a short
        try: z = c.quote(q['symbol']); notional += q['volume'] / 100 * (z[0] + z[1]) / 2
        except Exception: notional += q['volume'] / 100 * q['price']
    room = R.RULE_EXPO_MAX * B.SIZE_ALL * B.limits(bst)['share'] * eq - notional; vol, note = B.to_volume(min(want, max(0.0, room)) / px, inf)
    if vol <= 0 or vol / 100 * px < LEAST * lev * eq: say('no room under the exposure cap' if room < want else 'under the smallest size'); return n
    rec = dict(id=tid, sym='NQ', side=s, closing=True, entry_time=R.hm(ENTRY_MIN), first_seen=R.hm(now_min), price_at_signal=round(px, 2), risk_pts=round(dist, 2), stop=round(px - s * dist, 2), units=vol / 100, volume=vol, push_bp=p['push_bp'], usual_bp=p['usual'], size_note=note or '; '.join(notes))
    if s == -1:
        rec['flat_core'] = True
        if place and R.core_in(c, syms):
            n += R.core_out(c, state, syms, now_min, place, [tid])
            if R.core_in(c, syms): say('the core could not be stepped out first'); return n
    if not place: rec['status'] = 'would_open'; state['trades'][tid] = rec; R.event(dict(kind='would_open', **rec)); say('would go with it'); return n + 1
    p['answer'] = 'sent'; state['closing'] = p; state['trades'][tid] = dict(rec, status='gave_up', reason='sent, no answer yet'); R.keep(state)      # 25 Dec: killed right after the order, the next start finds it (adopt) and sends no second one
    try: r = c.market(sym['id'], 'BUY' if s == 1 else 'SELL', vol, label=B.RULE_LABEL, comment=tid, rel_stop=R.rel_stop(dist, inf['digits']))
    except Exception as e:
        r, why = R.recover_order(c, sym, dict(side=s), vol, tid, px - s * dist, inf, e)
        if r is None: rec.update(status='gave_up', reason=why[:300]); state['trades'][tid] = rec; R.event(dict(kind='rejected', **rec)); say('order refused'); return n + 1
        rec['order_note'] = why[:300]
    if not r.get('position'): rec.update(status='gave_up', reason=f"order {r.get('type')} with no position"); state['trades'][tid] = rec; R.event(dict(kind='rejected', **rec)); say('order refused'); return n + 1
    rec.update(status='open', position=r['position'], opened_at=R.hm(now_min))
    if r.get('fill'): rec.update(fill=r['fill'], slip_pts=round(s * (r['fill'] - px), 2))
    state['trades'][tid] = rec; R.keep(state); R.event(dict(kind='open', **rec)); say('went with it'); return n + 1

def adopt(c, state, now_min):
    """An order whose answer got lost may have filled after all: the ticket is ours, with its stop, until 16:00 (25 Dec)."""
    import rules as R
    for v in state.get('trades', {}).values():
        if v.get('closing') and v.get('status') == 'gave_up':
            p = next((q for q in c.positions() if q.get('comment') == v['id']), None)
            if p is not None and R.with_stop(c, p, v.get('stop')): v.update(status='open', position=p['id'], opened_at=R.hm(now_min), order_note='adopted a late fill'); R.event(dict(kind='open', **v))
def finish(c, state, now_min, place):
    """16:00: out, whatever happened."""
    import rules as R
    for k in is_open(state): R.close_one(c, k, state['trades'][k], {q['id']: q for q in c.positions()}, now_min, 'the close (16:00)')
    for v in state.get('trades', {}).values():
        if v.get('closing') and v.get('status') == 'would_open': v.update(status='would_closed', closed_at=R.hm(now_min), close_reason='the close (16:00)'); R.event(dict(kind='would_close', id=v['id'], reason=v['close_reason']))
