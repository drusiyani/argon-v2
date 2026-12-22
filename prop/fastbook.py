"""Fast signals for the prop bot (22 Dec 2026; batch 141: faster entries are worth +8-10% net a campaign in both eras).

The full book (mirror/intraday.compute) rebuilds ~300 days of trades every minute: ~14 s on the UK server. Only two things
in it need more than ~6 weeks of history: which QuantLab / noise-band variant the monthly re-pick uses. That choice depends
on finished months only, so it cannot change during a session. So:
  1. once, before the open (warm_up): the full book runs, as before, and gives this month's two variant picks;
  2. every minute: the SAME official rule functions (research/common.py) run on a root holding the last KEEP days of NQ
     (and ES on 3rd Fridays), and today's trades of the picked variants go through the same cost rule and the same output
     shape as mirror/intraday.run_book;
  3. the gate: at warm-up both paths must give identical trades on the last GATE_DAYS sessions, or the whole session uses
     the old path. Any error in a fast check also falls back to the old path for that check.
Also here: Yahoo is fetched before the minute ends (its bars are ~10 minutes old anyway), and a check waits up to
BAR_WAIT_S for the broker's bar of the minute that just closed (21 Dec: the 09:34 bar was not there at 09:35:01, so the
09:35 entry was seen a minute late; that happened in 10 of 1,122 live minutes).
mirror/ and research/ are not changed; the Capital.com demo mirror keeps the old path."""
import os, sys, json, time, glob, shutil, traceback, datetime as dt, importlib.util
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
NY = ZoneInfo('America/New_York'); UTC = dt.timezone.utc
KEEP = 60                                               # calendar days in the short root (the noise band needs 21 full sessions)
GATE_DAYS = 10                                          # sessions compared with the full book before every open
BAR_WAIT_S = 4.0                                        # longest wait for the broker's last finished bar
F = ('id', 'side', 'entry_min', 'exit_min', 'entry', 'stop', 'risk_pts', 'contracts', 'state', 'exit', 'strategy', 'sym')

def _mi():
    """mirror/intraday.py as a module (the one prop/rules.py already loaded, if any)."""
    if 'mirror_intraday' in sys.modules: return sys.modules['mirror_intraday']
    sp = importlib.util.spec_from_file_location('mirror_intraday', os.path.join(ROOT, 'mirror', 'intraday.py'))
    m = importlib.util.module_from_spec(sp); sys.modules['mirror_intraday'] = m; sp.loader.exec_module(m); return m

def third_friday(d): return d.weekday() == 4 and 15 <= d.day <= 21

# ---------------------------------------------------------------- inside the worker process
def _nb_load(c, MI):
    """research/common.nb_load, same result, with the file parsing served from the worker's cache."""
    def load(s):
        if s in c._NB: return c._NB[s]
        import collections
        days = collections.defaultdict(dict); off = {}; iid = {}
        for f in sorted(glob.glob(f'{c.ROOT}/data/{c.DATA}/{s}_*.csv.gz')):
            for ts, o, h, l, cl, v, ii in MI._rows(f):
                k = ts // 86400
                if k not in off:
                    d0 = dt.date.fromordinal(719163 + k)
                    off[k] = (int(dt.datetime(d0.year, d0.month, d0.day, 12, tzinfo=UTC).astimezone(NY).utcoffset().total_seconds() / 60),
                              d0.isoformat(), (d0 - dt.timedelta(days=1)).isoformat())
                of, day, prev = off[k]; m = ts % 86400 // 60 + of
                if m < 0: m += 1440; day = prev
                if 570 <= m < 960: days[day][m] = (m, o, h, l, cl, v); iid.setdefault(day, ii)
        out = {d: sorted(v.values()) for d, v in days.items() if len(v) >= 300 and min(v) == 570}
        keys = sorted(out); rl = {b for a, b in zip(keys, keys[1:]) if iid[a] != iid[b]}
        c._NB[s] = (out, rl); return c._NB[s]
    return load

def _modules(root, MI, short):
    """Fresh copies of the official modules from the root, with cached file parsing. short: only the markets in the root."""
    MI._fresh_book_modules(root); import common
    if short:
        def m1():
            if common._G is None:
                full = open(common.ROOT + '/engine/backtest_core.py').read(); assert 'def load_db(sym):' in full
                src = full.split('# Databento futures if we have them')[0].replace('def load_db(sym):', 'def _load_db_original(sym):', 1)
                g = {'__file__': common.ROOT + '/engine/x.py'}; g['load_db'] = lambda sym: MI._fast_load_db(g, sym); exec(src, g)
                syms = sorted({os.path.basename(f).split('_')[0] for f in glob.glob(f'{common.ROOT}/data/databento/*_*.csv.gz')})
                g['B5'] = {x: g['load_db'](x) for x in syms}; common._G = g
            return common._G['M1'], common._G['ROLL_DAYS']
        common.m1 = m1
    common.nb_load = _nb_load(common, MI); return common

