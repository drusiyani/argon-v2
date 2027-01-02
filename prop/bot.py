"""Argon on a prop firm account (The5ers High Stakes $5K, cTrader) - the daily part: Nasdaq core + crypto trend x1.

Plan tested in analysis/batch85.py (classic | crypto1_then_half): while in the challenge, core = 1 x Argon's w and
crypto trend x1; once funded, both at half. The intraday rules (0.5% risk) are a later step and are NOT in this file.

Each US trading day at ~15:50 New York (.github/workflows/prop.yml; manual until switched on):
  core:   long NAS100 notional = C x w x equity      (w = engine/core.py inputs(), the same number as the book)
  crypto: BTCUSD and ETHUSD notional = S x weight x equity each, weight = trend sign over 21/63/126/252 days x 5% / 60-day
          vol, capped at +-1 (batch 72/81). Re-set on the first run of each week, as in the tests (every 5 days).
Guard (mode guard; meant to run at :15 and :45 once scheduled - never on the hour or half hour, when US news comes out
and The5ers forbids executing orders from 2 minutes before to 2 minutes after high-impact news):
  - day reference = the higher of balance and equity at the first look after server midnight (the firm counts it this
    way or more loosely); today's loss >= GUARD_DAY of the start balance -> close everything until tomorrow;
  - equity below GUARD_TOTAL of the start balance -> close everything and write prop/STOP (delete by hand to restart);
  - every position gets a server-side stop, set so that all of them stopping together still leaves the account above
    the firm's limits less a buffer (a backstop for moves between guard runs).
The firm's own limits are 5% a day and 10% in total; the day guard trips first, the total guard is the firm's own floor (b182).
Sizing on top (batches 86-91): throttle, lock-in, Step 2 x0.6, and a volatility brake (size x clip(1% / the account's
recent daily swing, 0.5, 1)), shared with the intraday rules (prop/rules.py), which also skip Fed decision days.
Refuses to trade if: the account is not the one in state.json, the balance is far from the start balance, the account
currency is not USD, total exposure would pass MAX_EXPOSURE x equity, or prop/STOP exists.
Usage: python prop/bot.py check|dry|trade|guard [--force] [--crypto]     check = read the account, print, place nothing;
--force = outside the 15:35-16:30 window; --crypto = refresh the crypto signal now instead of once a week."""
import os, sys, json, math, time, traceback, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import keepsafe as KEEP                                 # the saved files, twice and never raising (2 Jan 2027)
NY = ZoneInfo('America/New_York'); SERVER = ZoneInfo('Europe/Athens')    # prop servers reset the daily loss at midnight GMT+2/3
LOG = os.path.join(HERE, 'log.jsonl'); STOP = os.path.join(HERE, 'STOP'); STATE = os.path.join(HERE, 'state.json')
# Lead setup from batch 88 (pre-registered): crypto x2, guard, throttle, lock-in, Step 2 at 0.6; funded at half.
# Crypto S = 0 since batch 98: at The5ers' real swaps (BTC ~50%/yr, ETH ~100%/yr) no crypto won 2021-26 (the
# pre-registered tie-break). Was S = 2.0 / 2.0 / 1.5.
# Middle setup (batch 106, chosen by Dru 10 Dec): rules 0.75% in the steps, funded core 0.75 / rules 0.5% - challenge vs
# funded rule size 1.5x, inside The5ers' 'sizes much bigger in the evaluation than when funded' rule. Was 0.5% / 0.375%.
SIZES = {'step1': dict(C=1.0, S=0.0, K=0.009), 'step2': dict(C=1.0, S=0.0, K=0.009), 'funded': dict(C=0.75, S=0.0, K=0.007)}
# 13 Dec (Dru, batch 133 'G steps'): Steps rules 0.9% (was 0.75%), no vol brake in the Steps, Step 2 x0.85; funded unchanged.
# 23 Dec (batches 160, 161, 163): funded rules 0.7% (was 0.5%) with a 1.5% vol brake (was 1%) - judged over 3 years with a lost account replaced;
# better in both eras and in 23 of 24 stress checks. Steps / funded risk is now 1.29x (was 1.8x), well inside The5ers' size-change rule.
# 24 Dec (batches 200-206): the tickets stay at 0.9% / 0.7%. What changes is QuantLab: only when the open breaks out of the overnight range, at most 2.5x
# equity in the steps, off once funded (prop/rules.py QL_NIGHT_MAX). For ONE account that is not replaced this beats the 1.1% / 0.9% version of batch 186 by
# about a fifth in both eras and in 22 of 22 stress checks; over three years with lost accounts replaced the two are level.
TARGET = {'step1': 0.10, 'step2': 0.05}
SCALE_AT = 0.10                                        # funded: the next level comes at +10% in total (paid out + still inside) with 3 profitable days
MAX_CRYPTO = 1.0                                       # crypto notional <= 1x equity (crypto margin at The5ers is high)

THROTTLE = False                                       # batch 99
STEPS_BRAKE = False                                    # batch 133 G (Dru, 13 Dec)
VOL_TARGET = 0.01                                     # the daily swing a new account is assumed to have (the simulator's start value)
FUNDED_BRAKE = 0.015                                  # batch 91: size x clip(this / the account's recent daily swing, 0.5, 1), funded only; was 1%, 1.5% since batch 161
FUNDED_CUSHION = 0.5                                  # batches 211 / 213: once funded everything (core, tickets, Tokyo leg) is sized with the room above the floor: x 1 + this x (equity / level start - 1) / 10%,
CUSHION_LIMITS = (0.25, 1.5)                          # between these. At -5% x0.75, at the start x1, at +8% x1.4. 0 = off. One account lives longer (after a year 26 / 45% still funded instead of 17 / 24%)
LADDER = (2500, 3500, 5000, 7500, 10000, 12500, 15000, 20000, 25000, 30000, 40000, 50000, 60000, 70000, 80000, 100000, 125000, 150000, 175000, 200000, 250000, 300000, 350000,
          400000, 450000, 500000)                     # High Stakes levels (The5ers' catalogue, 25 Dec): profit left inside is a cushion, not a new start (b158, b161) - loss floor
                                                      # and targets stay on the level's own size
