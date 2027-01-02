"""Argon's four intraday rules on the prop account (The5ers, cTrader), minute by minute through the New York session.

Signals: the EXACT official book code, through the same machinery as the Capital.com demo mirror (mirror/intraday.py:
Yahoo's delayed 1-minute futures bars, extended to the last finished minute with the broker's real-time CFD bars shifted
by the measured futures-minus-CFD gap). Only the broker side is new: bars and orders go to cTrader (prop/ctrader.py).

Sizing: each rule trade risks K of equity (prop/bot.py SIZES: 0.9% in the steps, 0.7% funded) x the
same throttle / lock-in / Step 2 multiplier as the daily legs, so units = risk x equity / the trade's risk in points
(1 CFD unit = $1 a point). No AI-desk multiplier. Trades whose stop is within 3 spreads of the price are skipped.
Each order goes out with its stop attached (relative stop, so it exists on the server from the first moment).
Safety, in order, every minute:
  - the daily bot's guard (prop/bot.py): today's loss >= 4% of the start balance or equity under 90% (the firm's floor) -> close everything;
  - no new trade first seen more than LATE_MAX_MIN after its signal, or once price has moved SLIP_MAX_R of the risk -
    except quantlab's tested 1-minute-late entry, taken at the late price with Argon's stop (batch 105: skipping the
    run-ups cost ~$60-70 of half-edge net per campaign in both eras; they are the strongest breakouts);
  - stop must be on the right side of the price; total open notional <= RULE_EXPO_MAX x equity (a trade that would pass
    it is shrunk to fit, batch 107; skipped only if under a tenth of its size); hedging accounts only
    (a short rule trade must never net against the core's long);
  - no order inside the news windows (The5ers High Stakes forbids executing orders 2 min either side of high-impact
    news): 09:58-10:02 and 13:58-14:02 New York every day - entries wait (the lateness rules still apply), exits wait;
  - every rule position is closed from 15:56 New York (rules never hold overnight), then the daily legs are re-set
    (prop/bot.py trade) so the 15:50 job has nothing left to do.
Usage: python prop/rules.py loop --until 16:05 [--dry]     (--dry: everything except orders)"""
import os, sys, json, time, traceback, datetime as dt, importlib.util
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'engine'))
NY = ZoneInfo('America/New_York')
import keepsafe as KEEP                                 # the saved files, twice and never raising (2 Jan 2027)
import closing as CLO                                   # the closing ticket, only once funded (batches 231 / 235 / 237; Dru's OK 25 Dec 16:22)
import opening as OPN                                   # the opening ticket once funded (batches 238 / 240), OFF until Dru says so
_spec = importlib.util.spec_from_file_location('mirror_intraday', os.path.join(ROOT, 'mirror', 'intraday.py'))
MI = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(MI)          # signal machinery only; its broker code is unused
MI.KEEP_DAYS = 300                                      # 12 Dec (mirror/speedtest.json): 270 days of history gave identical trades on
MI.PARALLEL_YAHOO = True                                # 17/17 past days and cut the book run 11.7s -> 5.0s; 300 for headroom. Prop bot only.

FAST = os.environ.get('PROP_FAST', '1') == '1'          # 22 Dec (b141, Dru's OK): prop/fastbook.py - today's trades only, ~1 s instead of
                                                        # ~14; gated every morning against the full book, falls back to it on any doubt
NOISE_TREND = True                                      # batches 144 + 146: the noise-trend rule instead of the noise band. Dru's OK 22 Dec 18:07 ("swap it")
EARLY_ENTRY = True                                      # batch 118: act on a rule trade as soon as its entry minute STARTS (its
                                                        # signal uses finished bars only) instead of ~80 s later. b118: +$34-58 net.
ENTRY_WAIT_MIN = 0 if EARLY_ENTRY else 1                # batch 90: entering 1 minute late (as `delay1`) was the tested live case
WAIT_STRATS = {'quantlab'}                              # batch 93: only quantlab waits; the other rules enter as soon as seen
RULES_VXN = (0.5, 1.5)                                  # batch 96: rule risk x clip(VXN / its 1-year median = 1 / core w); top 2 -> 1.5 (b117)
def vxn_mult(w): return min(RULES_VXN[1], max(RULES_VXN[0], 1.0 / max(w, 1e-6)))
MIN_STOP_SPREADS = 3                                    # skip a trade whose stop is closer than 3 spreads (the open is wide)
LATE_MAX_MIN = MI.LATE_MAX_MIN; SLIP_MAX_R = MI.SLIP_MAX_R; EOD_MIN = MI.EOD_MIN
FLAT_CORE_STRATS = {'noiseband', 'atrband', 'quantlab', 'expiry', 'noisetrend'}   # batches 110-111: the core steps aside while ANY rule is short the Nasdaq
FLAT_CORE_SYMS = ('NQ', 'ES')                           # batch 117: ... or the S&P (The5ers bans opposing positions on highly correlated markets)
TARGET_FLAT = True                                      # batch 119: in Steps 1-2, close EVERYTHING the minute equity reaches the
TARGET_OVER = 0.0005                                    # target + 0.05% and the step has (or today makes) its 3 profitable days
FUNDED_LOCK = True                                      # once funded the same at +10% in total (b131, b161, b191: worth +12 to +17% a year; every funded result since b131 assumes it)
FOMC_TRIM_MIN = 13 * 60 + 55                            # batch 119: the pre-FOMC leg is sold at 13:55, clear of the 13:58 news ban
MAX_OPEN_NQ = 2                                         # batch 117: at most 2 Nasdaq rule tickets open at once (The5ers' 'bulk trading')
RULE_EXPO_MAX = 8.0                                     # all open notional (core + crypto + rules) <= 8x equity
QL_NIGHT_MAX = dict(step1=2.5, step2=2.5, funded=0)     # batches 204-206: QuantLab trades only when its opening candle (09:30-09:34) closes beyond the overnight high (long) or
                                                        # low (short), 18:00-09:29 New York, on the broker's own bars: one day in five, most of its profit. One ticket holds at most
                                                        # this x equity (its narrow stop asks for 4-6x and squeezes the noise trend out of the 8x cap); 0 = none in that stage
QL_EXPO_MAX = dict(step1=0, step2=0, funded=0)          # ... the same limit on all other days: none. (QL_NIGHT_MAX = None: no difference between days, QL_EXPO_MAX holds for all)
NT_NIGHT = 0.0                                          # batches 214, 257, 258, 270 and 271, switched on with Dru's OK: a noise-trend ticket AGAINST the night's side (pointing away from the half of the
                                                        # overnight range the opening candle closed in) gets this share of its size: 0 = none, 0.5 = half, None = off. One ticket in four: -0.12R each in 2021-26, the
                                                        # others +0.37R; +13 / +35% for one account in 2015-20 / 2021-26. Missed one check: with the range since 04:00 instead of 18:00 it cost money in 2015-20
NIGHT_MIN_BARS = 600                                    # of 930 minutes; fewer = the range is not known = not a breakout day
NEWS = ((9 * 60 + 43, 9 * 60 + 47), (9 * 60 + 58, 10 * 60 + 2), (13 * 60 + 58, 14 * 60 + 2))   # 09:45 flash PMIs added 10 Dec (Gemini)
NAMES = {'NQ': ('NAS100', 'US100', 'USTEC', 'NDX100', 'USTECH100'), 'ES': ('SP500', 'US500', 'SPX500', 'US500CASH', 'USA500')}
EPIC = {'NQ': 'US100', 'ES': 'US500'}                   # the mirror's names for the two markets (its feed code keys on them)
STATE = os.path.join(HERE, 'rules_state.json'); LOG = os.path.join(HERE, 'rules_log.jsonl')

