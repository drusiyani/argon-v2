"""Six o'clock, traded at the size of the always-on Nasdaq (batch 281 and looks 100 to 105, 27 Dec 2026). SWITCHED OFF until Dru says so (ON = False).

When the Nasdaq has moved further than usual in the night (last 15:59 close to 06:00 New York, against the average of the last 20 sessions), part of the move is given back between 06:00 and 07:30.
Found on 2010-20 (+2.2 bp in the first half, t 2.3, +5.3 in the second, t 5.1), asked once of 2021-26: +2.9 bp before costs (558 nights, t 2.6), the S&P 500, the Russell and another broker's CFD the same way; but only +1.0 in 2024-26,
and +1.4 after the real spread on this account's own ticks since July 2025. About 98 nights a year.

  05:50  the guard, the 20 sessions' usual night, the 14-day daily range and the last 15:59 close, from the broker's own minute bars (read only)
  06:00  the finished 05:59 bar decides, only if the night was at least as big as usual:
         night down = one more Nasdaq ticket, exactly as big as the always-on one, server stop half the daily range away
         night up   = the always-on Nasdaq steps out. No short is ever sent
  07:30  the ticket is closed / the always-on Nasdaq is bought back and its server stop set again
python prop/sixoclock.py trade | dry   its own job (.github/workflows/prop-six.yml, started by the alarm chain at 05:45 New York)
python prop/sixoclock.py finish        after it in the same job: what a crash left open is ended at 07:30 all the same
Nets, one under the other: the ticket's stop is on the server from the first moment; what is about to be done is written to prop/six_state.json before the order goes; `finish` in the same job; the rules session looks once more when it starts
(sweep, 08:00); the daily run at 15:50 sets the always-on Nasdaq to its size anyway. (The file is not called six.py: a Python package that pandas needs has that name.)"""
import os, sys, json, math, time, traceback, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
import closing as CLO, opening as O
from closing import NY, daily_range
ON = False                                              # <- Dru's word needed
PREP, ENTRY, EXIT = (5, 50, 0), (6, 0, 0), (7, 30, 0); LEAD_S = 0.4; LATE_S = 60; TIMES = 1.0; STOP_RANGE = 0.5; NIGHT_MIN = 360              # bars wanted of the 720 minutes since 18:00
LOG = os.path.join(HERE, 'six_log.jsonl'); STATE = os.path.join(HERE, 'six_state.json')

def label():
    import bot as B
    return B.RULE_LABEL + '-six'                        # a rule ticket for every other program: its risk counts, and the evening's sweep closes it
def log(rec):
    with open(LOG, 'a') as f: f.write(json.dumps(rec, default=str) + '\n')
    print('SIX', json.dumps(rec, default=str)[:900], flush=True)
def load():
    try: return json.load(open(STATE))
    except (OSError, ValueError): return {}
def save(s):
    tmp = STATE + '.tmp'
    with open(tmp, 'w') as f: json.dump(s, f, indent=1, default=str); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, STATE)
def at(day, hms): return dt.datetime(day.year, day.month, day.day, *hms, tzinfo=NY)
def wait(t, now, sleep, c=None):
    while True:
        s = (t - now()).total_seconds()
        if s <= 0: return
        sleep(min(s, 10) if s > .5 else s)
        if c is not None and s > 10:
            try: c.ping()
            except Exception: pass

def move(v, px):
    """v: one session's minutes {since 18:00: (o, h, l, c)}, px: the last 15:59 close -> the night so far at 06:00 in bp, None if an end is missing"""
    a = next((v[k] for k in range(O.since(359), O.since(359) - 61, -1) if k in v), None); return math.log(a[3] / px) * 1e4 if a and px else None
def history(c, sid, day):
    """The sessions before `day` -> (their nights at 06:00, oldest first, None = no full session; the last 15:59 close before `day`)."""
    D = O.sessions(O.minutes(c, sid, CLO.epoch(day - dt.timedelta(days=O.BACK_DAYS), 0), CLO.epoch(day - dt.timedelta(days=1), 1080))); px, H = None, []
    for d in sorted(D):
        v = D[d]
        if d.weekday() >= 5 or d >= day: continue
        full = sum(O.since(570) <= k < O.since(960) for k in v) > O.DAY_BARS and sum(k < O.since(O.ENTRY_MIN) for k in v) > O.NIGHT_BARS; H.append(move(v, px) if full else None); y = [k for k in v if k < O.since(960)]
        if y and max(y) >= O.since(750): px = v[max(y)][3]                                        # a half day ends at 13:00: its last minute
    return H, px
