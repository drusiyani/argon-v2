"""Offline tests for the prop account bot (prop/bot.py, prop/ctrader.py). No network.
Part 1: the bot against a fake cTrader account. Part 2: the wire client against a fake server on a local socket pair."""
import os, sys, json, struct, socket, threading, itertools, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'prop')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import pytest
import bot as P, ctrader as CT
from ctrader_open_api.messages import OpenApiMessages_pb2 as M, OpenApiModelMessages_pb2 as MM, OpenApiCommonMessages_pb2 as CMSG

SYMS = {'NAS100': 1, 'BTCUSD': 2, 'ETHUSD': 3, 'EURUSD': 4}
INFO = {i: dict(digits=2, lot=100, min_vol=1, step=1, max_vol=10**7, swap_long=0, swap_short=0) for i in (1, 2, 3)}
PX = {1: 25000.0, 2: 90000.0, 3: 3000.0}

class Fake:
    """Fake cTrader account: balance is realised only; open P/L comes from price moves per position (like cTrader)."""
    def __init__(self, balance=5000.0):
        self.balance = balance; self.pos = {}; self.ids = itertools.count(100); self.orders = []; self.px = dict(PX)
        self.is_live_host = True; self.login = 123; self.broker = 'The5ers'; self.ccy = 'USD'; self.extra_upl = 0.0
    def trader(self): return dict(balance=self.balance, login=123, broker=self.broker, leverage=30, deposit_asset=1, money_digits=2)
    def asset_name(self, a): return self.ccy
    def symbols(self): return dict(SYMS)
    def symbol_info(self, ids): return {i: INFO[i] for i in ids}
    def positions(self): return [dict(p) for p in self.pos.values()]
    def unrealized(self):
        return {p['id']: (self.px[p['symbol']] - p['price']) * p['volume'] / 100 * (1 if p['side'] == 'BUY' else -1) for p in self.pos.values()}
    def equity(self): b = self.balance; return b + sum(self.unrealized().values()) + self.extra_upl, b
    def quote(self, sid): return self.px[sid] - 1, self.px[sid] + 1
    def market(self, sid, side, vol, label='', comment=''):
        i = next(self.ids); self.pos[i] = dict(id=i, symbol=sid, volume=vol, side=side, label=label, price=self.px[sid], sl=None)
        self.orders.append(('open', sid, side, vol)); return dict(type='ORDER_FILLED', position=i)
    def close_position(self, pid, vol):
        p = self.pos[pid]; self.orders.append(('close', p['symbol'], vol))
        self.balance += (self.px[p['symbol']] - p['price']) * vol / 100 * (1 if p['side'] == 'BUY' else -1)   # realise the P/L
        if vol >= p['volume']: del self.pos[pid]
        else: p['volume'] -= vol
        return 'ORDER_FILLED'
    def set_stop(self, pid, price): self.pos[pid]['sl'] = price; return 'ORDER_REPLACED'
    def close(self): pass

@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(P, 'LOG', str(tmp_path / 'log.jsonl')); monkeypatch.setattr(P, 'STOP', str(tmp_path / 'STOP'))
    monkeypatch.setattr(P, 'STATE', str(tmp_path / 'state.json'))
    monkeypatch.setattr(P, 'PRE_FOMC', False); monkeypatch.setattr(P, 'THIRD_FRIDAY', False)   # date-proof: own tests turn them on
    f = Fake(); order = []
    monkeypatch.setattr(CT, 'connect_from_env', lambda: (order.append('connect'), f)[1])
    import core; monkeypatch.setattr(core, 'inputs', lambda nxt, today: (order.append('core'), dict(w=1.2, vxn=20.0))[1])
    closes = {'BTC-USD': trend(1.002), 'ETH-USD': trend(0.998)}
    monkeypatch.setattr(P, 'yahoo_closes', lambda t: (order.append('yahoo'), closes[t])[1])
    f.order = order; return f, tmp_path

def net(f, sid): return sum(p['volume'] if p['side'] == 'BUY' else -p['volume'] for p in f.pos.values() if p['symbol'] == sid)
def state(tmp): return json.load(open(tmp / 'state.json'))
def put_state(tmp, **kw):
    s = state(tmp) if (tmp / 'state.json').exists() else {}; s.update(kw); json.dump(s, open(tmp / 'state.json', 'w'))
def last_log(tmp): return json.loads(open(tmp / 'log.jsonl').read().strip().split('\n')[-1])
def crypto_upl(f): return sum(v for k, v in f.unrealized().items() if f.pos[k]['symbol'] != 1)

# ---------------------------------------------------------------- pure helpers
def test_symbols_matched_by_name():
    assert P.find_symbols({'US Tech 100': 9, 'BTC/USD': 7, 'ETHUSD': 8})['core']['id'] == 9
    assert set(P.find_symbols({'NAS100': 1, 'BTCUSD': 2, 'ETHUSD': 3})) == {'core', 'BTC', 'ETH'}
    assert 'core' not in P.find_symbols({'US500': 1})                       # never mistakes the S&P for the Nasdaq

import math
def trend(g): return [100 * g ** k * (1 + 0.01 * math.sin(k)) for k in range(400)]     # drift plus some noise

def test_crypto_weight_sign_and_cap():
    up, dn = trend(1.002), trend(0.998)
    assert P.crypto_weight([100.0] * 400) == 0.0                           # no volatility: no position (no divide-by-zero)
    assert P.crypto_weight(up) > 0 > P.crypto_weight(dn); assert abs(P.crypto_weight(up)) <= 1
    assert P.crypto_weight(up[:100]) == 0.0

def test_volume_rounding():
    info = dict(min_vol=10, step=10, max_vol=10**6)
    assert P.to_volume(0.26, info)[0] == 30
    assert P.to_volume(0.06, info)[0] == 10 and 'minimum' in P.to_volume(0.06, info)[1]
    assert P.to_volume(0.04, info)[0] == 0 and P.to_volume(-1, info)[0] == 0

# ---------------------------------------------------------------- the bot
def test_network_reads_happen_before_connecting(env):
    f, _ = env; P.main('trade', True); assert f.order.index('connect') > max(i for i, x in enumerate(f.order) if x in ('core', 'yahoo'))

def test_no_crypto_by_default(env):
    f, _ = env; P.main('trade', True)
    assert net(f, 2) == 0 and net(f, 3) == 0 and 'yahoo' not in f.order and net(f, 1) == round(1.2 * 5000 / 25000 * 100)

def test_challenge_sizes(env, monkeypatch):
    monkeypatch.setattr(P, 'SIZES', {'step1': dict(C=1.0, S=2.0, K=0.005), 'step2': dict(C=1.0, S=2.0, K=0.005), 'funded': dict(C=0.75, S=1.5, K=0.00375)})   # crypto machinery, if ever switched back on
    f, _ = env; P.main('trade', True)
    assert net(f, 1) == round(1.0 * 1.2 * 5000 / 25000 * 100)            # 0.24 units of NAS100
    assert net(f, 2) > 0 and net(f, 3) < 0                                 # BTC trend up, ETH trend down
    assert abs(net(f, 2)) / 100 * 90000 <= 5000 * 1.0 + 900                # capped at 1 x equity (+ one rounding step)

def test_funded_is_half(env):
    f, tmp = env; put_state(tmp, phase='funded', start_balance=5000.0, day={})
    P.main('trade', True); assert net(f, 1) == round(0.75 * 1.2 * 5000 / 25000 * 100)

