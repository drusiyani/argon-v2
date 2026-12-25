"""The opening ticket, once the account is funded (batches 238 and 240, 25 Dec 2026). SWITCHED OFF until Dru says so (ON = False).

When the half hour before the open (09:00 to 09:28 New York) pushes the Nasdaq further in the direction the night has already gone, by at least its usual size (20 sessions)
and at least 6.5 basis points, the move overshoots: it gives back in the first ten minutes of the session. +7.7 bp a trade in 2010-20 (492 trades, t 5.7) and +8.0 in 2021-26
(278, t 3.5), before costs; the same on the CFD's own prices; S&P 500 and Russell too. It missed ONE line of its own batch (half the edge in 2015-20: -4% for one account).

  09:16  the 20 sessions' usual push, the 14-day daily range and yesterday's 15:59 close, from the broker's own bars (once; read only)
  09:28  the finished 09:27 bar decides: against the push, stop 0.3 of the daily range. For a short the long core steps out first
  09:40  out; the core comes back with the same check
Size: the funded ticket risk (prop/bot.py SIZES, x VXN, x the same multipliers) at the stop, at most 2.5x equity, never above the 8x cap. No rule of the funded stage opens before 09:40
(QuantLab is off there, the noise trend starts at 09:45); should one be open the other way, no opening ticket."""
import datetime as dt, time
import closing as CLO
from closing import epoch, push_bp, daily_range
ON = False                                              # <- Dru's word needed
STAGES = ('funded',)
MIN_BP = 6.5; TIMES_USUAL = 1.0; DAYS = 20; MIN_DAYS = 10; STOP_RANGE = 0.3; MAX_X = 2.5; LEAST = 0.1
PREP_MIN, FROM_MIN, ENTRY_MIN, LATE, EXIT_MIN = 556, 540, 568, 1, 580
PREP_TRIES = 3; BAR_TRIES = 4; PAUSE = 0.25

def wanted(bst):
    import bot as B
    return ON and B.phase_of(bst) in STAGES
