"""USDJPY Gotobi leg B on The5ers (batches 122-123; live guards from Gemini's 10th pass).

On a Gotobi day (the 5th/10th/15th/20th/25th/30th or the last day of February; a weekend or Japanese holiday moves it to
the previous Tokyo business day), SELL USDJPY just after the 09:55 JST Tokyo fix (00:55 UTC), server-side stop 0.25 x
ATR14, flat at 02:25 UTC = 11:25 Tokyo (`LATE`, batch 278; 01:30 before that). Risk 1.00% of equity in every stage (0.75% funded until 23 Dec, batch 137), times the daily bot's size_mult (Step 2,
lock-in) but NOT its Nasdaq vol brake (batch 127 got_free) - exactly the backtest.

Guards: skip Bank of Japan decision days; skip if prop/STOP exists or the daily guard says stop; skip if equity is already
2.5% of the start balance below the day's reference; spread (<= 1.0 pip) and size are settled at 00:54:30, the order is sent at
00:54:59.8 so it fills on the fix second (if the quote failed or was wide: polling until 00:55:18, else skip); close at 02:25 (retried for ten minutes) and sweep any leftover Gotobi position two minutes later.

Modes: dry (default: everything except orders), trade (real orders - only once Dru says go), spreads (read-only quotes at
00:50, 00:55, 01:15, 01:30, 02:25 UTC whatever the date). Run from 00:40 UTC; it waits for each time itself.
Log: prop/gotobi_log.jsonl."""
import os, sys, json, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
import bot as B
import holidays
UTC = dt.timezone.utc
RISK = {'step1': 0.010, 'step2': 0.010, 'funded': 0.010}
ATR_K = 0.25; MAX_SPREAD = 0.010; DAY_SKIP = 0.025; LABEL = 'argon-rule-gotobi'
CONNECT_AT = (0, 46, 0); PREP = (0, 54, 30); ENTRY = (0, 54, 59, 800000); ENTRY_UNTIL = (0, 55, 18)
LATE = True                                              # batch 278 (26 Dec 2026): out at 11:25 Tokyo instead of 10:30, same size, same stop. It missed one of eight checks (its own Sharpe since 2021, 1.40 against 1.47), so only with Dru's own yes. False = as before.
EXIT, SWEEP = ((2, 25, 0), (2, 27, 0)) if LATE else ((1, 30, 0), (1, 32, 0))
# (23 Dec, analysis/fixsec.py: 1,219 Gotobi days of ticks. The backtest sells at the first tick of 00:55:00; USDJPY then drops 0.4-0.6 bp within
#  3 seconds, so the old 00:55:03 send gave away 7 / 28 / 17% of the leg's gross gain (2010-14 / 2015-20 / 2021-26).)
SAMPLES = ((0, 50, 0), (0, 55, 0), (1, 15, 0), (1, 30, 0), (2, 25, 0))
BOJ = {'2026-12-18', '2027-01-22', '2027-03-18', '2027-04-28', '2027-06-11', '2027-07-22', '2027-09-22', '2027-10-29', '2027-12-17'}
# (BoJ decision = the 2nd meeting day; boj.or.jp "Scheduled Dates of Monetary Policy Meetings in 2027", 31 Jul 2026)
LOG = os.path.join(HERE, 'gotobi_log.jsonl')
JP = holidays.Japan(years=range(2025, 2030))
for _y in range(2025, 2030): JP.update({dt.date(_y, 12, 31): 'bank holiday', dt.date(_y, 1, 2): 'bank holiday', dt.date(_y, 1, 3): 'bank holiday'})   # Tokyo banks shut

def gotobi_days(y, mo):
    import calendar
    ks = [5, 10, 15, 20, 25] + ([30] if mo != 2 else [calendar.monthrange(y, 2)[1]])
    out = set()
    for k in ks:
        d = dt.date(y, mo, k)
        while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
        out.add(d)
    return out
def is_gotobi(d): return d in gotobi_days(d.year, d.month) or d in gotobi_days(*((d.year, d.month + 1) if d.month < 12 else (d.year + 1, 1)))

def log(rec):
    with open(LOG, 'a') as f: f.write(json.dumps(rec) + '\n')

def at(d, hms): return dt.datetime(d.year, d.month, d.day, *hms, tzinfo=UTC)
def wait_until(t, c=None, now=lambda: dt.datetime.now(UTC), sleep=time.sleep):
    while True:
        s = (t - now()).total_seconds()
        if s <= 0: return
        sleep(min(s, 10))
        if c is not None and s > 10:
            try: c.ping()
            except Exception: pass

def usdjpy(c):
    for name, sid in c.symbols().items():
        if B.norm(name) == 'USDJPY': return name, sid
    raise B.Refuse('USDJPY not found on this account')