def norm(s): return ''.join(ch for ch in s.upper() if ch.isalnum())
def rule_symbols(syms):
    by = {norm(k): (k, v) for k, v in syms.items()}; out = {}
    for fut, names in NAMES.items():
        hit = next((by[n] for n in names if n in by), None)
        if hit: out[fut] = dict(name=hit[0], id=hit[1])
    return out
def in_news(m): return any(a <= m <= b for a, b in NEWS)
def fomc_day(d):
    import calendar_us
    return d.isoformat() in set(calendar_us.FOMC)                       # batch 91: no rule trades on Fed decision days
def hm(m): return MI.hm(m)

def load_state(day):
    s = KEEP.load(STATE)                                                         # 2 Jan (failure drill): the newest copy that can be read
    if s is None: s = {}; event(dict(kind='error', error='rules_state.json cannot be read, nor can its second copy: the tickets are taken from the account itself'))
    if s.get('date') != day.isoformat():
        s = dict(date=day.isoformat(), done=False, trades={}, carried=[v for v in s.get('trades', {}).values() if v.get('status') in ('open', 'close_failed')])
    return s
def save_state(s): return KEEP.save(STATE, s)
_LIVE = {}                                              # set by loop() when orders are real: keep() then writes the state after every order
def keep(state):
    """The state as it is right now, on disk: a program that dies between an order and the end of its minute must find the order again (25 Dec)."""
    if _LIVE.get('on'):
        try: save_state(state)
        except Exception as e: print('state not saved:', str(e)[:120])
def event(rec):
    rec = {'at': dt.datetime.now(NY).strftime('%Y-%m-%d %H:%M:%S'), **{k: v for k, v in rec.items() if k != 'at'}}
    KEEP.add(LOG, json.dumps(rec, default=str))
    print('EVENT', json.dumps(rec, default=str))
    try: import bot as B; B.note_event(rec)               # 17 Dec: the widget feed carries the latest events, so they are
    except Exception: pass                                # visible while the job runs, not only after it

SLOW_BOOK_S = 20                                     # a book slower than this gets a fresh cTrader connection after it

class Session:
    """ONE cTrader connection for the whole loop (Gemini audit: a fresh login ~4 times a minute risks
    REQUEST_FREQUENCY_EXCEEDED). Callable like connect_from_env; drop() forces a clean reconnect next time."""
    persistent = True
    def __init__(self, factory): self.factory = factory; self.c = None
    def __call__(self):
        if self.c is None: self.c = self.factory()
        return self.c
    def ping(self):
        if self.c is not None:
            try: self.c.ping()
            except Exception: self.drop()
    def drop(self):
        if self.c is not None:
            try: self.c.close()
            except Exception: pass
        self.c = None

def _done(connect, c):
    if not getattr(connect, 'persistent', False): c.close()

def ct_bars(connect, ids, epic, day, upto):
    """The mirror's cfd_bars(), from cTrader: finished 1-minute bars from 08:00 New York, {start: (o, h, l, c)}."""
    if epic not in ids: return {}
    a = dt.datetime.combine(day, dt.time(8, 0), NY).timestamp()
    c = connect()
    try: bars = c.trendbars(ids[epic], a * 1000, upto * 1000)
    finally: _done(connect, c)
    _BARS[epic] = {t: (o, h, l, cl) for t, o, h, l, cl in bars if t + 60 <= upto}; return _BARS[epic]
_BARS = {}                                              # the last answer, so the opening candle needs no request of its own at 09:35

def night_bounds(day):
    """(18:00 the evening before, 09:30, 09:35) New York, as epoch seconds."""
    at = lambda d, h, m: int(dt.datetime.combine(d, dt.time(h, m), NY).timestamp()); return at(day - dt.timedelta(days=1), 18, 0), at(day, 9, 30), at(day, 9, 35)

def night_fetch(connect, state, ids, day):
    """The overnight range on the broker's own Nasdaq bars, once per day (asked for again next minute if it is not there). Never raises."""
    n = state.get('night') or {}
    if (QL_NIGHT_MAX is None and NT_NIGHT is None) or (n.get('day') == day.isoformat() and n.get('bars', 0) >= NIGHT_MIN_BARS) or EPIC['NQ'] not in ids: return
    a, b, _ = night_bounds(day)
    try:
        c = connect()
        try: bars = [x for x in c.trendbars(ids[EPIC['NQ']], a * 1000, b * 1000) if a <= x[0] < b]
        finally: _done(connect, c)
        state['night'] = dict(day=day.isoformat(), bars=len(bars), **(dict(hi=max(x[2] for x in bars), lo=min(x[3] for x in bars)) if bars else {})); event(dict(kind='night', **state['night']))
    except Exception as e: event(dict(kind='night', ok=False, why=f'{type(e).__name__}: {e}'[:200]))

def night_break(state, trades, day):
    """Did QuantLab's opening candle close beyond the overnight range on its trade's side? True / False / None = not known. Decided once, at the signal."""
    n = state.get('night') or {}; n = n if n.get('day') == day.isoformat() else {}; q = next((t for t in trades if t.get('strategy') == 'quantlab'), None)
    if q is None: return None
    if n.get('side') == q['side'] and n.get('out') is not None: return n['out']
    x = _BARS.get(EPIC['NQ'], {}).get(night_bounds(day)[2] - 60); out = None                                  # the 09:34 bar
    if x is not None and n.get('bars', 0) >= NIGHT_MIN_BARS: out = bool(x[3] > n['hi'] if q['side'] == 1 else x[3] < n['lo'])
    new = dict(n, day=day.isoformat(), side=q['side'], close=x[3] if x else None, out=out)
    if new != n: state['night'] = new; event(dict(kind='night', signal=q['id'], **new))                    # (once, not every minute)
    return out

def night_side(state, day):
    """Which half of the overnight range did the opening candle (09:30-09:34) close in? 1 = the upper, -1 = the lower, 0 = its exact middle, None = not known. Kept once seen."""
    n = state.get('night') or {}
    if n.get('day') != day.isoformat() or n.get('bars', 0) < NIGHT_MIN_BARS: return None
    if n.get('close') is None:
        x = _BARS.get(EPIC['NQ'], {}).get(night_bounds(day)[2] - 60)                                             # the 09:34 bar
        if x is None: return None
        state['night'] = n = dict(n, close=x[3])
    mid = (n['hi'] + n['lo']) / 2; k = (n['close'] > mid) - (n['close'] < mid)
    if n.get('half') != k: state['night'] = dict(n, half=k); event(dict(kind='night_side', half=k, close=n['close'], mid=round(mid, 2)))    # (once a day)
    return k

def nt_limit(state, day):
    """{side: share of its size a noise-trend ticket gets today}. Not known = as always, like the simulator."""
    if NT_NIGHT is None: return {}
    k = night_side(state, day); return {-k: NT_NIGHT} if k else {}

def rel_stop(dist, digits):
    """Stop distance in cTrader's 1/100000 units, rounded OUT to the symbol's price step (never tighter than asked)."""
    import math
    step = 10 ** (5 - digits); return int(math.ceil(dist * 1e5 / step)) * step

ENTRY_TRIES = 3
def is_lost(err): return isinstance(err, OSError) or any(k in str(err).lower() for k in ('no answer', 'connection', 'timed out', 'broken pipe'))     # we do not know whether the server did it
def core_in(c, syms, pos=None):
    """Is a long core on the account right now? (25 Dec: the state file can be wrong after a lost answer, the account cannot.)"""
    import bot as B
    return any(p['symbol'] == syms['NQ']['id'] and B.is_core(p) and p['side'] == 'BUY' for p in (c.positions() if pos is None else pos))