def official_start(bal):
    """The account level a balance belongs to. Never more than 11% above it (the account is scaled up at +10%): if it is, the level is one we do not
    know, and the balance itself is used - the stricter loss floor, as before 23 Dec."""
    lv = max((x for x in LADDER if x <= bal * 1.0005), default=0)
    return float(lv) if lv and bal / lv <= 1.11 else round(float(bal), 2)
# The5ers counts a step's profitable day from CLOSED positions: min(midnight balance, midnight equity) - the previous
# day's balance >= 0.5% of the start balance (3 such days per step). A core held open for weeks books nothing, and a core
# that is under water drags every day down. So the daily run closes the core and re-opens it at the new size: each day's
# result is booked (batch 103; the simulator already charged a full spread on the whole core every day).
REALIZE_DAILY = False                                   # batch 117: OFF - The5ers (30 Nov 2026) bans closing and reopening the
                                                        # same trade idea across days to log profitable days; costs ~nothing
PROF_DAY = 0.005; MIN_PROF_DAYS = 3
SPREAD_EXTRA = {'USDJPY': ('USDJPY',), 'EURJPY': ('EURJPY',), 'WTI': ('XTIUSD', 'USOIL', 'WTI', 'USOUSD', 'CL'),   # spreads mode only
                'EURUSD': ('EURUSD',), 'GBPUSD': ('GBPUSD',), 'USDCAD': ('USDCAD',),
                'XAUUSD': ('XAUUSD', 'GOLD'), 'BTCUSD': ('BTCUSD', 'BTCUSDT', 'BITCOIN')}   # Gemini 12th pass: b131 gates (gold, Bitcoin)
STEP2_MULT = 0.85                                       # batch 126: 0.85 = same net, funded within 3 months +5 points (Dru OK'd with G, 13 Dec)
PRE_FOMC = True                                         # batch 119/119b: the race core's pre-FOMC leg - an extra 1x core (x stage size x
                                                        # size_mult, not x w) bought at the close before a Fed day, sold 13:55 by prop/rules.py
THIRD_FRIDAY = False                                    # OFF 12 Dec (diag_3f): the 3rd-Friday spike was real 2010-14 (+16-19 bp) but
                                                        # ~0 in 2015-20 and -8 bp in 2021-26 (NQ and ES); b119b's gain was plain overnight drift.
                                                        # Was: +0.5 x the core from the 3rd Thursday's close, sold at the
                                                        # 3rd-Friday open by prop/rules.py (Baltussen, Terstegge & Whelan's 3rd-Friday spike)
BOOK_AT = 0.0048   # batch 115 (Gemini audit): book (close + re-open) only on a day that would count - up >= 0.48% of the start
                   # balance since the server day began - while the phase still needs profitable days. Other days move only
                   # the difference: no daily BUY-only close-and-reopen streak in the log, and far less spread.

def update_swing(st, eq):
    """Once a day (the daily run): fold today's account return into the exponentially weighted (0.94) daily swing."""
    last = st.get('last_close_equity')
    if st.get('ewv') is None: st['ewv'] = VOL_TARGET ** 2      # 15 Dec review: a stored null crashed this on live day 2
    if last and st.get('last_close_day') != dt.datetime.now(NY).date().isoformat():
        r = eq / last - 1; st['ewv'] = 0.94 * st['ewv'] + 0.06 * r * r
    st['last_close_equity'] = eq; st['last_close_day'] = dt.datetime.now(NY).date().isoformat()

def phase_of(st): return {'challenge': 'step1'}.get(st['phase'], st['phase'])
# 25 Dec (batches 228 to 230; loaded 25 Dec 2026): a bigger account has other limits. High Stakes: 5% a day / 10% in all up to 40K and again from 250K, but 4% / 8% from
# 50K to 200K, bought or grown into. With nothing changed our own 4% day stop IS the firm's limit there, and only 13 to 26% of such accounts got funded in the simulator.
TIGHT = (45000.0, 240000.0)                             # start balances of the levels 50K to 200K. A balance of 45K to 50K is no level we know (40K grows at 44K): the tighter limits then
TIGHT_DAY = 0.04; TIGHT_TOTAL = 0.08                    # own day stop then 3.2%, server stop 0.4 points inside the firm's limit
TIGHT_SHARE = dict(steps=0.8, funded=1.0); TIGHT_CUSHION = 0.0   # batch 230: every size and cap at 0.8 in the steps, as on a 5K once funded, no cushion there. 42 to 65% of the accounts
                                                        # get funded (13 to 26% with nothing changed, 43 to 70% on a 5K); $19,100 / 8,200 and 20,900 / 7,100 a year on a 50K that is bought again when lost
def limits(st):
    """The firm's limits for this account's size, our own day stop inside them, and the share of the sizes that goes with them."""
    tight = TIGHT[0] <= float(st['start_balance']) < TIGHT[1]; day, total = (TIGHT_DAY, TIGHT_TOTAL) if tight else (FIRM_DAY, FIRM_TOTAL)
    return dict(tight=tight, day=day, total=total, guard=round(GUARD_DAY * day / FIRM_DAY, 6), floor=1 - total if tight else GUARD_TOTAL, cushion=TIGHT_CUSHION if tight else FUNDED_CUSHION, share=TIGHT_SHARE['steps' if phase_of(st) in TARGET else 'funded'] if tight else 1.0)
SIZE_ALL = 1.0                                          # batches 225 to 227 (25 Dec), an OPTION: everything - core, tickets, Tokyo leg, exposure caps - at this share of its size. 1.0 is best if a
                                                        # lost account is simply bought again ($45). If this one has to last: 0.7 gets it funded 70-91% of the time (61-81), in 3 to 4 months
                                                        # (2 to 3), alive after two years 24-79% (5-35), middle outcome $370-4,600 (130-3,300). 0.85 is in between. Dru's and his parents' choice
