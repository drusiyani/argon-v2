import pytest
"""prop/alarm_plan.py: the prop jobs' timetable (no cron on the prop workflows; prop-alarm.yml dispatches them)."""
import os, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'prop'))
import alarm_plan as P
UTC = dt.timezone.utc
def seq(start, n):
    t = start; out = []
    for _ in range(n):
        j = P.next_job(t); out.append((j[0].strftime('%a %d %H:%M'), j[1], j[2])); t = j[0]
    return out

def test_a_normal_winter_week():
    s = seq(dt.datetime(2026, 12, 13, 12, 0, tzinfo=UTC), 6)          # Sunday midday -> Monday's run
    assert s == [('Sun 13 22:05', 'prop.yml', '-f mode=guard'), ('Mon 14 00:40', 'prop-gotobi.yml', ''),
                 ('Mon 14 13:00', 'prop-rules.yml', ''), ('Mon 14 19:00', 'prop.yml', '-f mode=dry -f timed=yes'),
                 ('Mon 14 22:05', 'prop.yml', '-f mode=guard'), ('Tue 15 00:40', 'prop-gotobi.yml', '')]

def test_half_day_and_christmas():
    s = seq(dt.datetime(2026, 12, 24, 1, 0, tzinfo=UTC), 4)
    assert s[0] == ('Thu 24 17:20', 'prop.yml', '-f mode=dry -f timed=yes')        # half day: no rules, legs at 12:20 NY
    assert s[1] == ('Thu 24 22:05', 'prop.yml', '-f mode=guard') and s[2][1] == 'prop-gotobi.yml'   # Fri 25: Gotobi job runs
    assert s[3] == ('Sun 27 22:05', 'prop.yml', '-f mode=guard')                    # nothing US on Christmas, nothing Saturday

def test_us_summer_time_follows_new_york():
    s = seq(dt.datetime(2027, 6, 14, 1, 0, tzinfo=UTC), 2)
    assert s == [('Mon 14 12:00', 'prop-rules.yml', ''), ('Mon 14 18:00', 'prop.yml', '-f mode=dry -f timed=yes')]

def test_never_waits_more_than_one_hop():
    for h in range(0, 24 * 7, 5):
        t = dt.datetime(2026, 12, 14, tzinfo=UTC) + dt.timedelta(hours=h); j = P.next_job(t)
        assert j and j[0] > t

def test_live_switch_from_a_date(monkeypatch):
    monkeypatch.setattr(P, 'LIVE_FROM', '2026-12-17')
    s = seq(dt.datetime(2026, 12, 16, 12, 0, tzinfo=UTC), 6)
    assert s[:3] == [('Wed 16 13:00', 'prop-rules.yml', ''), ('Wed 16 19:00', 'prop.yml', '-f mode=dry -f timed=yes'),
                     ('Wed 16 22:05', 'prop.yml', '-f mode=guard')]
    assert s[3:] == [('Thu 17 00:40', 'prop-gotobi.yml', '-f mode=trade'), ('Thu 17 13:00', 'prop-rules.yml', '-f dry=no'),
                     ('Thu 17 19:00', 'prop.yml', '-f mode=trade -f timed=yes')]

def test_live_from_thursday_17_dec():
    assert REAL_LIVE_FROM == '2026-12-17'   # Dru's go (16 Dec), after the clean Wednesday dry run

REAL_LIVE_FROM = P.LIVE_FROM

@pytest.fixture(autouse=True)
def _dry_unless_a_test_says_so(monkeypatch):
    """The timetable tests check the jobs themselves; the live switch has its own tests."""
    monkeypatch.setattr(P, 'LIVE_FROM', None)

def test_no_empty_string_ternary_in_bot_workflows():
    """17 Dec: `x && '' || '--dry'` is ALWAYS '--dry' in GitHub Actions ('' is falsy) - the first live day ran dry."""
    import glob, re
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for f in glob.glob(os.path.join(root, '.github', 'workflows', 'prop*.yml')):
        assert not re.search(r"&&\s*''\s*\|\|", open(f).read()), f

def test_rules_workflow_maps_dry_no_to_orders():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    s = open(os.path.join(root, '.github', 'workflows', 'prop-rules.yml')).read()
    assert s.count("inputs.dry == 'no' && 'live' || 'dry'") == 2 and s.count('F=--dry; if [ "$DRY" = "live" ]; then F=""; fi') == 2