def atr14(c, sid, today, now):
    """ATR14 from UTC-day bars, Sundays left out (as analysis/flows.py) - built from ONE call of hourly bid bars over 28
    days (Gemini 11th: 21 one-minute calls risked cTrader's historical-data rate limit)."""
    t0 = at(today - dt.timedelta(days=28), (0, 0, 0)); bars = c.trendbars(sid, t0.timestamp() * 1000, at(today, (0, 0, 0)).timestamp() * 1000, period='H1')
    day = {}
    for ts, o, h, l, cl in bars:
        d = dt.datetime.fromtimestamp(ts, UTC).date()
        if d.weekday() == 6 or d >= today: continue
        x = day.get(d)
        day[d] = (h, l, cl) if x is None else (max(x[0], h), min(x[1], l), cl)
    ds = sorted(day); trs = []
    for p, d in zip(ds, ds[1:]):
        h, l, _ = day[d]; pc = day[p][2]; trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    if len(trs) < 14: raise B.Refuse(f'only {len(trs)} days of bars for ATR14')
    return sum(trs[-14:]) / 14

def sample(c, sid, tag):
    try: b, a = c.quote(sid); return dict(at=tag, bid=b, ask=a, spread_pips=round((a - b) / 0.01, 2))
    except Exception as e: return dict(at=tag, error=f'{type(e).__name__}: {e}'[:120])   # a quote failure never strands the position