def size_mult(st, eq, brake=True):
    """Batch 86-88 sizing on top of SIZES: throttle (smaller near the 10% floor), lock-in (x0.3 once 75% of the step's
    target is made), Step 2 x0.6. All relative to this account's start balance."""
    ph = phase_of(st); x = eq / st['start_balance']; notes = []
    m = SIZE_ALL                                        # throttle removed by batch 99 (leave-one-out without crypto); was
    if SIZE_ALL != 1: notes.append(f'all sizes x{SIZE_ALL:g}')
    lim = limits(st)
    if lim['tight']: m *= lim['share']; notes.append(f'limits {lim["day"]:.0%} / {lim["total"]:.0%} at this size: x{lim["share"]:g}')
    if THROTTLE:                                        # x clip(0.25 + 0.75 (x - 0.90) / 0.10, 0.25, 1)
        th = min(1.0, max(0.25, round(0.25 + 0.75 * (x - 0.90) / 0.10, 9))); m *= th
        if th < 1: notes.append(f'throttle x{th:.2f}')
    booked = len(st.get('prof_days', [])) if st.get('prof_phase') == ph else 0      # batch 103 (LQ): lock in only once the step
    if ph in TARGET and x >= 1 + 0.75 * TARGET[ph] and booked >= MIN_PROF_DAYS:     # has its 3 profitable days
        m *= 0.3; notes.append('lock-in x0.3')
    elif ph in TARGET and x >= 1 + 0.75 * TARGET[ph]: notes.append(f'near target, {booked} of {MIN_PROF_DAYS} profitable days: full size')
    if ph == 'step2': m *= STEP2_MULT; notes.append(f'step 2 x{STEP2_MULT:g}')
    if ph == 'funded' and SIZES['step1']['K'] / SIZES['funded']['K'] > 1.5:   # G (13 Dec): decide funded sizing with The5ers
        notes.append('SIZE GAP: Steps rule risk > 1.5x funded - check The5ers before trading funded')
    if ph == 'funded' and lim['cushion']:
        cu = min(CUSHION_LIMITS[1], max(CUSHION_LIMITS[0], round(1 + lim['cushion'] * (x - 1) / lim['total'], 9)))
        if cu != 1: m *= cu; notes.append(f'cushion x{cu:.2f}')
    if not brake: return m, notes                       # batch 127 (got_free): the Gotobi leg skips the Nasdaq vol brake
    if ph in TARGET and not STEPS_BRAKE:                # batch 133 G: no vol brake in Steps 1-2 (funded keeps it)
        notes.append('no vol brake in the steps'); return m, notes
    vb = min(1.0, max(0.5, FUNDED_BRAKE / math.sqrt(st.get('ewv') or VOL_TARGET ** 2)))   # null / missing -> no brake
    if vb < 1: m *= vb; notes.append(f'vol brake x{vb:.2f}')
    return m, notes
WMAX = 1.5; CRYPTO_VOL = 0.05; MIN_CHANGE = 0.10; MAX_EXPOSURE = 3.0
GUARD_DAY = 0.04                                        # our trip point for the day (firm: 5%)
GUARD_TOTAL = 0.90                                      # the firm's own floor. It was 0.915 from 8 to 23 Dec: the bot then stopped for good at -8.5%, which loses the
                                                        # account just as surely as the firm's -10% and cost 23-30% of the money in batches 182 / 184. Tickets keep their stops
FIRM_DAY = 0.05; FIRM_TOTAL = 0.10; STOP_BUFFER = 0.004 # server-side stops keep 0.4% of the start balance in hand
NAMES = {'core': ('NAS100', 'US100', 'USTEC', 'NDX100', 'USTECH100', 'NAS100CASH', 'US100CASH', 'USTECH'),
         'BTC': ('BTCUSD', 'BITCOIN', 'BTCUSDT'), 'ETH': ('ETHUSD', 'ETHEREUM', 'ETHUSDT')}
YAHOO = {'BTC': 'BTC-USD', 'ETH': 'ETH-USD'}

class Refuse(Exception): pass
RULE_LABEL = 'argon-rule'                              # positions of the intraday rules (prop/rules.py): never part of the daily legs
def is_rule(p): return (p.get('label') or '').startswith(RULE_LABEL)
# 17 Dec (Dru placed a trade by hand): the bot owns only positions it labelled itself (argon-core, argon-rule..., argon).
# A hand-placed position (no label) is never resized, closed into the core, stepped out for a short, or given a new stop.
# The guards still close EVERYTHING when a loss limit trips: the firm's limits count the whole account.
def is_mine(p): return (p.get('label') or '').startswith('argon')
def is_core(p): return is_mine(p) and not is_rule(p)
FLOW_LABEL = 'argon-rule-flow'                         # the ten-minute currency tickets (prop/flows.py): not in the Nasdaq exposure, not in the core's stop room
def is_flow(p): return (p.get('label') or '').startswith(FLOW_LABEL)
def own_positions(c): return [p for p in c.positions() if is_core(p)]

def norm(s): return ''.join(ch for ch in s.upper() if ch.isalnum())
def find_symbols(syms):
    by = {norm(k): (k, v) for k, v in syms.items()}; out = {}
    for leg, names in NAMES.items():
        hit = next((by[n] for n in names if n in by), None)
        if hit: out[leg] = dict(name=hit[0], id=hit[1])
    return out

def load_state():
    s = KEEP.load(STATE, same=('login_tag', 'phase', 'start_balance'))           # 2 Jan (failure drill): the newest copy that can be read
    if s is None: raise Refuse('state.json cannot be read, nor can its second copy: without the account\'s stage and numbers nothing is traded')
    s.setdefault('phase', 'step1'); s.setdefault('start_balance', 5000.0); s.setdefault('day', {}); return s
def save_state(s):
    """In one stroke: the currency program reads this file while the rules loop writes it every minute (25 Dec). Twice, and never raising (2 Jan)."""
    return KEEP.save(STATE, s)

