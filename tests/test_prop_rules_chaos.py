"""The Nasdaq session, broken on purpose (25 Dec 2026): prop/rules.py minute by minute through hundreds of made-up days against a server that loses lines and answers, refuses orders and closings, fills late, and stops tickets out on its own.
Tickets of both sides come and go by a made-up book; the long core is in from the start. Whatever happens:
  never a long and a short Nasdaq position together (The5ers forbids it); never the same ticket twice; never more core than there was; no ticket left after the close; the core back at its size (or its return written down for the next minute / the daily job);
  the day stop and the target close everything, however often it takes; the loop never raises."""
import os, sys, json, random, types, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B, ctrader as CT
DAY = dt.date(2026, 12, 29); IDS = {'US100': 1, 'US500': 5}; INF = dict(digits=2, min_vol=1, step=1, max_vol=10 ** 9, lot=100)
class Died(BaseException): pass
class Server:
    def __init__(self, seed, p_drop=0., p_lost=0., p_refuse=0., p_die=0., vol=9.0, eq=5000.0, drift=0.0):
        self.r = random.Random(seed); self.p_drop, self.p_lost, self.p_refuse, self.p_die, self.deaths = p_drop, p_lost, p_refuse, p_die, 0; self.bal = eq; self.pos = {}; self.n = 0; self.log = []; self.late = []; self.bad = []; self.m = 570; q = random.Random(seed + 7); x = 25000.0; self.path = {}
        for m in range(560, 975): x += q.gauss(drift, vol); self.path[m] = x
        self.core0 = 24; self.open_(1, 'BUY', 24, 'argon-core', '', None)
    def px(self): return self.path[self.m]
    def open_(self, sid, side, vol, label, comment, rel):
        p = self.px(); f = p + 1 if side == 'BUY' else p - 1; nq = [q for q in self.pos.values() if q['symbol'] == 1]
        if any(q['side'] != side for q in nq): self.bad.append((self.m, 'long and short together', side, label, [(q['side'], q['label'], q['comment']) for q in nq]))
        if comment and any(q['comment'] == comment for q in nq): self.bad.append((self.m, 'the same ticket twice', comment))
        self.n += 1; self.pos[self.n] = dict(id=self.n, symbol=sid, side=side, volume=vol, label=label, comment=comment, price=f, sl=None if not rel else f - rel / 1e5 if side == 'BUY' else f + rel / 1e5); self.log.append((self.m, 'open', side, vol, label, comment))
        core = sum(q['volume'] for q in self.pos.values() if q['label'] == 'argon-core')
        if core > self.core0: self.bad.append((self.m, 'more core than there was', core))
        return self.n
    def shut(self, i, vol, px=None):
        p = self.pos[i]; f = px if px is not None else self.px() - 1 if p['side'] == 'BUY' else self.px() + 1; self.bal += (f - p['price']) * vol / 100 * (1 if p['side'] == 'BUY' else -1); p['volume'] -= vol; self.log.append((self.m, 'close', p['side'], vol, p['label'], p['comment'])); p['volume'] or self.pos.pop(i); return f
    def tick(self, m):
        a, self.m = self.m, m
        for q in self.late: self.open_(*q)
        self.late = []
        for i, p in list(self.pos.items()):
            if p['sl'] and ((p['side'] == 'BUY' and min(self.path[a], self.path[m]) <= p['sl']) or (p['side'] == 'SELL' and max(self.path[a], self.path[m]) >= p['sl'])): self.shut(i, p['volume'], p['sl'])
    def upl(self): return {i: (self.px() - p['price']) * p['volume'] / 100 * (1 if p['side'] == 'BUY' else -1) for i, p in self.pos.items()}
    def connect(self):
        if self.r.random() < self.p_drop * 2: raise ConnectionError('refused')
        return Conn(self)