def usual(H): h = [abs(x) for x in H[-O.DAYS:] if x is not None]; return (sum(h) / len(h), len(h)) if len(h) >= O.MIN_DAYS else (None, len(h))
def tonight(c, sid, day, sleep=time.sleep):
    """This session's minutes, 18:00 the evening before to 05:59; waits up to two seconds for the last one."""
    v = {}
    for _ in range(O.BAR_TRIES):
        v = {k: x for k, x in O.sessions(O.minutes(c, sid, CLO.epoch(day - dt.timedelta(days=1), 1080), CLO.epoch(day, 360))).get(day, {}).items() if k < O.since(360)}
        if O.since(359) in v: break
        sleep(0.5)
    return v
def decide(x, u): return (-1 if x > 0 else 1) if x is not None and u and x and abs(x) >= TIMES * u else 0                  # against the night

class Line:
    """The account over a line that may break: the same question again over a new one."""
    def __init__(self, connect, sleep=time.sleep): self.connect, self.sleep, self.c, self.errors = connect, sleep, None, []
    def __call__(self):
        if self.c is None: self.c = self.connect()
        return self.c
    def drop(self):
        try: self.c is not None and self.c.close()
        except Exception: pass
        self.c = None
    def ping(self):
        try: self.c is not None and self.c.ping()
        except Exception: self.drop()
    def ask(self, f, tries=6, pause=2):
        for k in range(tries):
            try: return f(self())
            except Exception as e:
                self.errors.append(f'{type(e).__name__}: {e}'[:140]); del self.errors[20:]; self.drop()
                if k == tries - 1: raise
                self.sleep(pause * (k + 1))

def core_of(c, sid): return O.core_volume(c, sid)
def mine(c): return [p for p in c.positions() if p.get('label') == label()]
def step_out(line, sid):
    """Close the always-on Nasdaq -> the volume that is gone. Looks at the account after every order, so a lost answer costs nothing."""
    import bot as B
    before = line.ask(lambda c: core_of(c, sid))
    for k in range(3):
        def shut(c):
            for p in [p for p in c.positions() if p['symbol'] == sid and B.is_core(p) and p['side'] == 'BUY']: c.close_position(p['id'], p['volume'])
        try: shut(line()); break
        except Exception as e: line.errors.append(f'step out: {type(e).__name__}: {e}'[:140]); line.drop(); line.sleep(.5 * (k + 1))
    return before - line.ask(lambda c: core_of(c, sid))
def step_in(line, sid, target, tries=8):
    """Buy back until the account holds `target` again -> is it all there? Looks before every order, and twice after one, so nothing is bought twice."""
    lack = lambda: (lambda g: 0 if g < max(1, .02 * target) else g)(target - line.ask(lambda c: core_of(c, sid)))
    for k in range(tries):
        try:
            gone = lack()
            if not gone: return True
            line().market(sid, 'BUY', gone, label='argon-core')
        except Exception as e: line.errors.append(f'step in: {type(e).__name__}: {e}'[:140]); line.drop(); line.sleep(min(30, 2 * (k + 1)))
        for w in (.5, 3):                                                                         # filled, but not in the list yet? It gets two chances to show up
            if not lack(): return True
            line.sleep(w)
    return not lack()