def recover_order(c, sym, t, vol, tid, stop_cash, inf, err, label=None):
    """17 Dec (the first live day's 09:35 entry was not placed). After a failed entry order: (1) if our position exists
    anyway (the answer was lost), adopt it; (2) on a lost answer with no position, give up (never risk a double); (3) on a
    server rejection, one retry with no attached stop, then the stop is set as a price; if that fails the position is
    closed at once. Returns (market()-like dict or None, note)."""
    import bot as B
    msg = str(err); label = label or B.RULE_LABEL
    try: mine = [p for p in c.positions() if p.get('comment') == tid and p['symbol'] == sym['id']]
    except Exception: mine = []
    if mine: return dict(position=mine[0]['id'], fill=mine[0].get('price')), f'adopted our position after: {msg}'
    if is_lost(err): return None, msg or type(err).__name__      # 17 Dec review: a socket timeout is a lost answer too (it raises TimeoutError,
                                                         # not 'no answer') - the next minute adopts a late fill or tries again
    side = 'BUY' if t['side'] == 1 else 'SELL'
    try: r = c.market(sym['id'], side, vol, label=label, comment=tid, rel_stop=None)
    except Exception as e2:
        note = f'{msg} | retry with no attached stop: {e2 or type(e2).__name__}'
        if not is_lost(e2): return None, note
        try: mine = [p for p in c.positions() if p.get('comment') == tid and p['symbol'] == sym['id']]             # 25 Dec: this answer can get lost as well
        except Exception: mine = []
        if not mine: return None, note + ' (no answer: it may still fill)'
        r = dict(position=mine[0]['id'], fill=mine[0].get('price'))
    px = round(stop_cash, inf.get('digits', 2))
    try: c.set_stop(r['position'], px)
    except Exception as e3:
        try: c.close_position(r['position'], vol)
        except Exception as e4: return r, f'{msg} | retried OK but the stop failed ({e3}) and so did the close ({e4})'
        return None, f'{msg} | retried OK but the stop failed ({e3}): closed at once'
    return r, f'{msg} | placed with no attached stop, stop then set at {px}'

def with_stop(c, p, price, digits=2):
    """An adopted position must have a stop on the server like every other: set it if there is none; close it at once if that fails. -> is it (still) there?"""
    if p.get('sl') or price is None: return True
    try: c.set_stop(p['id'], round(price, digits)); return True
    except Exception as e:
        event(dict(kind='error', error=f"adopted position without a stop, and none could be set ({e}): closed"[:300])); c.close_position(p['id'], p['volume']); return False
