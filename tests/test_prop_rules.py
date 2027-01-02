"""Offline tests for the intraday rules on the prop account (prop/rules.py) against a fake cTrader. No network."""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'prop')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import pytest
import rules as R, bot as B, ctrader as CT
from test_prop import Fake, SYMS, INFO
from ctrader_open_api.messages import OpenApiModelMessages_pb2 as MM

class FakeR(Fake):
    def __init__(self):
        super().__init__(); self.px[5] = 6000.0; self.acct = 'HEDGED'
    def symbols(self): return dict(SYMS, SP500=5)
    def symbol_info(self, ids): return {i: dict(INFO.get(i, INFO[1])) for i in ids}
    def trader(self): return dict(super().trader(), account_type=self.acct)
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        r = super().market(sid, side, vol, label, comment); p = self.pos[r['position']]
        if rel_stop: p['sl'] = p['price'] - rel_stop / 1e5 if side == 'BUY' else p['price'] + rel_stop / 1e5
        p['rel_stop'] = rel_stop; return r

def trade(id='t1', side=1, entry=25100.0, stop=25070.0, entry_min=615, state='open', exit_min=None, exit=None, sym='NQ', strategy='quantlab'):
    return dict(id=id, strategy=strategy, sym=sym, side=side, contracts=1, entry_min=entry_min, entry=entry, stop=stop, risk_pts=abs(entry - stop),
                exit_min=exit_min, exit=exit, state=state)
INFO_FEEDS = dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=601)
SY = {'NQ': dict(name='NAS100', id=1), 'ES': dict(name='SP500', id=5)}
SI = {1: INFO[1], 5: INFO[1]}

@pytest.fixture
def f(tmp_path, monkeypatch):
    monkeypatch.setattr(R, 'LOG', str(tmp_path / 'rl.jsonl')); monkeypatch.setattr(R, 'STATE', str(tmp_path / 'rs.json'))
    monkeypatch.setattr(R, 'QL_EXPO_MAX', dict(step1=99.0, step2=99.0, funded=99.0))   # QuantLab's limits have their own tests (test_quantlab_*, test_prop_night.py): the others use narrow stops
    monkeypatch.setattr(R, 'QL_NIGHT_MAX', None)
    return FakeR()

def st(): return dict(date='2026-12-10', trades={}, carried=[])

def test_size_is_half_percent_risk_and_stop_goes_with_the_order(f):
    s = st(); f.px[1] = 25000.0                                   # futures entry 25100, offset 100 -> cash entry 25000
    R.reconcile(f, [trade()], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    p = list(f.pos.values())[0]; v = s['trades']['t1']
    assert v['status'] == 'open' and p['label'] == B.RULE_LABEL and p['side'] == 'BUY'
    dist = f.quote(1)[1] - 24970                                   # b117: off the real stop distance from the fill (~30 + half spread)
    assert p['volume'] == round(0.005 * 5000 / dist * 100) and p['volume'] / 100 * dist <= 25 * 1.01   # (lot rounding)   # $25 risk at most
    assert abs(p['sl'] - (25070 - 100)) <= 1.01                    # stop at the cash level (rounded out, never tighter)

def test_funded_risk_is_quarter_percent(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade()], s, 616, INFO_FEEDS, 5000.0, B.SIZES['funded']['K'], SY, SI)
    assert list(f.pos.values())[0]['volume'] == round(B.SIZES['funded']['K'] * 5000 / (f.quote(1)[1] - 24970) * 100)