def test_dry_places_nothing(env):
    f, _ = env; P.main('dry', True); assert f.orders == [] and f.pos == {} and all(p['sl'] is None for p in f.pos.values())

def test_rebalance_moves_to_target_not_adds(env, monkeypatch):
    monkeypatch.setattr(P, 'REALIZE_DAILY', False)                             # the incremental way (before batch 103)
    f, tmp = env; P.main('trade', True); first = net(f, 1)
    import core; monkeypatch.setattr(core, 'inputs', lambda nxt, today: dict(w=0.6, vxn=40.0))
    P.main('trade', True); assert net(f, 1) == round(0.6 * 5000 / 25000 * 100) < first
    monkeypatch.setattr(core, 'inputs', lambda nxt, today: dict(w=0.64, vxn=39.0))
    n = len(f.orders); P.main('trade', True); assert len(f.orders) == n          # under 10% change: no trade

def test_equity_not_double_counted(env):
    """The Capital.com bug: open P/L counted twice. Equity must be balance + open P/L, once."""
    f, tmp = env; P.main('trade', True); f.px[1] = 24000.0                     # Nasdaq -4%: core loses 0.24 x 1000 = 240
    eq, bal = f.equity(); assert bal == 5000.0 and abs(eq - (5000 - 240 + crypto_upl(f))) < 1e-6
    P.main('guard', False); assert abs(last_log(tmp)['equity'] - round(eq, 2)) < 0.01

def test_day_reference_is_higher_of_balance_and_equity(env):
    """Positions down at midnight: the firm measures today's loss from the (higher) balance, so must we."""
    f, tmp = env; P.main('trade', True); put_state(tmp, day={})
    f.px[1] = 24600.0                                                          # core -96 at the 'midnight' look
    P.main('guard', False); day = list(state(tmp)['day'])[0]; d = state(tmp)['day'][day]
    eq, bal = f.equity(); assert d['ref'] == max(eq, bal) == bal
    f.extra_upl = bal - 0.04 * 5000 - 0.01 - f.equity()[0]                    # equity now 4% + 1c below the BALANCE
    P.main('guard', False); assert f.pos == {} and state(tmp)['day'][day].get('halted')

def test_day_guard_closes_and_blocks_new_trades(env):
    f, tmp = env; P.main('trade', True); assert f.pos
    f.extra_upl = -0.041 * 5000; P.main('guard', False)
    assert f.pos == {} and any(v.get('halted') for v in state(tmp)['day'].values())
    n = len(f.orders); P.main('trade', True); assert len(f.orders) == n

def test_total_guard_stops(env):
    f, tmp = env; P.main('trade', True); put_state(tmp, day={})
    f.extra_upl = -0.101 * 5000; P.main('guard', False)                       # under the firm's own floor
    assert f.pos == {} and os.path.exists(tmp / 'STOP')
    n = len(f.orders); P.main('trade', True); assert len(f.orders) == n and 'STOP' in last_log(tmp)['skip']

def test_bot_trades_on_between_the_old_stop_and_the_firms_floor(env):
    """b182 / b184: at -9% the account is alive (the firm's floor is -10%), so the bot keeps going - it used to stop for good at -8.5%."""
    f, tmp = env; put_state(tmp, day={}); f.balance = 4550.0; P.main('guard', False); assert not os.path.exists(tmp / 'STOP')
    P.main('trade', True); assert f.pos and not os.path.exists(tmp / 'STOP') and P.GUARD_TOTAL == 1 - P.FIRM_TOTAL
    assert all(p['sl'] for p in f.pos.values())                               # and the core's server stop still sits above the floor

def test_server_side_stops_keep_account_above_the_firm_limits(env):
    """If every position hit its stop at once, equity must stay above both of the firm's limits."""
    f, tmp = env; P.main('trade', True)
    assert f.pos and all(p['sl'] for p in f.pos.values())
    ref = list(state(tmp)['day'].values())[0]['ref']
    for p in f.pos.values(): f.px[p['symbol']] = p['sl']                     # everything gaps to its stop
    eq, _ = f.equity()
    assert eq >= ref - 0.05 * 5000 and eq >= 0.90 * 5000
    assert eq <= ref - (0.05 - P.STOP_BUFFER) * 5000 + 5                    # and the stops are not needlessly tight

def test_refuses_other_account_currency_and_balance(env):
    f, tmp = env; P.main('trade', True); n = len(f.orders)
    f.login = 999; P.main('trade', True); assert len(f.orders) == n and 'state.json' in last_log(tmp)['refused']
    f.login = 123; f.ccy = 'GBP'; P.main('trade', True); assert len(f.orders) == n and 'USD' in last_log(tmp)['refused']
    f.ccy = 'USD'; f.balance = 100000.0; P.main('trade', True); assert len(f.orders) == n and '20%' in last_log(tmp)['refused']

def test_exposure_cap(env, monkeypatch):
    f, tmp = env; monkeypatch.setattr(P, 'MAX_EXPOSURE', 0.5); P.main('trade', True)
    assert f.orders == [] and 'exposure' in last_log(tmp)['refused']

def test_errors_are_logged_without_secrets(env, monkeypatch):
    f, tmp = env; monkeypatch.setenv('CTRADER_CLIENT_SECRET', 'sekrit-xyz')
    def boom(*a, **k): raise CT.CTraderError('order error: MARKET_CLOSED')
    f.market = boom
    with pytest.raises(CT.CTraderError): P.main('trade', True)
    txt = open(tmp / 'log.jsonl').read(); assert 'MARKET_CLOSED' in txt and 'sekrit-xyz' not in txt

def test_check_mode_never_trades(env):
    f, _ = env; P.main('check', False); assert f.orders == []

def test_broker_check_refuses_other_brokers(monkeypatch):
    class C(CT.CTrader):
        def open(self): return self
        def auth_app(self, *a): return self
        def accounts(self, tok): return [dict(id=1, live=True, login=55)]
        def auth_account(self, *a): self.acc = 1; return self
        def trader(self): return dict(balance=1000.0, broker='SomeRealBroker Ltd', login=55, leverage=30, deposit_asset=1, money_digits=2)
    monkeypatch.setattr(CT, 'CTrader', C)
    for k in ('CTRADER_CLIENT_ID', 'CTRADER_CLIENT_SECRET', 'CTRADER_ACCESS_TOKEN'): monkeypatch.setenv(k, 'x')
    with pytest.raises(CT.CTraderError, match='refusing'): CT.connect_from_env()

def test_two_accounts_without_pin_refused(monkeypatch):
    class C(CT.CTrader):
        def open(self): return self
        def auth_app(self, *a): return self
        def accounts(self, tok): return [dict(id=1, live=True, login=55), dict(id=2, live=True, login=56)]
    monkeypatch.setattr(CT, 'CTrader', C); monkeypatch.delenv('CTRADER_ACCOUNT', raising=False)
    for k in ('CTRADER_CLIENT_ID', 'CTRADER_CLIENT_SECRET', 'CTRADER_ACCESS_TOKEN'): monkeypatch.setenv(k, 'x')
    with pytest.raises(CT.CTraderError, match='expected one account'): CT.connect_from_env()