def end(line, st, rec, bst, place=True, core=True):
    """07:30 (or later): the extra ticket out, the always-on Nasdaq back. Safe to call again and again. -> is everything as it was?"""
    import bot as B
    ok = True; sid = st.get('sid')
    if place:
        for k in range(8):
            try:
                left = mine(line())
                for p in left: line().close_position(p['id'], p['volume']); rec['exit_fill'] = getattr(line(), 'last_fill', None)
                if not mine(line()): break
            except Exception as e: line.errors.append(f'close: {type(e).__name__}: {e}'[:140]); line.drop(); line.sleep(min(30, 2 * (k + 1)))
        ok = not line.ask(mine)
        if st.get('status') == 'out' and core:
            back = step_in(line, sid, st['core_volume']); ok = ok and back; rec['core_back'] = back; rec['core_fill'] = getattr(line.c, 'last_fill', None)
            try:
                r = dict(ts_ny=dt.datetime.now(NY).strftime('%Y-%m-%d %H:%M')); stop, eq, ref = B.guard(line(), bst, r, 'trade'); B.save_state(bst)
                if not stop: B.place_stops(line(), bst, ref, eq, r, 'trade'); rec['stops'] = r.get('stops')
            except Exception as e: rec.setdefault('errors', []).append(f'stops: {type(e).__name__}: {e}'[:140]); ok = False
    if ok: st.update(status='done'); save(st)
    return ok

def main(mode='dry', now=lambda: dt.datetime.now(NY), sleep=time.sleep, connect=None):
    if mode not in ('dry', 'trade'): raise SystemExit(f'unknown mode {mode}')
    import bot as B, rules as R
    from run_days import trading, half_day
    t = now(); day = t.date(); rec = dict(kind='six', ts_ny=t.strftime('%Y-%m-%d %H:%M'), mode=mode, day=day.isoformat()); place = mode == 'trade'
    def out(why, **k): rec.update(answer=why, **k); (line.errors and rec.update(line_errors=line.errors[:8])) if line else None; log(rec); return rec
    line = None
    if not ON: return out('switched off')
    if not trading(day) or half_day(day): return out('no full US session today')
    if R.fomc_day(day): return out('Fed decision day: no rule trades')
    if os.path.exists(B.STOP): return out('prop/STOP exists')
    if t > at(day, ENTRY) + dt.timedelta(seconds=LATE_S): return out('started too late')
    if connect is None: import ctrader; connect = ctrader.connect_from_env
    line = Line(connect, sleep); wait(at(day, PREP), now, sleep)
    try:
        bst = B.load_state()
        def ready(c):                                                                             # everything the night needs, in one go: one lost answer and the whole of it is asked again over a new line
            tr = c.trader(); B.safety(c, bst, tr, c.asset_name(tr['deposit_asset'])); syms = R.rule_symbols(c.symbols()); sid = syms['NQ']['id']; inf = c.symbol_info([sid])[sid]; H, px = history(c, sid, day); return syms, sid, inf, H, px, daily_range(c, sid, day)
        syms, sid, inf, H, px, r14 = line.ask(ready); ids = {syms[k]['id'] for k in R.FLAT_CORE_SYMS if syms.get(k)}; u, n = usual(H); rec.update(usual_bp=u and round(u, 2), nights=n, range=r14 and round(r14, 2), last_close=px)
        if not (u and px and r14): return out('the usual night is not known')
        wait(at(day, (5, 59, 30)), now, sleep, line); g = dict(ts_ny=rec['ts_ny']); stop, eq, ref = line.ask(lambda c: B.guard(c, bst, g, mode)); place and B.save_state(bst)
        if stop: return out('the guard says stop')
        wait(at(day, ENTRY) + dt.timedelta(seconds=LEAD_S), now, sleep, line)
        if now() > at(day, ENTRY) + dt.timedelta(seconds=LATE_S): return out('too late')
        v = line.ask(lambda c: tonight(c, sid, day, sleep), tries=3, pause=1); x = move(v, px) if len(v) >= NIGHT_MIN else None; s = decide(x, u); rec.update(bars=len(v), night_bp=x and round(x, 2), side=s)
        if x is None: return out('no bars')
        if not s: return out('an ordinary night')
        pos = line.ask(lambda c: c.positions()); core = O.core_volume(None, sid, pos); b, a = line.ask(lambda c: c.quote(sid)); mid = (a + b) / 2; rec.update(core_volume=core, spread_bp=round(1e4 * (a - b) / mid, 2), mid=round(mid, 2))
        if not core: return out('the always-on Nasdaq is not in')
        st = dict(day=day.isoformat(), side=s, sid=sid, core_volume=core, status='out' if s < 0 else 'ticket', until='07:30')
        if s < 0:
            if place:
                save(st); gone = step_out(line, sid); rec.update(volume=gone, fill=getattr(line.c, 'last_fill', None))
                if gone <= 0: st['status'] = 'done'; save(st); return out('the always-on Nasdaq could not be stepped out')
            rec['answer'] = 'stepped out' if place else 'would step out'
        else:
            if any(not B.is_mine(p) and p['symbol'] in ids and p['side'] != 'BUY' for p in pos): return out('a hand-placed Nasdaq/S&P trade is open the other way (The5ers: no opposing positions)')
            dist = STOP_RANGE * r14
            if dist < R.MIN_STOP_SPREADS * (a - b): return out('the spread is too wide')
            vol, note = B.to_volume(core / 100, inf); rec.update(volume=vol, stop=round(mid - dist, 2), size_x=round(core / 100 * mid / eq, 3)); tid = f'six-{day.isoformat()}'
            if vol <= 0: return out('under the smallest size')
            if place:
                save(st)
                try: r = line().market(sid, 'BUY', vol, label=label(), comment=tid, rel_stop=R.rel_stop(dist, inf['digits']))
                except Exception as e:
                    line.errors.append(f'order: {type(e).__name__}: {e}'[:140]); line.drop(); r = None
                    for p in line.ask(mine):                                                    # only the answer was lost: it is ours, with its stop
                        if R.with_stop(line(), p, mid - dist, inf['digits']): r = dict(position=p['id'], fill=p.get('price'))
                if not r or not r.get('position'): st['status'] = 'done' if not line.ask(mine) else 'ticket'; save(st); return out('order refused')
                rec.update(position=r['position'], fill=r.get('fill')); st['position'] = r['position']; save(st)
            rec['answer'] = 'bought one more' if place else 'would buy one more'
        log(dict(rec, kind='six_in')); wait(at(day, EXIT) + dt.timedelta(seconds=LEAD_S), now, sleep, line)
        if place and s > 0: rec['stopped'] = not line.ask(mine)
        ok = end(line, st, rec, bst, place)
        try: b2, a2 = line.ask(lambda c: c.quote(sid)); m2 = (a2 + b2) / 2; rec.update(mid_out=round(m2, 2), spread_out_bp=round(1e4 * (a2 - b2) / m2, 2), made_bp=round(s * 1e4 * math.log(m2 / mid), 2))
        except Exception: pass
        rec['ok'] = ok; out(rec['answer'])
        if not ok: raise RuntimeError('not everything is back as it was')                         # `finish` takes over, and the job shows as failed
        return rec
    finally: line.drop()

