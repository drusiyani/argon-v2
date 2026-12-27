"""The opening line, traded at the size of the always-on Nasdaq (batches 267, 268, 280 and 281, 27 Dec 2026). SWITCHED OFF until Dru says so (ON = False).

What the night and the last half hour before the open have done to the Nasdaq tends to give back in the first ten minutes of the session, the more so the further the price travelled in the night.
A line on four numbers says which way and how strongly (fitted once on 2010-20, Nasdaq and S&P 500 futures; `forecast`):
  z = the night's move (last 15:59 close to 08:59), p = the push from 09:00 to 09:28, each over its own average size on the last 20 sessions; both alone and times
  v = the log of the night's path (sum of the five-minute moves from 18:04 to 09:24) over its own 20-session average
Asked once of 2021-26: strongest third of the mornings +6.0 bp before costs (508, t 3.6; +6.6 on another broker's CFD), about 88 a year; since July 2025 the account's own ticks give +1.6 after the spread, so expect less than the test.

  09:16  the 20 sessions' averages, the 14-day daily range and the last 15:59 close, from the broker's own minute bars (once; read only)
  09:28  the finished 09:27 bar decides, only if the forecast is beyond LINE:
         up   = one more Nasdaq ticket, exactly as big as the always-on one is now, server stop half the daily range away
         down = the always-on Nasdaq steps out. No short is ever sent
  09:40  the ticket is closed / the always-on Nasdaq is bought back
A short rule ticket that wants in before 09:40 (QuantLab at 09:35) goes first: the extra ticket is closed for it (one direction at a time), a stepped-out core simply stays out until that short is over.
With six o'clock (prop/six.py) it is batch 281's clock book without its two smallest parts: in the account +19% money on average over two years (+10% at two thirds of its edge, nothing at one third, -8% if the edge is gone), funded a little more often."""
import datetime as dt, math, time
import closing as CLO
from closing import daily_range
ON = False                                              # <- Dru's word needed
STAGES = ('step1', 'step2', 'funded')
W = (-0.04863569443028498, -0.04812389951700309, -0.2765055896093822, -0.09472004029501936); LINE = 0.08946354859020461      # analysis/batch268_line.json: z, p, z x v, p x v; the strongest third
DAYS = 20; MIN_DAYS = 10; STOP_RANGE = 0.5; LEAST = 0.1; BACK_DAYS = 33
PREP_MIN, FROM_MIN, ENTRY_MIN, LATE, EXIT_MIN = 556, 540, 568, 1, 580
PREP_TRIES = 3; BAR_TRIES = 4; PAUSE = 0.25; NIGHT_BARS, DAY_BARS = 600, 300                                               # a session counts with more than 600 minutes of night and 300 of day

def wanted(bst):
    import bot as B
    return ON and B.phase_of(bst) in STAGES
def since(m): return (m - 1080) % 1440                                                                                       # minutes since 18:00, when the session starts
def minutes(c, sid, a, b):
    """[(epoch, open, high, low, close)] of the finished minute bars from epoch a up to (not with) b, a day a call."""
    out = {}
    while a < b:
        e = min(b, a + 86400); out.update({x[0]: x for x in c.trendbars(sid, a * 1000, e * 1000) if a <= x[0] < e}); a = e
        if a < b: time.sleep(PAUSE)
    return [out[t] for t in sorted(out)]
def sessions(rows):
    """{trading day: {minutes since 18:00 the evening before: (open, high, low, close)}}"""
    D = {}
    for t, o, h, l, cl in rows:
        x = dt.datetime.fromtimestamp(t, CLO.NY); m = x.hour * 60 + x.minute
        if m >= 1080 or m < 1020: D.setdefault(x.date() + dt.timedelta(days=1) if m >= 1080 else x.date(), {})[since(m)] = (o, h, l, cl)
    return D
