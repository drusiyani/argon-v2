"""Offline tests for the prop account bot (prop/bot.py, prop/ctrader.py) against a fake cTrader. No network."""
import os, sys, json, struct, itertools, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'prop')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import pytest
import bot as P, ctrader as CT

SYMS = {'NAS100': 1, 'BTCUSD': 2, 'ETHUSD': 3, 'EURUSD': 4}
INFO = {1: dict(digits=2, lot=100, min_vol=1, step=1, max_vol=10**7, swap_long=0, swap_short=0),
        2: dict(digits=2, lot=100, min_vol=1, step=1, max_vol=10**6, swap_long=0, swap_short=0),
        3: dict(digits=2, lot=100, min_vol=1, step=1, max_vol=10**6, swap_long=0, swap_short=0)}
PX = {1: 25000.0, 2: 90000.0, 3: 3000.0}

class Fake:
    def __init__(self, balance=5000.0, upl=0.0):
        self.balance = balance; self.upl = upl; self.pos = {}; self.ids = itertools.count(100); self.orders = []
        self.is_live_host = True; self.login = 123
    def trader(self): return dict(balance=self.balance, login=123, broker='The5ers', leverage=30, deposit_asset=1, money_digits=2)
    def symbols(self): return dict(SYMS)
    def symbol_info(self, ids): return {i: INFO[i] for i in ids}
    def positions(self): return [dict(p) for p in self.pos.values()]
    def equity(self): return self.balance + self.upl
    def quote(self, sid, digits=5): return PX[sid] - 1, PX[sid] + 1
    def market(self, sid, side, vol, label='', comment=''):
        i = next(self.ids); self.pos[i] = dict(id=i, symbol=sid, volume=vol, side=side, label=label, price=PX[sid]); self.orders.append(('open', sid, side, vol))
        return dict(type='ORDER_FILLED', position=i)
    def close_position(self, pid, vol):
        p = self.pos[pid]; self.orders.append(('close', p['symbol'], vol))
        if vol >= p['volume']: del self.pos[pid]
        else: p['volume'] -= vol
        return 'ORDER_FILLED'
    def close(self): pass

@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(P, 'LOG', str(tmp_path / 'log.jsonl')); monkeypatch.setattr(P, 'STOP', str(tmp_path / 'STOP'))
    monkeypatch.setattr(P, 'STATE', str(tmp_path / 'state.json'))
    f = Fake(); monkeypatch.setattr(CT, 'connect_from_env', lambda live=None: f)
    import core; monkeypatch.setattr(core, 'inputs', lambda nxt, today: dict(w=1.2, vxn=20.0))
    closes = {'BTC-USD': [100 * 1.002 ** k for k in range(400)], 'ETH-USD': [100 * 0.998 ** k for k in range(400)]}
    monkeypatch.setattr(P, 'yahoo_closes', lambda t: closes[t]); return f, tmp_path

def net(f, sid): return sum(p['volume'] if p['side'] == 'BUY' else -p['volume'] for p in f.pos.values() if p['symbol'] == sid)

def test_symbols_matched_by_name():
    assert P.find_symbols({'US Tech 100': 9, 'BTC/USD': 7, 'ETHUSD': 8})['core']['id'] == 9
    assert set(P.find_symbols({'NAS100': 1, 'BTCUSD': 2, 'ETHUSD': 3})) == {'core', 'BTC', 'ETH'}

def test_crypto_weight_sign_and_cap():
    up = [100 * 1.002 ** k for k in range(400)]; dn = [100 * 0.998 ** k for k in range(400)]
    assert P.crypto_weight(up) > 0 > P.crypto_weight(dn); assert abs(P.crypto_weight(up)) <= 1
    assert P.crypto_weight(up[:100]) == 0.0

def test_volume_rounding():
    info = dict(min_vol=10, step=10, max_vol=10**6)
    assert P.to_volume(0.26, info)[0] == 30
    assert P.to_volume(0.06, info)[0] == 10 and 'minimum' in P.to_volume(0.06, info)[1]
    assert P.to_volume(0.04, info)[0] == 0
    assert P.to_volume(0.02, info)[0] == 0

def test_challenge_sizes(env):
    f, _ = env; P.main('trade', True)
    assert net(f, 1) == round(1.0 * 1.2 * 5000 / 25000 * 100)            # 0.24 units of NAS100
    assert net(f, 2) > 0 and net(f, 3) < 0                                 # BTC trend up, ETH trend down
    assert abs(net(f, 2)) / 100 * 90000 <= 5000 * 1.0 + 900                # capped at 1 x equity (+ one rounding step)

def test_funded_is_half(env):
    f, tmp = env; json.dump(dict(phase='funded', start_balance=5000.0, day={}), open(tmp / 'state.json', 'w'))
    P.main('trade', True); assert net(f, 1) == round(0.5 * 1.2 * 5000 / 25000 * 100)

def test_dry_places_nothing(env):
    f, _ = env; P.main('dry', True); assert f.orders == [] and f.pos == {}

def test_rebalance_reduces_not_doubles(env, monkeypatch):
    f, _ = env; P.main('trade', True); first = net(f, 1)
    import core; monkeypatch.setattr(core, 'inputs', lambda nxt, today: dict(w=0.6, vxn=40.0))
    P.main('trade', True); assert net(f, 1) == round(0.6 * 5000 / 25000 * 100) < first
    monkeypatch.setattr(core, 'inputs', lambda nxt, today: dict(w=0.62, vxn=39.0))
    n = len(f.orders); P.main('trade', True); assert len(f.orders) == n            # under 10% change: no trade

def test_day_guard_closes_and_halts(env):
    f, _ = env; P.main('trade', True); assert f.pos
    f.upl = -0.041 * 5000; P.main('guard', False)
    assert f.pos == {}; st = json.load(open(env[1] / 'state.json')); assert any(v.get('halted') for v in st['day'].values())
    n = len(f.orders); P.main('trade', True); assert len(f.orders) == n            # no new trades the same day

def test_total_guard_stops(env):
    f, tmp = env; P.main('trade', True); f.upl = -0.09 * 5000
    st = json.load(open(tmp / 'state.json')); st['day'] = {}; json.dump(st, open(tmp / 'state.json', 'w'))
    f.balance = 5000 - 0.09 * 5000 + 0; f.upl = 0; P.main('guard', False)
    assert f.pos == {} and os.path.exists(tmp / 'STOP')
    n = len(f.orders); P.main('trade', True); assert len(f.orders) == n

def test_wire_framing_roundtrip():
    """A request framed by the client parses back to the same message."""
    sent = []
    class S:
        def sendall(self, b): sent.append(b)
    c = CT.CTrader(live=False); c.sock = S()
    c._send(CT.M.ProtoOATraderReq(ctidTraderAccountId=42)); b = sent[0]
    n = struct.unpack('>I', b[:4])[0]; assert n == len(b) - 4
    env = CT.CMSG.ProtoMessage(); env.ParseFromString(b[4:]); m = CT.M.ProtoOATraderReq(); m.ParseFromString(env.payload)
    assert env.payloadType == m.payloadType == 2121 and m.ctidTraderAccountId == 42

def test_no_secret_in_logs(env, monkeypatch):
    monkeypatch.setenv('CTRADER_CLIENT_SECRET', 'sekrit-xyz'); f, tmp = env; P.main('trade', True)
    assert 'sekrit-xyz' not in open(tmp / 'log.jsonl').read()