def main(mode='dry', now=lambda: dt.datetime.now(UTC), sleep=time.sleep, connect=None):
    if mode not in ('dry', 'trade', 'spreads'): raise SystemExit(f'unknown mode {mode}')
    t = now(); today = t.date(); rec = dict(ts_utc=t.isoformat(timespec='seconds'), ts_ny=t.astimezone(B.NY).strftime('%Y-%m-%d %H:%M'), mode=mode, day=today.isoformat())
    if mode != 'spreads':
        if not is_gotobi(today): rec.update(kind='not_gotobi'); log(rec); return rec
        if today.isoformat() in BOJ: rec.update(kind='skip', reason='Bank of Japan decision day'); log(rec); return rec
        if os.path.exists(B.STOP): rec.update(kind='skip', reason='prop/STOP exists'); log(rec); return rec
    import ctrader
    wait_until(at(today, CONNECT_AT), None, now, sleep)   # (Gemini 12th) no socket open for 45 min of pings before entry
    for k in range(12):                                    # 25 Dec: one refused connection at 00:46 used to cost the night; there are eight minutes
        try: c = (connect or ctrader.connect_from_env)(); break
        except Exception as e:
            rec.setdefault('connect_errors', []).append(f'{type(e).__name__}: {e}'[:120])
            if k == 11 or now() > at(today, (0, 53, 0)): rec.update(kind='skip', reason='no connection'); log(rec); raise
            sleep(10 + 5 * k)
    def reconnect(c, why):                                 # a failed reconnect is logged and retried, never fatal
        try: c.close()
        except Exception: pass
        try: return (connect or ctrader.connect_from_env)()
        except Exception as e: rec.setdefault('close_errors', []).append(f'{why} reconnect: {type(e).__name__}: {e}'[:120]); return c
    try:
        name, sid = usdjpy(c); si = c.symbol_info([sid])[sid]; rec['symbol'] = name; rec['spreads'] = []
        rec['symbol_info'] = {k: si.get(k) for k in ('min_vol', 'step', 'max_vol', 'commission', 'commission_type', 'swap_long', 'swap_short', 'pip_position')}
        if mode == 'spreads':
            for hms in SAMPLES:
                wait_until(at(today, hms), c, now, sleep); rec['spreads'].append(sample(c, sid, '%02d:%02d' % hms[:2]))
            rec['kind'] = 'spreads'; log(rec); return rec
        bst = B.load_state(); ph = B.phase_of(bst)
        t_ = c.trader(); B.safety(c, bst, t_, c.asset_name(t_['deposit_asset']))              # same account as state.json, USD
        stop_now, eq, ref = B.guard(c, bst, rec, 'trade' if mode == 'trade' else 'dry')
        if mode == 'trade': B.save_state(bst)
        if stop_now: rec.update(kind='skip', reason='daily guard says stop'); log(rec); return rec
        skip = DAY_SKIP * B.limits(bst)['day'] / B.FIRM_DAY                                     # half the firm's day limit: 2.5%, on 50K to 200K accounts 2%
        if eq <= ref - skip * bst['start_balance']: rec.update(kind='skip', reason=f'equity {eq:.2f} already {100 * skip:g}% under the day reference {ref:.2f}'); log(rec); return rec
        mlt, notes = B.size_mult(bst, eq, brake=False); risk_usd = RISK[ph] * mlt * eq   # b127: no Nasdaq vol brake on this leg
        a = atr14(c, sid, today, now()); dist = ATR_K * a
        rec.update(phase=ph, equity=round(eq, 2), size_mult=round(mlt, 3), size_notes=notes, risk_usd=round(risk_usd, 2), atr14=round(a, 4), stop_dist=round(dist, 4))
        wait_until(at(today, SAMPLES[0]), c, now, sleep); rec['spreads'].append(sample(c, sid, '00:50'))
        import rules as RL                                     # loaded now, not in the entry second
        def look():                                            # one quote; None if it fails or the spread is too wide
            nonlocal c
            try: b, ak = c.quote(sid)
            except Exception as e:
                rec.setdefault('quote_errors', []).append(f'{type(e).__name__}: {e}'[:120])
                if RL.is_lost(e): c = reconnect(c, 'quote')     # 25 Dec: the line died before the entry - a new one, there is time
                return None
            return (b, ak) if ak - b <= MAX_SPREAD + 1e-9 else None
        wait_until(at(today, PREP), c, now, sleep); q = look()
        wait_until(at(today, ENTRY), c, now, sleep)
        while q is None and now() <= at(today, ENTRY_UNTIL):
            q = look()
            if q is None: sleep(1)
        if q is None: rec.update(kind='skip', reason=f'spread above {MAX_SPREAD / 0.01:.1f} pip until 00:55:18'); log(rec); return rec
        b, ak = q; mid = (b + ak) / 2; units = risk_usd * mid / dist; vol, vnote = B.to_volume(units, si)
        rec['entry_quote'] = dict(bid=b, ask=ak, spread_pips=round((ak - b) / 0.01, 2)); rec['sent_at'] = now().strftime('%H:%M:%S.%f')[:12]
        rec.update(volume=vol, volume_note=vnote, stop_price=round(b + dist, 3))
        if vol <= 0: rec.update(kind='skip', reason='size under the minimum'); log(rec); return rec
        if mode == 'dry': rec['kind'] = 'would_sell'
        else:
            try: r = c.market(sid, 'SELL', vol, label=LABEL, comment='gotobi leg B', rel_stop=RL.rel_stop(dist, si.get('digits', 3)))
            except Exception as e:                                    # 17 Dec: same recovery as the rule entries
                r, note = RL.recover_order(c, dict(id=sid), dict(side=-1), vol, 'gotobi leg B', b + dist, si, e, label=LABEL)
                rec['order_note'] = note[:300]
                if r is None and not (RL.is_lost(e) or RL.is_lost(note)): rec.update(kind='skip', reason='order failed: ' + note[:200]); log(rec); return rec
                if r is None:                                   # 25 Dec: only the answer is lost - the short may be in: stay, see that it has its stop, and close whatever carries our label at the exit
                    for k in range(4):
                        try:
                            for p in [p for p in c.positions() if p.get('label') == LABEL and not p.get('sl')]: c.set_stop(p['id'], round(b + dist, si.get('digits', 3)))
                            break
                        except Exception as e3: rec.setdefault('close_errors', []).append(f'after a lost answer: {type(e3).__name__}: {e3}'[:120]); sleep(1 + k); c = reconnect(c, 'order')
            rec.update(kind='sold' if r else 'order answer lost', fill=r)
        for hm in ((1, 15), (1, 30)):                          # 01:30 = what the old exit would have got
            if (*hm, 0) < EXIT: wait_until(at(today, (*hm, 0)), c, now, sleep); rec['spreads'].append(sample(c, sid, '%02d:%02d' % hm))
        wait_until(at(today, EXIT), c, now, sleep); rec['spreads'].append(sample(c, sid, '%02d:%02d' % EXIT[:2]))
        if mode == 'trade':
            def close_mine(c):
                for p in [p for p in c.positions() if p.get('label') == LABEL]: c.close_position(p['id'], p['volume'])
            for k in range(30):                                # (Gemini 11th) a dropped socket reconnects instead of stranding the short; 25 Dec: for about ten minutes, not three times
                try: close_mine(c); break
                except Exception as e:
                    rec.setdefault('close_errors', []).append(f'{type(e).__name__}: {e}'[:120]); del rec['close_errors'][12:]; sleep(min(25, 2 * (k + 1))); c = reconnect(c, 'close')
            wait_until(at(today, SWEEP), c, now, sleep)
            for k in range(3):
                try:
                    left = [p for p in c.positions() if p.get('label') == LABEL]; close_mine(c); rec['left_after_sweep'] = len(left); break
                except Exception as e:
                    rec.setdefault('close_errors', []).append(f'sweep: {type(e).__name__}: {e}'[:120]); sleep(2); c = reconnect(c, 'sweep')
            try: eq2, _ = c.equity(); rec['pnl_pct'] = round((eq2 - eq) / bst['start_balance'] * 100, 3)
            except Exception as e: eq2 = None; rec['pnl_pct'] = None; rec.setdefault('close_errors', []).append(f'equity: {e}'[:120])
            bst['gotobi'] = dict(day=today.isoformat(), pnl_pct=rec['pnl_pct']); B.save_state(bst)
        log(rec); return rec
    except B.Refuse as e:
        rec.update(kind='refused', reason=str(e)); log(rec); return rec
    finally:
        try: c.close()
        except Exception: pass

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