def inputs(v, px):
    """v: one session's minutes up to 09:27, px: the last 15:59 close -> (night bp, push bp, path of the night in bp); None if an end is missing"""
    def edge(m, back=15): return next((v[k] for k in range(m, m - back - 1, -1) if k in v), None)
    a, b, s = edge(since(539)), edge(since(ENTRY_MIN - 1)), next((v[k] for k in range(since(FROM_MIN), since(FROM_MIN + 5)) if k in v), None)
    if not (a and b and s and px): return None
    last, w, prev = None, 0., None
    for m in range(0, since(565)):
        if m in v: last = v[m][3]
        if m % 5 == 4:
            if last is not None and prev is not None: w += abs(math.log(last / prev)) * 1e4
            prev = last
    return math.log(a[3] / px) * 1e4, math.log(b[3] / s[0]) * 1e4, w
def usual(hist):
    """The average size of each input on the last 20 sessions (None = no good data that day), and how many there were."""
    h = [x for x in hist[-DAYS:] if x]; return ([sum(abs(x[i]) for x in h) / len(h) for i in range(3)], len(h)) if len(h) >= MIN_DAYS else (None, len(h))
def forecast(x, u):
    """The line: above 0 = up from 09:28 to 09:40, in usual twelve-minute moves."""
    c = lambda q, k: max(-k, min(k, q)); z, p, v = c(x[0] / u[0], 4), c(x[1] / u[1], 4), c(math.log(max(x[2] / u[2], .05)), 1.5); return W[0] * z + W[1] * p + W[2] * z * v + W[3] * p * v
def decide(f): return (1 if f > 0 else -1) if abs(f) >= LINE else 0
def history(c, sid, day):
    """The sessions before `day` -> (their inputs, oldest first, the last 15:59 close before `day`)."""
    D = sessions(minutes(c, sid, CLO.epoch(day - dt.timedelta(days=BACK_DAYS), 0), CLO.epoch(day - dt.timedelta(days=1), 1080))); px, H = None, []
    for d in sorted(D):
        v = D[d]
        if d.weekday() >= 5 or d >= day: continue
        full = sum(since(570) <= k < since(960) for k in v) > DAY_BARS and sum(k < since(ENTRY_MIN) for k in v) > NIGHT_BARS; H.append(inputs({k: q for k, q in v.items() if k < since(ENTRY_MIN)}, px) if full else None); y = [k for k in v if k < since(960)]
        if y and max(y) >= since(750): px = v[max(y)][3]                                                                      # a half day ends at 13:00: its last minute
    return H, px
def tonight(c, sid, day):
    """This session's minutes, 18:00 the evening before to 09:27; waits up to two seconds for the 09:27 bar."""
    v = {}
    for _ in range(BAR_TRIES):
        v = {k: x for k, x in sessions(minutes(c, sid, CLO.epoch(day - dt.timedelta(days=1), 1080), CLO.epoch(day, ENTRY_MIN))).get(day, {}).items() if k < since(ENTRY_MIN)}
        if since(ENTRY_MIN - 1) in v: break
        time.sleep(0.5)
    return v

def prepare(c, state, bst, now_min, day, syms, event):
    """09:16 to 09:27: what 09:28 needs. Never raises, never trades."""
    p = state.get('opening') or {}
    if not wanted(bst) or not PREP_MIN <= now_min < ENTRY_MIN or 'NQ' not in syms or (p.get('day') == day.isoformat() and (p.get('usual') or p.get('tries', 0) >= PREP_TRIES)): return
    p = p if p.get('day') == day.isoformat() else dict(day=day.isoformat(), tries=0); p['tries'] += 1; state['opening'] = p
    try:
        sid = syms['NQ']['id']; H, px = history(c, sid, day); u, n = usual(H); r = daily_range(c, sid, day)
        if u and min(u) > 0 and r and px: p.update(usual=[round(x, 4) for x in u], sessions=n, range=round(r, 2), last_close=px); event(dict(kind='opening_ready', **p))
        else: event(dict(kind='opening_ready', ok=False, why=f'{n} sessions, range {r}, last close {px}'))
    except Exception as e_: event(dict(kind='opening_ready', ok=False, why=f'{type(e_).__name__}: {e_}'[:200]))

def aside(state):
    """Is the always-on Nasdaq out for the opening line right now?"""
    return bool((state.get('opening') or {}).get('aside'))
def is_open(state):
    """What 09:40 has to end: the extra ticket, or the time the core spends outside."""
    return [k for k, v in state.get('trades', {}).items() if v.get('opening') and v.get('status') in ('open', 'close_failed')] + (['aside'] if aside(state) else [])