def reconcile(c, trades, state, now_min, info, equity, risk, syms, sinfo, place=True, ql_max=None, ql_why='QuantLab is off in this stage (b186)', nt_x=None, share=1.0, ql_wait=False):
    """One pass: open new rule trades, close finished ones, notice server-side stop-outs. Returns the number of changes."""
    import bot as B
    if ql_max is None: ql_max = QL_EXPO_MAX['step1']
    ql_max *= B.SIZE_ALL * share; expo_max = RULE_EXPO_MAX * B.SIZE_ALL * share  # batch 225: the caps shrink with the sizes, so that every ticket keeps its share (share: 50K to 200K, B.limits)
    changed = 0; offs = {s: (info['feeds'].get(s) or {}).get('offset') for s in EPIC}; news = in_news(now_min)
    pos = c.positions(); live = {p['id']: p for p in pos}; stale = False         # stale: a ticket was closed in this pass, `pos` still lists it
    if place and any(B.is_flow(p) for p in pos):                                 # the net under prop/flows.py: a currency ticket that is over is closed here too
        try: import flows as FL; n_ = FL.sweep(c, pos=pos); n_ and event(dict(kind='error', error=f'{n_} currency ticket(s) left over, closed'))
        except Exception as e: event(dict(kind='error', error=f'currency ticket not closed: {e}'[:200]))
    for tid, v in state['trades'].items():                                       # stopped out on the server (or closed elsewhere)?
        if v.get('status') == 'open' and v.get('position') not in live:
            v.update(status='closed', closed_at=hm(now_min), close_reason='stop hit on the server (or closed elsewhere)'); changed += 1; event(dict(kind='gone', id=tid))
        elif v.get('status') == 'close_failed':                                  # 16 Dec review: a failed close is retried every
            if v.get('position') not in live:                                    # minute (5 tries), not left until 15:56
                v.update(status='closed', closed_at=hm(now_min), close_reason=(v.get('close_reason') or '') + '; gone on recheck'); changed += 1
            elif place and not news and v.get('close_tries', 0) < 5:
                v['close_tries'] = v.get('close_tries', 0) + 1; close_one(c, tid, v, live, now_min, 'retry of a failed close'); changed += 1; stale = True
    seen = {t['id'] for t in trades}
    for tid, v in state['trades'].items():                                       # vanished from the official book (data revision)
        if v.get('closing') or v.get('opening'): continue                        # these two are not in the book (prop/closing.py, prop/opening.py): out at 16:00 / 09:40
        if v.get('status') == 'open' and tid not in seen:
            v['vanished'] = v.get('vanished', 0) + 1
            if v['vanished'] >= 2 and place and not news: close_one(c, tid, v, live, now_min, 'signal vanished from the book'); changed += 1; stale = True
        if v.get('status') == 'would_open' and tid not in seen:
            v['vanished'] = v.get('vanished', 0) + 1
            if v['vanished'] >= 2: v.update(status='would_closed', closed_at=hm(now_min), close_reason='signal vanished from the book'); changed += 1
    for t in sorted(trades, key=lambda x: x['entry_min']):
        tid = t['id']; v = state['trades'].get(tid); sym = syms.get(t['sym'])
        if v and v.get('status') == 'open':
            v['vanished'] = 0
            if t['state'] == 'closed' and place and not news:
                close_one(c, tid, v, live, now_min, f"Argon exited {hm(t['exit_min'])} at {t['exit']:.2f}"); changed += 1; stale = True
                if v.get('exit_fill') and v.get('offset') is not None:           # 16 Dec: exit slippage vs Argon's exit (CFD terms)
                    v['exit_slip_pts'] = round(t['side'] * (t['exit'] - v['offset'] - v['exit_fill']), 2)
            continue
        if v and v.get('status') == 'would_open' and t['state'] == 'closed':     # 15 Dec review: a dry trade ends when Argon's does,
            v.update(status='would_closed', closed_at=hm(now_min), close_reason=f"Argon exited {hm(t['exit_min'])} at {t['exit']:.2f}")   # or it
            event(dict(kind='would_close', id=tid, reason=v['close_reason'])); changed += 1; continue   # blocked every later trade
        if v and place and v.get('status') == 'rejected' and sym is not None:    # 17 Dec review: after a lost answer the first
            late_fill = [p for p in pos if p.get('comment') == tid and p['symbol'] == sym['id']]   # order may fill later: adopt it
            if late_fill and not with_stop(c, late_fill[0], v.get('stop_cash'), sinfo[sym['id']].get('digits', 2)): v['tries'] = ENTRY_TRIES; pos = c.positions(); continue
            if late_fill:                                                        # (any try, any lateness) - never send a double
                v.update(status='open', position=late_fill[0]['id'], opened_at=hm(now_min), order_note='adopted a late fill of an earlier order')
                v.pop('reason', None); changed += 1; event(dict(kind='open', **v)); continue
        if v and not (place and v.get('status') == 'rejected' and v.get('tries', 1) < ENTRY_TRIES): continue   # 17 Dec: a rejected
        rec = dict(id=tid, sym=t['sym'], side=t['side'], entry_time=hm(t['entry_min']), entry=round(t['entry'], 2), stop=round(t['stop'], 2),   # entry is
                   risk_pts=round(t['risk_pts'], 2), first_seen=(v or {}).get('first_seen', hm(now_min)), tries=(v or {}).get('tries', 0) + 1)   # tried again
        def done(status, why=None, kind='skip'):
            rec.update(status=status, **({'reason': why} if why else {})); state['trades'][tid] = rec; keep(state); event(dict(kind=kind, **rec))
        there = [p for p in pos if p.get('comment') == tid and sym is not None and p['symbol'] == sym['id']] if v is None and place else []
        if there:                                                                # 25 Dec: on the account but not in the file (the program died right after its order and was started again): ours, not a new one
            off = offs.get(t['sym']); sc = None if off is None else round(t['stop'] - off, 2); rec.update(offset=off, stop_cash=sc, volume=there[0]['volume'], position=there[0]['id'], opened_at=hm(now_min), order_note='found on the account after a restart')
            if t['side'] == -1 and t['sym'] in FLAT_CORE_SYMS and t.get('strategy') in FLAT_CORE_STRATS: rec['flat_core'] = True
            if with_stop(c, there[0], sc, sinfo[sym['id']].get('digits', 2)): done('open', None, 'open')
            else: done('gave_up', 'found on the account without a stop, closed'); pos = c.positions()
            changed += 1; continue
        if t['state'] == 'closed': done('missed', 'entered and exited between two checks', 'missed'); changed += 1; continue
        if sym is None: done('skipped', f"no {t['sym']} symbol on this account"); changed += 1; continue
        if t.get('strategy') == 'quantlab' and ql_wait and now_min <= t['entry_min']: continue      # the overnight range is not there yet: one more minute (b105: a minute late is as good), then the answer stands
        if t.get('strategy') == 'quantlab' and not ql_max: done('skipped', ql_why); changed += 1; continue
        share = (nt_x or {}).get(t['side'], 1) if t.get('strategy') == 'noisetrend' else 1
        if not share: done('skipped', "against the night's side: the opening candle closed in the other half of the overnight range (b214)"); changed += 1; continue
        late = now_min - t['entry_min']
        if late < ENTRY_WAIT_MIN and t.get('strategy') in WAIT_STRATS: continue  # batches 90/93: quantlab enters from the next minute
        if late > LATE_MAX_MIN: done('skipped', f'first seen {late} min after entry (max {LATE_MAX_MIN})'); changed += 1; continue
        if news or offs.get(t['sym']) is None: continue                         # wait (news window / no gap measured yet); lateness still applies
        off = offs[t['sym']]; inf = sinfo[sym['id']]
        bid, ask = c.quote(sym['id']); px = (bid + ask) / 2
        entry_cash = t['entry'] - off; stop_cash = t['stop'] - off
        fill_ref = ask if t['side'] == 1 else bid; dist = (fill_ref - stop_cash) * t['side']
        units = risk * share * equity / max(t['risk_pts'], dist); vol, note = B.to_volume(units, inf)   # batch 117: size off the REAL stop distance -
        if dist > t['risk_pts']: note = (note + '; ' if note else '') + f'sized off the {dist:.1f}-point stop, not {t["risk_pts"]:.1f}'   # a stop-out never costs > 1R
        if share != 1: note = (note + '; ' if note else '') + f"x{share:g}: against the night's side (b214)"
        rec.update(offset=off, entry_cash=round(entry_cash, 2), stop_cash=round(stop_cash, 2), units=round(units, 4), volume=vol, price_at_signal=round(px, 2), size_note=note)
        moved = (px - entry_cash) * t['side'] / t['risk_pts']; why = None; spread = ask - bid
        if vol <= 0: why = f'size {units:.4f} units under the minimum'
        elif abs(px - stop_cash) < MIN_STOP_SPREADS * spread: why = f'stop only {abs(px - stop_cash):.1f} points away with a {spread:.1f}-point spread'
        elif moved > SLIP_MAX_R and not (t.get('strategy') in WAIT_STRATS and late <= ENTRY_WAIT_MIN + 1):
            why = f'price already {moved:.2f}R past the entry'      # batch 105: quantlab's 1-minute-late entry is taken whatever the run-up
        elif (t['side'] == 1 and stop_cash >= bid) or (t['side'] == -1 and stop_cash <= ask): why = 'price already beyond the stop'
        else:
            if stale: pos = c.positions(); stale = False                        # 23 Dec: a ticket closed a moment ago must not eat the new one's room
            act = ('open',) if place else ('open', 'would_open')
            mine = [v for v in state['trades'].values() if v.get('status') in act and v.get('sym') in ('NQ', 'ES')]
            if any(v.get('status') == 'rejected' and v.get('lost_min') == now_min and v.get('sym') in ('NQ', 'ES') and v['side'] != t['side'] for v in state['trades'].values()): continue      # 25 Dec: an order the other way whose answer got lost this minute may still fill
            if any(v['side'] != t['side'] for v in mine): why = 'an opposite Nasdaq/S&P rule trade is open (The5ers: no opposing positions)'   # b117
            elif any(B.is_rule(p) and not B.is_flow(p) and p['symbol'] in {syms[k]['id'] for k in FLAT_CORE_SYMS if syms.get(k)} and (p['side'] == 'BUY') != (t['side'] == 1) for p in pos):
                if late < LATE_MAX_MIN: continue                              # 25 Dec: on its way out (its closing failed a moment ago): look again next minute
                why = 'an opposite rule ticket could not be closed yet (The5ers: no opposing positions)'
            elif t['sym'] == 'NQ' and sum(v['sym'] == 'NQ' for v in mine) >= MAX_OPEN_NQ: why = f'{MAX_OPEN_NQ} Nasdaq rule trades already open (bulk-trading cap)'
            if not why and t['sym'] in FLAT_CORE_SYMS:                      # 17 Dec: a hand-placed Nasdaq/S&P trade the other way is
                ids_ = {syms[k]['id'] for k in FLAT_CORE_SYMS if syms.get(k)}   # never closed by the bot - so the rule trade waits
                if any(not B.is_mine(p) and p['symbol'] in ids_ and (p['side'] == 'BUY') != (t['side'] == 1) for p in pos):
                    why = 'a hand-placed Nasdaq/S&P trade is open the other way (The5ers: no opposing positions)'
            fc = t['side'] == -1 and t['sym'] in FLAT_CORE_SYMS and t.get('strategy') in FLAT_CORE_STRATS
            nq = syms.get('NQ'); notional = 0.0
            for p in pos:
                if B.is_flow(p): continue
                if fc and nq and p['symbol'] == nq['id'] and B.is_core(p) and p['side'] == 'BUY': continue   # the core goes out for this short
                try: q = c.quote(p['symbol']); notional += p['volume'] / 100 * (q[0] + q[1]) / 2
                except Exception: notional += p['volume'] / 100 * p['price']
            room = expo_max * equity - notional                              # batch 107: shrink to fit the cap, don't skip -
            capx = f'{expo_max:g}x exposure cap'                         # (and QuantLab its own, smaller one: b169)
            if t.get('strategy') == 'quantlab' and ql_max * equity < room: room = ql_max * equity; capx = f'{ql_max:g}x limit for a QuantLab ticket'
            if not why and vol / 100 * px > room:                                          # skipping cost ~$310 a campaign on the middle setup
                fit, _ = B.to_volume(max(0.0, room) / px, inf)
                if fit >= 0.1 * vol and fit > 0: rec.update(volume=fit, size_note=f'shrunk {vol / 100} -> {fit / 100} units to fit the {capx}'); vol = fit
                else: why = f'exposure cap ({expo_max:g}x equity)'
            if not why and fc and place and core_in(c, syms):                 # core out FIRST (never long and short together) -
                changed += core_out(c, state, syms, now_min, place, [tid]); pos = c.positions()   # but only once the short will go
                if core_in(c, syms, pos): why = 'the core could not be stepped out first'
        if why: done('skipped', why); changed += 1; continue
        if t['side'] == -1 and t['sym'] in FLAT_CORE_SYMS and t.get('strategy') in FLAT_CORE_STRATS: rec['flat_core'] = True
        if not place: done('would_open', None, 'would_open'); changed += 1; continue
        try:
            r = c.market(sym['id'], 'BUY' if t['side'] == 1 else 'SELL', vol, label=B.RULE_LABEL, comment=tid, rel_stop=rel_stop(dist, inf['digits']))
        except Exception as e:
            r, note = recover_order(c, sym, t, vol, tid, stop_cash, inf, e)
            if r is None: rec['lost_min'] = now_min if is_lost(e) or is_lost(note) else None; done('rejected', note[:300], 'rejected'); changed += 1; continue
            rec['order_note'] = note[:300]
        if not r.get('position'):                                                # cancelled / expired: no position to manage
            done('rejected', f"order {r.get('type')} with no position", 'rejected'); changed += 1; continue
        rec.update(status='open', position=r['position'], opened_at=hm(now_min), late_min=late); state['trades'][tid] = rec; keep(state); changed += 1
        if r.get('fill'):                                                        # 16 Dec: slippage log - fill vs Argon's price (CFD terms)
            rec.update(fill=r['fill'], slip_pts=round(t['side'] * (r['fill'] - entry_cash), 2), slip_R=round(t['side'] * (r['fill'] - entry_cash) / t['risk_pts'], 3))
        pos = c.positions(); event(dict(kind='open', **rec))
    if not news: changed += core_sync(c, state, syms, now_min, place)
    return changed

