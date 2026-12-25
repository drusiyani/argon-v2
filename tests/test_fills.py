"""prop/fills.py: the real-fills report (read-only)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prop'))
import fills as F
LOG = [dict(kind='open', id='quantlab|NQ|2026-12-21|575|5', side=1, entry_cash=27981.24, stop_cash=27925.22, fill=27947.59, position=11),
       dict(kind='gone', id='quantlab|NQ|2026-12-21|575|5'),
       dict(kind='open', id='noiseband|NQ|2026-12-22|750|1', side=-1, entry_cash=27288.89, stop_cash=27542.02, fill=27290.32, position=12),
       dict(kind='close', id='noiseband|NQ|2026-12-22|750|1', reason='Argon exited 12:59'), dict(kind='open', id='x|NQ|2026-12-22|1|1', side=1, entry_cash=1.0, stop_cash=0.5)]
def c(pos, exit, entry, vol, gross, at=1.8e9, swap=0.0): return dict(position=pos, symbol=1, at=at, exit=exit, entry=entry, volume=vol, gross=gross, swap=swap, commission=0.0)
def test_stop_and_rule_exit():
    r = {x['position']: x for x in F.rows([c(11, 27923.72, 27947.59, 94, -22.44), c(12, 27354.0, 27290.32, 17, -10.83), c(99, 1.0, 2.0, 5, 1.0)], LOG)}
    assert set(r) == {11, 12}                                                    # a core or hand-placed position is not a rule ticket
    a = r[11]; assert a['exit_kind'] == 'stop' and a['stop_slip_pts'] == 1.5 and a['entry_slip_pts'] == -33.65 and a['R'] == round(-22.44 / (22.37 * .94), 3)
    b = r[12]; assert b['exit_kind'] == 'rule' and b['stop_slip_pts'] is None and 'Argon exited' in b['exit_why'] and b['entry_slip_pts'] == -1.43 and b['R'] < 0
def test_partial_closes_are_joined_and_old_rows_not_repeated():
    x = F.rows([c(11, 28000.0, 27947.59, 40, 20.96), c(11, 28010.0, 27947.59, 54, 33.7, at=1.8e9 + 60)], LOG); assert len(x) == 1 and x[0]['units'] == .94 and x[0]['gross'] == 54.66 and 28000 < x[0]['exit'] < 28010
    assert F.rows([c(11, 28000.0, 27947.59, 94, 1.0)], LOG, have={11}) == []
def test_main_appends_only_new_rows(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(F, 'OUT', str(tmp_path / 'f.jsonl')); monkeypatch.setattr(F, 'RLOG', str(tmp_path / 'r.jsonl')); open(tmp_path / 'r.jsonl', 'w').write('\n'.join(json.dumps(x) for x in LOG))
    import ctrader as CT
    class Fk:
        n = 0
        def closings(self, a, b): Fk.n += 1; assert 0 < b - a <= 7 * 86400 * 1000 + 1; return [c(11, 27923.72, 27947.59, 94, -22.44)]
        def close(self): pass
    monkeypatch.setattr(CT, 'connect_from_env', lambda: Fk()); F.main(7); F.main(7)
    assert Fk.n == 4 and len(F.read(F.OUT)) == 1 and 'average slip 1.50' in capsys.readouterr().out
def test_the_closing_ticket_has_a_row_too():
    """25 Dec: its id has no market in it and its prices are the account's own already; the report used to stop there."""
    L = LOG + [dict(kind='open', id='closing-2027-02-01', side=1, stop=27950.0, price_at_signal=28000.0, position=13), dict(kind='close', id='closing-2027-02-01', reason='the close (16:00)'), dict(kind='open', id='broken', side=1, position=14)]
    r = {x['position']: x for x in F.rows([c(13, 28010.0, 28000.5, 100, 9.5), c(14, 1.0, 2.0, 5, 1.0), c(12, 27354.0, 27290.32, 17, -10.83)], L)}; assert set(r) == {12, 13} and r[13]['day'] == '2027-02-01' and r[13]['entry_slip_pts'] == .5 and r[13]['R'] == round(9.5 / 50.5, 3) and r[13]['exit_why'] == 'the close (16:00)'