def test_only_a_broken_line_is_tried_again_not_a_refused_login(monkeypatch):
    """25 Dec: connect_from_env tries three times when the line fails, once when the server says no, and never for long"""
    n = []; w = []; monkeypatch.setattr(CT.time, 'sleep', w.append)
    def conn(*errs):
        n.clear(); w.clear(); left = list(errs)
        def f(): n.append(1); x = left.pop(0) if left else 'ok'; return x if x == 'ok' else (_ for _ in ()).throw(x)
        monkeypatch.setattr(CT, '_connect', f)
    conn(ConnectionError('reset'), CT.CTraderError('connection closed by server')); assert CT.connect_from_env() == 'ok' and len(n) == 3 and w == [1, 3]
    conn(*[TimeoutError('timed out')] * 5)
    with pytest.raises(TimeoutError): CT.connect_from_env()
    assert len(n) == 3
    conn(CT.CTraderError('ProtoOAAccountAuthReq: CH_ACCESS_TOKEN_INVALID '))
    with pytest.raises(CT.CTraderError): CT.connect_from_env()
    assert len(n) == 1 and not w
    clock = [0.0]; monkeypatch.setattr(CT.time, 'time', lambda: (clock.__setitem__(0, clock[0] + 20), clock[0])[1]); conn(TimeoutError('timed out'))
    with pytest.raises(TimeoutError): CT.connect_from_env()                       # it hung for 20 s: the caller decides
    assert len(n) == 1

def test_a_daily_run_that_broke_halfway_is_put_right(env, monkeypatch):
    """25 Dec: the core's order filled but its answer got lost: the run ended there, without a stop, and the next one said 'already done today' - over a weekend nothing would have set it"""
    f, tmp = env; w = []; monkeypatch.setattr(P.time, 'sleep', w.append); real = f.market; n = []
    def market(*a, **k): r = real(*a, **k); n.append(1); return r if len(n) > 1 else (_ for _ in ()).throw(TimeoutError('timed out'))
    f.market = market; P.run('trade', True); core = [p for p in f.pos.values() if p['label'] == 'argon-core']; assert len(core) == 1 and core[0]['sl'] and len(n) == 1 and w == [30]                                        # no second core, and its stop is there
    L = [json.loads(l) for l in open(P.LOG)]; assert [bool(r.get('error')) for r in L] == [True, False]; d = dt.date.fromisoformat(L[-1]['ts_ny'][:10]); assert P.done_today(d)
    open(P.LOG, 'w').write(json.dumps(L[0]) + '\n'); assert not P.done_today(d)
def test_a_core_without_a_stop_is_a_failed_run(env, monkeypatch):
    f, tmp = env; monkeypatch.setattr(P.time, 'sleep', lambda s: None); real = f.set_stop; n = []
    def set_stop(i, px): n.append(1); return real(i, px) if len(n) > 5 else (_ for _ in ()).throw(CT.CTraderError('order error: MARKET_CLOSED'))
    f.set_stop = set_stop; P.run('trade', True); L = [json.loads(l) for l in open(P.LOG)]; assert [('NO STOP' in str(r.get('error'))) for r in L] == [True, True, False] and all(p['sl'] for p in f.pos.values())
    n.clear(); f.px[1] = 25500.0; P.run('guard', False); assert not last_log(tmp).get('error')                                                              # it has one already: the old stop stays, nothing to alarm about
def test_the_bot_stops_for_good_only_once_everything_is_out(env, monkeypatch):
    f, tmp = env; monkeypatch.setattr(P.time, 'sleep', lambda s: None); P.main('trade', True); put_state(tmp, day={}); f.extra_upl = -0.101 * 5000; real = f.close_position; n = []
    def close(i, v): n.append(1); return real(i, v) if len(n) > 4 else (_ for _ in ()).throw(CT.CTraderError('order error: busy'))
    f.close_position = close; seen = []; orig = P.save_state; monkeypatch.setattr(P, 'save_state', lambda s: (seen.append((bool(f.pos), os.path.exists(P.STOP))), orig(s))[1]); P.run('guard', False); assert not f.pos and os.path.exists(P.STOP) and (True, True) not in seen and (True, False) in seen
def test_a_payout_is_never_counted_twice(env, monkeypatch):
    f, tmp = env; n = []; monkeypatch.setattr(P, 'main', lambda *a: (n.append(1), 1 / 0)); monkeypatch.setattr(P.time, 'sleep', lambda s: None)
    with pytest.raises(ZeroDivisionError): P.run('reset-cycle', True)
    assert len(n) == 1
def test_the_daily_job_waits_for_the_server(env, monkeypatch):
    f, _ = env; n = []; w = []; monkeypatch.setattr(P.time, 'sleep', w.append)
    monkeypatch.setattr(CT, 'connect_from_env', lambda: (n.append(1), f)[1] if len(n) == 2 else (n.append(1), (_ for _ in ()).throw(ConnectionError('refused')))[1]); P.main('trade', True); assert len(n) == 3 and w[:2] == [10, 20] and any(p['label'] == 'argon-core' for p in f.pos.values())

# ---------------------------------------------------------------- the wire client against a fake server
def frame(msg, mid=''):
    env = CMSG.ProtoMessage(payloadType=msg.payloadType, payload=msg.SerializeToString(), clientMsgId=mid)
    b = env.SerializeToString(); return struct.pack('>I', len(b)) + b

def read_frame(s):
    hdr = b''
    while len(hdr) < 4: hdr += s.recv(4 - len(hdr))
    n = struct.unpack('>I', hdr)[0]; body = b''
    while len(body) < n: body += s.recv(n - len(body))
    env = CMSG.ProtoMessage(); env.ParseFromString(body); return env

def wired(script):
    """Client on one end of a socket pair; script(server_socket) plays the server in a thread."""
    a, b = socket.socketpair(); a.settimeout(3); c = CT.CTrader(live=False, timeout=3); c.sock = a; c.acc = 7
    th = threading.Thread(target=script, args=(b,), daemon=True); th.start(); return c, th

def test_wire_framing_roundtrip():
    sent = []
    class S:
        def sendall(self, b): sent.append(b)
    c = CT.CTrader(live=False); c.sock = S(); c._send(M.ProtoOATraderReq(ctidTraderAccountId=42)); b = sent[0]
    assert struct.unpack('>I', b[:4])[0] == len(b) - 4
    env = CMSG.ProtoMessage(); env.ParseFromString(b[4:]); m = M.ProtoOATraderReq(); m.ParseFromString(env.payload)
    assert env.payloadType == m.payloadType == 2121 and m.ctidTraderAccountId == 42

def test_wire_heartbeat_answered_and_money_digits():
    got = []
    def srv(s):
        env = read_frame(s); s.sendall(frame(CMSG.ProtoHeartbeatEvent()))
        got.append(read_frame(s).payloadType)                                 # client must answer the heartbeat
        t = MM.ProtoOATrader(ctidTraderAccountId=7, balance=512345, depositAssetId=1, moneyDigits=2, brokerName='The5ers')
        s.sendall(frame(M.ProtoOATraderRes(ctidTraderAccountId=7, trader=t), env.clientMsgId))
    c, th = wired(srv); t = c.trader(); th.join(2)
    assert got == [51] and t['balance'] == 5123.45