def test_short_trade_is_its_own_position_and_core_steps_aside(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core')
    R.reconcile(f, [trade(side=-1, entry=25100.0, stop=25130.0)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    sides = sorted((p['label'], p['side']) for p in f.pos.values())
    assert sides == [(B.RULE_LABEL, 'SELL')] and s['core_off']['volume'] == 24     # its own position; core steps aside (b111)

def test_short_skipped_by_exposure_cap_leaves_core_in(f):
    """Gemini 5th audit: check the cap BEFORE the core goes out, so a skipped short never closes and reopens the core."""
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); f.market(1, 'SELL', 158, label=B.RULE_LABEL)   # 39,500 of 40,000 used
    R.reconcile(f, [trade(id='sh', side=-1, entry=25100.0, stop=25130.0)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['sh']['status'] == 'skipped' and 'exposure' in s['trades']['sh']['reason']
    assert 'core_off' not in s and sum(p['volume'] for p in f.pos.values() if p['label'] == 'argon-core') == 24

def test_late_and_slipped_and_wrong_side_are_skipped(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(id='late', entry_min=605)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    f.px[1] = 25020.0                                              # 20 of 30 points past the entry = 0.67R
    R.reconcile(f, [trade(id='slip', strategy='noiseband')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    f.px[1] = 24960.0                                              # under the cash stop 24970
    R.reconcile(f, [trade(id='beyond')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert f.pos == {} and [s['trades'][k]['status'] for k in ('late', 'slip', 'beyond')] == ['skipped'] * 3

def test_news_window_waits_then_trades(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=599)], s, 600, INFO_FEEDS, 5000.0, 0.005, SY, SI)     # 10:00 = news window
    assert f.pos == {} and 't1' not in s['trades']
    R.reconcile(f, [trade(entry_min=599)], s, 603, INFO_FEEDS, 5000.0, 0.005, SY, SI)     # 10:03, 4 min late: allowed
    assert s['trades']['t1']['status'] == 'open'

def test_exit_waits_for_news_window_to_pass(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    R.reconcile(f, [trade(entry_min=590, state='closed', exit_min=599, exit=25120.0)], s, 600, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'open' and f.pos
    R.reconcile(f, [trade(entry_min=590, state='closed', exit_min=599, exit=25120.0)], s, 603, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'closed' and f.pos == {}

def test_server_stop_out_is_noticed(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade()], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); f.pos.clear()
    R.reconcile(f, [trade()], s, 617, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'closed' and 'stop' in s['trades']['t1']['close_reason'] and sum(o[0] == 'open' for o in f.orders) == 1

def test_no_gap_measurement_means_wait(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade()], s, 616, dict(feeds={'NQ': dict(offset=None)}, last_min=601), 5000.0, 0.005, SY, SI)
    assert f.pos == {} and s['trades'] == {}

def test_exposure_cap_shrinks_then_skips(f, monkeypatch):
    """Batch 107: a trade that would pass the cap is shrunk to fit; skipped only if that leaves under a tenth of it."""
    s = st(); f.px[1] = 25000.0; monkeypatch.setattr(R, 'RULE_EXPO_MAX', 1.0)   # 0.83 units = $20.8K = 4.2x equity
    R.reconcile(f, [trade()], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    p = list(f.pos.values())[0]; assert p['volume'] == 20 and 'shrunk' in s['trades']['t1']['size_note']   # 0.2 units = 1x
    assert p['volume'] / 100 * 25000 <= 1.0 * 5000
    s2 = st(); f.pos.clear(); monkeypatch.setattr(R, 'RULE_EXPO_MAX', 0.3)
    R.reconcile(f, [trade(id='t2')], s2, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert f.pos == {} and 'exposure' in s2['trades']['t2']['reason']

def test_caps_shrink_with_all_sizes(f, monkeypatch):
    """Batch 225: with everything at 0.5 the 1x cap is 0.5x, and QuantLab's own cap too."""
    import bot as B
    monkeypatch.setattr(B, 'SIZE_ALL', 0.5); monkeypatch.setattr(R, 'RULE_EXPO_MAX', 1.0); s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade()], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert list(f.pos.values())[0]['volume'] == 10 and '0.5x exposure cap' in s['trades']['t1']['size_note']
    monkeypatch.setattr(R, 'RULE_EXPO_MAX', 8.0); s2 = st(); f.pos.clear()
    R.reconcile(f, [trade(id='q', strategy='quantlab')], s2, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI, ql_max=2.0); assert list(f.pos.values())[0]['volume'] == 20 and '1x limit for a QuantLab ticket' in s2['trades']['q']['size_note']

def test_ticket_closed_in_the_same_minute_leaves_its_room(f):
    """23 Dec: QuantLab out and a new ticket in at the same check - the closed one no longer counts against the 8x cap."""
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 20, label='argon-core')
    R.reconcile(f, [trade(id='ql', entry_min=575)], s, 576, INFO_FEEDS, 5000.0, 0.008, SY, SI)
    ql = f.pos[s['trades']['ql']['position']]['volume']; assert ql > 100                                   # 5x equity or more
    gone = trade(id='ql', entry_min=575, state='closed', exit_min=594, exit=25100.0); new = trade(id='nt', entry_min=595, strategy='noisetrend')
    R.reconcile(f, [gone, new], s, 595, INFO_FEEDS, 5000.0, 0.008, SY, SI)
    v = s['trades']['nt']; assert s['trades']['ql']['status'] == 'closed' and v['status'] == 'open' and 'shrunk' not in (v.get('size_note') or '')
    assert f.pos[v['position']]['volume'] == ql

QLD = dict(R.QL_NIGHT_MAX); QLR = dict(R.QL_EXPO_MAX); QLM = QLD['step1']   # the live values, read before any fixture touches them
def test_quantlab_ticket_is_limited_and_leaves_room_for_the_noise_trend(f, monkeypatch):
    """b165 / b167 / b169: a QuantLab ticket holds at most QL_EXPO_MAX x equity; its stop stays where it is, the noise trend keeps its full size."""
    monkeypatch.setattr(R, 'QL_EXPO_MAX', dict(step1=QLM, step2=QLM, funded=QLM)); s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 20, label='argon-core')      # core 1.0x
    ql = trade(id='ql', entry_min=575); nt = trade(id='nt', entry_min=580, strategy='noisetrend', stop=25030.0)                              # stops 30 and 70 points
    R.reconcile(f, [ql], s, 575, INFO_FEEDS, 5000.0, 0.009, SY, SI); v = s['trades']['ql']; p = f.pos[v['position']]
    full = 0.009 * 5000 / (f.quote(1)[1] - 24970) * 100; assert full * 250 > 5 * 5000                                                       # it asks for more than 5x
    assert QLM * 5000 * .97 < p['volume'] / 100 * 25000 <= QLM * 5000 and 'limit for a QuantLab ticket' in v['size_note'] and abs(p['sl'] - 24970) <= 1.01
    R.reconcile(f, [ql, nt], s, 580, INFO_FEEDS, 5000.0, 0.009, SY, SI); w = s['trades']['nt']; q = f.pos[w['position']]
    assert w['status'] == 'open' and 'shrunk' not in (w.get('size_note') or '') and q['volume'] == round(0.009 * 5000 / (f.quote(1)[1] - 24930) * 100)
    assert sum(x['volume'] for x in f.pos.values()) / 100 * 25000 <= 8.0 * 5000

def test_quantlab_wide_stop_is_untouched_and_the_total_cap_still_rules(f, monkeypatch):
    monkeypatch.setattr(R, 'QL_EXPO_MAX', dict(step1=QLM, step2=QLM, funded=QLM)); s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(id='w', stop=24950.0)], s, 616, INFO_FEEDS, 5000.0, 0.009, SY, SI); v = s['trades']['w']                              # 150 points: 1.5x
    assert v['status'] == 'open' and 'shrunk' not in (v.get('size_note') or '')
    f.pos.clear(); s = st(); f.market(1, 'BUY', 150, label='argon-core')                                                                      # 7.5x already open
    R.reconcile(f, [trade(id='x')], s, 616, INFO_FEEDS, 5000.0, 0.009, SY, SI); v = s['trades']['x']
    assert (v['status'] == 'skipped' and 'exposure cap (8x equity)' in v['reason']) or f.pos[v['position']]['volume'] / 100 * 25000 <= 0.5 * 5000 + 1

def test_quantlab_is_off_once_funded(f):
    """ql_max 0: the ticket is skipped once with its reason, the other rules trade on, and a long core stays in for a QuantLab short."""
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 20, label='argon-core')
    ql = trade(id='ql', entry_min=575, side=-1, stop=25130.0); nt = trade(id='nt', entry_min=580, strategy='noisetrend', stop=25030.0)
    R.reconcile(f, [ql], s, 575, INFO_FEEDS, 5000.0, 0.009, SY, SI, ql_max=0); R.reconcile(f, [ql, nt], s, 580, INFO_FEEDS, 5000.0, 0.009, SY, SI, ql_max=0)
    assert s['trades']['ql']['status'] == 'skipped' and 'off in this stage' in s['trades']['ql']['reason'] and s['trades']['nt']['status'] == 'open' and not s.get('core_off')
    assert sorted(p['label'] for p in f.pos.values()) == ['argon-core', B.RULE_LABEL] and QLD == dict(step1=2.5, step2=2.5, funded=0) and QLR == dict(step1=0, step2=0, funded=0)   # b206

def test_dry_places_nothing(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade()], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI, place=False)
    assert f.pos == {} and s['trades']['t1']['status'] == 'would_open'

def test_close_rules_leaves_core_and_crypto(f):
    s = st(); f.market(1, 'BUY', 24, label='argon-core'); f.market(2, 'BUY', 2, label='argon-btc'); f.market(1, 'SELL', 50, label=B.RULE_LABEL)
    R.close_rules(f, s, 956, 'end of day')
    assert sorted(p['label'] for p in f.pos.values()) == ['argon-btc', 'argon-core']

def test_daily_bot_ignores_rule_positions(f, tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'LOG', str(tmp_path / 'l')); monkeypatch.setattr(B, 'STOP', str(tmp_path / 'S')); monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json')); monkeypatch.setattr(B, 'PRE_FOMC', False); monkeypatch.setattr(B, 'THIRD_FRIDAY', False)
    monkeypatch.setattr(CT, 'connect_from_env', lambda: f)
    import core; monkeypatch.setattr(core, 'inputs', lambda a, b: dict(w=1.2))
    from test_prop import trend
    monkeypatch.setattr(B, 'yahoo_closes', lambda t: trend(1.002) if 'BTC' in t else trend(0.998))
    f.market(1, 'SELL', 80, label=B.RULE_LABEL); f.pos[list(f.pos)[0]]['sl'] = 25030.0; monkeypatch.setattr(B, 'rules_shut', lambda now: False)
    B.main('trade', True)
    core_net = sum(p['volume'] for p in f.pos.values() if p['label'] == 'argon-core')
    rule = [p for p in f.pos.values() if p['label'] == B.RULE_LABEL][0]
    assert core_net == round(1.2 * 5000 / 25000 * 100) and rule['volume'] == 80 and rule['sl'] == 25030.0   # rule untouched, its stop kept

def test_stops_leave_room_for_rule_trades(f, tmp_path, monkeypatch):
    """Daily legs' stops + every rule stop hit together must still stay above the firm's day limit."""
    monkeypatch.setattr(B, 'LOG', str(tmp_path / 'l')); monkeypatch.setattr(B, 'STOP', str(tmp_path / 'S')); monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json')); monkeypatch.setattr(B, 'PRE_FOMC', False); monkeypatch.setattr(B, 'THIRD_FRIDAY', False)
    monkeypatch.setattr(CT, 'connect_from_env', lambda: f)
    import core; monkeypatch.setattr(core, 'inputs', lambda a, b: dict(w=1.2))
    from test_prop import trend
    monkeypatch.setattr(B, 'yahoo_closes', lambda t: trend(1.002) if 'BTC' in t else trend(0.998))
    f.market(5, 'BUY', 400, label=B.RULE_LABEL); f.pos[list(f.pos)[0]]['sl'] = 5990.0      # 4 units x 10 points = $40 at risk (0.8%)
    B.main('trade', True)
    ref = list(json.load(open(tmp_path / 's.json'))['day'].values())[0]['ref']
    assert all(p['sl'] for p in f.pos.values()), [(p['label'], p['sl']) for p in f.pos.values()]
    for p in f.pos.values(): f.px[p['symbol']] = p['sl']
    assert f.equity()[0] >= ref - 0.05 * 5000

def test_rel_stop_rounds_out():
    assert R.rel_stop(30.004, 2) == 3001000 and R.rel_stop(30.0, 2) == 3000000

def test_bars_from_trendbars():
    tb = [MM.ProtoOATrendbar(period=MM.M1, low=2500000000, deltaOpen=1000, deltaHigh=5000, deltaClose=2000, utcTimestampInMinutes=29000000, volume=1)]
    assert CT.bars_from(tb) == [(29000000 * 60, 25000.01, 25000.05, 25000.0, 25000.02)]

def test_rule_symbols():
    assert R.rule_symbols({'NAS100': 1, 'SP500': 5, 'US30': 9}) == {'NQ': dict(name='NAS100', id=1), 'ES': dict(name='SP500', id=5)}

def test_enters_in_the_entry_minute_itself(f):
    """Batch 118: no deliberate wait - the trade goes in as soon as its entry minute starts."""
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=616)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert R.EARLY_ENTRY and s['trades']['t1']['status'] == 'open'

def test_old_one_minute_wait_when_early_entry_off(f, monkeypatch):
    monkeypatch.setattr(R, 'ENTRY_WAIT_MIN', 1)
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=616)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert f.pos == {} and s['trades'] == {}
    R.reconcile(f, [trade(entry_min=616)], s, 617, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'open'

def test_fomc_days_skipped():
    import calendar_us, datetime as dt
    d = sorted(calendar_us.FOMC)[-1]; assert R.fomc_day(dt.date.fromisoformat(d))
    assert not R.fomc_day(dt.date(2026, 12, 8)) or '2026-12-08' in calendar_us.FOMC

def test_other_rules_enter_without_waiting(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=616, strategy='noiseband')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'open'

def test_vxn_multiplier():
    assert R.vxn_mult(1.0) == 1.0 and R.vxn_mult(0.4) == 1.5 and R.vxn_mult(0.8) == 1.25   # top 1.5 since b117
    assert abs(R.vxn_mult(1.5) - 1 / 1.5) < 1e-9 and R.vxn_mult(0.0) == 1.5

# ---------------------------------------------------------------- the minute cycle and the loop's start, end to end on fakes
class FakeC(FakeR):
    def trendbars(self, sid, a, b): return []
    def symbol_info(self, ids): return {i: dict(INFO[1]) for i in ids}

@pytest.fixture
def loopenv(f, tmp_path, monkeypatch):
    fc = FakeC(); fc.px[1] = 25000.0
    monkeypatch.setattr(B, 'LOG', str(tmp_path / 'l')); monkeypatch.setattr(B, 'STOP', str(tmp_path / 'S')); monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json')); monkeypatch.setattr(B, 'PRE_FOMC', False); monkeypatch.setattr(B, 'THIRD_FRIDAY', False)
    monkeypatch.setattr(CT, 'connect_from_env', lambda: fc)
    calls = []
    def compute(day, now_ep, c, eq, replay=False, fast=None, ahead=0):
        calls.append(now_ep); assert ahead == (1 if R.EARLY_ENTRY else 0); return [trade(entry_min=630, strategy='noiseband')], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=631)
    monkeypatch.setattr(R.MI, 'compute', compute)
    return fc, calls

def test_cycle_opens_then_closes_at_end_of_day(loopenv):
    import datetime as dt
    fc, calls = loopenv; bst = B.load_state(); s = R.load_state(dt.date(2026, 12, 10))
    assert R.cycle(CT.connect_from_env, s, bst, 631, dt.date(2026, 12, 10), {'US100': 1, 'US500': 5}, True) is False
    assert s['trades']['t1']['status'] == 'open' and s['sizing']['risk_pct'] > 0 and calls
    fc.market(1, 'BUY', 24, label='argon-core')
    assert R.cycle(CT.connect_from_env, s, bst, R.EOD_MIN, dt.date(2026, 12, 10), {'US100': 1, 'US500': 5}, True) is True
    assert s['done'] and [p['label'] for p in fc.pos.values()] == ['argon-core']           # rule closed, core kept

def test_cycle_guard_halts(loopenv):
    import datetime as dt
    fc, calls = loopenv; bst = B.load_state(); s = R.load_state(dt.date(2026, 12, 10))
    R.cycle(CT.connect_from_env, s, bst, 631, dt.date(2026, 12, 10), {'US100': 1}, True)
    fc.extra_upl = -0.045 * 5000
    assert R.cycle(CT.connect_from_env, s, bst, 640, dt.date(2026, 12, 10), {'US100': 1}, True) is True
    assert s.get('halted') and fc.pos == {}

def test_loop_start_refuses_netting_accounts(loopenv, monkeypatch):
    fc, calls = loopenv; fc.acct = 'NETTED'
    import run_days; monkeypatch.setattr(run_days, 'trading', lambda d: True); monkeypatch.setattr(run_days, 'half_day', lambda d: False); monkeypatch.setattr(R, 'fomc_day', lambda d: False)
    with pytest.raises(B.Refuse, match='hedging'): R.loop('00:00', place=True)

def test_loop_start_closes_carried_and_exits(loopenv, monkeypatch, tmp_path):
    import datetime as dt
    fc, calls = loopenv
    import run_days; monkeypatch.setattr(run_days, 'trading', lambda d: True); monkeypatch.setattr(run_days, 'half_day', lambda d: False); monkeypatch.setattr(R, 'fomc_day', lambda d: False)
    monkeypatch.setattr(B, 'main', lambda *a, **k: None)
    r = fc.market(1, 'SELL', 50, label=B.RULE_LABEL)
    json.dump(dict(date='2000-01-01', trades={'old': dict(id='old', status='open', position=r['position'])}), open(R.STATE, 'w'))
    R.loop('00:00', place=True)
    assert fc.pos == {} and json.load(open(R.STATE))['carried'] == []

def _open_day(monkeypatch):
    import run_days; monkeypatch.setattr(run_days, 'trading', lambda d: True); monkeypatch.setattr(run_days, 'half_day', lambda d: False); monkeypatch.setattr(R, 'fomc_day', lambda d: False); monkeypatch.setattr(B, 'main', lambda *a, **k: None); w = []; monkeypatch.setattr(R.time, 'sleep', w.append); return w
def test_a_refused_connection_at_the_start_does_not_end_the_session(loopenv, monkeypatch):
    """25 Dec: one refused connection at 08:26 New York used to end the whole morning"""
    fc, calls = loopenv; w = _open_day(monkeypatch); n = []
    def conn(): n.append(1); return fc if len(n) > 3 else (_ for _ in ()).throw(ConnectionError('refused'))
    monkeypatch.setattr(CT, 'connect_from_env', conn); R.loop('00:00', place=True); assert len(n) == 4 and w == [5, 10, 15] and json.load(open(R.STATE))['carried'] == []
    n.clear(); w.clear(); monkeypatch.setattr(CT, 'connect_from_env', lambda: (n.append(1), 1 / 0))
    with pytest.raises(ZeroDivisionError): R.loop('00:00', place=True)
    assert len(n) == R.START_TRIES and 400 < sum(w) < 600                       # then the job itself starts the program again
def test_a_refusal_at_the_start_is_asked_three_times_and_then_stands(loopenv, monkeypatch):
    fc, calls = loopenv; w = _open_day(monkeypatch); n = []; monkeypatch.setattr(CT, 'connect_from_env', lambda: (n.append(1), fc)[1]); fc.acct = 'NETTED'
    with pytest.raises(B.Refuse): R.loop('00:00', place=True)
    assert len(n) == 3 and w == [20, 20]                          # 2 Jan 2027: half an answer can look like the wrong account
@pytest.mark.parametrize('was', ['open', 'close_failed'])
def test_a_ticket_from_yesterday_that_will_not_close_is_tried_again_every_minute(loopenv, monkeypatch, was):
    import datetime as dt
    fc, calls = loopenv; _open_day(monkeypatch); r = fc.market(1, 'SELL', 50, label=B.RULE_LABEL); real = fc.close_position; fc.close_position = lambda i, v: (_ for _ in ()).throw(CT.CTraderError('order error: MARKET_CLOSED'))
    json.dump(dict(date='2000-01-01', trades={'old': dict(id='old', sym='NQ', side=-1, status=was, position=r['position'])}), open(R.STATE, 'w')); R.loop('00:00', place=True); s = json.load(open(R.STATE)); assert fc.pos and s['trades']['old']['status'] == 'close_failed' and s['carried'] == []
    fc.close_position = real; R.minute(R.Session(CT.connect_from_env), s, B.load_state(), 640, dt.date(2026, 12, 10), {'US100': 1}, True, 0); assert s['trades']['old']['status'] == 'closed' and all(p['label'] != B.RULE_LABEL or p.get('comment') == 't1' for p in fc.pos.values())
def test_the_file_knows_every_order_at_once(f, monkeypatch):
    """killed right after an order: the file on disk already has it; with orders off nothing is written"""
    s = st(); s.update(date='2026-12-10'); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); short = trade(id='nb', side=-1, entry=25100.0, stop=25130.0, strategy='noiseband'); assert not os.path.exists(R.STATE)
    monkeypatch.setitem(R._LIVE, 'on', True); seen = []; real = f.market
    def market(*a, **k): seen.append(json.load(open(R.STATE))); return real(*a, **k)
    f.market = market; R.reconcile(f, [short], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert seen[0]['core_off']['volume'] == 24 and json.load(open(R.STATE))['trades']['nb']['status'] == 'open'
    monkeypatch.setitem(R._LIVE, 'on', False); os.remove(R.STATE); R.reconcile(f, [dict(short, state='closed', exit_min=640, exit=25050.0)], s, 641, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert not os.path.exists(R.STATE)
def test_a_ticket_the_file_lost_is_found_on_the_account(f):
    """the order went out, then the program was gone before it could write: started again, it takes the ticket as its own (with a stop), no second one, and closes it on time"""
    s = st(); f.px[1] = 25000.0; t = trade(id='x', entry_min=615, side=1, entry=25100.0, stop=25070.0); i = f.market(1, 'BUY', 80, label=B.RULE_LABEL)['position']; f.pos[i].update(comment='x', sl=None)
    R.reconcile(f, [t], s, 618, INFO_FEEDS, 5000.0, 0.005, SY, SI); v = s['trades']['x']; assert v['status'] == 'open' and v['position'] == i and len(f.pos) == 1 and f.pos[i]['sl'] == v['stop_cash'] == 24970.0
    R.reconcile(f, [dict(t, state='closed', exit_min=640, exit=25150.0)], s, 641, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert not f.pos and v['status'] == 'closed'
def test_quantlab_late_entry_taken_after_a_run_up_as_tested(f):
    """Batch 105: quantlab enters one minute late at the price then, with Argon's stop, however far it ran; b117: sized
    off the real stop distance, so the stop-out still costs 1R, not 2.7R."""
    s = st(); f.px[1] = 25050.0                                    # 50 of 30 points past the cash entry 25000 = 1.67R
    R.reconcile(f, [trade(id='ql', entry_min=615)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    p = list(f.pos.values())[0]
    dist = f.quote(1)[1] - 24970
    assert s['trades']['ql']['status'] == 'open' and p['volume'] == round(0.005 * 5000 / dist * 100) and p['volume'] / 100 * dist <= 25 * 1.01   # (lot rounding)
    assert abs(p['sl'] - (25070 - 100)) <= 1.01                    # Argon's stop, not a new one
    s2 = st(); f.pos.clear()
    R.reconcile(f, [trade(id='stale', entry_min=612)], s2, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)   # 4 minutes late: stale
    assert f.pos == {} and 'past the entry' in s2['trades']['stale']['reason']

def test_core_steps_aside_during_noiseband_short_and_comes_back(f):
    """Batch 110: a noise-band / ATR-band short on the Nasdaq takes the long core out; it returns when the short ends."""
    s = st(); f.px[1] = 25000.0; r = f.market(1, 'BUY', 24, label='argon-core'); f.pos[r['position']]['sl'] = 24000.0
    short = trade(id='nb', side=-1, entry=25100.0, stop=25130.0, strategy='noiseband')
    R.reconcile(f, [short], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert [p['side'] for p in f.pos.values()] == ['SELL'] and s['core_off']['volume'] == 24      # no long next to the short
    done = dict(short, state='closed', exit_min=640, exit=25050.0)
    R.reconcile(f, [done], s, 641, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    core = [p for p in f.pos.values() if p['label'] == 'argon-core']
    assert len(core) == 1 and core[0]['volume'] == 24 and not s['core_off'] and s['need_stops']     # stops re-set from today's room
    assert not any(p['side'] == 'SELL' for p in f.pos.values())

def test_nasdaq_and_sp_shorts_both_take_the_core_out(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core')
    R.reconcile(f, [trade(side=-1, entry=25100.0, stop=25130.0)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)   # quantlab short
    assert [p['side'] for p in f.pos.values()] == ['SELL'] and s['core_off']['volume'] == 24
    s2 = st(); f.pos.clear(); f.px[5] = 6000.0; f.market(1, 'BUY', 24, label='argon-core')
    R.reconcile(f, [trade(id='es', side=-1, entry=6020.0, stop=6030.0, sym='ES', strategy='expiry')], s2, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert [p['side'] for p in f.pos.values()] == ['SELL'] and s2['core_off']['volume'] == 24   # b117: never long NQ while short the S&P

def test_core_out_dry_run_only_logs(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); n = len(f.orders)
    R.reconcile(f, [trade(id='nb', side=-1, entry=25100.0, stop=25130.0, strategy='atrband')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI, place=False)
    assert len(f.orders) == n and s['core_off']['volume'] == 24

def test_core_closed_before_the_short_is_sent(f):
    """Gemini audit: never long and short together, not even for a second; the core's notional must not shrink the short."""
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); n = len(f.orders)
    R.reconcile(f, [trade(id='nb', side=-1, entry=25100.0, stop=25130.0, strategy='noiseband')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    new = f.orders[n:]
    assert new[0][0] == 'close' and new[1][:3] == ('open', 1, 'SELL')

def test_core_return_retries_after_a_broker_error(f, monkeypatch):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core')
    short = trade(id='nb', side=-1, entry=25100.0, stop=25130.0, strategy='noiseband')
    R.reconcile(f, [short], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    real = f.market
    def boom(*a, **k): raise RuntimeError('broker busy')
    monkeypatch.setattr(f, 'market', boom)
    R.reconcile(f, [dict(short, state='closed', exit_min=640, exit=25050.0)], s, 641, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['core_off']['volume'] == 24                                             # not forgotten
    monkeypatch.setattr(f, 'market', real)
    R.reconcile(f, [dict(short, state='closed', exit_min=640, exit=25050.0)], s, 642, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert not s['core_off'] and any(p['label'] == 'argon-core' and p['volume'] == 24 for p in f.pos.values())

def test_0945_news_window():
    assert R.in_news(9 * 60 + 45) and not R.in_news(9 * 60 + 36) and not R.in_news(9 * 60 + 50)

# ---------------------------------------------------------------- Gemini's 4th pass (11 Dec)
def test_session_keeps_one_connection_and_reconnects_after_drop():
    made = []
    class C:
        def __init__(self): made.append(self); self.closed = False
        def ping(self): pass
        def close(self): self.closed = True
    s = R.Session(C)
    assert s() is s() and len(made) == 1
    s.drop(); assert made[0].closed and s() is made[1]

def test_cycles_share_one_session(loopenv, monkeypatch):
    import datetime as dt
    fc, calls = loopenv; n = []
    monkeypatch.setattr(CT, 'connect_from_env', lambda: (n.append(1), fc)[1])
    sess = R.Session(CT.connect_from_env); R._CACHE.clear(); bst = B.load_state(); s = R.load_state(dt.date(2026, 12, 10))
    R.cycle(sess, s, bst, 631, dt.date(2026, 12, 10), {'US100': 1}, True); R.cycle(sess, s, bst, 632, dt.date(2026, 12, 10), {'US100': 1}, True)
    assert len(n) == 1                                                       # one login for both minutes

def test_rules_skip_half_days(loopenv, monkeypatch, capsys):
    fc, calls = loopenv
    import run_days; monkeypatch.setattr(run_days, 'trading', lambda d: True); monkeypatch.setattr(run_days, 'half_day', lambda d: True)
    R.loop('00:00', place=True); assert 'half day' in capsys.readouterr().out and not calls

def test_half_days_calendar():
    import datetime as dt, run_days
    assert run_days.half_day(dt.date(2026, 12, 24)) and run_days.half_day(dt.date(2026, 11, 27)) and not run_days.half_day(dt.date(2026, 12, 23))
    assert not run_days.trading(dt.date(2027, 12, 24))                       # a full holiday in 2027, not a half day

def test_no_opposing_rule_trades(f):
    """Batch 117: a rule trade against an open Nasdaq/S&P rule ticket is skipped (The5ers: no opposing positions)."""
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(id='long')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    R.reconcile(f, [trade(id='long'), trade(id='short', side=-1, entry=25100.0, stop=25130.0)], s, 617, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['short']['status'] == 'skipped' and 'opposite' in s['trades']['short']['reason']
    assert [p['side'] for p in f.pos.values()] == ['BUY']

def test_at_most_two_nasdaq_rule_tickets(f):
    s = st(); f.px[1] = 25000.0; ts = []
    for k in range(3):
        ts.append(trade(id=f'l{k}')); R.reconcile(f, list(ts), s, 616 + k, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert [s['trades'][f'l{k}']['status'] for k in range(3)] == ['open', 'open', 'skipped'] and 'bulk' in s['trades']['l2']['reason']

# ---------------------------------------------------------------- batch 119: flatten at the target, the pre-FOMC leg's 13:55 sale
def _bst(days, phase='step1'):
    import datetime as dt_
    return dict(phase=phase, start_balance=5000.0, prof_days=['d'] * days, prof_phase=phase,
                day={dt_.datetime.now(B.SERVER).date().isoformat(): dict(bal0=5480.0)})

def test_flat_at_target_closes_everything_and_stops(f, tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP'))
    f.market(1, 'BUY', 24, label='argon-core'); f.market(1, 'BUY', 30, label=B.RULE_LABEL); s = st()
    f.equity = lambda: (5400.0, 5400.0); assert not R.flat_at_target(f, s, _bst(3), 700, True, 5503.0) and f.pos and not (tmp_path / 'STOP').exists()      # one reading over the target, a second later under it: nothing (2 Jan 2027)
    f.equity = lambda: (5503.0, 5400.0); assert R.flat_at_target(f, s, _bst(3), 700, True, 5503.0)                 # 5,503 >= 5,000 x 1.1005
    assert f.pos == {} and (tmp_path / 'STOP').exists() and s['target_flat']['kind'] == 'target_flat'

def test_flat_at_target_waits_for_profitable_days_and_level(f, tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP')); f.market(1, 'BUY', 24, label='argon-core')
    assert not R.flat_at_target(f, st(), _bst(3), 700, True, 5501.0)          # under target + 0.05%
    assert not R.flat_at_target(f, st(), _bst(1), 700, True, 5600.0)          # only 1 profitable day
    f.equity = lambda: (5600.0, 5500.0); assert R.flat_at_target(f, st(), _bst(2), 700, True, 5600.0)              # 2 + today (+120 >= 25) makes 3
    assert not R.flat_at_target(f, st(), _bst(3), 840, True, 5600.0)          # 14:00 news window: wait

def test_funded_lock_at_plus_ten_in_total(f, tmp_path, monkeypatch):
    """Once funded: flat and stopped the minute the level's total profit (paid out + still inside) is 10.05% with 3 profitable days."""
    monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP')); f.market(1, 'BUY', 24, label='argon-core'); f.market(1, 'BUY', 30, label=B.RULE_LABEL)
    assert not R.flat_at_target(f, st(), _bst(3, 'funded'), 700, True, 5502.0)                                  # 10.04%
    assert not R.flat_at_target(f, st(), _bst(1, 'funded'), 700, True, 5600.0)                                  # 1 profitable day + today = 2
    assert not R.flat_at_target(f, st(), dict(_bst(3, 'funded'), level_paid=200.0), 700, True, 5302.0)          # 200 paid out + 302 inside: 10.04%
    assert not R.flat_at_target(f, st(), _bst(3, 'funded'), 840, True, 5600.0) and f.pos and not (tmp_path / 'STOP').exists()   # news window
    monkeypatch.setattr(R, 'FUNDED_LOCK', False); assert not R.flat_at_target(f, st(), _bst(3, 'funded'), 700, True, 9999.0)
    monkeypatch.setattr(R, 'FUNDED_LOCK', True); s = st()
    f.equity = lambda: (5303.0, 5200.0); assert R.flat_at_target(f, s, dict(_bst(3, 'funded'), level_paid=200.0), 700, True, 5303.0)
    assert f.pos == {} and 'next level' in (tmp_path / 'STOP').read_text() and s['target_flat']['phase'] == 'funded'

def test_paid_out_money_never_counts_in_the_steps(f, tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP')); f.market(1, 'BUY', 24, label='argon-core')
    assert not R.flat_at_target(f, st(), dict(_bst(3), level_paid=400.0), 700, True, 5300.0)

def test_flat_at_target_dry_run_only_records(f, tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP')); f.market(1, 'BUY', 24, label='argon-core'); s = st()
    assert not R.flat_at_target(f, s, _bst(3), 700, False, 5503.0)
    assert f.pos and not (tmp_path / 'STOP').exists() and s['target_flat']['kind'] == 'would_target_flat'

def test_fomc_trim_sells_only_the_extra_leg(f, tmp_path, monkeypatch):
    import datetime as dt_
    monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json')); monkeypatch.setattr(B, 'PRE_FOMC', False); monkeypatch.setattr(B, 'THIRD_FRIDAY', False); R._CACHE['syms'] = SY
    f.market(1, 'BUY', 44, label='argon-core'); f.market(1, 'SELL', 10, label=B.RULE_LABEL)
    bst = dict(fomc_extra=dict(day=dt_.datetime.now(R.NY).date().isoformat(), volume=20)); s = st()
    R.trim_extra(f, s, bst, 'fomc_extra', 'fomc', 835, True)
    core = sum(p['volume'] for p in f.pos.values() if p['label'] == 'argon-core')
    assert core == 24 and bst['fomc_extra'] is None and s['fomc_trimmed']
    assert any(p['label'] == B.RULE_LABEL and p['volume'] == 10 for p in f.pos.values())   # rule trades untouched
    R._CACHE.clear()

def test_third_friday_trim_leaves_other_days_alone(f, tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json')); monkeypatch.setattr(B, 'PRE_FOMC', False); monkeypatch.setattr(B, 'THIRD_FRIDAY', False); R._CACHE['syms'] = SY
    f.market(1, 'BUY', 36, label='argon-core'); s = st()
    R.trim_extra(f, s, dict(f3_extra=dict(day='2001-01-19', volume=12)), 'f3_extra', 'f3', 571, True)   # not today: nothing
    assert sum(p['volume'] for p in f.pos.values()) == 36 and s['f3_trimmed']
    R._CACHE.clear()

def test_prop_bot_uses_short_history_and_parallel_yahoo():
    """12 Dec speed-up (mirror/speedtest.json: identical trades on 17/17 days at 270 days, book 11.7s -> 5.0s)."""
    assert R.MI.KEEP_DAYS == 300 and R.MI.PARALLEL_YAHOO is True

def test_make_root_keeps_only_recent_rows(tmp_path, monkeypatch):
    import gzip, datetime as dt_
    root = tmp_path / 'repo'; dd = root / 'data' / 'databento'; dd.mkdir(parents=True)
    for d in ('engine', 'research'): (root / d).mkdir()
    rows = ['ts_event,x\n', '2025-01-05T15:00:00,1\n', '2026-03-01T15:00:00,2\n', '2026-11-30T15:00:00,3\n']
    with gzip.open(dd / 'NQ_2025.csv.gz', 'wt') as f: f.writelines(rows[:2])
    with gzip.open(dd / 'NQ_2026.csv.gz', 'wt') as f: f.writelines([rows[0]] + rows[2:])
    monkeypatch.setattr(R.MI, 'ROOT', str(root))
    import live_view; monkeypatch.setattr(live_view, 'YAHOO', {'NQ': 'x'})
    tmp = R.MI.make_root(dt_.date(2026, 12, 11), keep=300)
    got = sorted(os.listdir(os.path.join(tmp, 'data', 'databento')))
    assert got == ['NQ_2026.csv.gz']                                          # 2025 file is older than 300 days: left out
    lines = gzip.open(os.path.join(tmp, 'data', 'databento', 'NQ_2026.csv.gz'), 'rt').read().splitlines()
    assert lines == ['ts_event,x', '2026-03-01T15:00:00,2', '2026-11-30T15:00:00,3']

def test_slow_book_gets_a_fresh_connection(loopenv, monkeypatch):
    """14 Dec dry run: the book took >2 min, cTrader closed the idle socket, and every check failed. A slow book now
    drops the session, so the account calls after it use a new connection."""
    import datetime as dt
    fc, calls = loopenv; n = []
    monkeypatch.setattr(CT, 'connect_from_env', lambda: (n.append(1), fc)[1])
    clock = [1000.0]; monkeypatch.setattr(R.time, 'time', lambda: clock[0])
    def slow(day, now_ep, c, eq, replay=False, fast=None, ahead=0):
        clock[0] += 130; return [], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=631)
    monkeypatch.setattr(R.MI, 'compute', slow)
    sess = R.Session(CT.connect_from_env); R._CACHE.clear(); bst = B.load_state(); s = R.load_state(dt.date(2026, 12, 10))
    R.cycle(sess, s, bst, 631, dt.date(2026, 12, 10), {'US100': 1}, False)
    assert len(n) == 2                                                       # one login before the book, a fresh one after it

def test_fast_book_keeps_the_connection(loopenv, monkeypatch):
    import datetime as dt
    fc, calls = loopenv; n = []
    monkeypatch.setattr(CT, 'connect_from_env', lambda: (n.append(1), fc)[1])
    sess = R.Session(CT.connect_from_env); R._CACHE.clear(); bst = B.load_state(); s = R.load_state(dt.date(2026, 12, 10))
    R.cycle(sess, s, bst, 631, dt.date(2026, 12, 10), {'US100': 1}, False)
    assert len(n) == 1

def test_dry_trades_end_when_argons_end(f):
    """15 Dec review: in dry mode a 'would_open' trade must end when Argon's trade ends, or it blocks every later trade
    (2-ticket cap, no opposing trades) and the core never comes back - dry runs would show far fewer trades than live."""
    s = st()
    R.reconcile(f, [trade(id='a', entry_min=615)], s, 616, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False)
    R.reconcile(f, [trade(id='b', entry_min=616)], s, 617, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False)
    assert s['trades']['a']['status'] == s['trades']['b']['status'] == 'would_open'
    done = [trade(id='a', entry_min=615, state='closed', exit_min=640, exit=25150.0), trade(id='b', entry_min=616, state='closed', exit_min=641, exit=25150.0)]
    R.reconcile(f, done, s, 642, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False)
    assert s['trades']['a']['status'] == s['trades']['b']['status'] == 'would_closed'
    R.reconcile(f, done + [trade(id='c', side=-1, entry=25100.0, stop=25130.0, entry_min=642)], s, 643, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False)
    assert s['trades']['c']['status'] == 'would_open'                         # not blocked by the two finished longs

def test_dry_trade_that_vanishes_ends(f):
    s = st()
    R.reconcile(f, [trade(id='a')], s, 616, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False)
    R.reconcile(f, [], s, 617, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False); R.reconcile(f, [], s, 618, INFO_FEEDS, 5000.0, 0.009, SY, SI, place=False)
    assert s['trades']['a']['status'] == 'would_closed'

def test_failed_close_is_retried_next_minute(f):
    """16 Dec review: a close that errors is retried on the next check instead of waiting for 15:56."""
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    real = f.close_position; f.close_position = lambda *a: (_ for _ in ()).throw(CT.CTraderError('timeout'))
    R.reconcile(f, [trade(entry_min=590, state='closed', exit_min=610, exit=25120.0)], s, 611, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'close_failed' and f.pos
    f.close_position = real
    R.reconcile(f, [trade(entry_min=590, state='closed', exit_min=610, exit=25120.0)], s, 612, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'closed' and f.pos == {} and s['trades']['t1']['close_tries'] == 1

def test_failed_close_that_went_through_is_marked_closed(f):
    s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    s['trades']['t1']['status'] = 'close_failed'; f.pos.clear()
    R.reconcile(f, [], s, 612, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'closed' and 'recheck' in s['trades']['t1']['close_reason']

def test_slippage_logged_on_real_fills(f):
    """16 Dec: a real fill records its price and the slippage against Argon's entry/exit (CFD terms; + = worse)."""
    s = st(); f.px[1] = 25000.0
    real_m, real_c = f.market, f.close_position
    def m(*a, **k): r = real_m(*a, **k); r['fill'] = 25002.0; f.last_fill = 25002.0; return r
    def cl(*a, **k): out = real_c(*a, **k); f.last_fill = 25015.0; return out
    f.market, f.close_position = m, cl
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    v = s['trades']['t1']; assert v['fill'] == 25002.0 and v['slip_pts'] == 2.0 and v['slip_R'] == round(2 / 30, 3)
    R.reconcile(f, [trade(entry_min=590, state='closed', exit_min=610, exit=25120.0)], s, 611, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert v['exit_fill'] == 25015.0 and v['exit_slip_pts'] == 5.0

def test_fill_price_never_raises():
    class E:
        def HasField(self, k): raise ValueError('x')
    assert CT.fill_price(E()) is None

# ---- 17 Dec: the first live entry (09:35 quantlab) was not placed - recovery, retries and the live event feed
def _reject_with_stop(f):
    real = f.market
    def m(sid, side, vol, label='', comment='', rel_stop=None):
        if rel_stop is not None: raise CT.CTraderError('order ORDER_REJECTED (error TRADING_BAD_STOPS)')
        return real(sid, side, vol, label, comment)
    f.market = m

def test_rejected_attached_stop_retries_plain_then_sets_the_stop(f):
    s = st(); f.px[1] = 25000.0; _reject_with_stop(f)
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    v = s['trades']['t1']; p = f.pos[v['position']]
    assert v['status'] == 'open' and 'stop then set' in v['order_note'] and p['sl'] == v['stop_cash']

def test_retry_whose_stop_fails_is_closed_at_once(f):
    s = st(); f.px[1] = 25000.0; _reject_with_stop(f)
    f.set_stop = lambda *a: (_ for _ in ()).throw(CT.CTraderError('amend refused'))
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'rejected' and 'closed at once' in s['trades']['t1']['reason'] and f.pos == {}

def test_lost_answer_with_our_position_is_adopted(f):
    s = st(); f.px[1] = 25000.0; real = f.market
    def m(sid, side, vol, label='', comment='', rel_stop=None):
        r = real(sid, side, vol, label, comment); f.pos[r['position']]['comment'] = comment
        raise CT.CTraderError('ProtoOANewOrderReq: no answer in 20s')
    f.market = m
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    v = s['trades']['t1']; assert v['status'] == 'open' and v['position'] in f.pos and 'adopted' in v['order_note'] and len(f.pos) == 1

def test_lost_answer_without_position_is_not_doubled(f):
    s = st(); f.px[1] = 25000.0
    f.market = lambda *a, **k: (_ for _ in ()).throw(CT.CTraderError('ProtoOANewOrderReq: no answer in 20s'))
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'rejected' and f.pos == {}

def test_rejected_entry_is_tried_again_next_minute_up_to_3_times(f):
    s = st(); f.px[1] = 25000.0; real = f.market; calls = []
    def m(*a, **k):
        calls.append(1)
        if len(calls) <= 2: raise CT.CTraderError('order ORDER_REJECTED (error MARKET_CLOSED)')
        return real(*a[:3], k.get('label', ''), k.get('comment', ''))
    f.market = m
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'rejected' and s['trades']['t1']['tries'] == 1
    R.reconcile(f, [trade(entry_min=590)], s, 592, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'open' and s['trades']['t1']['tries'] == 2 and s['trades']['t1']['first_seen'] == '09:51'

def test_events_reach_the_widget_feed(f):
    B.WIDGET_EXTRA.clear(); s = st(); f.px[1] = 25000.0
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    ev = B.WIDGET_EXTRA['events']; assert ev[-1]['kind'] == 'open' and ev[-1]['id'] == 't1' and B.WIDGET_EXTRA['force']
    B.WIDGET_EXTRA.clear()

def test_core_step_out_failure_blocks_the_short_and_keeps_the_core(f):
    """17 Dec review: if the core cannot be closed before a noise-band short, the short is not sent and nothing is lost."""
    s = st(); f.px[1] = 25000.0
    f.market(1, 'BUY', 20, label='argon-core')
    real = f.close_position; f.close_position = lambda *a: (_ for _ in ()).throw(CT.CTraderError('close refused'))
    R.reconcile(f, [trade(side=-1, entry=25000.0 + 100, stop=25030.0 + 100, entry_min=590, strategy='noiseband')], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    f.close_position = real
    assert not s.get('core_off') and s['trades']['t1']['status'] == 'skipped' and 'stepped out' in s['trades']['t1']['reason']
    assert [p['side'] for p in f.pos.values()] == ['BUY']

def test_core_step_out_never_closes_a_hand_placed_long(f):
    """17 Dec: Dru's own NAS100 buy (no label) is not the core: a short-side step-out must not close it."""
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); r = f.market(1, 'BUY', 23, label='')
    R.core_out(f, s, SY, 616, True, ['x'])
    assert r['position'] in f.pos and f.pos[r['position']]['volume'] == 23 and s['core_off']['volume'] == 24

def test_short_waits_while_a_hand_placed_long_is_open(f):
    """The5ers bans opposing positions; the bot never closes his trade, so its short is skipped instead."""
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); r = f.market(1, 'BUY', 23, label=''); n = len(f.orders)
    R.reconcile(f, [trade(id='nb', side=-1, entry=25100.0, stop=25130.0, strategy='noiseband')], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert len(f.orders) == n and 'hand-placed' in s['trades']['nb']['reason'] and not s.get('core_off')
    assert sorted(p['volume'] for p in f.pos.values()) == [23, 24]          # core kept, his trade kept

def test_long_rule_trade_still_goes_next_to_a_hand_placed_long(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 23, label=''); n = len(f.orders)
    R.reconcile(f, [trade(id='od', side=1, entry=24990.0, stop=24960.0)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['od']['status'] == 'open' and f.orders[n][:3] == ('open', 1, 'BUY')

def test_daily_trim_ignores_a_hand_placed_long(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); r = f.market(1, 'BUY', 23, label='')
    assert [p['volume'] for p in B.own_positions(f)] == [24]

def test_retry_after_a_lost_answer_adopts_a_late_fill_not_a_double(f):
    """17 Dec review: the first order's answer is lost and its fill shows up only later - the next minute's retry must
    adopt that position, never send a second order."""
    s = st(); f.px[1] = 25000.0; real = f.market; pending = []
    def m(sid, side, vol, label='', comment='', rel_stop=None):
        pending.append((sid, side, vol, label, comment)); raise CT.CTraderError('ProtoOANewOrderReq: no answer in 20s')
    f.market = m
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'rejected' and f.pos == {}
    f.market = real; sid, side, vol, label, comment = pending[0]
    r = real(sid, side, vol, label, comment); f.pos[r['position']]['comment'] = comment     # the late fill arrives
    n = len(f.orders)
    R.reconcile(f, [trade(entry_min=590)], s, 592, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert len(f.orders) == n and len(f.pos) == 1 and s['trades']['t1']['status'] == 'open' and s['trades']['t1']['position'] == r['position']

def test_cancelled_market_order_is_not_recorded_as_open(f):
    s = st(); f.px[1] = 25000.0
    f.market = lambda *a, **k: dict(type='ORDER_CANCELLED', position=None, fill=None)
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert s['trades']['t1']['status'] == 'rejected' and 'no position' in s['trades']['t1']['reason']

def test_socket_timeout_is_a_lost_answer_not_an_instant_retry(f):
    """A real cTrader timeout raises TimeoutError('timed out'), not 'no answer': it must not send a second order at once."""
    s = st(); f.px[1] = 25000.0; calls = []
    def m(*a, **k): calls.append(1); raise TimeoutError('timed out')
    f.market = m
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    assert len(calls) == 1 and s['trades']['t1']['status'] == 'rejected'

def test_late_fill_is_adopted_even_after_the_last_try(f):
    s = st(); f.px[1] = 25000.0; real = f.market; pending = []
    def m(sid, side, vol, label='', comment='', rel_stop=None): pending.append((sid, side, vol, label, comment)); raise TimeoutError('timed out')
    f.market = m
    R.reconcile(f, [trade(entry_min=590)], s, 591, INFO_FEEDS, 5000.0, 0.005, SY, SI)
    s['trades']['t1']['tries'] = R.ENTRY_TRIES
    f.market = real; r = real(*pending[0]); f.pos[r['position']]['comment'] = pending[0][4]
    R.reconcile(f, [trade(entry_min=590)], s, 620, INFO_FEEDS, 5000.0, 0.005, SY, SI)        # 30 minutes on: still adopted
    assert s['trades']['t1']['status'] == 'open' and s['trades']['t1']['position'] == r['position'] and len(f.pos) == 1

# ---- 25 Dec: what the random days of test_prop_rules_chaos.py found, each on its own
def test_no_long_next_to_a_short_that_would_not_close(f):
    """its closing failed: the new long waits, minute by minute, and is dropped when it is too late for it"""
    s = st(); f.px[1] = 25000.0; f.market(1, 'SELL', 80, label=B.RULE_LABEL, comment='old'); i = max(f.pos); s['trades']['old'] = dict(id='old', sym='NQ', side=-1, status='close_failed', position=i, flat_core=True, close_tries=9)
    R.reconcile(f, [trade(id='new', entry_min=615)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert 'new' not in s['trades'] and len(f.pos) == 1
    R.reconcile(f, [trade(id='new', entry_min=615)], s, 615 + R.LATE_MAX_MIN, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert s['trades']['new']['status'] == 'skipped' and 'opposite' in s['trades']['new']['reason'] and len(f.pos) == 1
    f.pos.clear(); s2 = st(); R.reconcile(f, [trade(id='new', entry_min=615)], s2, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert s2['trades']['new']['status'] == 'open'
def test_the_core_is_not_bought_twice_when_the_answer_gets_lost(f):
    s = st(); f.px[1] = 25000.0; s['core_off'] = dict(volume=24, kept=0, since='10:00', by=['x']); real = f.market
    def lost(*a, **k): real(*a, **k); raise TimeoutError('timed out')
    f.market = lost; R.core_sync(f, s, SY, 640, True); assert s['core_off']; f.market = real; R.core_sync(f, s, SY, 641, True)
    assert not s['core_off'] and s['need_stops'] and sum(p['volume'] for p in f.pos.values()) == 24
def test_a_core_that_went_although_the_answer_got_lost_comes_back(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); real = f.close_position
    def lost(i, v): real(i, v); raise TimeoutError('timed out')
    f.close_position = lost; R.reconcile(f, [trade(side=-1, entry=25100.0, stop=25130.0)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); f.close_position = real; assert s['core_off']['volume'] == 24 and s['trades']['t1']['status'] == 'open'
    R.reconcile(f, [trade(side=-1, entry=25100.0, stop=25130.0, state='closed', exit_min=640, exit=25050.0)], s, 641, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert [p['label'] for p in f.pos.values()] == ['argon-core'] and list(f.pos.values())[0]['volume'] == 24
def test_the_core_waits_a_minute_after_a_short_whose_answer_got_lost(f):
    s = st(); f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); real = f.market
    def lost(*a, **k): raise CT.CTraderError('ProtoOANewOrderReq: no answer in 20s')
    f.market = lost; R.reconcile(f, [trade(side=-1, entry=25100.0, stop=25130.0)], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert s['trades']['t1']['status'] == 'rejected' and not f.pos and s['core_off']      # nothing sent back yet
    f.market = real; f.market(1, 'SELL', 80, label=B.RULE_LABEL); f.pos[max(f.pos)]['comment'] = 't1'; R.reconcile(f, [trade(side=-1, entry=25100.0, stop=25130.0)], s, 617, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert s['trades']['t1']['status'] == 'open' and [p['side'] for p in f.pos.values()] == ['SELL']      # it had filled late: adopted
def test_the_end_of_the_day_is_not_over_before_the_last_ticket_is_out(loopenv):
    import datetime as dt
    fc, calls = loopenv; bst = B.load_state(); s = R.load_state(dt.date(2026, 12, 10)); R.cycle(CT.connect_from_env, s, bst, 631, dt.date(2026, 12, 10), {'US100': 1, 'US500': 5}, True); real = fc.close_position; n = []
    def no(i, v): n.append(1); raise CT.CTraderError('order error: TRADING_DISABLED ')
    fc.close_position = no
    for m in (956, 957): assert R.minute(R.Session(CT.connect_from_env), s, bst, m, dt.date(2026, 12, 10), {'US100': 1, 'US500': 5}, True, 0) == (False, 0)
    fc.close_position = real; assert R.minute(R.Session(CT.connect_from_env), s, bst, 958, dt.date(2026, 12, 10), {'US100': 1, 'US500': 5}, True, 0) == (True, 0) and s['done'] and not fc.pos and len(n) == 2
def test_the_guard_comes_back_until_everything_is_out(loopenv):
    import datetime as dt
    fc, calls = loopenv; bst = B.load_state(); d = dt.date(2026, 12, 10); s = R.load_state(d); R.cycle(CT.connect_from_env, s, bst, 631, d, {'US100': 1}, True); fc.extra_upl = -0.045 * 5000; real = fc.close_position
    fc.close_position = lambda i, v: (_ for _ in ()).throw(CT.CTraderError('order error: busy')); assert R.minute(R.Session(CT.connect_from_env), s, bst, 640, d, {'US100': 1}, True, 0) == (False, 0) and not s.get('halted') and fc.pos
    fc.close_position = real; fc.extra_upl = 0.0; assert R.minute(R.Session(CT.connect_from_env), s, bst, 641, d, {'US100': 1}, True, 0) == (True, 0) and s['halted'] and not fc.pos
def test_five_failed_checks_do_not_end_the_day_with_a_ticket_open(loopenv, monkeypatch):
    import datetime as dt
    fc, calls = loopenv; bst = B.load_state(); d = dt.date(2026, 12, 10); s = R.load_state(d); R.cycle(CT.connect_from_env, s, bst, 631, d, {'US100': 1}, True); monkeypatch.setattr(R, 'cycle', lambda *a: 1 / 0); real = fc.close_position; fc.close_position = lambda i, v: (_ for _ in ()).throw(CT.CTraderError('busy')); e = 0
    for m in range(632, 638): over, e = R.minute(R.Session(CT.connect_from_env), s, bst, m, d, {'US100': 1}, True, e); assert not over
    fc.close_position = real; assert R.minute(R.Session(CT.connect_from_env), s, bst, 638, d, {'US100': 1}, True, e)[0] and s['halted'] and not fc.pos
def test_no_order_the_other_way_while_an_answer_is_out(f):
    """found on one of 700 very bad days: a short's answer was lost, a long went out in the same minute, then the short filled after all"""
    s = st(); f.px[1] = 25000.0; real = f.market; n = []
    def lost_short(sid, side, vol, **k):
        if side == 'SELL': n.append(1); raise CT.CTraderError('no answer in 20s')
        return real(sid, side, vol, **k)
    f.market = lost_short; two = [trade(id='s', side=-1, entry=25100.0, stop=25130.0, entry_min=615), trade(id='l', side=1, entry=25100.0, stop=25070.0, entry_min=616)]
    R.reconcile(f, two, s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert n and s['trades']['s']['status'] == 'rejected' and 'l' not in s['trades'] and not f.pos
    real(1, 'SELL', 80, label=B.RULE_LABEL); f.pos[max(f.pos)].update(comment='s', sl=25030.0); R.reconcile(f, two, s, 617, INFO_FEEDS, 5000.0, 0.005, SY, SI); assert s['trades']['s']['status'] == 'open' and s['trades']['l']['status'] == 'skipped' and [p['side'] for p in f.pos.values()] == ['SELL']