class Conn:
    last_fill = None; login = 1; acc = 1
    def __init__(self, s): self.s, self.dead = s, False
    def _(self):
        if self.dead: raise CT.CTraderError('connection closed by server')
        if self.s.r.random() < self.s.p_drop: self.dead = True; raise ConnectionError('reset by peer')
        self.die()
    def die(self, x=1.0):                                    # the program itself is gone: killed, no memory, the machine started again
        if self.s.p_die and self.s.r.random() < self.s.p_die * x: self.s.deaths += 1; raise Died()
    def ping(self): pass
    def close(self): self.dead = True
    def symbols(self): self._(); return dict(NAS100=1, SP500=5)
    def symbol_info(self, ids): self._(); return {i: dict(INF) for i in ids}
    def trader(self): self._(); return dict(balance=self.s.bal, deposit_asset=1, account_type='HEDGED', broker='5ers')
    def equity(self): self._(); return self.s.bal + sum(self.s.upl().values()), self.s.bal
    def positions(self): self._(); return [dict(p) for p in self.s.pos.values()]
    def quote(self, sid): self._(); return self.s.px() - 1, self.s.px() + 1
    def trendbars(self, *a, **k): self._(); return []
    def set_stop(self, i, px): self._(); self.s.pos[i]['sl'] = px; return 'ORDER_REPLACED'
    def lost(self): self.dead = self.s.r.random() < .5; raise CT.CTraderError('no answer in 20s') if self.s.r.random() < .5 else TimeoutError('timed out')
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        self._(); x = self.s.r.random()
        if x < self.s.p_refuse: raise CT.CTraderError('order error: TRADING_BAD_STOPS ')
        if x < self.s.p_refuse + self.s.p_lost:
            k = self.s.r.randrange(4)
            if k <= 1: self.s.open_(sid, side, vol, label, comment, rel_stop)            # it went through all the same
            if k == 2: self.s.late.append((sid, side, vol, label, comment, rel_stop))         # it goes through before the next minute
            self.lost()
        i = self.s.open_(sid, side, vol, label, comment, rel_stop); self.last_fill = self.s.pos[i]['price']; self.die(30); return dict(type='ORDER_FILLED', position=i, fill=self.last_fill)
    def close_position(self, i, vol):
        self._(); x = self.s.r.random()
        if i not in self.s.pos: raise CT.CTraderError('ProtoOAClosePositionReq: POSITION_NOT_FOUND ')
        if x < self.s.p_refuse: raise CT.CTraderError('order error: TRADING_DISABLED ')
        if x < self.s.p_refuse + self.s.p_lost:
            if self.s.r.random() < .5: self.s.shut(i, vol)
            self.lost()
        self.last_fill = self.s.shut(i, vol); self.die(30); return 'ORDER_FILLED'
def book(s, seed):
    """a made-up book: four to eight tickets a day, both sides, some overlapping, stops of 0.2 to 0.8%"""
    q = random.Random(seed + 99); T = []
    for k in range(q.randint(4, 8)):
        a = q.randint(575, 930); b = a + q.randint(5, 150); sd = q.choice((-1, 1)); e = s.path[a] + 100; st = q.choice(('noisetrend', 'atrband', 'quantlab', 'noisetrend')); T.append(dict(id=f'{st}|NQ|{DAY}|{a}|{k}', strategy=st, sym='NQ', side=sd, contracts=1, entry_min=a, entry=e, stop=e - sd * e * q.uniform(.002, .008), out=b))
    for t in T: t['risk_pts'] = abs(t['entry'] - t['stop'])
    return T