def test_wire_equity_is_balance_plus_open_pl_once():
    """The Capital.com bug, at the wire level: equity = balance (realised) + net unrealised P/L, each counted once."""
    def srv(s):
        env = read_frame(s); t = MM.ProtoOATrader(ctidTraderAccountId=7, balance=500000, depositAssetId=1, moneyDigits=2)
        s.sendall(frame(M.ProtoOATraderRes(ctidTraderAccountId=7, trader=t), env.clientMsgId))
        env = read_frame(s)
        u = [MM.ProtoOAPositionUnrealizedPnL(positionId=1, grossUnrealizedPnL=-25000, netUnrealizedPnL=-25500),
             MM.ProtoOAPositionUnrealizedPnL(positionId=2, grossUnrealizedPnL=4000, netUnrealizedPnL=3900)]
        s.sendall(frame(M.ProtoOAGetPositionUnrealizedPnLRes(ctidTraderAccountId=7, positionUnrealizedPnL=u, moneyDigits=2), env.clientMsgId))
    c, th = wired(srv); eq, bal = c.equity(); th.join(2)
    assert bal == 5000.0 and abs(eq - (5000 - 255 + 39)) < 1e-9

def test_stop_prices_rounded_safely(env):
    """Long stops round down, short stops round up (never tighter than the room allows), to the symbol's digits."""
    f, tmp = env; P.main('trade', True)
    for p in f.pos.values():
        assert p['sl'] == round(p['sl'], 2)
        assert (p['sl'] < f.px[p['symbol']]) if p['side'] == 'BUY' else (p['sl'] > f.px[p['symbol']])

def test_wire_error_raises():
    def srv(s):
        env = read_frame(s); s.sendall(frame(M.ProtoOAErrorRes(errorCode='CH_ACCESS_TOKEN_INVALID', description='expired'), env.clientMsgId))
    c, th = wired(srv)
    with pytest.raises(CT.CTraderError, match='CH_ACCESS_TOKEN_INVALID'): c.positions()

def test_wire_order_waits_for_its_own_fill_not_another_positions_event():
    def srv(s):
        env = read_frame(s)
        other = M.ProtoOAExecutionEvent(ctidTraderAccountId=7, executionType=MM.ORDER_FILLED,
            position=MM.ProtoOAPosition(positionId=1, tradeData=MM.ProtoOATradeData(symbolId=2, volume=5, tradeSide=MM.SELL), positionStatus=MM.POSITION_STATUS_CLOSED, swap=0),
            order=MM.ProtoOAOrder(orderId=9, tradeData=MM.ProtoOATradeData(symbolId=2, volume=5, tradeSide=MM.SELL, label='stop'), orderType=MM.STOP_LOSS_TAKE_PROFIT, orderStatus=MM.ORDER_STATUS_FILLED, closingOrder=True))
        s.sendall(frame(other))                                                # a stop-out elsewhere, no clientMsgId
        mine = lambda et: M.ProtoOAExecutionEvent(ctidTraderAccountId=7, executionType=et,
            position=MM.ProtoOAPosition(positionId=50, tradeData=MM.ProtoOATradeData(symbolId=1, volume=24, tradeSide=MM.BUY), positionStatus=MM.POSITION_STATUS_OPEN, swap=0),
            order=MM.ProtoOAOrder(orderId=10, tradeData=MM.ProtoOATradeData(symbolId=1, volume=24, tradeSide=MM.BUY, label='argon-core'), orderType=MM.MARKET, orderStatus=MM.ORDER_STATUS_ACCEPTED))
        s.sendall(frame(mine(MM.ORDER_ACCEPTED), env.clientMsgId)); s.sendall(frame(mine(MM.ORDER_FILLED), env.clientMsgId))
    c, th = wired(srv); r = c.market(1, 'BUY', 24, label='argon-core'); th.join(2)
    assert {k: r[k] for k in ('type', 'position')} == dict(type='ORDER_FILLED', position=50) and 'fill' in r and len(c.events) == 1

def test_wire_rejected_order_raises():
    def srv(s):
        env = read_frame(s); s.sendall(frame(M.ProtoOAOrderErrorEvent(ctidTraderAccountId=7, errorCode='NOT_ENOUGH_MONEY', description='margin'), env.clientMsgId))
    c, th = wired(srv)
    with pytest.raises(CT.CTraderError, match='NOT_ENOUGH_MONEY'): c.market(1, 'BUY', 24)

def test_wire_refuses_zero_volume():
    c = CT.CTrader(live=False)
    with pytest.raises(CT.CTraderError): c.market(1, 'BUY', 0)
    with pytest.raises(CT.CTraderError): c.close_position(1, 0)

def test_wire_quote_uses_spot_that_arrived_before_the_answer():
    def srv(s):
        env = read_frame(s)
        s.sendall(frame(M.ProtoOASpotEvent(ctidTraderAccountId=7, symbolId=1, bid=2500012345, ask=2500112345)))   # before the Res
        s.sendall(frame(M.ProtoOASubscribeSpotsRes(ctidTraderAccountId=7), env.clientMsgId))
        env2 = read_frame(s); s.sendall(frame(M.ProtoOAUnsubscribeSpotsRes(ctidTraderAccountId=7), env2.clientMsgId))
    c, th = wired(srv); b, a = c.quote(1); th.join(2)
    assert (round(b, 5), round(a, 5)) == (25000.12345, 25001.12345)

def test_wire_timeout_when_server_silent():
    def srv(s): read_frame(s)
    c, th = wired(srv); c.timeout = 0.5; c.sock.settimeout(0.5)
    with pytest.raises((CT.CTraderError, socket.timeout, TimeoutError)): c.positions()

# ---------------------------------------------------------------- batch 88 lead sizing
def test_funded_sizes_follow_the_cushion(monkeypatch):
    """Batches 211 / 213: once funded x 1 + 0.5 x (equity / level start - 1) / 10%, between x0.25 and x1.5; the steps never."""
    st = dict(phase='funded', start_balance=5000.0, ewv=0.005 ** 2)
    for eq, want in ((5000.0, 1.0), (4750.0, .75), (4500.0, .5), (5200.0, 1.2), (5400.0, 1.4), (5500.0, 1.5), (6000.0, 1.5), (3000.0, .25)): assert abs(P.size_mult(st, eq)[0] - want) < 1e-9 and abs(P.size_mult(st, eq, brake=False)[0] - want) < 1e-9
    assert any('cushion x1.40' in n for n in P.size_mult(st, 5400.0)[1]) and not any('cushion' in n for n in P.size_mult(st, 5000.0)[1])
    st['ewv'] = 0.03 ** 2; assert abs(P.size_mult(st, 5400.0)[0] - .7) < 1e-9 and abs(P.size_mult(st, 5400.0, brake=False)[0] - 1.4) < 1e-9      # the vol brake works on top
    for ph in ('step1', 'step2'): assert not any('cushion' in n for eq in (4700.0, 5200.0) for n in P.size_mult(dict(phase=ph, start_balance=5000.0), eq)[1])
    monkeypatch.setattr(P, 'FUNDED_CUSHION', 0); st['ewv'] = 0.005 ** 2; assert P.size_mult(st, 5400.0)[0] == 1.0 and P.size_mult(st, 4600.0)[0] == 1.0