def core_volume(c, sid, pos=None):
    import bot as B
    return sum(q['volume'] for q in (c.positions() if pos is None else pos) if q['symbol'] == sid and B.is_core(q) and q['side'] == 'BUY')

def enter(c, state, bst, now_min, day, syms, sinfo, place):
    """09:28 (or 09:29): decide once and act. Returns the number of changes."""
    import bot as B, rules as R
    p = state.get('opening') or {}
    if not wanted(bst) or now_min < ENTRY_MIN or now_min >= EXIT_MIN or p.get('day') != day.isoformat() or p.get('answer'): return 0
    def say(why, **k): p.update(answer=why, **k); state['opening'] = p; R.keep(state); R.event(dict(kind='opening', **p)); return 0
    if now_min > ENTRY_MIN + LATE: return say('too late')
    if not p.get('usual'): return say('the usual size is not known')
    if state.get('target_flat') or state.get('halted') or state.get('watch'): return say('no rule trades today' if state.get('watch') else 'the day is over for this account')
    sym = syms['NQ']; inf = sinfo[sym['id']]; v = tonight(c, sym['id'], day); x = inputs(v, p['last_close']) if len(v) > NIGHT_BARS else None
    if x is None: return say('no bars')
    f = forecast(x, p['usual']); s = decide(f); p.update(night_bp=round(x[0], 2), push_bp=round(x[1], 2), path_bp=round(x[2], 1), forecast=round(f, 4), last_bar=since(ENTRY_MIN - 1) in v)
    if not s: return say('the forecast is too weak')
    pos = c.positions(); core = core_volume(c, sym['id'], pos); p['core_volume'] = core
    if not core or state.get('core_off'): return say('the always-on Nasdaq is not in')
    if s == -1:                                                                                   # down: only out of the way, never short
        p.update(answer='stepping out', aside=True); state['opening'] = p; R.keep(state)          # written down first: killed right after the order, the next start still knows how much has to come back
        n = R.core_out(c, state, syms, now_min, place, ['opening'])
        if place and not state.get('core_off'): p['aside'] = False; say('the core could not be stepped out'); return n
        say('stepped out'); return n
    ids_ = {syms[k]['id'] for k in R.FLAT_CORE_SYMS if syms.get(k)}; act = ('open', 'would_open', 'close_failed'); tid = f'opening-{day.isoformat()}'
    if any(not B.is_mine(q) and q['symbol'] in ids_ and q['side'] != 'BUY' for q in pos): return say('a hand-placed Nasdaq/S&P trade is open the other way (The5ers: no opposing positions)')
    mine = [q for q in state.get('trades', {}).values() if q.get('status') in act and q.get('sym') in ('NQ', 'ES')]
    if any(q.get('side') == -1 for q in mine): return say('a rule ticket is open the other way')
    if sum(q.get('sym') == 'NQ' for q in mine) >= R.MAX_OPEN_NQ: return say(f'{R.MAX_OPEN_NQ} Nasdaq tickets are open already')
    eq, _ = c.equity(); bid, ask = c.quote(sym['id']); px = (bid + ask) / 2; dist = STOP_RANGE * p['range']; p.update(size_x=round(core / 100 * px / eq, 3), stop_points=round(dist, 2))
    if dist < R.MIN_STOP_SPREADS * (ask - bid): return say(f'stop only {dist:.1f} points away with a {ask - bid:.1f}-point spread')
    notional = 0.0
    for q in pos:
        if B.is_flow(q): continue
        try: z = c.quote(q['symbol']); notional += q['volume'] / 100 * (z[0] + z[1]) / 2
        except Exception: notional += q['volume'] / 100 * q['price']
    room = R.RULE_EXPO_MAX * B.SIZE_ALL * B.limits(bst)['share'] * eq - notional; vol, note = B.to_volume(min(core / 100, max(0.0, room) / px), inf)
    if vol <= 0 or vol < LEAST * core: return say('no room under the exposure cap')
    rec = dict(id=tid, sym='NQ', side=1, opening=True, entry_time=R.hm(ENTRY_MIN), first_seen=R.hm(now_min), price_at_signal=round(px, 2), risk_pts=round(dist, 2), stop=round(px - dist, 2), units=vol / 100, volume=vol, push_bp=p['push_bp'], night_bp=p['night_bp'], forecast=p['forecast'], size_note=note or 'as big as the core')
    if not place: rec['status'] = 'would_open'; state['trades'][tid] = rec; R.event(dict(kind='would_open', **rec)); say('would buy one more'); return 1
    p['answer'] = 'sent'; state['opening'] = p; state['trades'][tid] = dict(rec, status='gave_up', reason='sent, no answer yet'); R.keep(state)
    try: r = c.market(sym['id'], 'BUY', vol, label=B.RULE_LABEL, comment=tid, rel_stop=R.rel_stop(dist, inf['digits']))
    except Exception as e:
        r, why = R.recover_order(c, sym, dict(side=1), vol, tid, px - dist, inf, e)
        if r is None: rec.update(status='gave_up', reason=why[:300]); state['trades'][tid] = rec; R.event(dict(kind='rejected', **rec)); say('order refused'); return 1
        rec['order_note'] = why[:300]
    if not r.get('position'): rec.update(status='gave_up', reason=f"order {r.get('type')} with no position"); state['trades'][tid] = rec; R.event(dict(kind='rejected', **rec)); say('order refused'); return 1
    rec.update(status='open', position=r['position'], opened_at=R.hm(now_min))
    if r.get('fill'): rec.update(fill=r['fill'], slip_pts=round(r['fill'] - px, 2))
    state['trades'][tid] = rec; R.event(dict(kind='open', **rec)); say('bought one more'); return 1