def picks_of(c, P, month):
    """The variant the official monthly re-pick uses in `month`, read off the official function itself: one empty probe
    trade per variant is added in that month and the ones that come back are the pick."""
    r = P.raw(); out = {}
    for strat in ('quantlab', 'noiseband'):
        real = [t for t in r[strat] if t['month'] <= month]; vs = sorted({t['variant'] for t in real})
        probe = [dict(strat=strat, sym='NQ', date=month + '-00', month=month, variant=v, gross=0.0, cost=0.0, probe=1) for v in vs]
        got = {t['variant'] for t in c.walkforward(real + probe, 1.0) if t.get('probe')}
        if len(got) != 1: raise RuntimeError(f'{strat}: no single variant pick for {month}: {sorted(got)}')
        out[strat] = got.pop()
    return out

def _nt():
    """analysis/noisetrend.py (the code batch 144 / 146 tested), loaded by path."""
    sp = importlib.util.spec_from_file_location('noisetrend', os.path.join(ROOT, 'analysis', 'noisetrend.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def with_noise_trend(c, P, tr):
    """Batch 144's nt_for_nb: the noise-trend rule instead of the noise band (its own 0.1R cost cap)."""
    return sorted([t for t in tr if t['strat'] != 'noiseband'] + [t for t in _nt().trades(c, 'NQ') if t['cost'] <= P.CONFIG['cost_cap_R']], key=lambda t: (t['date'], t['entry_min']))

def short_book(c, P, day, picks):
    """Portfolio.book(1.0) for the days near `day`, with the monthly picks given. {month: {strategy: variant}}."""
    kw = P.CONFIG['strategies']; out = []; mon = lambda t: picks.get(t['month'], {})
    out += [t for t in c.quantlab('NQ', **kw['quantlab']) if mon(t).get('quantlab') == t['variant']]
    out += [t for t in c.noiseband('NQ', **kw['noiseband']) if mon(t).get('noiseband') == t['variant']]
    out += c.atrband('NQ', **kw['atrband'])
    if third_friday(day): out += c.opex('NQ', **kw['expiry']) + c.opex('ES', **kw['expiry'])
    sk = [t for t in out if t['cost'] > P.CONFIG['cost_cap_R']]
    return sorted([t for t in out if t['cost'] <= P.CONFIG['cost_cap_R']], key=lambda t: (t['date'], t['entry_min'])), sk

def shape(tr, live, risk, equity, last_min, ahead):
    """mirror/intraday.run_book's output, line for line."""
    out = []
    for t in tr:
        if t['entry_min'] > last_min + ahead: continue
        state = 'closed' if t['exit_min'] <= last_min or last_min >= 955 else 'open'
        out.append(dict(id=live.tid(t), strategy=t['strat'], sym=t['sym'], side=t['side'], contracts=live.contracts(t, equity, risk),
                        entry_min=t['entry_min'], entry=t['entry'], stop=t['stop'], risk_pts=t['risk_pts'], exit_min=t['exit_min'] if state == 'closed' else None,
                        exit=t['exit'] if state == 'closed' else None, state=state))
    return out

def answer(root, MI, q):
    day = dt.date.fromisoformat(q['day']); d = q['day']; short = q['op'] == 'short'
    c = _modules(root, MI, short); import portfolio as P, live
    risk = live.RISK_PACKAGE if d >= live.SWITCH else P.CONFIG['risk_pct']; eq = q.get('equity', 100000.0)
    if q['op'] == 'full':                                                     # warm-up: picks + the last sessions' trades for the gate
        months = sorted({(day.replace(day=1) - dt.timedelta(days=k)).strftime('%Y-%m') for k in (0, 1, 32)} | {d[:7]})
        book = P.book(1.0); picks = {}
        for m in months:
            try: picks[m] = picks_of(c, P, m)
            except RuntimeError:
                if m == d[:7]: raise
        days_ = [x for x in c.daily('NQ')[1] if x < d][-GATE_DAYS:]
        return dict(picks=picks, gate={x: shape([t for t in book if t['date'] == x and t['strat'] != 'expiry'], live, risk, eq, 959, 0) for x in days_})
    tr, sk = short_book(c, P, day, q['picks'])
    if q.get('gate'): return dict(gate={x: shape([t for t in tr if t['date'] == x and t['strat'] != 'expiry'], live, risk, eq, 959, 0) for x in q['gate']})
    if q.get('nt'): tr = with_noise_trend(c, P, tr); sk = [t for t in sk if t['strat'] != 'noiseband']
    lm, ah = q['last_min'], q.get('ahead', 0)
    return dict(trades=shape([t for t in tr if t['date'] == d], live, risk, eq, lm, ah),
                skipped=[live.tid(t) for t in sk if t['date'] == d and t['entry_min'] <= lm + ah], risk_pct=risk)

def serve():
    root = os.environ['ARGON_ROOT']; sys.path.insert(0, os.path.join(root, 'engine')); sys.path.insert(0, os.path.join(root, 'research')); MI = _mi()
    for ln in sys.stdin:
        q = json.loads(ln); t0 = time.time()
        try: res = answer(root, MI, q); res['worker_s'] = round(time.time() - t0, 2)
        except Exception as e: res = dict(error=f'{type(e).__name__}: {e}'[:800], tb=traceback.format_exc()[-1500:])
        print('@@' + json.dumps(res), flush=True)

# ---------------------------------------------------------------- in the bot
class Worker:
    """One long-running serve() process (same protocol as mirror/intraday.Worker, with free-form requests)."""
    def __init__(self, tmp): self.tmp = tmp; self.p = None; self.buf = b''
    def ask(self, q, timeout=60):
        import select, subprocess
        if self.p is None or self.p.poll() is not None:
            env = dict(os.environ, ARGON_ROOT=self.tmp, ARGON_FULL='1'); self.buf = b''
            self.p = subprocess.Popen([sys.executable, os.path.abspath(__file__), '--serve'], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.p.stdin.write((json.dumps(q) + '\n').encode()); self.p.stdin.flush(); fd = self.p.stdout.fileno(); end = time.monotonic() + timeout
        while True:
            while b'\n' in self.buf:
                ln, self.buf = self.buf.split(b'\n', 1)
                if ln.startswith(b'@@'):
                    r = json.loads(ln[2:])
                    if 'error' in r: raise RuntimeError('fast book failed: ' + r['error'] + '\n' + r.get('tb', ''))
                    return r
            left = end - time.monotonic()
            if left <= 0: self.close(True); raise TimeoutError(f'fast book took over {timeout}s')
            if not select.select([fd], [], [], left)[0]: continue
            chunk = os.read(fd, 65536)
            if not chunk: self.p = None; raise RuntimeError('fast book worker exited')
            self.buf += chunk
    def close(self, kill=False):
        if self.p and self.p.poll() is None:
            if not kill:
                try: self.p.stdin.close(); self.p.wait(timeout=10)
                except Exception: kill = True
            if kill:
                self.p.kill()
                try: self.p.wait(timeout=10)
                except Exception: pass
        self.p = None; self.buf = b''

def short_root(day, cut=None, keep=KEEP):
    """mirror/intraday.make_root with `keep` days, minus the markets the rules do not trade today (YM, RTY; ES except on
    a 3rd Friday)."""
    import live_view as LV
    MI = _mi(); want = ('NQ', 'ES') if third_friday(day) else ('NQ',); allm = LV.YAHOO; LV.YAHOO = {s: allm[s] for s in want}
    try: return MI.make_root(day, cut, keep=keep), want
    finally: LV.YAHOO = allm

def write_feeds(tmp, day, feeds, want):
    """mirror/intraday.write_feeds for the markets in the short root (same file, same padding)."""
    import live_view as LV
    MI = _mi(); keep = LV.YAHOO; LV.YAHOO = {s: keep[s] for s in want}
    try: return MI.write_feeds(tmp, day, feeds)
    finally: LV.YAHOO = keep

def norm_trades(x): return sorted(tuple(t.get(k) for k in F) for t in x)

class FastBook:
    """compute(day, now_ep) like mirror/intraday.compute: (trades, skipped, info). ok=False -> callers use the old path."""
    def __init__(self, bars, event=None, nt=False):
        self.nt = nt                                                          # batch 144's rule swap (prop/rules.py NOISE_TREND)
        self.bars = bars; self.event = event or (lambda r: None)              # bars(epic, day, upto) -> finished CFD bars
        self.ok = False; self.day = None; self.tmp = None; self.w = None; self.picks = None; self.want = ('NQ',); self.why = 'not warmed up'
        self.ycache = {}; self.fut = None; self.fails = 0; self.last_feeds = None

    def warm_up(self, day, cut=None):
        """Before the open: picks from the full book, then the gate. Never raises; ok stays False if anything differs."""
        MI = _mi(); t0 = time.time(); full = None; self.close()
        try:
            froot = MI.make_root(day, cut); full = Worker(froot)
            try:
                MI.write_feeds(froot, day, {}); a = full.ask(dict(op='full', day=day.isoformat()), timeout=600)
            finally: full.close(); shutil.rmtree(froot, ignore_errors=True)
            self.day = day; self.picks = a['picks']; self.tmp, self.want = short_root(day, cut); self.w = Worker(self.tmp)
            write_feeds(self.tmp, day, {}, self.want)
            b = self.w.ask(dict(op='short', day=day.isoformat(), picks=self.picks, gate=sorted(a['gate'])), timeout=300)
            bad = [d for d in a['gate'] if norm_trades(a['gate'][d]) != norm_trades(b['gate'][d])]
            n = sum(len(v) for v in a['gate'].values()); self.ok = not bad and len(a['gate']) >= 5
            self.why = 'ok' if self.ok else (f'different trades on {bad}' if bad else f'only {len(a["gate"])} sessions to compare')
            self.event(dict(kind='fastbook', ok=self.ok, why=self.why, picks=self.picks.get(day.strftime('%Y-%m')), sessions=len(a['gate']), trades=n, took_s=round(time.time() - t0, 1)))
        except Exception as e:
            self.ok = False; self.why = f'{type(e).__name__}: {e}'[:300]; self.event(dict(kind='fastbook', ok=False, why=self.why))
        return self.ok

    def resume(self, day, picks, cut=None):
        """A later job of the same day: the morning's gate passed, so only the short root is built. Never raises."""
        t0 = time.time(); self.close()
        try:
            self.day = day; self.picks = picks; self.tmp, self.want = short_root(day, cut); self.w = Worker(self.tmp)
            write_feeds(self.tmp, day, {}, self.want)
            self.w.ask(dict(op='short', day=day.isoformat(), picks=picks, last_min=569, ahead=1, nt=self.nt), timeout=300); self.ok = True; self.why = 'ok (morning check)'
            self.event(dict(kind='fastbook', ok=True, why=self.why, took_s=round(time.time() - t0, 1)))
        except Exception as e:
            self.ok = False; self.why = f'{type(e).__name__}: {e}'[:300]; self.event(dict(kind='fastbook', ok=False, why=self.why))
        return self.ok

    # ---- feeds
    def _yahoo(self, s):
        import live_view as LV
        y = LV.yahoo_1m(s); self.ycache[s] = y; return y
    def prefetch(self):
        """Start the Yahoo downloads now; compute() collects them. Called ~12 s before the minute ends."""
        from concurrent.futures import ThreadPoolExecutor
        if not self.ok: return
        ex = ThreadPoolExecutor(2); self.fut = {s: ex.submit(self._yahoo, s) for s in self.want}; ex.shutdown(wait=False)
    def feeds(self, day, now_ep, clock=time.time, sleep=time.sleep):
        MI = _mi(); feeds, info = {}, {}; fut, self.fut = self.fut or {}, None; last = now_ep // 60 * 60 - 60; waited = 0.0
        for s in self.want:
            try: y = fut[s].result(timeout=8) if s in fut else self._yahoo(s)
            except Exception as e:
                if s not in self.ycache: raise
                y = self.ycache[s]; print(f'Yahoo {s} failed ({str(e)[:120]}); using the cached bars')
            cf = self.bars(MI.EPIC[s], day, now_ep); t0 = clock()
            while cf and last not in cf and clock() - t0 < BAR_WAIT_S:         # the minute that just closed is not there yet
                sleep(0.4); cf = self.bars(MI.EPIC[s], day, now_ep) or cf
            waited = max(waited, clock() - t0)
            if y and cf and y[-1][0] // 60 * 60 in cf and y[-1][0] >= last - 1800: y = y[:-1]   # Yahoo's newest bar is unfinished
            feeds[s], info[s] = MI.merge(y, cf)
        return feeds, info, round(waited, 1)

    def compute(self, day, now_ep, equity=100000.0, ahead=1, feeds=None):
        MI = _mi()
        if not self.ok or day != self.day: raise RuntimeError(f'fast book not ready: {self.why}')
        fd, fi, waited = self.last_feeds = feeds if feeds is not None else self.feeds(day, now_ep); t0 = time.time()
        info = write_feeds(self.tmp, day, fd, self.want); lr = info['NQ']['last_real']
        last_min = int(lr[11:13]) * 60 + int(lr[14:16]) if lr and lr[:10] == day.isoformat() else -1
        base = dict(last_min=last_min, feeds=fi, markets=info, risk_pct=None, waited=waited, fastbook=True)
        if last_min < 570: return [], [], base
        r = self.w.ask(dict(op='short', day=day.isoformat(), picks=self.picks, last_min=last_min, ahead=ahead, equity=equity, nt=self.nt), timeout=20)
        return r['trades'], r['skipped'], dict(base, risk_pct=r['risk_pct'], worker_s=r.get('worker_s'), book_s=round(time.time() - t0, 2))

    def close(self):
        if self.w: self.w.close(); self.w = None
        if self.tmp: shutil.rmtree(self.tmp, ignore_errors=True); self.tmp = None
        self.ok = False

if __name__ == '__main__':
    if sys.argv[1:] == ['--serve']: serve()
    else: print(__doc__)