def live_day(day=None):
    """Is `day` (default today) a real-money day per prop/alarm_plan.LIVE_FROM? Loaded by path: engine/ has its own alarm_plan.py."""
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location('prop_alarm_plan', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alarm_plan.py'))
        AP = importlib.util.module_from_spec(sp); sp.loader.exec_module(AP)
        return bool(AP.LIVE_FROM) and (day or dt.date.today()).isoformat() >= AP.LIVE_FROM
    except Exception: return False

def disk_free():
    """How much of this machine's disk is free, in % (2 Jan): the alarm beside the session says when it runs full."""
    try: import shutil; u = shutil.disk_usage(HERE); return round(100 * u.free / u.total, 1)
    except Exception: return None
def write_widget(st, eq, bal, d, day, n_open, mode):
    """16 Dec: prop/widget.json beside the state file - balance, equity, today, step progress and a 30-day history for
    Dru's phone widget (public repo, like log.jsonl). Written at every guard read; never raises, never affects trading."""
    try:
        path = os.path.join(os.path.dirname(STATE), 'widget.json'); ph = phase_of(st); start = st['start_balance']
        try: old = json.load(open(path))
        except Exception: old = {}
        hist = [h for h in old.get('history', []) if h.get('d') != day][-29:] + [dict(d=day, eq=round(eq, 2))]
        live = live_day()
        w = dict(updated=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), live=live, phase=ph, start=start,
                 equity=round(eq, 2), balance=round(bal, 2), day_pnl=round(eq - d.get('bal0', bal), 2), target=TARGET.get(ph),
                 prof_days=len(st.get('prof_days', [])) if st.get('prof_phase') == ph else 0, need_days=MIN_PROF_DAYS,
                 open=n_open, halted=bool(d.get('halted')), history=hist,
                 disk_free=disk_free(), scope=WIDGET_EXTRA.get('scope'), access=WIDGET_EXTRA.get('access'), events=WIDGET_EXTRA.get('events', []))
        tmp = path + '.tmp'; json.dump(w, open(tmp, 'w'), indent=1); os.replace(tmp, path)
        f = WIDGET_EXTRA.pop('force', False)
        if WIDGET_DEFER:                                    # 22 Dec: the rules loop sends it after the minute's orders, never before
            WIDGET_EXTRA['pending'] = (path, f or (WIDGET_EXTRA.get('pending') or ('', False))[1]); return
        if not push_widget(path, f) and f and os.environ.get('GITHUB_TOKEN'): WIDGET_EXTRA['force'] = True   # not sent yet: next write
    except Exception as e: print('widget.json not written:', e)

def flush_widget():
    """Send the widget file a deferred write_widget left behind. Never raises."""
    try:
        p = WIDGET_EXTRA.pop('pending', None)
        if p and not push_widget(p[0], p[1]) and p[1] and os.environ.get('GITHUB_TOKEN'): WIDGET_EXTRA['force'] = True
    except Exception as e: print('widget flush failed:', str(e)[:120])

WIDGET_DEFER = False
WIDGET_PUSH_S = 540
WIDGET_EXTRA = {}                                       # 17 Dec: latest bot events + token scope, for the widget feed
IMPORTANT = ('open', 'rejected', 'error', 'skip', 'missed', 'close', 'gone', 'start', 'core_out', 'core_back', 'halted')
def note_event(rec):
    e = {k: rec.get(k) for k in ('at', 'kind', 'id', 'status', 'reason', 'error', 'order_note', 'scope', 'access', 'ok', 'why', 'took_s') if rec.get(k) is not None}
    for k in ('reason', 'error', 'order_note', 'why'):
        if k in e: e[k] = str(e[k])[:200]
    WIDGET_EXTRA['events'] = (WIDGET_EXTRA.get('events', []) + [e])[-8:]
    if rec.get('kind') in IMPORTANT: WIDGET_EXTRA['force'] = True

def push_widget(path, force=False):
    """Copy widget.json to the repo's `widget` branch through the GitHub API (at most every 9 min). Only inside a
    workflow (GITHUB_TOKEN); never touches the checkout or main; never raises."""
    import base64, urllib.request
    tok, repo = os.environ.get('GITHUB_TOKEN'), os.environ.get('GITHUB_REPOSITORY')
    if not tok or not repo: return False
    mark = path + '.pushed'
    try:
        if os.path.exists(mark) and time.time() - os.path.getmtime(mark) < (50 if force else WIDGET_PUSH_S): return False
        url = f'https://api.github.com/repos/{repo}/contents/prop/widget.json'
        h = {'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'}
        sha = None
        try:
            with urllib.request.urlopen(urllib.request.Request(url + '?ref=widget', headers=h), timeout=8) as r: sha = json.loads(r.read()).get('sha')
        except Exception: pass
        body = dict(message='widget: prop balance', branch='widget', content=base64.b64encode(open(path, 'rb').read()).decode())
        if sha: body['sha'] = sha
        urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method='PUT'), timeout=8).read()
        open(mark, 'w').write(str(time.time())); return True
    except Exception as e: print('widget push failed:', str(e)[:120]); return False
def log(rec):
    KEEP.add(LOG, json.dumps(rec, default=str))
    print(json.dumps(rec, indent=1, default=str))