def day(seed, tmp, monkeypatch, bst=None, line=None, **kw):
    s = Server(seed, **kw); T = book(s, seed); monkeypatch.setattr(R, 'LOG', f'{tmp}/rl'); monkeypatch.setattr(R, 'STATE', f'{tmp}/rs{seed}'); monkeypatch.setattr(B, 'LOG', f'{tmp}/l'); monkeypatch.setattr(B, 'STATE', f'{tmp}/s{seed}'); monkeypatch.setattr(B, 'STOP', f'{tmp}/STOP{seed}'); monkeypatch.setattr(B, 'PRE_FOMC', False); monkeypatch.setattr(R, 'QL_NIGHT_MAX', None); monkeypatch.setattr(R, 'QL_EXPO_MAX', dict(step1=2.5, step2=2.5, funded=2.5)); monkeypatch.setattr(CT, 'connect_from_env', s.connect)
    monkeypatch.setattr(R.time, 'sleep', lambda x: None); R._FB.clear(); R._CACHE.clear(); R._BARS.clear()
    def compute(d, now_ep, c, eq, replay=False, fast=None, ahead=0): return [dict(t, state='open' if t['out'] > s.m else 'closed', exit_min=None if t['out'] > s.m else t['out'], exit=None if t['out'] > s.m else s.path[t['out']] + 100) for t in T if t['entry_min'] <= s.m], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=s.m - 1)
    monkeypatch.setattr(R.MI, 'compute', compute); st = R.load_state(DAY); b = dict(B.load_state(), **(bst or {})); sess = R.Session(s.connect); e = 0; over = False; away = 0; monkeypatch.setitem(R._LIVE, 'on', bool(s.p_die))
    if line:                                                                            # the opening line (prop/opening.py) says up or down at 09:28
        K = R.OPN; monkeypatch.setattr(K, 'ON', True); monkeypatch.setattr(K, 'tonight', lambda *a: dict.fromkeys(range(929))); monkeypatch.setattr(K, 'inputs', lambda v, px: (1., 1., 1.)); monkeypatch.setattr(K, 'forecast', lambda x, u: float(line)); monkeypatch.setattr(K, 'history', lambda *a: ([(1., 1., 1.)] * 20, 25000.0)); monkeypatch.setattr(K, 'daily_range', lambda *a: 300.0); s.m = 559
        for m in range(560, 571):
            s.path.setdefault(559, s.path[560]); s.tick(m)
            if m < away or not R.open_due(st, b, m): continue
            try: R.before_the_open(sess, st, b, m, DAY, True); R.save_state(st)
            except Died: st = R.load_state(DAY); b = dict(B.load_state(), **(bst or {})); sess = R.Session(s.connect); away = m + 1 + s.r.randrange(3); R._CACHE.clear()
            except Exception: sess.drop(); R.save_state(st)
    for m in range(571, 966):
        s.tick(m)
        if m < away: continue
        try:
            over, e = R.minute(sess, st, b, m, DAY, IDS, True, e)
            if s.p_die: R.save_state(st)
        except Died:                                         # prop-rules.yml starts it again: what it knows is what the file says, and a minute or two are gone
            st = R.load_state(DAY); b = dict(B.load_state(), **(bst or {})); sess = R.Session(s.connect); e = 0; away = m + 1 + s.r.randrange(3); R._CACHE.clear(); R._BARS.clear(); continue
        if over: break
    s.tick(min(970, s.m + 1)); return s, st, b, over
def check(s, st, hard=True):
    assert not s.bad, s.bad[:3]; left = [p for p in s.pos.values() if p['label'] != 'argon-core']; assert not left or (not st.get('done') and not st.get('halted') and not st.get('target_flat')), left
    if hard: assert not left, left
    core = sum(p['volume'] for p in s.pos.values() if p['label'] == 'argon-core')
    if st.get('done'): assert core <= s.core0
    return core
@pytest.fixture(autouse=True)
def quiet(capsys): yield
N = int(os.environ.get('CHAOS', 25))
def test_good_days(tmp_path, monkeypatch):
    n = 0                                                                               # (a short still in at 15:56: the daily job brings the core back)
    for i in range(N): s, st, b, over = day(i, tmp_path, monkeypatch); core = check(s, st); assert over and (st.get('done') and core == (0 if any(q[0] >= 956 and q[1] == 'close' and q[2] == 'SELL' for q in s.log) else s.core0) or st.get('halted')); n += sum(q[1] == 'open' for q in s.log)
    assert n > 3 * N
@pytest.mark.parametrize('kw', [dict(p_drop=.004), dict(p_drop=.02), dict(p_lost=.3), dict(p_refuse=.3), dict(p_drop=.008, p_lost=.15, p_refuse=.15)], ids=str)
def test_bad_days(tmp_path, monkeypatch, kw):
    for i in range(N): s, st, b, over = day(500 + i, tmp_path, monkeypatch, **kw); check(s, st, hard=kw.get('p_refuse', 0) < .3 and kw.get('p_drop', 0) < .01)