def test_all_sizes_option(monkeypatch):
    """Batch 225: one number shrinks everything, on top of lock-in, step 2, cushion and brake. Off (1.0) unless Dru picks it."""
    assert P.SIZE_ALL == 1.0; monkeypatch.setattr(P, 'SIZE_ALL', 0.7); s1 = dict(phase='step1', start_balance=5000.0, prof_phase='step1', prof_days=['a', 'b', 'c'])
    m, n = P.size_mult(s1, 5000.0); assert abs(m - .7) < 1e-9 and any('all sizes x0.7' in x for x in n)
    assert abs(P.size_mult(s1, 5380.0)[0] - .21) < 1e-9 and abs(P.size_mult(dict(s1, phase='step2'), 5000.0)[0] - .7 * .85) < 1e-9
    fu = dict(phase='funded', start_balance=5000.0, ewv=0.005 ** 2); assert abs(P.size_mult(fu, 5200.0)[0] - .7 * 1.2) < 1e-9 and abs(P.size_mult(fu, 4000.0)[0] - .7 * .25) < 1e-9
    fu['ewv'] = 0.03 ** 2; assert abs(P.size_mult(fu, 5000.0)[0] - .35) < 1e-9 and abs(P.size_mult(fu, 5000.0, brake=False)[0] - .7) < 1e-9
    monkeypatch.setattr(P, 'THROTTLE', True); assert abs(P.size_mult(dict(phase='step1', start_balance=5000.0), 4750.0)[0] - .7 * .625) < 1e-9

def test_size_mult_throttle_lockin_step2(monkeypatch):
    monkeypatch.setattr(P, 'THROTTLE', True)
    st = dict(phase='step1', start_balance=5000.0, prof_phase='step1', prof_days=['a', 'b', 'c'])
    assert P.size_mult(st, 5000.0)[0] == 1.0
    assert abs(P.size_mult(st, 4750.0)[0] - 0.625) < 1e-9                 # halfway to the floor
    assert P.size_mult(st, 4500.0)[0] == 0.25 and P.size_mult(st, 4000.0)[0] == 0.25
    assert abs(P.size_mult(st, 5380.0)[0] - 0.3) < 1e-9                   # +7.6% >= 75% of the 10% target: lock-in
    assert P.size_mult(st, 5370.0)[0] == 1.0
    st2 = dict(phase='step2', start_balance=5000.0, prof_phase='step2', prof_days=['a', 'b', 'c'])
    assert abs(P.size_mult(st2, 5000.0)[0] - 0.85) < 1e-9 and abs(P.size_mult(st2, 5190.0)[0] - 0.255) < 1e-9   # Step 2 x0.85 (13 Dec)
    assert P.size_mult(dict(phase='challenge', start_balance=5000.0), 5000.0)[0] == 1.0   # old name = step 1

def test_throttle_off_since_batch_99(env):
    f, tmp = env; f.balance = 4750.0; P.main('trade', True)
    assert net(f, 1) == round(1.2 * 4750 / 25000 * 100)

def test_throttle_shrinks_the_daily_legs(env, monkeypatch):
    monkeypatch.setattr(P, 'THROTTLE', True)
    f, tmp = env; put_state(tmp, phase='step1', start_balance=5000.0, day={})
    f.balance = 4750.0; P.main('trade', True)
    assert net(f, 1) == round(0.625 * 1.2 * 4750 / 25000 * 100)

def test_crypto_capped_at_one_x_equity(env, monkeypatch):
    monkeypatch.setattr(P, 'SIZES', {'step1': dict(C=1.0, S=2.0, K=0.005), 'step2': dict(C=1.0, S=2.0, K=0.005), 'funded': dict(C=0.75, S=1.5, K=0.00375)})   # crypto machinery, if ever switched back on
    f, tmp = env; monkeypatch.setattr(P, 'crypto_weight', lambda closes: 0.9)        # very low vol: big weights
    P.main('trade', True)
    notional = sum(abs(net(f, s)) / 100 * f.px[s] for s in (2, 3))
    assert notional <= 5000 * P.MAX_CRYPTO * 1.05 and 'crypto_cap' in last_log(tmp)

def test_vol_brake():
    st = dict(phase='step1', start_balance=5000.0, ewv=0.02 ** 2)               # G (13 Dec): no vol brake in the Steps
    assert P.size_mult(st, 5000.0)[0] == 1.0 and 'no vol brake in the steps' in P.size_mult(st, 5000.0)[1]
    st['phase'] = 'funded'                                                     # funded keeps it, at 1.5% since batch 161: swinging 2% a day -> x0.75
    assert abs(P.size_mult(st, 5000.0)[0] - 0.75) < 1e-9
    st['ewv'] = 0.03 ** 2; assert abs(P.size_mult(st, 5000.0)[0] - 0.5) < 1e-9       # never under half
    st['ewv'] = 0.0125 ** 2; assert P.size_mult(st, 5000.0)[0] == 1.0
    st['ewv'] = 0.005 ** 2; assert P.size_mult(st, 5000.0)[0] == 1.0                 # calm: never above 1

def test_swing_updates_once_a_day():
    st = dict(last_close_equity=5000.0, last_close_day='2000-01-01', ewv=0.01 ** 2)
    P.update_swing(st, 5100.0); assert abs(st['ewv'] - (0.94 * 1e-4 + 0.06 * 0.02 ** 2)) < 1e-12
    v = st['ewv']; P.update_swing(st, 4000.0); assert st['ewv'] == v                  # same day again: no change

def test_crypto_signal_weekly_size_daily(env, monkeypatch):
    monkeypatch.setattr(P, 'SIZES', {'step1': dict(C=1.0, S=2.0, K=0.005), 'step2': dict(C=1.0, S=2.0, K=0.005), 'funded': dict(C=0.75, S=1.5, K=0.00375)})   # crypto machinery, if ever switched back on
    """The crypto signal is fetched once a week, but its size follows the day's multiplier (like the simulator)."""
    monkeypatch.setattr(P, 'STEPS_BRAKE', True)                                # (the brake under test; off in the Steps since G)
    monkeypatch.setattr(P, 'FUNDED_BRAKE', 0.01)
    f, tmp = env; P.main('trade', True); btc0 = net(f, 2); n_yahoo = f.order.count('yahoo')
    st = state(tmp); st['ewv'] = 0.02 ** 2; json.dump(st, open(tmp / 'state.json', 'w'))   # account swinging 2%/day: brake x0.5
    P.main('trade', True)
    assert f.order.count('yahoo') == n_yahoo                                    # no new download the same week
    assert abs(net(f, 2)) < abs(btc0) and abs(abs(net(f, 2)) - abs(btc0) / 2) <= 1  # but the size halved

def test_state_never_holds_the_login_number(env):
    f, tmp = env; f.login = 98765432; P.main('trade', True)
    txt = open(tmp / 'state.json').read() + open(tmp / 'log.jsonl').read()
    assert '98765432' not in txt and state(tmp)['login_tag'] == P.login_tag(98765432)

# ---------------------------------------------------------------- batch 103: The5ers' profitable days need CLOSED profit
def test_booking_is_off_by_default(env):
    """Batch 117: The5ers (30 Nov 2026) bans closing and reopening the same trade idea to log profitable days."""
    f, tmp = env; P.main('trade', True); f.px[1] = 25500.0; P.main('trade', True)
    assert P.REALIZE_DAILY is False and f.balance == 5000.0 and not last_log(tmp)['legs'][0].get('booked')

def test_core_is_booked_every_day(env, monkeypatch):
    """(Switched off in b117; the mechanism is kept tested.) Close and re-open the core so the day reaches the balance."""
    monkeypatch.setattr(P, 'REALIZE_DAILY', True)
    f, tmp = env; P.main('trade', True); assert net(f, 1) == 24 and f.balance == 5000.0
    f.px[1] = 25500.0                                                          # Nasdaq +2%: core +0.24 x 500 = +120 open
    import core; monkeypatch.setattr(core, 'inputs', lambda nxt, today: dict(w=1.25, vxn=19.0))   # small change (<10%)
    P.main('trade', True)
    assert f.balance == 5120.0                                                 # booked
    core_pos = [p for p in f.pos.values() if p['symbol'] == 1]
    assert len(core_pos) == 1 and core_pos[0]['price'] == 25500.0             # one fresh position at today's price
    assert net(f, 1) == round(1.25 * 5120 / 25500 * 100)                       # sized on the new equity, no 10% dead band
    assert last_log(tmp)['legs'][0].get('booked')