def adopt(c, state, now_min):
    """An order whose answer got lost may have filled after all: the ticket is ours, with its stop, until 09:40."""
    import rules as R
    for v in state.get('trades', {}).values():
        if v.get('opening') and v.get('status') == 'gave_up':
            q = next((q for q in c.positions() if q.get('comment') == v['id']), None)
            if q is not None and R.with_stop(c, q, v.get('stop')): v.update(status='open', position=q['id'], opened_at=R.hm(now_min), order_note='adopted a late fill'); R.event(dict(kind='open', **v))
def give_way(c, state, now_min, place, why='a short rule ticket goes in: one direction at a time'):
    """Before a short rule ticket is sent: the extra long ticket goes. Returns the number of tickets closed."""
    import rules as R
    n = 0
    for k, v in state.get('trades', {}).items():
        if not v.get('opening') or v.get('side') != 1: continue
        if v.get('status') in ('open', 'close_failed'): R.close_one(c, k, v, {q['id']: q for q in c.positions()}, now_min, why); n += 1
        elif v.get('status') == 'would_open': v.update(status='would_closed', closed_at=R.hm(now_min), close_reason=why); R.event(dict(kind='would_close', id=k, reason=why)); n += 1
    return n
def finish(c, state, syms, now_min, place):
    """09:40: the extra ticket out, or the core back in. Returns the number of changes (tried again every check until it is done)."""
    import bot as B, rules as R
    n = 0; why = 'the opening is over (09:40)'
    for k in [k for k in is_open(state) if k != 'aside']: R.close_one(c, k, state['trades'][k], {q['id']: q for q in c.positions()}, now_min, why); n += 1
    for v in state.get('trades', {}).values():
        if v.get('opening') and v.get('status') == 'would_open': v.update(status='would_closed', closed_at=R.hm(now_min), close_reason=why); R.event(dict(kind='would_close', id=v['id'], reason=why)); n += 1
    if aside(state):
        p = state['opening']
        if place and not state.get('core_off'):                                                   # killed between the order and the note of it: what is missing is what has to come back
            here = core_volume(c, syms['NQ']['id']); gone = p.get('core_volume', 0) - here
            if gone > 0: state['core_off'] = dict(volume=gone, kept=here, since=R.hm(ENTRY_MIN), by=['opening'])
        p['aside'] = False; R.keep(state); R.event(dict(kind='opening_over', core_off=state.get('core_off'))); n += 1
    if n: n += R.core_sync(c, state, syms, now_min, place)
    return n