class StillOpen(Exception):
    """Everything has to go and something would not close: the loop comes back next minute over a new line, as often as it takes."""
def flat_at_target(c, state, bst, now_min, place, eq):
    """Batch 119: in Steps 1-2, the first minute equity >= start x (1 + target + 0.05%) and the step has its 3 profitable
    days (or today makes the 3rd), close every position and stop - the step is passed. +$23-32 half-edge net a campaign,
    funded within 3 months 12% -> 16% (2015-20) and 18% -> 25% (2021-26). FUNDED_LOCK: once funded the same at +10% since the
    level began, counting what was paid out from it (state.json level_paid, kept by reset-cycle)."""
    import bot as B
    ph = B.phase_of(bst)
    fun = FUNDED_LOCK and ph == 'funded'
    if not (ph in B.TARGET or fun) or in_news(now_min) or state.get('target_flat'): return False
    start = bst['start_balance']; paid = float(bst.get('level_paid') or 0) if fun else 0.0; again = bool(state.get('flatten'))              # begun last minute, something would not close: go on whatever the price did since
    if not again and eq + paid < start * (1 + (B.SCALE_AT if fun else B.TARGET[ph]) + TARGET_OVER): return False
    booked = len(bst.get('prof_days', [])) if bst.get('prof_phase') == ph else 0
    bal0 = bst.get('day', {}).get(dt.datetime.now(B.SERVER).date().isoformat(), {}).get('bal0')
    if not again and not (booked >= B.MIN_PROF_DAYS or (booked == B.MIN_PROF_DAYS - 1 and bal0 is not None and eq - bal0 >= B.PROF_DAY * start)): return False
    if place and not again:                                                       # 2 Jan (failure drill): one wrong answer from the broker must not end the step: asked twice, as in the guard
        time.sleep(1); eq = c.equity()[0]
        if eq + paid < start * (1 + (B.SCALE_AT if fun else B.TARGET[ph]) + TARGET_OVER): return False
    pos = c.positions(); rec = dict(kind='target_flat' if place else 'would_target_flat', phase=ph, equity=round(eq, 2), positions=len(pos), booked_days=booked)
    if place:
        B.close_all(c, pos, f'{ph} target reached', rec)
        if rec.get('left'): state['flatten'] = f'{ph} target reached'; raise StillOpen(f"target reached, but {len(rec['left'])} position(s) still open: again in a minute")
    state['target_flat'] = rec; state.pop('flatten', None)
    if place:
        for v in state['trades'].values():
            if v.get('status') == 'open': v.update(status='closed', closed_at=hm(now_min), close_reason='target reached: everything flat')
        state['core_off'] = None
        KEEP.add(B.STOP, f'{ph} target reached {dt.datetime.now(NY):%Y-%m-%d %H:%M} NY at equity {eq:.2f}: flat and stopped. '
                 + ('The account owner asks The5ers for the next level; once it is there: reset-cycle, then delete this file.' if fun else 'Check The5ers moved the account on, then reset-cycle / new account before deleting this file.'))
    event(rec); return place

def trim_extra(c, state, bst, key, tag, now_min, place):
    """Batch 119: sell an extra core leg bought at yesterday's close by prop/bot.py - the pre-FOMC leg at 13:55 on the Fed
    day ('fomc_extra'), the 3rd-Friday leg at Friday's open ('f3_extra'). Only on its day; never touches rule trades."""
    import bot as B
    fx = bst.get(key) or {}; state[f'{tag}_trimmed'] = True
    if fx.get('day') != dt.datetime.now(NY).date().isoformat() or not fx.get('volume'): return
    sym = (_CACHE.get('syms') or {}).get('NQ') or rule_symbols(c.symbols()).get('NQ')
    rec = dict(kind=f'{tag}_trim' if place else f'would_{tag}_trim', volume=fx['volume']); rec['legs'] = []
    pos = B.own_positions(c); cur = B.net_volume(pos, sym['id'])
    B.set_leg(c, 'core', sym, max(0, cur - fx['volume']), pos, 'trade' if place else 'dry', rec)
    if place: bst[key] = None; B.save_state(bst)
    event(rec)

def core_out(c, state, syms, now_min, place, by):
    """Close the long core (remember its size); dry runs only record it."""
    import bot as B
    sym = syms.get('NQ')
    core = [p for p in c.positions() if p['symbol'] == sym['id'] and B.is_core(p) and p['side'] == 'BUY']   # never a hand-placed trade
    vol = sum(p['volume'] for p in core); gone = 0; err = None
    if place:
        for p in core:                                            # 17 Dec: a failed close must not lose the core for the day:
            try: c.close_position(p['id'], p['volume']); gone += p['volume']   # remember only what really went, and say so
            except Exception as e:
                err = str(e)[:200]
                try: there = {q['id']: q['volume'] for q in c.positions()}; gone += p['volume'] - there.get(p['id'], 0); err = err if p['id'] in there else None       # 25 Dec: only the answer got lost - it is closed
                except Exception: pass
                if err: break
    else: gone = vol
    if err and not gone:                                          # nothing closed: no core_off, the short is not sent (caller checks)
        event(dict(kind='error', error=f'core step-out failed, short not sent: {err}')); return 0
    state['core_off'] = dict(volume=gone, kept=vol - gone, since=hm(now_min), by=by, **({'partial': err} if err else {})); keep(state)
    event(dict(kind='core_out' if place else 'would_core_out', volume=gone, by=by, **({'error': err} if err else {}))); return 1

def core_sync(c, state, syms, now_min, place):
    """Batches 110-111: while any rule is short the Nasdaq, the long core is out; it comes back (same size) when the last
    such short ends. 2021-26 half-edge net $568 -> $792, 2015-20 $487 -> $590, core Sharpe 2010-20 0.68 -> 0.82. The
    core goes out BEFORE the short is sent (reconcile), so the account never holds a long and a short Nasdaq together.
    Coming back: state is cleared only once the buy has filled, and the caller re-sets every server stop from the
    account's room right now (place_stops) - never an old stop distance."""
    import bot as B
    act = ('open', 'close_failed') if place else ('open', 'would_open')      # 25 Dec: a short whose close failed is still there - the core waits
    shorts = [k for k, v in state['trades'].items() if v.get('flat_core') and (v.get('status') in act or (v.get('status') == 'rejected' and v.get('lost_min') == now_min))]      # a short whose answer got lost this minute may still fill: the core waits one more
    off = state.get('core_off'); sym = syms.get('NQ')
    if sym is None: return 0
    if shorts and not off: return core_out(c, state, syms, now_min, place, shorts)
    if off and not shorts:
        vol = off.get('volume', 0)
        if place and vol > 0 and 'kept' in off:                              # 25 Dec: what is there already? (a buy whose answer got lost must not be sent twice)
            vol = max(0, vol + off['kept'] - sum(p['volume'] for p in c.positions() if p['symbol'] == sym['id'] and B.is_core(p) and p['side'] == 'BUY'))
            if vol < .02 * off['volume']: vol = 0; state['need_stops'] = True
        if place and vol > 0:
            try: c.market(sym['id'], 'BUY', vol, label='argon-core')
            except Exception as e:
                event(dict(kind='error', error=f'core return failed, will retry next minute: {e}'[:300])); return 0
            state['need_stops'] = True
        state['core_off'] = None; keep(state)
        event(dict(kind='core_back' if place else 'would_core_back', volume=off.get('volume', 0), **({} if vol == off.get('volume', 0) else dict(sent=vol)))); return 1
    return 0