def test_booking_dry_run_only_describes(env, monkeypatch):
    monkeypatch.setattr(P, 'REALIZE_DAILY', True)
    f, tmp = env; P.main('trade', True); n = len(f.orders); f.px[1] = 25500.0; P.main('dry', True)
    assert len(f.orders) == n and 'book the day' in last_log(tmp)['legs'][0]['would']

def test_booking_leaves_rule_positions_alone(env, monkeypatch):
    f, tmp = env; monkeypatch.setattr(P, 'rules_shut', lambda now: False); P.main('trade', True)
    f.market(1, 'SELL', 10, label='argon-rule-quantlab')                       # an intraday rule short on the same symbol
    P.main('trade', True)
    assert any(p['label'].startswith('argon-rule') and p['volume'] == 10 for p in f.pos.values())

@pytest.mark.parametrize('mode', ['trade', 'guard'])
def test_a_rule_ticket_left_over_after_the_close_is_closed_by_the_daily_jobs(env, monkeypatch, mode):
    """25 Dec: rule tickets never stay overnight - not even when the rules loop died or its server refused every closing. The Tokyo leg, a running currency ticket and hand-placed trades are not touched."""
    f, tmp = env; P.main('trade', True); monkeypatch.setattr(P, 'rules_shut', lambda now: True); import datetime as dt; t = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M')
    f.market(1, 'SELL', 10, label='argon-rule'); f.market(1, 'SELL', 11, label='argon-rule-gotobi'); f.market(1, 'SELL', 12, label='argon-rule-flow'); f.pos[max(f.pos)]['comment'] = f'flow {t}'; f.market(1, 'SELL', 13, label='')
    P.main(mode, True); assert sorted(p['volume'] for p in f.pos.values() if p['side'] == 'SELL') == [11, 12, 13] and last_log(tmp)['rule_tickets_left_over']
def test_the_clock_of_that_net():
    import datetime as dt; assert [P.rules_shut(dt.datetime(2026, 12, 28, *q)) for q in ((9, 29), (9, 30), (12, 0), (15, 55), (15, 56), (16, 3), (17, 5))] == [True, False, False, False, True, True, True]
def test_profitable_days_counted_like_the5ers():
    st = dict(phase='step1', start_balance=5000.0, day={'2026-12-10': dict(bal0=5000.0)})
    P.score_day(st, '2026-12-11', eq=5030.0, bal=5030.0, mode='guard')       # +30 booked >= 25 (0.5% of 5000)
    assert st['prof_days'] == ['2026-12-10']
    st['day']['2026-12-11'] = dict(bal0=5030.0)
    P.score_day(st, '2026-12-12', eq=5040.0, bal=5080.0, mode='guard')       # +50 closed but an open loss: min() = +10
    assert st['prof_days'] == ['2026-12-10'] and st['day']['2026-12-11']['booked'] == 10.0
    st['day']['2026-12-12'] = dict(bal0=5080.0)
    P.score_day(st, '2026-12-13', eq=5120.0, bal=5100.0, mode='dry')         # dry runs never count
    assert len(st['prof_days']) == 1
    st['phase'] = 'step2'; P.score_day(st, '2026-12-13', eq=5120.0, bal=5100.0, mode='guard')
    assert st['prof_phase'] == 'step2' and st['prof_days'] == []             # a new step starts a new count (new account)

def test_guard_records_the_days_opening_balance(env):
    f, tmp = env; P.main('trade', True); put_state(tmp, day={}); P.main('guard', False)
    d = list(state(tmp)['day'].values())[0]; assert d['bal0'] == 5000.0 and 'profitable_days' in last_log(tmp)

def test_lock_in_waits_for_three_profitable_days():
    """Batch 103 (LQ): near the target, full size until the step has its 3 profitable days (counted in this phase)."""
    st = dict(phase='step1', start_balance=5000.0, prof_phase='step1', prof_days=['a', 'b'])
    assert P.size_mult(st, 5400.0)[0] == 1.0
    st['prof_days'].append('c'); assert abs(P.size_mult(st, 5400.0)[0] - 0.3) < 1e-9
    st['prof_phase'] = 'step2'; assert P.size_mult(st, 5400.0)[0] == 1.0          # days from another phase don't count

def test_g_setup_sizes(monkeypatch):
    """13 Dec (Dru, batch 133 G): Steps rules 0.9%. 23 Dec (batches 160-163): funded 0.7%, so the steps are 1.29x the funded size
    and the size-gap warning is gone; it comes back if anyone widens the gap past 1.5x again."""
    assert P.SIZES['step1']['K'] == P.SIZES['step2']['K'] == 0.009 and P.SIZES['funded'] == dict(C=0.75, S=0.0, K=0.007) and P.FUNDED_BRAKE == 0.015   # b206 keeps them
    assert P.STEP2_MULT == 0.85 and P.STEPS_BRAKE is False
    assert not any('SIZE GAP' in n for n in P.size_mult(dict(phase='funded', start_balance=5000.0), 5000.0)[1])
    monkeypatch.setitem(P.SIZES, 'funded', dict(C=0.75, S=0.0, K=0.005)); assert any('SIZE GAP' in n for n in P.size_mult(dict(phase='funded', start_balance=5000.0), 5000.0)[1])
    assert not any('SIZE GAP' in n for n in P.size_mult(dict(phase='step1', start_balance=5000.0), 5000.0)[1])

def test_core_not_booked_on_a_flat_day_or_once_three_days_are_in(env, monkeypatch):
    """Batch 115: book only on a day that would count (>= +0.48%) while the phase still needs profitable days."""
    f, tmp = env; P.main('trade', True); n = len(f.orders)
    f.px[1] = 25050.0                                                          # +12 on the day: under 0.48% of 5000
    P.main('trade', True); assert not last_log(tmp)['book_core'] and len(f.orders) == n   # inside the 10% band: nothing traded
    f.px[1] = 25500.0; put_state(tmp, prof_phase='step1', prof_days=['a', 'b', 'c'])
    P.main('trade', True); assert not last_log(tmp)['book_core']           # 3 days in: never closes and re-opens

# ---------------------------------------------------------------- Gemini's 4th pass (11 Dec)
def test_core_runs_without_crypto_symbols(env, monkeypatch):
    """Crypto is off: missing BTC / ETH symbols or quotes must not stop the Nasdaq core."""
    f, tmp = env
    monkeypatch.setattr(f, 'symbols', lambda: {'NAS100': 1, 'EURUSD': 4})
    real = f.quote; monkeypatch.setattr(f, 'quote', lambda sid: real(sid) if sid == 1 else (_ for _ in ()).throw(RuntimeError('no quote')))
    P.main('trade', True); assert net(f, 1) > 0 and 'yahoo' not in f.order

def test_reset_cycle_new_start_and_count(env):
    f, tmp = env; P.main('trade', True); put_state(tmp, prof_phase='funded', prof_days=['a', 'b', 'c'], phase='funded')
    f.balance = 7500.0; P.main('reset-cycle', True)
    s = state(tmp); assert s['start_balance'] == 7500.0 and s['prof_days'] == [] and s['prof_phase'] == 'funded'