def crypto_weight(closes):
    """Latest target weight from daily closes (oldest first): batch 72/81 rule."""
    r = [closes[k] / closes[k - 1] - 1 for k in range(1, len(closes))]
    if len(r) < 252: return 0.0
    sig = sum((math.prod(1 + x for x in r[-L:]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
    vol = stt.pstdev(r[-60:]) * math.sqrt(365)
    return max(-1.0, min(1.0, sig * CRYPTO_VOL / vol)) if vol > 1e-9 else 0.0

def yahoo_closes(t):
    import yfinance as yf
    df = yf.download(t, period='2y', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    v = [float(x) for x in df['Close'] if x == x and x > 0]
    if len(v) < 300: raise RuntimeError(f'{t}: only {len(v)} closes from Yahoo')
    last = df.index[-1].date()
    if (dt.date.today() - last).days > 4: raise RuntimeError(f'{t}: Yahoo data stale (last {last})')
    return v

def to_volume(units, info):
    """Units -> cTrader volume (units x 100), rounded to the step; below the minimum: the minimum if the target is at least
    half of it, else 0. Returns (volume, note)."""
    v = units * 100; step = max(1, info['step'])
    if v <= 0: return 0, ''
    if v < info['min_vol']:
        if v >= info['min_vol'] / 2: return info['min_vol'], f'{units:.4f} units rounded up to the minimum {info["min_vol"] / 100}'
        return 0, f'{units:.4f} units is under half the minimum {info["min_vol"] / 100}: skipped'
    vol = max(info['min_vol'], int(round(v / step)) * step); return min(vol, info['max_vol'] or vol), ''

def net_volume(pos, sid):
    return sum(p['volume'] if p['side'] == 'BUY' else -p['volume'] for p in pos if p['symbol'] == sid)

def set_leg(c, leg, sym, target_vol, pos, mode, rec, realize=False):
    """Move the net position in this symbol to target_vol (signed). Closes opposite / excess positions, then opens the rest.
    realize: close every position of the leg first and open target_vol fresh, so the day's result is booked."""
    sid = sym['id']; cur = net_volume(pos, sid); diff = target_vol - cur; a = dict(leg=leg, symbol=sym['name'], before=cur, target=target_vol)
    rec['legs'].append(a); mine = [p for p in pos if p['symbol'] == sid]
    if realize and mine:
        if mode != 'trade': a['would'] = f'close {len(mine)} position(s) ({cur / 100} units) to book the day, then open {target_vol / 100} units'; return
        done = []; a['actions'] = done; a['booked'] = True
        for p in mine: done.append(['close', p['id'], p['volume'], c.close_position(p['id'], p['volume'])])
        if target_vol: done.append(['open', target_vol, c.market(sid, 'BUY' if target_vol > 0 else 'SELL', abs(target_vol), label=f'argon-{leg}'.lower())])
        return
    if diff == 0: a['action'] = 'none'; return
    if mode != 'trade': a['would'] = f'{"buy" if diff > 0 else "sell"} {abs(diff) / 100} units'; return
    done = []; a['actions'] = done
    for p in sorted(mine, key=lambda p: -p['volume']):            # reduce positions on the wrong side of the change first
        if diff == 0: break
        if (p['side'] == 'BUY') == (diff < 0):
            v = min(p['volume'], abs(diff)); done.append(['close', p['id'], v, c.close_position(p['id'], v)])
            diff += v if diff < 0 else -v
    if diff != 0:
        r = c.market(sid, 'BUY' if diff > 0 else 'SELL', abs(diff), label=f'argon-{leg}'.lower()); done.append(['open', diff, r])

def rules_shut(now): return not 9 * 60 + 30 <= now.hour * 60 + now.minute < 15 * 60 + 56      # New York: no rule ticket may be open then
def close_all(c, pos, why, rec, tries=3):
    """Close these positions. What fails is looked up (its answer may only have got lost) and tried again; rec['left'] = the ids that are still open after all that (25 Dec: one refused closing used to
    stay open while the day - or, at the target, the whole bot - stopped)."""
    rec['closed'] = []; rec['why'] = why; left = list(pos)
    for k in range(tries):
        bad = []
        for p in left:
            try: rec['closed'].append([p['id'], c.close_position(p['id'], p['volume'])])
            except Exception as e: rec['closed'].append([p['id'], f'error: {e}']); bad.append(p)
        if not bad: left = []; break
        try: now_ = {q['id']: q for q in c.positions()}; left = [now_[p['id']] for p in bad if p['id'] in now_]
        except Exception: left = bad; break                                                # the line is gone: the caller comes back over a new one
        if not left: break
        time.sleep(.4 * (k + 1))
    if left: rec['left'] = [p['id'] for p in left]

def place_stops(c, st, day_ref, eq, rec, mode, digits=None):
    """Server-side backstop: one adverse move f (the same % for every position) that takes equity down to the firm's
    nearest limit plus a buffer. f = room / total notional, capped at 50%."""
    start = st['start_balance']; lim = limits(st); floor = max(day_ref - (lim['day'] - STOP_BUFFER) * start, start * (1 - lim['total'] + STOP_BUFFER))
    allp = c.positions(); pos = [p for p in allp if is_core(p)]; rec['stops'] = []
    if not pos: return
    px = {}; notional = 0.0; rule_risk = 0.0
    rules_ = [q for q in allp if not is_core(q) and not is_flow(q)]; names = {}          # rule trades AND hand-placed ones: their risk comes off the room
    if any(not is_mine(q) for q in rules_): rec['manual_positions'] = sum(not is_mine(q) for q in rules_)
    if rules_:
        try: names = {v: k for k, v in c.symbols().items()}
        except Exception: names = {}
    for p in rules_:                                          # rule trades carry their own stops: their worst case comes off the room
        try: b, a = c.quote(p['symbol']); m = (b + a) / 2
        except Exception: m = p['price']
        r_ = p['volume'] / 100 * (abs(m - p['sl']) if p.get('sl') else 0.05 * m)   # in the symbol's quote currency
        if norm(names.get(p['symbol'], '')).endswith('JPY'): r_ /= m                  # e.g. the Gotobi USDJPY leg: yen -> USD (Gemini 11th)
        rule_risk += r_
    rec['rule_risk'] = round(rule_risk, 2)
    for p in pos:
        if p['symbol'] not in px:
            try: px[p['symbol']] = c.quote(p['symbol'])
            except Exception as e: px[p['symbol']] = None; rec.setdefault('stop_notes', []).append(f'no quote for {p["symbol"]}: {e}')
        q = px[p['symbol']]; notional += p['volume'] / 100 * (sum(q) / 2 if q else p['price'])
    room = eq - floor - rule_risk; f = min(0.5, room / notional) if notional else 0.5
    rec['stop_move_pct'] = round(100 * f, 2)
    if f <= 0: rec.setdefault('stop_notes', []).append(f'no room left for stops (room {room:.2f}): the guard is the only protection'); return
    if digits is None:
        try: digits = {k: v['digits'] for k, v in c.symbol_info(sorted({p['symbol'] for p in pos})).items()}
        except Exception: digits = {}
    for p in pos:
        if not px[p['symbol']]:                                     # 25 Dec (random evenings): the line went at this quote, and the new core had no stop with nobody noticing
            if not p.get('sl') and mode in ('trade', 'guard'): rec['stops'].append([p['id'], None, 'NO STOP, error: no quote'])
            continue
        b, a = px[p['symbol']]; nd = digits.get(p['symbol'], 2)
        stop = math.floor(b * (1 - f) * 10 ** nd) / 10 ** nd if p['side'] == 'BUY' else math.ceil(a * (1 + f) * 10 ** nd) / 10 ** nd
        if p.get('sl') and abs(p['sl'] / stop - 1) < 0.001: continue
        if mode in ('trade', 'guard'):
            for k in range(2):
                try: rec['stops'].append([p['id'], stop, c.set_stop(p['id'], stop)]); break
                except Exception as e:
                    if k: rec['stops'].append([p['id'], stop, f'error: {e}' if p.get('sl') else f'NO STOP, error: {e}'])
                    else: time.sleep(1)
        else: rec['stops'].append([p['id'], stop, 'would set'])

def guard(c, st, rec, mode):
    """Day and total loss guards. Returns (stop trading now?, equity, day reference)."""
    now = dt.datetime.now(SERVER); day = now.date().isoformat(); eq, bal = c.equity(); start = st['start_balance']; lim = limits(st)
    hit = lambda e: e < start * lim['floor'] or (day in st['day'] and st['day'][day]['ref'] - e >= lim['guard'] * start)
    if mode in ('trade', 'guard') and hit(eq):                      # 2 Jan (failure drill): one wrong answer from the broker closed everything and stopped the bot for good. So it is asked twice, a second apart
        time.sleep(1); first = eq; eq, bal = c.equity()
        if not hit(eq): rec['wrong_reading'] = round(first, 2); note_event(dict(at=rec.get('ts_ny'), kind='wrong_reading', why=f'equity read as {first:.2f}, a second later {eq:.2f}'))
    new_day = day not in st['day']
    d = st['day'].setdefault(day, dict(ref=max(eq, bal), first_seen=now.strftime('%H:%M'), bal0=round(bal, 2)))
    if new_day: score_day(st, day, eq, bal, mode)
    st['day'] = {k: v for k, v in st['day'].items() if k >= (now.date() - dt.timedelta(days=10)).isoformat()}
    rec.update(equity=round(eq, 2), balance=round(bal, 2), day_ref=round(d['ref'], 2), server_day=day,
               profitable_days=len(st.get('prof_days', [])))
    pos = c.positions()
    write_widget(st, eq, bal, d, day, len(pos), mode)
    if eq < start * lim['floor']:
        if mode in ('trade', 'guard'):
            close_all(c, pos, f'equity {eq:.2f} < {lim["floor"]:.1%} of {start}', rec)
            if not rec.get('left'): KEEP.add(STOP, f'{rec["ts_ny"]} {rec["why"]}')      # 25 Dec: stopped for good only once everything is out
        else: rec['would'] = 'close everything and STOP (total guard)'
        return True, eq, d['ref']
    if d['ref'] - eq >= lim['guard'] * start or d.get('halted'):
        if mode in ('trade', 'guard') and pos: close_all(c, pos, f'day loss {d["ref"] - eq:.2f} >= {lim["guard"]:.1%} of {start}', rec)
        if mode in ('trade', 'guard'): d['halted'] = True
        rec['halted_today'] = True; return True, eq, d['ref']
    return False, eq, d['ref']

def score_day(st, day, eq, bal, mode):
    """At the first look of a server day (the guard runs just after server midnight): did the day that just ended count
    as a profitable day the way The5ers counts it - min(balance, equity) now minus the balance at the previous day's
    first look, at least PROF_DAY of the start balance? Counted per phase; a new phase starts a new count."""
    if st.get('prof_phase') != phase_of(st): st['prof_phase'] = phase_of(st); st['prof_days'] = []
    prev = max((k for k in st['day'] if k < day and 'bal0' in st['day'][k]), default=None)
    if prev is None or mode not in ('trade', 'guard'): return
    v = min(bal, eq) - st['day'][prev]['bal0']; st['day'][prev]['booked'] = round(v, 2)
    if v >= PROF_DAY * st['start_balance'] and prev not in st['prof_days']: st['prof_days'].append(prev)

def login_tag(login):
    """The repo is public: state.json keeps a short hash of the account login, never the number itself."""
    import hashlib
    return hashlib.sha256(str(login).encode()).hexdigest()[:12]

def safety(c, st, t, ccy):
    st.pop('login', None) if st.get('login') is None else None
    tag = login_tag(c.login)
    if st.get('login_tag') is None: st['login_tag'] = tag
    if st['login_tag'] != tag:
        raise Refuse('connected to a different account than state.json is for: new phase? reset state.json (login_tag, start_balance, phase) first')
    if ccy != 'USD': raise Refuse(f'account currency is {ccy}, the bot only sizes in USD')
    if abs(t['balance'] / st['start_balance'] - 1) > 0.20:
        raise Refuse(f'balance {t["balance"]} is more than 20% from start_balance {st["start_balance"]}: wrong account or state')

def done_today(today):
    """Did a daily run finish today? One that broke halfway does not count: the next one puts right what is missing (25 Dec: it used to say 'already done', with the core perhaps in without a stop)."""
    if not os.path.exists(LOG): return False
    def row(x):                                                                  # 2 Jan (failure drill): a line that was only half written must not stop the daily job for good
        try: return json.loads(x)
        except ValueError: return {}
    return any(r.get('mode') == 'trade' and r.get('legs') and not r.get('error') and str(r.get('ts_ny'))[:10] == today.isoformat() for r in map(row, open(LOG)))
def run(mode, force, crypto_refresh=False, tries=3):
    """main(), once more over a new line if it broke halfway (25 Dec). It looks at the account before every step, so the next try only does what is still missing. Never for reset-cycle: that one counts a payout."""
    for k in range(tries):
        try: return main(mode, force, crypto_refresh)
        except Exception as e:
            if k == tries - 1 or mode not in ('trade', 'guard'): raise
            print(f'try {k + 1} broke: {type(e).__name__}: {e}'[:200]); time.sleep(30 * (k + 1))
def need_all(rec, mode):
    """Something that has to be out is still in, or a position has no stop at all: that is a failed run (run() tries again)."""
    if mode not in ('trade', 'guard'): return
    if rec.get('left'): raise RuntimeError(f"{len(rec['left'])} position(s) would not close")
    bad = [x[2] for x in rec.get('stops', []) if str(x[2]).startswith('NO STOP')] + [x[1] for x in rec.get('rule_tickets_left_over', []) if str(x[1]).startswith('error')] + [x for x in (rec.get('currency_ticket_error'),) if x]
    if bad: raise RuntimeError(f'not done: {bad[0]}'[:200])
def main(mode, force, crypto_refresh=False):
    import ctrader
    now = dt.datetime.now(NY); today = now.date(); rec = dict(ts_ny=now.strftime('%Y-%m-%d %H:%M'), mode=mode)
    # reset-cycle places no order and comes BEFORE the STOP file is deleted, so it may run while the bot is stopped
    if os.path.exists(STOP) and mode not in ('check', 'spreads', 'reset-cycle'): rec['skip'] = 'prop/STOP exists; delete it by hand to restart'; return log(rec)
    st = load_state(); rec['phase'] = st['phase']
    if mode in ('dry', 'trade'):
        from run_days import trading, next_session
        if not force:
            if not trading(today): return print('not a US trading day')
            from run_days import half_day
            lo, hi = (12 * 60 + 35, 12 * 60 + 55) if half_day(now.date()) else (15 * 60 + 35, 16 * 60 + 30)   # half days close 13:00
            if not (lo <= now.hour * 60 + now.minute <= hi): return print(f'outside {lo // 60}:{lo % 60:02d}-{hi // 60}:{hi % 60:02d} New York')
            if done_today(today): return print('already done today')
        import core                                              # all slow network reads BEFORE the cTrader session opens
        inp = core.inputs(next_session(today).isoformat(), today.isoformat()); w = min(WMAX, max(0.0, float(inp['w'])))
        # crypto: the trend signal is refreshed once a week (as tested: every 5 days); the SIZE follows today's multiplier
        # every day, like every other leg in the simulator. --crypto forces a refresh.
        week = list(today.isocalendar()[:2]); fresh = st.get('crypto_week') != week or not st.get('crypto_w') or crypto_refresh
        no_crypto = all(v['S'] == 0 for v in SIZES.values())
        wts = {'BTC': 0.0, 'ETH': 0.0} if no_crypto else ({leg: crypto_weight(yahoo_closes(YAHOO[leg])) for leg in ('BTC', 'ETH')} if fresh else dict(st['crypto_w']))
        rec.update(w=w, vxn=inp.get('vxn'), crypto_weights={k: round(v, 4) for k, v in wts.items()}, crypto_signal='refreshed' if fresh else 'this week\'s')
    for k in range(6):                                          # 25 Dec: the server may be away for a moment; no job is lost for that
        try: c = ctrader.connect_from_env(); break
        except Exception as e:
            print(f'connect, try {k + 1}: {type(e).__name__}: {e}'[:200])
            if k == 5: raise
            time.sleep(10 * (k + 1))
    try:
        t = c.trader(); ccy = c.asset_name(t['deposit_asset']); allsyms = c.symbols(); syms = find_symbols(allsyms)
        info = c.symbol_info([s['id'] for s in syms.values()]) if syms else {}
        if mode == 'check':
            eq, bal = c.equity()
            import rules as RL
            print(json.dumps(dict(login_tag=login_tag(c.login), broker=c.broker, live_host=c.is_live_host, currency=ccy, account_type=t.get('account_type'),
                                  rule_symbols=RL.rule_symbols(allsyms), balance=bal, equity=round(eq, 2),
                                  leverage=t['leverage'], matched=syms, missing=[k for k in NAMES if k not in syms],
                                  sizes={k: dict(info[v['id']], min_units=info[v['id']]['min_vol'] / 100, step_units=info[v['id']]['step'] / 100) for k, v in syms.items()},
                                  positions=c.positions(), state=st), indent=1, default=str)); return
        if mode == 'spreads':                                       # read-only: what the open / midday / close really cost
            import rules as RL
            rs = RL.rule_symbols(allsyms); out = dict(ts_ny=rec['ts_ny'], mode='spreads')
            by = {norm(k_): (k_, v_) for k_, v_ in allsyms.items()}                   # Gemini 8th pass: the flow sleeves' markets too
            for leg, names in SPREAD_EXTRA.items():
                hit = next((by[norm(n_)] for n_ in names if norm(n_) in by), None)
                if hit: rs[leg] = dict(name=hit[0], id=hit[1])
            for k, v in rs.items():
                try: b_, a_ = c.quote(v['id']); si = c.symbol_info([v['id']])[v['id']]
                except Exception as e: out[k] = dict(symbol=v['name'], error=f'{type(e).__name__}: {e}'[:120]); continue   # one bad symbol never stops the log
                out[k] = dict(symbol=v['name'], bid=b_, ask=a_, spread=round(a_ - b_, 5), spread_bp=round(1e4 * (a_ - b_) / ((a_ + b_) / 2), 3),
                              min_units=si['min_vol'] / 100, step_units=si['step'] / 100, swap_long=si.get('swap_long'), swap_short=si.get('swap_short'),
                              swap_type=si.get('swap_type'), swap_3day=si.get('swap_3day'), swap_weekends=si.get('swap_weekends'),
                              pip_position=si.get('pip_position'), digits=si.get('digits'), commission=si.get('commission'), commission_type=si.get('commission_type'))   # swap units (Gemini)
            with open(os.path.join(HERE, 'spreads.jsonl'), 'a') as f: f.write(json.dumps(out) + '\n')
            return print(json.dumps(out))
        if mode == 'reset-cycle':                                   # after a payout or a scale-up (funded): new start, new count
            if st.get('login_tag') not in (None, login_tag(c.login)): raise Refuse('different account than state.json: not resetting')
            eq, bal = c.equity(); old = st['start_balance']; new = official_start(bal); paid = os.environ.get('PAID', '').strip()
            if phase_of(st) == 'funded' and new <= old * 1.0005 and not paid:   # a payout, not a new level: what left the account still counts towards the +10%
                raise Refuse(f'balance {bal:.2f} is still level {old:g}: give the profit that left the account (the whole amount before the split) as "paid"; 0 if none')
            lp = 0.0 if phase_of(st) != 'funded' or new > old * 1.0005 else round(float(st.get('level_paid') or 0) + float(paid), 2)
            st.update(start_balance=new, prof_days=[], prof_phase=phase_of(st), level_paid=lp)
            st['last_close_equity'] = round(eq, 2)                          # (Gemini 11th) no fake -x% swing for the vol brake,
            sday = dt.datetime.now(SERVER).date().isoformat()                # and no same-day guard trip from the payout itself
            st.setdefault('day', {})[sday] = dict(st['day'].get(sday, {}), ref=max(eq, bal), bal0=round(bal, 2), first_seen=dt.datetime.now(SERVER).strftime('%H:%M'))
            save_state(st)
            rec.update(reset=f'start balance {old} -> {st["start_balance"]} (balance {round(bal, 2)}), profitable days cleared, paid out on this level so far {lp}'); return log(rec)
        safety(c, st, t, ccy)
        if mode in ('trade', 'guard') and any(is_flow(p) for p in c.positions()):   # the net under prop/flows.py
            try: import flows; rec['currency_tickets_left_over'] = flows.sweep(c)
            except Exception as e: rec['currency_ticket_error'] = str(e)[:200]
        if mode in ('trade', 'guard') and rules_shut(now):                          # 25 Dec: rule tickets never stay overnight; the net for a loop that could not close one (or died)
            for p in [p for p in c.positions() if is_rule(p) and not is_flow(p) and not (p.get('label') or '').startswith(RULE_LABEL + '-gotobi')]:
                try: rec.setdefault('rule_tickets_left_over', []).append([p['id'], c.close_position(p['id'], p['volume'])])
                except Exception as e: rec.setdefault('rule_tickets_left_over', []).append([p['id'], f'error: {e}'[:120]])
        stop_now, eq, ref = guard(c, st, rec, mode)
        if mode == 'guard' or stop_now:
            if not stop_now: place_stops(c, st, ref, eq, rec, mode)
            need_all(rec, mode); save_state(st); return log(rec)
        legs = ('core',) if no_crypto and not any(p['symbol'] in [syms[k]['id'] for k in ('BTC', 'ETH') if k in syms] for p in own_positions(c)) else ('core', 'BTC', 'ETH')
        missing = [k for k in legs if k not in syms]                      # crypto off (batch 98): BTC / ETH not needed
        if missing: raise Refuse(f'symbols not found: {missing}')
        if mode == 'trade': update_swing(st, eq)
        sz = SIZES[phase_of(st)]; mlt, mnotes = size_mult(st, eq); rec.update(size_mult=round(mlt, 3), size_notes=mnotes)
        pos = own_positions(c); rec['legs'] = []
        bid, ask = c.quote(syms['core']['id']); px = {'core': (bid + ask) / 2}
        targets = {}
        from run_days import next_session as _ns
        import calendar_us as _cal
        nd = _ns(today); nxt = nd.isoformat(); pf = PRE_FOMC and nxt in _cal.FOMC
        f3 = THIRD_FRIDAY and nd.weekday() == 4 and 15 <= nd.day <= 21
        vol, note = to_volume(mlt * sz['C'] * (w * (1.5 if f3 else 1.0) + (1.0 if pf else 0.0)) * eq / px['core'], info[syms['core']['id']]); rec['core_note'] = note
        if f3:
            xv3, _ = to_volume(mlt * sz['C'] * 0.5 * w * eq / px['core'], info[syms['core']['id']]); rec['third_friday'] = dict(day=nxt, extra_volume=xv3)
            if mode == 'trade': st['f3_extra'] = dict(day=nxt, volume=xv3)          # prop/rules.py sells this at Friday's open
        if pf:
            xv, _ = to_volume(mlt * sz['C'] * eq / px['core'], info[syms['core']['id']]); rec['pre_fomc'] = dict(day=nxt, extra_volume=xv)
            if mode == 'trade': st['fomc_extra'] = dict(day=nxt, volume=xv)        # prop/rules.py sells this at 13:55 on the Fed day
        cur = net_volume(pos, syms['core']['id'])
        ph_ = phase_of(st); booked = len(st.get('prof_days', [])) if st.get('prof_phase') == ph_ else 0
        dref = st['day'].get(rec.get('server_day'), {}).get('bal0')
        book = REALIZE_DAILY and booked < MIN_PROF_DAYS and dref is not None and eq - dref >= BOOK_AT * st['start_balance']
        rec['book_core'] = bool(book)
        fs = st['day'].get(rec.get('server_day'), {}).get('first_seen', '')
        if fs and not ('00:00' <= fs < '01:00'): rec['warn_day_start'] = f'day start balance first seen at {fs} server time, not just after midnight: booking may misjudge the day'
        if cur and not book and not pf and not f3 and abs(vol - cur) < MIN_CHANGE * abs(cur): vol = cur   # small change: leave it
        targets['core'] = vol
        cw = sum(abs(x) for x in wts.values()) * sz['S'] * mlt; cap = min(1.0, MAX_CRYPTO / cw) if cw else 1.0
        if cap < 1: rec['crypto_cap'] = f'crypto scaled x{cap:.2f} to stay under {MAX_CRYPTO:g}x equity'
        for leg in legs[1:]:
            sid = syms[leg]['id']; b, a = c.quote(sid); px[leg] = (b + a) / 2
            v, nt = to_volume(abs(cap * mlt * sz['S'] * wts.get(leg, 0.0) * eq) / px[leg], info[sid])
            v = int(math.copysign(v, wts[leg])) if wts.get(leg) else 0; cur = net_volume(pos, sid)
            if cur and v and (cur > 0) == (v > 0) and abs(v - cur) < MIN_CHANGE * abs(cur): v = cur   # small change: leave it
            targets[leg] = v; rec[f'{leg}_note'] = nt
        expo = sum(abs(targets[k]) / 100 * px.get(k, 0) for k in targets) / eq
        rec['exposure_x_equity'] = round(expo, 2)
        if expo > MAX_EXPOSURE: raise Refuse(f'exposure {expo:.2f} x equity would pass the cap {MAX_EXPOSURE}')
        for leg in legs: set_leg(c, leg, syms[leg], targets[leg], own_positions(c), mode, rec, realize=book and leg == 'core')
        ph = phase_of(st); bal_now = c.equity()[1]
        if ph in TARGET and bal_now >= st['start_balance'] * (1 + TARGET[ph]):
            rec['target'] = (f'{ph} target booked ({bal_now:.2f}); profitable days so far {len(st.get("prof_days", []))} of {MIN_PROF_DAYS}'
                             ' - The5ers should move the account on once both are met')
        if mode == 'trade' and fresh: st['crypto_week'] = week; st['crypto_w'] = wts
        eq2, _ = c.equity(); place_stops(c, st, ref, eq2, rec, mode); need_all(rec, mode)
        save_state(st); log(rec)
    except Refuse as e:
        rec['refused'] = str(e); save_state(st); log(rec)
    except Exception as e:
        rec['error'] = f'{type(e).__name__}: {e}'; rec['trace'] = traceback.format_exc()[-1500:]; save_state(st); log(rec); raise
    finally: c.close()

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('check', 'dry', 'trade', 'guard', 'spreads', 'reset-cycle') else 'check'
    run(mode, '--force' in sys.argv, '--crypto' in sys.argv)
