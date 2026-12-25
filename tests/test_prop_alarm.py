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
    """The timetable tests check the jobs themselves; the live switch and the currency minutes have their own tests."""
    monkeypatch.setattr(P, 'LIVE_FROM', None); monkeypatch.setattr(P, 'flow_minutes', lambda day: [])
REAL_MINUTES = P.flow_minutes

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

def test_currency_minutes_only_when_switched_on(monkeypatch, tmp_path):
    """prop/flows.py off: the timetable is the old one. On: a job ten minutes before every currency minute outside the rules session, never one inside it."""
    import re, shutil; monkeypatch.setattr(P, 'flow_minutes', REAL_MINUTES)
    here = tmp_path / 'prop'; here.mkdir(); src = open(os.path.join(P.HERE, 'flows.py')).read(); shutil.copy(os.path.join(P.HERE, 'flow_minutes.json'), here); monkeypatch.setattr(P, 'HERE', str(here)); setm = lambda m: (here / 'flows.py').write_text(re.sub(r"^MODE = '\w+'", f"MODE = '{m}'", src, flags=re.M))
    setm('off'); assert P.flow_minutes(dt.date(2027, 1, 13)) == []; setm('watch')
    f = lambda *d: [t.strftime('%d %H:%M') for t in P.flow_minutes(dt.date(*d))]
    assert f(2027, 1, 13) == ['13 00:00', '13 00:55', '13 05:59'] and f(2027, 7, 14) == ['14 00:55', '14 05:59', '14 23:00']                        # winter, summer (London midnight = 23:00 UTC)
    assert f(2027, 1, 16) == [] and f(2027, 1, 18) == ['18 00:00', '18 00:55', '18 05:59', '18 15:58', '18 20:00', '18 21:02']                       # a Saturday; a US holiday: no rules session, so its minutes get jobs of their own
    assert f(2027, 3, 24) == ['24 00:00', '24 00:55', '24 05:59']                                                                                    # New York already on summer time, London not: 21:02 London is 17:02 there, in the break
    s = seq(dt.datetime(2027, 1, 12, 22, 10, tzinfo=UTC), 6); assert s[:4] == [('Tue 12 23:50', 'prop-flows.yml', '-f until=00:12'), ('Wed 13 00:40', 'prop-gotobi.yml', ''), ('Wed 13 00:45', 'prop-flows.yml', '-f until=01:07'), ('Wed 13 05:49', 'prop-flows.yml', '-f until=06:11')] and s[4][1] == 'prop-rules.yml'