def test_reset_cycle_keeps_the_official_start_when_profit_is_left_in(env, monkeypatch):
    """Batches 158 / 161: $200 left inside a $5K account is a cushion above the firm's $4,500 floor, not a new start balance."""
    f, tmp = env; P.main('trade', True); put_state(tmp, prof_phase='funded', prof_days=['a'], phase='funded')
    f.balance = 5200.0; monkeypatch.setenv('PAID', '300'); P.main('reset-cycle', True); assert state(tmp)['start_balance'] == 5000.0
    f.balance = 7650.0; P.main('reset-cycle', True); assert state(tmp)['start_balance'] == 7500.0
    assert [P.official_start(x) for x in (4999.0, 5000.0, 5480.0, 7499.99, 10000.0)] == [5000.0, 5000.0, 5000.0, 7500.0, 10000.0]
    assert [P.official_start(x) for x in (1200.0, 17500.0, 6000.0)] == [1200.0, 17500.0, 6000.0]     # not a level we know: the stricter floor

def test_reset_cycle_counts_what_was_paid_out_on_the_level(env, monkeypatch):
    """The +10% for the next level counts paid-out profit: a payout adds to level_paid, a new level clears it, a missing amount is refused."""
    f, tmp = env; P.main('trade', True); put_state(tmp, prof_phase='funded', prof_days=['a', 'b', 'c'], phase='funded')
    monkeypatch.delenv('PAID', raising=False); f.balance = 5200.0; P.main('reset-cycle', True); s = state(tmp)
    assert s['prof_days'] == ['a', 'b', 'c'] and not s.get('level_paid')                                       # refused: nothing changed
    monkeypatch.setenv('PAID', '300'); P.main('reset-cycle', True); assert state(tmp)['level_paid'] == 300.0 and state(tmp)['prof_days'] == []
    monkeypatch.setenv('PAID', '120.5'); P.main('reset-cycle', True); assert state(tmp)['level_paid'] == 420.5
    monkeypatch.delenv('PAID'); f.balance = 7500.0; P.main('reset-cycle', True); s = state(tmp); assert s['level_paid'] == 0.0 and s['start_balance'] == 7500.0

def test_reset_cycle_runs_while_stopped_and_places_nothing(env, monkeypatch):
    """The target lock leaves prop/STOP behind; the new level is read in first, then the file is deleted by hand."""
    f, tmp = env; P.main('trade', True); put_state(tmp, prof_phase='funded', prof_days=['a'], phase='funded'); n = len(f.orders)
    open(P.STOP, 'w').write('funded target reached\n'); f.balance = 7500.0; P.main('reset-cycle', True)
    assert state(tmp)['start_balance'] == 7500.0 and len(f.orders) == n and __import__('os').path.exists(P.STOP)
    P.main('trade', True); assert len(f.orders) == n                                                              # still stopped

def test_spreads_mode_logs_and_places_nothing(env, monkeypatch, tmp_path):
    f, tmp = env; monkeypatch.setattr(P, 'HERE', str(tmp_path)); n = len(f.orders)
    import rules as RL; monkeypatch.setattr(RL, 'rule_symbols', lambda a: {'NQ': dict(id=1, name='NAS100')})
    P.main('spreads', False)
    rec = json.loads(open(tmp_path / 'spreads.jsonl').read().strip())
    assert rec['NQ']['spread'] == 2.0 and len(f.orders) == n

def test_half_day_window(env, monkeypatch, capsys):
    import run_days, datetime as dt
    f, tmp = env; monkeypatch.setattr(run_days, 'trading', lambda d: True); monkeypatch.setattr(run_days, 'half_day', lambda d: True)
    class T(dt.datetime):
        @classmethod
        def now(cls, tz=None): return dt.datetime(2026, 12, 24, 15, 50, tzinfo=tz)
    monkeypatch.setattr(P.dt, 'datetime', T)
    P.main('trade', False); assert 'outside 12:35-12:55' in capsys.readouterr().out

def test_pre_fomc_leg_adds_1x_core_before_a_fed_day(env, monkeypatch):
    """Batch 119: the race core's pre-FOMC leg - +1x (stage size, not x w) at the close before a Fed decision day."""
    import calendar_us, run_days, datetime as dt_
    f, tmp = env; monkeypatch.setattr(P, 'PRE_FOMC', True)
    nxt = run_days.next_session(dt_.datetime.now(P.NY).date()).isoformat(); monkeypatch.setattr(calendar_us, 'FOMC', {nxt})
    P.main('trade', True)
    assert net(f, 1) == round(2.2 * 5000 / 25000 * 100) and state(tmp)['fomc_extra'] == dict(day=nxt, volume=20)
    monkeypatch.setattr(calendar_us, 'FOMC', set()); P.main('trade', True)
    assert net(f, 1) == round(1.2 * 5000 / 25000 * 100)                       # next day: back to w (if 13:55 was missed)

def test_pre_fomc_off_by_switch(env, monkeypatch):
    import calendar_us, run_days, datetime as dt_
    f, tmp = env; monkeypatch.setattr(P, 'PRE_FOMC', False)
    monkeypatch.setattr(calendar_us, 'FOMC', {run_days.next_session(dt_.datetime.now(P.NY).date()).isoformat()})
    P.main('trade', True); assert net(f, 1) == 24 and 'fomc_extra' not in state(tmp)

def test_third_friday_leg_adds_half_w(env, monkeypatch):
    """Batch 119b: +0.5 x w core from the 3rd Thursday's close (sold at Friday's open by the rules loop)."""
    import run_days, datetime as dt_
    f, tmp = env; nd = dt_.date(2027, 1, 15); monkeypatch.setattr(P, 'THIRD_FRIDAY', True)   # a 3rd Friday
    monkeypatch.setattr(run_days, 'next_session', lambda d: nd)
    P.main('trade', True)
    assert net(f, 1) == round(1.2 * 1.5 * 5000 / 25000 * 100) and state(tmp)['f3_extra'] == dict(day='2027-01-15', volume=12)

def test_spreads_mode_also_logs_flow_markets(env, monkeypatch, tmp_path):
    """Gemini 8th pass: USDJPY / WTI etc. logged too when the broker has them (read-only)."""
    f, tmp = env; monkeypatch.setattr(P, 'HERE', str(tmp_path)); n = len(f.orders)
    import rules as RL; monkeypatch.setattr(RL, 'rule_symbols', lambda a: {})
    monkeypatch.setattr(f, 'symbols', lambda: {**SYMS, 'USDJPY': 1, 'XTIUSD': 2})
    P.main('spreads', False)
    rec = json.loads(open(tmp_path / 'spreads.jsonl').read().strip())
    assert rec['USDJPY']['symbol'] == 'USDJPY' and rec['WTI']['symbol'] == 'XTIUSD' and len(f.orders) == n


def test_place_stops_counts_a_yen_rule_position_in_usd(env, monkeypatch):
    """Gemini 11th: a USDJPY rule position's risk is in yen; place_stops must convert it, or the core loses its stop room."""
    f, tmp = env
    monkeypatch.setattr(f, 'symbols', lambda: {**SYMS, 'USDJPY': 9}); f.px[9] = 161.0; INFO[9] = dict(INFO[1])
    f.market(1, 'BUY', 24, label='argon-core'); i = next(iter(k for k in f.pos)); f.market(9, 'SELL', 3000000, label='argon-rule-gotobi')
    j = max(f.pos); f.pos[j]['sl'] = 161.3
    rec = {}; st = dict(start_balance=5000.0); P.place_stops(f, st, 5000.0, 5000.0, rec, 'trade')
    assert rec['rule_risk'] < 100                                             # ~$56 (0.3 yen x 30,000 / 161), not ~$9,000

