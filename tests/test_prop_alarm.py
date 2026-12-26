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

def test_a_late_link_starts_what_fell_into_the_gap(monkeypatch):
    """25 Dec: a link that GitHub starts some minutes late used to skip every job in between."""
    A = dt.datetime(2027, 1, 13, 13, 0, tzinfo=UTC); at = lambda h, m, s=0: dt.datetime(2027, 1, 13, h, m, s, tzinfo=UTC); K = lambda now, after=None: P.key(P.next_job(now, after))
    assert K(at(12, 59)) == '2027-01-13T13:00|prop-rules.yml' and K(at(13, 0, 30)) == '2027-01-13T19:00|prop.yml'                          # as ever without a key
    assert K(at(13, 4), '2027-01-13T00:40|prop-gotobi.yml') == '2027-01-13T13:00|prop-rules.yml'                                             # the last one started was the night's: 13:00 is still due
    assert K(at(13, 0, 30), '2027-01-13T13:00|prop-rules.yml') == '2027-01-13T19:00|prop.yml'                                                # never twice
    assert K(at(13, 30), '2027-01-13T00:40|prop-gotobi.yml') == '2027-01-13T19:00|prop.yml'                                                  # half an hour late: left alone
    for junk in ('', 'x', '2027|', None, '2027-13-40T00:00|a'): assert K(at(12, 59), junk) == '2027-01-13T13:00|prop-rules.yml'
    monkeypatch.setattr(P, 'jobs_on', lambda d: [(at(13, 0), 'a.yml', ''), (at(13, 0), 'b.yml', '')] if d == A.date() else []); assert K(at(13, 0, 25), '2027-01-13T13:00|a.yml') == '2027-01-13T13:00|b.yml'          # two at the same minute
@pytest.mark.parametrize('watcher', [True, False])
def test_the_chains_own_shell_lines(tmp_path, watcher):
    """The step of prop-alarm.yml itself, with a GitHub that refuses twice: the job is started once, with its arguments, and the baton carries the key. The watcher comes last (26 Dec), and nothing depends on it."""
    import subprocess, textwrap, stat
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lines = textwrap.dedent(open(os.path.join(root, '.github', 'workflows', 'prop-alarm.yml')).read().split('run: |\n')[-1]); bin_ = tmp_path / 'bin'; bin_.mkdir(); log = tmp_path / 'log'
    for nm, body in (('gh', f'n=$(cat {tmp_path}/n 2>/dev/null || echo 0); echo $((n+1)) > {tmp_path}/n; if [ "$n" -lt 2 ]; then exit 1; fi; {"" if watcher else 'case "$*" in *prop-watch*) exit 1;; esac;'} echo "$@" >> {log}'), ('sleep', 'exit 0'), ('python3', 'echo "5 2027-01-13T13:00|prop-rules.yml prop-rules.yml -f dry=no"')):
        f = bin_ / nm; f.write_text('#!/bin/bash\n' + body + '\n'); f.chmod(f.stat().st_mode | stat.S_IEXEC)
    r = subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', lines], env=dict(PATH=f'{bin_}:/usr/bin:/bin', GITHUB_REPOSITORY='x/y', AFTER='', GH_TOKEN='t'), capture_output=True, text=True, cwd=root); assert r.returncode == 0, r.stderr
    assert log.read_text().splitlines() == ['workflow run prop-rules.yml -f dry=no --repo x/y --ref main', 'workflow run prop-alarm.yml -f after=2027-01-13T13:00|prop-rules.yml --repo x/y --ref main'] + (['workflow run prop-watch.yml --repo x/y --ref main -f of=prop-rules.yml'] if watcher else [])
def test_no_jobs_for_the_currencies_at_christmas(monkeypatch): monkeypatch.setattr(P, 'flow_minutes', REAL_MINUTES); assert all(P.flow_minutes(dt.date(*d)) == [] for d in ((2026, 12, 25), (2026, 12, 26), (2027, 1, 1))) and all(t.hour < 17 for t in P.flow_minutes(dt.date(2026, 12, 31)))
@pytest.mark.parametrize('job,mode,rules_rc,hang,crashes', [('morning', 'live', 0, False, 0), ('afternoon', 'live', 3, True, 0), ('morning', 'dry', 0, False, 0), ('morning', 'live', 0, False, 2), ('afternoon', 'live', 0, True, 99)])
def test_the_rules_jobs_own_shell_lines(tmp_path, job, mode, rules_rc, hang, crashes):
    """The Run step of prop-rules.yml itself: the currency program runs beside the loop with the right end, never holds the job up (it is stopped after a while), its last step runs whatever happened, and the job ends with the loop's own result."""
    import subprocess, textwrap, stat, time
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); y = open(os.path.join(root, '.github', 'workflows', 'prop-rules.yml')).read(); block = y.split('  afternoon:\n')[0 if job == 'morning' else 1].split('      - name: Run\n')[1].split('run: |\n')[1].split('      - name: Save the log')[0]; bin_ = tmp_path / 'bin'; bin_.mkdir(); log = tmp_path / 'log'
    for nm, body in (('python', f'''echo "$@" >> {log}
case "$*" in *"flows.py finish"*) exit 0;; *flows.py*) {"exec /bin/sleep 60" if hang else "exit 0"};; *rules.py*) if [ $(grep -c rules.py {log}) -le {crashes} ]; then exit 137; fi; exit {rules_rc};; esac'''), ('sleep', '/bin/sleep 0.02'), ('free', 'echo; echo Mem: 1 1 1 1 1 1; echo Swap: 1 1 1')):
        f = bin_ / nm; f.write_text('#!/bin/bash\n' + body + '\n'); f.chmod(f.stat().st_mode | stat.S_IEXEC)
    import signal; t = time.time(); r = subprocess.Popen(['bash', '-e', '-o', 'pipefail', '-c', textwrap.dedent(block)], env=dict(PATH=f'{bin_}:/usr/bin:/bin', JOB=job, DRY=mode, RUNNER_TEMP=str(tmp_path)), stdout=open(tmp_path / 'out', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
    try: rc = r.wait(40)
    finally: os.killpg(r.pid, signal.SIGKILL)                                      # the memory watch runs on until the job ends
    L = log.read_text().splitlines(); assert rc == (137 if crashes > 5 else rules_rc), (tmp_path / 'out').read_text()[-600:]
    k = [x for x in L if 'rules.py' in x]; assert len(k) == min(crashes, 5) + 1 and len(set(k)) == 1; L = [x for i, x in enumerate(L) if 'rules.py' not in x or i == L.index(k[0])]      # 25 Dec: started again after a crash, six times at most
    if mode == 'dry': assert L == [f'-u prop/rules.py loop --until 12:47 --dry']
    else: assert set(L[:2]) == {f'-u prop/flows.py {"NY12:46" if job == "morning" else "NY16:13"}', f'-u prop/rules.py loop --until {"12:47" if job == "morning" else "16:05"}'} and L[2:] == ['-u prop/flows.py finish']