def sweep(connect, now=lambda: dt.datetime.now(NY), sleep=time.sleep, place=True):
    """The net for later programs: something of today's (or an older) six o'clock still open after 07:30? End it. -> what was done, None = nothing to do. Never raises."""
    import bot as B
    try:
        st = load()
        if st.get('status') not in ('out', 'ticket') or now() < at(now().date(), EXIT): return None
        if st.get('day') != now().date().isoformat(): st['status'] = 'done'; save(st); return None        # an older day: the daily run has set the core since, the evening's sweep has closed the ticket
        early = now() < at(now().date(), (9, 25, 0)); rec = dict(kind='six_sweep', day=st['day'], was=st['status'], core=early); line = Line(connect, sleep)      # later in the day a rule may be short: the core is then left to the daily run
        try: rec['ok'] = end(line, st, rec, B.load_state(), place, core=early); rec['line_errors'] = line.errors[:8]; log(rec); return rec
        finally: line.drop()
    except Exception as e: traceback.print_exc(); log(dict(kind='six_sweep', error=f'{type(e).__name__}: {e}'[:300])); return None
def finish(now=lambda: dt.datetime.now(NY), sleep=time.sleep, connect=None):
    """After main in the same job: a crash left something? Hold it to 07:30, then end it, for up to a quarter of an hour."""
    st = load(); day = now().date()
    if st.get('status') not in ('out', 'ticket') or st.get('day') != day.isoformat(): print('six: nothing left open'); return True
    if connect is None: import ctrader; connect = ctrader.connect_from_env
    wait(at(day, EXIT), now, sleep)
    for k in range(12):
        r = sweep(connect, now, sleep)
        if r and r.get('ok'): return True
        if load().get('status') == 'done': return True
        sleep(min(90, 15 * (k + 1)))
    raise RuntimeError('six: could not put everything back')

if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    finish() if m == 'finish' else main(m)