def close_one(c, tid, v, live, now_min, why):
    p = live.get(v.get('position'))
    if p is None: v.update(status='closed', closed_at=hm(now_min), close_reason=why + ' (already gone)')
    else:
        try:
            c.close_position(p['id'], p['volume']); v.update(status='closed', closed_at=hm(now_min), close_reason=why)
            if getattr(c, 'last_fill', None): v['exit_fill'] = c.last_fill            # 16 Dec: slippage log
        except Exception as e: v.update(status='close_failed', close_reason=f'{why}; {e}'[:300])
    event(dict(kind='close', id=tid, status=v['status'], reason=v.get('close_reason')))

def close_rules(c, state, now_min, why, but=()):
    """Close every rule position on the account (by label, so nothing is left even if the state file lost one). but: ids that stay (the closing ticket at 15:56)."""
    import bot as B
    for p in [p for p in c.positions() if B.is_rule(p) and not B.is_flow(p)]:       # a currency ticket has its own ten minutes and its own program (prop/flows.py); only the guard and the target close it early
        tid = next((k for k, v in state['trades'].items() if v.get('position') == p['id']), f"position {p['id']}")
        if tid in but: continue
        v = state['trades'].setdefault(tid, dict(id=tid, position=p['id'], status='open'))
        close_one(c, tid, v, {p['id']: p}, now_min, why)

_FB = {}                                                # the session's fastbook.FastBook, if any
def book_now(today, connect, ids):
    """Today's official trades right now: the fast path if its morning check passed, else the full book. A failed fast check
    falls back for this minute; three in a row switch the fast path off for the day."""
    fb = _FB.get('fb')
    if fb is not None and fb.ok:
        try:
            r = fb.compute(today, int(time.time()), ahead=1 if EARLY_ENTRY else 0); fb.fails = 0
            _FB['nt'] = [t for t in r[0] if t['strategy'] == 'noisetrend']; return r
        except Exception as e:
            fb.fails += 1; event(dict(kind='fastbook', ok=False, why=f'check failed ({fb.fails}), full book used: {type(e).__name__}: {e}'[:300]))
            if fb.fails >= 3: fb.ok = False; fb.why = '3 failed checks in a row'
    tr, sk, info = MI.compute(today, int(time.time()), None, 100000.0, ahead=1 if EARLY_ENTRY else 0)
    if fb is not None and getattr(fb, 'nt', False) and _FB.get('nt_day'):     # the full book has no noise-trend rule: no new ones and no noise
        tr = [t for t in tr if t['strategy'] != 'noiseband'] + _FB.get('nt', [])   # band today; open ones stay as last seen (their stop is on
    return tr, sk, info                                                       # the server, and 15:56 closes them)

def warm_fast(today, state, connect_bars):
    """Set up the fast path (once per job). The afternoon job reuses the morning's checked picks, so it starts in seconds."""
    if not FAST or not EARLY_ENTRY or state.get('watch'): return False
    try:
        import fastbook
        fb = fastbook.FastBook(connect_bars, event, nt=NOISE_TREND) if NOISE_TREND else fastbook.FastBook(connect_bars, event); saved = state.get('fastbook') or {}
        ok = fb.resume(today, saved['picks']) if saved.get('ok') and saved.get('day') == today.isoformat() else fb.warm_up(today)
        state['fastbook'] = dict(ok=ok, day=today.isoformat(), picks=fb.picks, why=fb.why); _FB['fb'] = fb; _FB['nt_day'] = bool(ok and NOISE_TREND); return ok
    except Exception as e:
        event(dict(kind='fastbook', ok=False, why=f'{type(e).__name__}: {e}'[:300])); _FB.pop('fb', None); return False

def audit_fast(today):
    """After the close, orders done: the day's fast trades against the full official book on the same bars. Log only."""
    fb = _FB.get('fb')
    if fb is None or not fb.last_feeds: return
    try:
        import fastbook
        feeds = fb.last_feeds[0]; fast = fb.compute(today, int(time.time()), feeds=fb.last_feeds)[0]
        full = MI.compute_fast(today, feeds, {}, None, 100000.0, 1)[0]
        if getattr(fb, 'nt', False): fast, full = ([t for t in x if t['strategy'] not in ('noiseband', 'noisetrend')] for x in (fast, full))
        same = fastbook.norm_trades(fast) == fastbook.norm_trades(full)
        event(dict(kind='fastbook_audit', ok=same, trades=len(full), **({} if same else dict(fast=[t['id'] for t in fast], full=[t['id'] for t in full]))))
    except Exception as e: event(dict(kind='fastbook_audit', ok=None, why=f'{type(e).__name__}: {e}'[:300]))

def ql_limit(state, trades, day, phase):
    """What the overnight range says about today's tickets: how much one QuantLab ticket may hold (x equity; 0 = none) and why if none, and the noise trend's shares by side."""
    rest = QL_EXPO_MAX.get(phase, 0); why = 'QuantLab is off in this stage (b186)'; nt = dict(nt_x=nt_limit(state, day))
    if QL_NIGHT_MAX is None: return dict(ql_max=rest, ql_why=why, **nt)
    out = night_break(state, trades, day)
    if out: return dict(ql_max=QL_NIGHT_MAX.get(phase, 0), ql_why=why, **nt)
    return dict(ql_max=rest, ql_why='the opening candle did not break the overnight range (b205)' if out is False else 'the overnight range is not known (b205)', ql_wait=out is None and QL_NIGHT_MAX.get(phase, 0) > 0, **nt)