def test_reset_cycle_resets_swing_and_day_reference(env, monkeypatch):
    f, tmp = env; P.main('trade', True)
    put_state(tmp, last_close_equity=7500.0); f.bal = 5000.0
    P.main('reset-cycle', False)
    s = state(tmp); sday = __import__('datetime').datetime.now(P.SERVER).date().isoformat()
    assert s['last_close_equity'] == round(f.equity()[0], 2) and s['day'][sday]['ref'] == max(f.equity())

def test_wire_heartbeat_backlog_gets_one_reply():
    """(Gemini 12th) 50 heartbeats buffered while the bot only pinged: reading them at once sends 1 reply, not 50."""
    got = []
    def srv(s):
        env = read_frame(s); s.sendall(b''.join(frame(CMSG.ProtoHeartbeatEvent()) for _ in range(50)))
        t = MM.ProtoOATrader(ctidTraderAccountId=7, balance=512345, depositAssetId=1, moneyDigits=2, brokerName='The5ers')
        s.sendall(frame(M.ProtoOATraderRes(ctidTraderAccountId=7, trader=t), env.clientMsgId))
        s.settimeout(0.5)
        try:
            while True: got.append(read_frame(s).payloadType)
        except Exception: pass
    c, th = wired(srv); t = c.trader(); th.join(3)
    assert t['balance'] == 5123.45 and got.count(51) == 1

def test_null_swing_state_never_crashes():
    """15 Dec review: state.json held "ewv": null. setdefault() keeps a null, so the 2nd live day's update_swing would
    have crashed on 0.94 * None, and the funded vol brake on sqrt(None)."""
    st = dict(phase='funded', start_balance=5000.0, ewv=None, last_close_equity=None)
    P.update_swing(st, 5000.0)                                                # day 1: just records the close
    st['last_close_day'] = '2000-01-01'; P.update_swing(st, 5100.0)          # day 2: folds in a +2% day
    assert abs(st['ewv'] - (0.94 * P.VOL_TARGET ** 2 + 0.06 * 0.02 ** 2)) < 1e-12
    st2 = dict(phase='funded', start_balance=5000.0, ewv=None)
    assert P.size_mult(st2, 5000.0)[0] == 1.0                                 # null swing: no brake, no crash

def test_guard_writes_the_widget_feed_beside_the_state(env, monkeypatch):
    """16 Dec: every guard read writes widget.json (balance, today, step, 30-day history); no token = no push, no error."""
    f, tmp = env; monkeypatch.delenv('GITHUB_TOKEN', raising=False)
    st = P.load_state(); rec = {}; P.guard(f, st, rec, 'dry')
    w = json.load(open(tmp / 'widget.json'))
    assert w['phase'] == 'step1' and w['start'] == 5000.0 and w['target'] == 0.10 and w['need_days'] == 3
    assert w['equity'] == rec['equity'] and len(w['history']) == 1 and w['history'][0]['eq'] == rec['equity']
    P.guard(f, st, {}, 'dry'); assert len(json.load(open(tmp / 'widget.json'))['history']) == 1   # one point per server day
    assert not (tmp / 'widget.json.pushed').exists()

def test_widget_feed_never_breaks_the_guard(env, monkeypatch):
    f, tmp = env; monkeypatch.setattr(P, 'STATE', str(tmp / 'nodir' / 'state.json'))
    P.write_widget(dict(phase='step1', start_balance=5000.0), 5000.0, 5000.0, {}, '2026-12-17', 0, 'dry')   # unwritable: just prints

def test_widget_live_flag_ignores_engine_alarm_plan(env, monkeypatch):
    """17 Dec: engine/alarm_plan.py sits first on the rules loop's path; the widget's Live flag must read prop's."""
    f, tmp = env; monkeypatch.delenv('GITHUB_TOKEN', raising=False)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'engine'))
    sys.modules.pop('alarm_plan', None)
    try:
        st = P.load_state(); P.guard(f, st, {}, 'dry')
        assert json.load(open(tmp / 'widget.json'))['live'] == (dt.date.today().isoformat() >= '2026-12-17')
    finally: sys.path.pop(0); sys.modules.pop('alarm_plan', None)

def test_live_day_reads_prop_timetable_not_engine():
    """17 Dec: the dry-on-live-day alarm and the widget both ask prop/alarm_plan.LIVE_FROM."""
    import importlib.util, os, datetime as dt
    sp = importlib.util.spec_from_file_location('ap', os.path.join(os.path.dirname(__file__), '..', 'prop', 'alarm_plan.py'))
    AP = importlib.util.module_from_spec(sp); sp.loader.exec_module(AP)
    d = dt.date.fromisoformat(AP.LIVE_FROM)
    assert P.live_day(d) and not P.live_day(d - dt.timedelta(days=1))

def test_rules_loop_alarms_when_a_live_day_runs_dry():
    src = open(os.path.join(os.path.dirname(__file__), '..', 'prop', 'rules.py')).read()
    assert 'if not place and B.live_day(today)' in src and 'LIVE DAY BUT RUNNING DRY' in src

def hand(f, sid=1, side='BUY', vol=23, sl=None):
    """A trade Dru places by hand in cTrader: no label."""
    r = f.market(sid, side, vol, label=''); f.pos[r['position']]['sl'] = sl; return r['position']

def test_daily_run_leaves_a_hand_placed_trade_alone(env):
    """17 Dec: Dru bought NAS100 by hand. The daily run sizes only its own argon-core and never trims his trade."""
    f, tmp = env; pid = hand(f, sl=24000.0); P.main('trade', True)
    assert f.pos[pid]['volume'] == 23 and f.pos[pid]['sl'] == 24000.0
    core = [p for p in f.pos.values() if p['label'] == 'argon-core']
    assert len(core) == 1 and core[0]['volume'] == round(1.2 * 5000 / 25000 * 100)      # full size, as if his trade were not there
    assert not any(o[0] == 'close' for o in f.orders)

def test_guard_stops_skip_a_hand_placed_trade_but_count_its_risk(env):
    f, tmp = env; pid = hand(f, sl=24900.0); P.main('trade', True); rec = last_log(tmp)   # his stop: 23 x 100 points = $23
    assert f.pos[pid]['sl'] == 24900.0 and rec['manual_positions'] == 1 and abs(rec['rule_risk'] - 23.0) < 1e-6
    core = next(p for p in f.pos.values() if p['label'] == 'argon-core')
    ref = state(tmp)['day'][rec['server_day']]['ref']
    worst = 23.0 + (core['price'] - core['sl']) * core['volume'] / 100        # both stops hit
    assert 5000 - worst >= ref - 0.05 * 5000 and 5000 - worst >= 0.90 * 5000

def test_loss_guard_still_closes_a_hand_placed_trade(env):
    """The firm's limits count the whole account: past the day guard, everything goes, his trade too."""
    f, tmp = env; P.main('trade', True); hand(f)
    f.extra_upl = -0.041 * 5000; P.main('guard', False)
    assert f.pos == {}