def bars(c, sid, day, a, b):
    """{minute of the day: (t, open, high, low, close)} of the finished bars from minute a up to (not with) b"""
    return {(x[0] - epoch(day, 0)) // 60: x for x in c.trendbars(sid, epoch(day, a) * 1000, epoch(day, b) * 1000) if epoch(day, a) <= x[0] < epoch(day, b)}
def edge(v, m, back=4):
    """The bar at minute m, or the last one at most `back` minutes older (a quiet minute has no bar)."""
    return next((v[k] for k in range(m, m - back - 1, -1) if k in v), None)
def first(v, m, on=4): return next((v[k] for k in range(m, m + on + 1) if k in v), None)
def push_of(v):
    """09:00 to 09:28 in bp, None if either end is missing."""
    a, b = first(v, FROM_MIN), edge(v, ENTRY_MIN - 1); return push_bp(a[1], b[4]) if a and b else None
def usual_push(c, sid, day, pause=PAUSE):
    v = []; d = day
    for _ in range(45):
        d -= dt.timedelta(days=1)
        if d.weekday() >= 5: continue
        x = push_of(bars(c, sid, d, FROM_MIN, ENTRY_MIN))
        if x is not None: v.append(abs(x))
        if len(v) >= DAYS: break
        time.sleep(pause)
    return (sum(v) / len(v), len(v)) if len(v) >= MIN_DAYS else (None, len(v))
def last_close(c, sid, day, pause=PAUSE):
    """The 15:59 close of the last regular session before today (a half day ends at 13:00: its 12:59)."""
    d = day
    for _ in range(10):
        d -= dt.timedelta(days=1)
        if d.weekday() >= 5: continue
        for m in (960, 780):
            v = bars(c, sid, d, m - 5, m); x = edge(v, m - 1)
            if x and (m == 960 or not bars(c, sid, d, 900, 905)): return x[4]
            time.sleep(pause)
    return None
def decide(x, usual, night):
    """-1 / 1 = against the push; 0 = not worth it or not the night's way."""
    if night == 0 or (x > 0) != (night > 0): return 0
    return (-1 if x > 0 else 1) if abs(x) >= MIN_BP and abs(x) >= TIMES_USUAL * usual else 0

def prepare(c, state, bst, now_min, day, syms, event):
    """09:16 to 09:27: what 09:28 needs. Never raises, never trades."""
    p = state.get('opening') or {}
    if not wanted(bst) or not PREP_MIN <= now_min < ENTRY_MIN or 'NQ' not in syms or (p.get('day') == day.isoformat() and (p.get('usual') or p.get('tries', 0) >= PREP_TRIES)): return
    p = p if p.get('day') == day.isoformat() else dict(day=day.isoformat(), tries=0); p['tries'] += 1; state['opening'] = p
    try:
        sid = syms['NQ']['id']; u, n = usual_push(c, sid, day); r = daily_range(c, sid, day); px = last_close(c, sid, day); v = bars(c, sid, day, FROM_MIN - 5, FROM_MIN); e = edge(v, FROM_MIN - 1)
        if u and r and px and e: p.update(usual=round(u, 3), sessions=n, range=round(r, 2), night_bp=round(push_bp(px, e[4]), 2)); event(dict(kind='opening_ready', **p))
        else: event(dict(kind='opening_ready', ok=False, why=f'{n} sessions, range {r}, last close {px}, 08:59 {bool(e)}'))
    except Exception as e_: event(dict(kind='opening_ready', ok=False, why=f'{type(e_).__name__}: {e_}'[:200]))

def is_open(state): return [k for k, v in state.get('trades', {}).items() if v.get('opening') and v.get('status') in ('open', 'close_failed')]
def todays_push(c, sid, day):
    for _ in range(BAR_TRIES):
        v = bars(c, sid, day, FROM_MIN, ENTRY_MIN)
        if ENTRY_MIN - 1 in v: return push_of(v)
        time.sleep(0.5)
    return push_of(v)                                    # no 09:27 bar after two seconds: the last one that is there

def enter(c, state, bst, now_min, day, syms, sinfo, place):
    """09:28 (or 09:29): decide once and send. Returns the number of changes."""
    import bot as B, rules as R
    p = state.get('opening') or {}
    if not wanted(bst) or now_min < ENTRY_MIN or now_min >= EXIT_MIN or p.get('day') != day.isoformat() or p.get('answer'): return 0
    def say(why, **k): p.update(answer=why, **k); state['opening'] = p; R.event(dict(kind='opening', **p)); return 0
    if now_min > ENTRY_MIN + LATE: return say('too late')
    if not p.get('usual'): return say('the usual size is not known')
    if state.get('target_flat') or state.get('halted') or state.get('watch'): return say('no rule trades today' if state.get('watch') else 'the day is over for this account')
    sym = syms['NQ']; inf = sinfo[sym['id']]; x = todays_push(c, sym['id'], day)
    if x is None: return say('no bars')
    s = decide(x, p['usual'], p['night_bp']); p['push_bp'] = round(x, 2)
    if not s: return say('the push is not worth it')
    act = ('open', 'would_open', 'close_failed'); pos = c.positions(); ids_ = {syms[k]['id'] for k in R.FLAT_CORE_SYMS if syms.get(k)}; tid = f'opening-{day.isoformat()}'; n = 0
    if any(not B.is_mine(q) and q['symbol'] in ids_ and (q['side'] == 'BUY') != (s == 1) for q in pos): return say('a hand-placed Nasdaq/S&P trade is open the other way (The5ers: no opposing positions)')
    mine = [v for v in state.get('trades', {}).values() if v.get('status') in act and v.get('sym') in ('NQ', 'ES')]
    if any(v.get('side') == -s for v in mine): return say('a rule ticket is open the other way')
    if sum(v.get('sym') == 'NQ' for v in mine) >= R.MAX_OPEN_NQ: return say(f'{R.MAX_OPEN_NQ} Nasdaq tickets are open already')
    eq, _ = c.equity(); mlt, notes = B.size_mult(bst, eq); bid, ask = c.quote(sym['id']); px = (bid + ask) / 2; dist = STOP_RANGE * p['range']; k = B.SIZES[B.phase_of(bst)]['K'] * state.get('vxn_mult', 1.0); lev = min(MAX_X, k * px / dist) * mlt; p.update(size_x=round(lev, 3), stop_points=round(dist, 2))
    if dist < R.MIN_STOP_SPREADS * (ask - bid): return say(f'stop only {dist:.1f} points away with a {ask - bid:.1f}-point spread')
    notional = 0.0
    for q in pos:
        if B.is_flow(q): continue
        if s == -1 and q['symbol'] == sym['id'] and B.is_core(q) and q['side'] == 'BUY': continue                      # the core goes out for a short
        try: z = c.quote(q['symbol']); notional += q['volume'] / 100 * (z[0] + z[1]) / 2
        except Exception: notional += q['volume'] / 100 * q['price']
    room = R.RULE_EXPO_MAX * B.SIZE_ALL * B.limits(bst)['share'] * eq - notional; vol, note = B.to_volume(min(lev * eq, max(0.0, room)) / px, inf)
    if vol <= 0 or vol / 100 * px < LEAST * lev * eq: return say('no room under the exposure cap' if room < lev * eq else 'under the smallest size')
    rec = dict(id=tid, sym='NQ', side=s, opening=True, entry_time=R.hm(ENTRY_MIN), first_seen=R.hm(now_min), price_at_signal=round(px, 2), risk_pts=round(dist, 2), stop=round(px - s * dist, 2), units=vol / 100, volume=vol, push_bp=p['push_bp'], usual_bp=p['usual'], night_bp=p['night_bp'], size_note=note or '; '.join(notes))
    if s == -1:
        rec['flat_core'] = True
        if place and not state.get('core_off'):
            n += R.core_out(c, state, syms, now_min, place, [tid])
            if not state.get('core_off') or state['core_off'].get('partial'): say('the core could not be stepped out first'); return n
    if not place: rec['status'] = 'would_open'; state['trades'][tid] = rec; R.event(dict(kind='would_open', **rec)); say('would go against it'); return n + 1
    try: r = c.market(sym['id'], 'BUY' if s == 1 else 'SELL', vol, label=B.RULE_LABEL, comment=tid, rel_stop=R.rel_stop(dist, inf['digits']))
    except Exception as e:
        r, why = R.recover_order(c, sym, dict(side=s), vol, tid, px - s * dist, inf, e)
        if r is None: rec.update(status='gave_up', reason=why[:300]); state['trades'][tid] = rec; R.event(dict(kind='rejected', **rec)); say('order refused'); return n + 1
        rec['order_note'] = why[:300]
    if not r.get('position'): rec.update(status='gave_up', reason=f"order {r.get('type')} with no position"); state['trades'][tid] = rec; R.event(dict(kind='rejected', **rec)); say('order refused'); return n + 1
    rec.update(status='open', position=r['position'], opened_at=R.hm(now_min))
    if r.get('fill'): rec.update(fill=r['fill'], slip_pts=round(s * (r['fill'] - px), 2))
    state['trades'][tid] = rec; R.event(dict(kind='open', **rec)); say('went against it'); return n + 1

def finish(c, state, syms, now_min, place):
    """09:40: out, and the core back with it. Returns the number of changes (tried again every check until it is gone)."""
    import rules as R
    n = 0
    for k in is_open(state): R.close_one(c, k, state['trades'][k], {q['id']: q for q in c.positions()}, now_min, 'the overshoot is over (09:40)'); n += 1
    for v in state.get('trades', {}).values():
        if v.get('opening') and v.get('status') == 'would_open': v.update(status='would_closed', closed_at=R.hm(now_min), close_reason='the overshoot is over (09:40)'); R.event(dict(kind='would_close', id=v['id'], reason=v['close_reason'])); n += 1
    if n: n += R.core_sync(c, state, syms, now_min, place)
    return n