@pytest.mark.parametrize('kw', [dict(p_die=.002), dict(p_die=.008), dict(p_die=.003, p_drop=.004, p_lost=.1, p_refuse=.1)], ids=str)
def test_days_on_which_the_program_dies(tmp_path, monkeypatch, kw):
    """killed in the middle of a minute, often right after an order, and started again by the job: no ticket twice, no long next to a short, nothing left after the close, and the core comes back unless it died between closing it and writing that down"""
    dead = back = n = 0
    for i in range(N):
        s, st, b, over = day(6000 + i, tmp_path, monkeypatch, **kw); core = check(s, st); dead += s.deaths; n += 1; back += core == s.core0 or any(q[0] >= 956 and q[1] == 'close' and q[2] == 'SELL' for q in s.log)
    assert dead > N // 2 and back >= .8 * n, (dead, back, n)
@pytest.mark.parametrize('kw', [dict(), dict(p_lost=.3), dict(p_refuse=.5), dict(p_drop=.01, p_refuse=.2, p_lost=.2)], ids=str)
def test_the_day_stop_closes_everything(tmp_path, monkeypatch, kw):
    """a crash of the market: 4% under the day's start -> out of everything, whatever the server does"""
    n = 0
    for i in range(N):
        s, st, b, over = day(2000 + i, tmp_path, monkeypatch, drift=-14.0, vol=20.0, **kw); assert not s.bad, s.bad[:3]
        if st.get('halted') and 'day loss' in str(st['halted']): n += 1; assert not s.pos, (st['halted'], s.pos)
    assert n > N // 5
@pytest.mark.parametrize('kw', [dict(), dict(p_lost=.3), dict(p_refuse=.5), dict(p_drop=.01, p_refuse=.2, p_lost=.2)], ids=str)
def test_the_target_closes_everything(tmp_path, monkeypatch, kw):
    """equity over +10% with three good days: flat, then the STOP file - and not before the last position is out"""
    n = 0
    for i in range(N):
        s, st, b, over = day(4000 + i, tmp_path, monkeypatch, bst=dict(prof_days=['a', 'b', 'c'], prof_phase='step1', phase='step1', start_balance=5000.0), eq=5480.0, drift=3.0, vol=12.0, **kw); assert not s.bad, s.bad[:3]
        if st.get('target_flat'): n += 1; assert not s.pos and os.path.exists(B.STOP)
        else: assert not os.path.exists(B.STOP)
    assert n > N // 5
@pytest.mark.parametrize('kw', [dict(), dict(p_lost=.3), dict(p_refuse=.3), dict(p_drop=.01, p_refuse=.1, p_lost=.2), dict(p_die=.003, p_drop=.004, p_lost=.1, p_refuse=.1)], ids=str)
def test_with_the_opening_line(tmp_path, monkeypatch, kw):
    """the same days, with the core stepping out or one more ticket from 09:28 to 09:40: still never a long next to a short, never more core than there was, nothing left over"""
    did = back = 0
    for i in range(N):
        up = 1 if i % 2 else -1; s, st, b, over = day(9000 + i, tmp_path, monkeypatch, line=up, **kw); core = check(s, st, hard=not kw.get('p_refuse')); early = [q for q in s.log if 566 <= q[0] <= 571]; did += any((q[1], q[2], q[4]) == (('open', 'BUY', 'argon-rule') if up > 0 else ('close', 'BUY', 'argon-core')) for q in early)
        assert not [q for q in s.log if q[0] < 575 and q[2] == 'SELL'] and not any(q[5].startswith('opening') for q in s.log if q[0] > 575 and q[1] == 'open' and q[0] > 580); assert not R.OPN.aside(st) or not over; back += core == s.core0 or any(q[0] >= 956 and q[1] == 'close' and q[2] == 'SELL' for q in s.log)
        ticket = [q for q in s.log if q[5].startswith('opening')]; assert len([q for q in ticket if q[1] == 'open']) <= 1 and (not ticket or kw or ticket[-1][0] <= 580)
    assert did > .6 * N and back >= (.75 if kw else .85) * N, (did, back)