_CACHE = {}
def cycle(connect, state, bst, now_min, today, ids, place):
    """One minute. Returns True when the session is finished for this account (end of day or a guard stop)."""
    import bot as B
    t_start = time.time(); c = connect()
    try:
        rec = dict(ts_ny=dt.datetime.now(NY).strftime('%Y-%m-%d %H:%M'), mode='rules')
        stop_now, eq, ref = B.guard(c, bst, rec, 'trade' if place else 'dry'); B.save_state(bst)
        if stop_now:
            if place and rec.get('left'): state['flatten'] = rec.get('why') or 'guard'; raise StillOpen(f"guard: {len(rec['left'])} position(s) still open: again in a minute")
            state['halted'] = dict(time=hm(now_min), why=rec.get('why') or 'day halted by the guard'); state.pop('flatten', None); event(dict(kind='guard', **state['halted'])); return True
        if TARGET_FLAT and flat_at_target(c, state, bst, now_min, place, eq): return True
        if not state.get('f3_trimmed'): trim_extra(c, state, bst, 'f3_extra', 'f3', now_min, place)   # 3rd Friday: before any core_out
        if now_min >= OPN.EXIT_MIN and OPN.is_open(state):                 # the opening ticket: out at 09:40, before the book, seconds count
            if _CACHE.get('syms') is None: _CACHE['syms'] = rule_symbols(c.symbols()); _CACHE['sinfo'] = c.symbol_info([s['id'] for s in _CACHE['syms'].values()])
            OPN.finish(c, state, _CACHE['syms'], now_min, place)
        if CLO.wanted(bst) and now_min >= CLO.PREP_MIN - 1:                # the closing ticket (once funded): 15:51, before the book, seconds count
            if _CACHE.get('syms') is None: _CACHE['syms'] = rule_symbols(c.symbols()); _CACHE['sinfo'] = c.symbol_info([s['id'] for s in _CACHE['syms'].values()])
            CLO.enter(c, state, bst, now_min, today, _CACHE['syms'], _CACHE['sinfo'], place)
            if place: CLO.adopt(c, state, now_min)
            if now_min >= EOD_MIN and CLO.is_open(state) and now_min < CLO.EXIT_MIN and not state.get('watch'):   # everything else out at 15:56, this one at 16:00
                if place and not in_news(now_min): close_rules(c, state, now_min, 'end of day (15:56)', but=CLO.is_open(state))
                return False
            if now_min >= CLO.EXIT_MIN: CLO.finish(c, state, now_min, place)
            if state.get('watch'):
                CLO.prepare(c, state, bst, now_min, today, _CACHE['syms'], event)
                if CLO.is_open(state) and now_min < CLO.EXIT_MIN: return False
        if state.get('watch'):                                            # Fed day: no rule trades, just the pre-FOMC trim and the checks
            if now_min >= FOMC_TRIM_MIN and not state.get('fomc_trimmed'): trim_extra(c, state, bst, 'fomc_extra', 'fomc', now_min, place)
            if now_min >= EOD_MIN: state['done'] = True; return True
            return False
        if now_min >= EOD_MIN:
            if in_news(now_min): return False
            if place:
                close_rules(c, state, now_min, 'end of day (15:56)'); left = [p for p in c.positions() if B.is_rule(p) and not B.is_flow(p)]
                if left: raise StillOpen(f'end of day: {len(left)} rule ticket(s) still open: again in a minute')      # 25 Dec: one refused closing used to stay open overnight
            state['core_off'] = None; state['done'] = True; return True          # the daily run re-sets the core
        if _CACHE.get('syms') is None:                                    # symbols and their sizes, once per loop
            _CACHE['syms'] = rule_symbols(c.symbols()); _CACHE['sinfo'] = c.symbol_info([s['id'] for s in _CACHE['syms'].values()])
        syms, sinfo = _CACHE['syms'], _CACHE['sinfo']
    finally: _done(connect, c)
    MI.cfd_bars = lambda _c, epic, day, upto: ct_bars(connect, ids, epic, day, upto)
    if now_min < 10 * 60 or now_min % 5 == 0: night_fetch(connect, state, ids, today)   # from 09:31, so 09:35 does not wait for it; later only if it is still missing
    t_book = time.time()
    trades, skipped, info = book_now(today, connect, ids); t_done = time.time()
    if time.time() - t_book > SLOW_BOOK_S and hasattr(connect, 'drop'):    # 14 Dec dry run: while the book ran for minutes the idle
        connect.drop(); event(dict(kind='reconnect', why=f'book took {time.time() - t_book:.0f}s'))   # socket was closed by cTrader: fresh one
    c = connect()
    try:
        eq, _ = c.equity()
        mlt, notes = B.size_mult(bst, eq); rv = state.get('vxn_mult', 1.0); risk = B.SIZES[B.phase_of(bst)]['K'] * mlt * rv
        if rv != 1.0: notes = notes + [f'VXN x{rv:.2f}']
        state['sizing'] = dict(risk_pct=round(100 * risk, 3), notes=notes)
        changed = reconcile(c, trades, state, now_min, info, eq, risk, syms, sinfo, place, share=B.limits(bst)['share'], **ql_limit(state, trades, today, B.phase_of(bst)))
        if state.pop('need_stops', False) and place:                    # the core came back: stops from the room left now
            srec = {}; eq2, _ = c.equity(); B.place_stops(c, bst, ref, eq2, srec, 'trade'); event(dict(kind='stops', **srec))
        CLO.prepare(c, state, bst, now_min, today, syms, event)
    finally: _done(connect, c)
    state['last'] = dict(at=dt.datetime.now(NY).strftime('%H:%M:%S'), last_min=hm(info['last_min']) if info['last_min'] >= 0 else None,
                         trades=len(trades), open=sum(v.get('status') == 'open' for v in state['trades'].values()), changed=changed,
                         secs=dict(guard=round(t_book - t_start, 1), book=round(t_done - t_book, 1), orders=round(time.time() - t_done, 1), bar_wait=info.get('waited')),
                         fast=bool(info.get('fastbook')))
    print(json.dumps(state['last'])); return False

def before_the_open(connect, state, bst, now_min, today, place):
    """09:16 to 09:30, only while the opening ticket is switched on: what it needs, then its one decision at 09:28."""
    import bot as B
    c = connect()
    try:
        if _CACHE.get('syms') is None: _CACHE['syms'] = rule_symbols(c.symbols()); _CACHE['sinfo'] = c.symbol_info([s['id'] for s in _CACHE['syms'].values()])
        if now_min < OPN.ENTRY_MIN: OPN.prepare(c, state, bst, now_min, today, _CACHE['syms'], event); return
        rec = dict(ts_ny=dt.datetime.now(NY).strftime('%Y-%m-%d %H:%M'), mode='rules'); stop_now, _, _ = B.guard(c, bst, rec, 'trade' if place else 'dry'); B.save_state(bst)
        if stop_now: state['halted'] = dict(time=hm(now_min), why=rec.get('why') or 'day halted by the guard'); event(dict(kind='guard', **state['halted'])); return
        OPN.enter(c, state, bst, now_min, today, _CACHE['syms'], _CACHE['sinfo'], place)
    finally: _done(connect, c)
def open_due(state, bst, mins):
    """Is there something for the opening ticket to do this minute?"""
    if not OPN.wanted(bst) or state.get('watch') or not OPN.PREP_MIN <= mins < OPN.EXIT_MIN: return False
    p = state.get('opening') or {}
    return not p.get('usual') and p.get('tries', 0) < OPN.PREP_TRIES if mins < OPN.ENTRY_MIN else not p.get('answer')

def minute(sess, state, bst, mins, today, ids, place, errors):
    """One check with the net under it -> (is the session over?, failed checks in a row)."""
    import ctrader, bot as B
    try: return bool(cycle(sess, state, bst, mins, today, ids, place)), 0
    except Exception as e:
        errors += 1; traceback.print_exc(); event(dict(kind='error', error=str(e)[:400])); sess.drop()   # reconnect cleanly
        if isinstance(e, StillOpen): return False, 0                            # not finished: it comes back every minute until nothing is left
        if 'FREQUENCY' in str(e): time.sleep(min(30, 5 * errors))                                  # back off when throttled
        if errors < 5 or not place: return False, errors
        try:                                                                    # something is badly wrong: flatten the rules and stop
            c = ctrader.connect_from_env()
            try: close_rules(c, state, mins, f'{errors} failed cycles in a row'); left = [p for p in c.positions() if B.is_rule(p) and not B.is_flow(p)]
            finally: c.close()
        except Exception as e2: event(dict(kind='error', error=f'emergency close failed: {e2}'[:400])); return False, errors       # 25 Dec: ... but only once they are out; until then again every minute
        if left: event(dict(kind='error', error=f'emergency close: {len(left)} still open')); return False, errors
        if type(e).__name__ == 'FeedDown' or is_lost(e): return False, errors      # 31 Dec: no prices is no reason to end the day: out of the rules' tickets, and back as soon as the prices are. 2 Jan: nor is a line to the broker that was away
        state['halted'] = dict(time=hm(mins), why=f'{errors} failed cycles in a row'); event(dict(kind='halted', **state['halted'])); return True, errors

START_TRIES = 14
def start_up(state, bst, place, today):
    """Connect, check the account, close what an earlier day left open -> {market name: symbol id}. Tried again for up to ten minutes: one refused connection at 08:26 used to end the whole session (25 Dec)."""
    import ctrader, bot as B
    for k in range(START_TRIES):
        c = None
        try:
            c = ctrader.connect_from_env(); t = c.trader(); B.safety(c, bst, t, c.asset_name(t['deposit_asset']))
            B.WIDGET_EXTRA.update(scope=getattr(c, 'scope', None), access=t.get('access_rights'))   # 17 Dec: can this token trade?
            event(dict(kind='start', mode='ORDERS' if place else 'dry', scope=getattr(c, 'scope', None), access=t.get('access_rights')))
            if not place and B.live_day(today):                                       # 17 Dec: a live day ran dry and nobody saw it
                event(dict(kind='error', error='LIVE DAY BUT RUNNING DRY: no orders will be placed - check the workflow inputs'))
            if place and (getattr(c, 'scope', None) not in (None, 'SCOPE_TRADE') or t.get('access_rights') not in (None, 'FULL_ACCESS')):
                event(dict(kind='error', error=f"this token/account cannot trade: scope {getattr(c, 'scope', None)}, access {t.get('access_rights')}"))
            if t.get('account_type') != 'HEDGED': raise B.Refuse(f"account type is {t.get('account_type')}: rule shorts would net against the core; hedging accounts only")
            syms = rule_symbols(c.symbols())
            if 'NQ' not in syms: raise B.Refuse('no Nasdaq symbol on this account')
            for v in list(state.get('carried', [])):                                  # rules never hold overnight
                if place:
                    close_one(c, v['id'], v, {p['id']: p for p in c.positions()}, -1, 'left open from an earlier day')
                    if v.get('status') == 'close_failed': state['trades'][v['id']] = v       # 25 Dec: not forgotten - tried again every minute
                state['carried'].remove(v)
            state['carried'] = []; return {EPIC[f]: s['id'] for f, s in syms.items()}
        except B.Refuse as e:                                                     # 2 Jan: half an answer from the broker can look like the wrong account: asked three times before the day is given up
            if k >= 2: raise
            event(dict(kind='error', error=f'start, try {k + 1}: refused: {e}'[:300])); time.sleep(20)
        except Exception as e:
            traceback.print_exc(); event(dict(kind='error', error=f'start, try {k + 1}: {type(e).__name__}: {e}'[:300]))
            if k == START_TRIES - 1: raise
            time.sleep(min(60, 5 * (k + 1)))
        finally:
            try: c is not None and c.close()
            except Exception: pass
def loop(until, place=True):
    import ctrader, bot as B
    from run_days import trading, half_day
    today = dt.datetime.now(NY).date()
    if not trading(today): return print('not a US trading day')
    if half_day(today): return print('US half day (13:00 close): no rule trades - Argon does not trade half days either')
    watch = fomc_day(today)                                                      # batch 91: no rule trades on Fed days; batch 119:
    if watch and not (TARGET_FLAT or B.PRE_FOMC): return print('Fed decision day: no rule trades today (batch 91); the daily legs run as usual')
    if os.path.exists(B.STOP): return print('prop/STOP exists: not trading')
    end = dt.datetime.combine(today, dt.time.fromisoformat(until), NY)
    bst = B.load_state(); state = load_state(today); state['watch'] = watch     # the loop still watches (13:55 trim, target)
    try:                                                                             # today's core weight -> the rules' VXN multiplier
        import core
        from run_days import prev_session
        w = float(core.inputs(today.isoformat(), prev_session(today).isoformat())['w']); state['vxn_mult'] = round(vxn_mult(w), 4); state['core_w'] = w
    except Exception as e:
        state['vxn_mult'] = 1.0; print('VXN multiplier unavailable, using 1:', str(e)[:200])
    ids = start_up(state, bst, place, today); _LIVE['on'] = bool(place)
    save_state(state); errors = 0; sess = Session(ctrader.connect_from_env); _CACHE.clear()
    print(f'rules loop until {until} NY | phase {B.phase_of(bst)} | base risk {B.SIZES[B.phase_of(bst)]["K"]:.2%} | {"ORDERS" if place else "dry"}')
    warmed = False; bars_ = lambda epic, day, upto: ct_bars(sess, ids, epic, day, upto); B.WIDGET_DEFER = True; _FB.clear()
    sv = state.get('fastbook') or {}                                               # afternoon job: only if the morning's check passed
    if dt.datetime.now(NY).time() >= dt.time(9, 31) and sv.get('ok') and sv.get('day') == today.isoformat(): warm_fast(today, state, bars_); sess.drop()   # fresh connection after the wait
    while dt.datetime.now(NY) < end and not state.get('done') and not state.get('halted'):
        now = dt.datetime.now(NY); mins = now.hour * 60 + now.minute
        if mins < 9 * 60 + 31:
            if os.environ.get('MIRROR_FAST') == '1' and mins >= 9 * 60 + 15 and not warmed:   # parse the history once before the
                warmed = True                                                               # open, so 9:35 takes seconds, not a minute
                warm_fast(today, state, bars_); save_state(state); sess.drop()
                try: MI.warm_up(today, 100000.0)
                except Exception as e: print('warm-up failed (checks fall back to the slow path):', str(e)[:300])
                continue
            if open_due(state, bst, mins):                                       # the opening ticket (off until Dru says so)
                try: before_the_open(sess, state, bst, mins, today, place)
                except Exception as e: traceback.print_exc(); event(dict(kind='error', error=f'opening ticket: {e}'[:400])); sess.drop(); time.sleep(1)
                save_state(state); B.flush_widget(); continue
            till = OPN.ENTRY_MIN if OPN.wanted(bst) and mins < OPN.ENTRY_MIN else 9 * 60 + 31          # one second after the minute
            time.sleep(min(30, max(1, till * 60 - (mins * 60 + now.second) + 1))); continue
        t0 = time.time(); over, errors = minute(sess, state, bst, mins, today, ids, place, errors)
        if over: break
        save_state(state); B.flush_widget()
        took = time.time() - t0                       # start each check 1s after the minute closes (its bar is then final)
        wake = time.time() + (0.5 if took > 55 else max(0.5, 60 - (time.time() % 60) + 1))
        fb = _FB.get('fb'); pre = False
        while time.time() < wake - 0.5:
            sess.ping()                                                                                # keep the session alive
            if fb is not None and not pre and wake - time.time() < 14: pre = True; fb.prefetch()       # Yahoo's (old) bars ahead of the minute
            time.sleep(min(10, max(0.1, wake - time.time() - (0 if pre or fb is None else 13))))
        time.sleep(max(0.0, wake - time.time()))
    if _FB.get('fb') is not None and state.get('fastbook'): state['fastbook'].update(ok=_FB['fb'].ok, why=_FB['fb'].why)   # for the afternoon job
    sess.drop(); save_state(state); _LIVE.clear(); B.WIDGET_DEFER = False; B.flush_widget()
    if state.get('done') and place:                                                # rules flat: re-set the daily legs now
        try: B.run('trade', True)
        except Exception as e: event(dict(kind='error', error=f'daily legs after the close failed: {e}'[:400]))
    if state.get('done'): audit_fast(today)
    if _FB.get('fb') is not None: _FB['fb'].close()
    _FB.clear(); MI.close_roots()

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['loop']:
        until = a[a.index('--until') + 1] if '--until' in a else '16:05'
        import bot as B_
        try: loop(until, place='--dry' not in a)
        except B_.Refuse as e: traceback.print_exc(); event(dict(kind='error', error=f'refused: {e}'[:300])); sys.exit(3)      # 3 = do not start again (prop-rules.yml starts anything else again)
    else: print(__doc__)
