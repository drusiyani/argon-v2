"""Is the day trading really running? (31 Dec 2026: Yahoo's prices stopped, the rules ended their day, nobody was told for a day.)

Started by prop-watch.yml beside every rules session, on GitHub's own machine, so it lives when the bot's server does not. Every
three minutes it reads the bot's public status file (widget branch, prop/widget.json: written every minute, sent at least every
nine) and speaks up when the rules have ended their day early, when their checks keep failing, or when nothing has been heard.
It never touches the account. python prop/session_watch.py <until, New York>"""
import os, sys, json, time, base64, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'engine')]
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York'); UTC = dt.timezone.utc
FIRST, LAST = 9 * 60 + 36, 15 * 60 + 50             # minutes of the New York day in which the rules check every minute
SILENT_MIN = 21; ERRORS = 3; EVERY_S = 180
TITLE = 'Argon: day trading has stopped'; FULL = "Argon: the bot's server is nearly full"; FREE_PCT = 8

def judge(w, now):
    """The status file and the New York time -> what is wrong, or None."""
    m = now.hour * 60 + now.minute
    if not FIRST <= m <= LAST: return None
    if w is None: return 'the status file cannot be read'
    up = dt.datetime.strptime(w['updated'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC); quiet = (now - up).total_seconds() / 60
    ev = [e for e in w.get('events', []) if str(e.get('at', ''))[:10] == now.date().isoformat()]
    if ev and ev[-1].get('kind') == 'halted': return f"the bot ended its day trading at {ev[-1]['at'][11:16]} New York: {ev[-1].get('why')}"
    if quiet > SILENT_MIN: return f'nothing heard from the bot for {quiet:.0f} minutes'
    bad = 0
    for e in reversed(ev):
        if e.get('kind') == 'error' and (now - dt.datetime.strptime(e['at'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=NY)).total_seconds() < 15 * 60: bad += 1
        elif e.get('kind') != 'fastbook': break
    return f"{bad} failed checks in a row, the last one: {str(ev[-1].get('error') or ev[-1].get('why'))[:160]}" if bad >= ERRORS else None

def gh(*a):
    r = subprocess.run(['gh', *a], capture_output=True, text=True, timeout=60)
    if r.returncode: raise RuntimeError(r.stderr[:200])
    return r.stdout
REPO = os.environ.get('GITHUB_REPOSITORY', '')
def read():
    return json.loads(base64.b64decode(json.loads(gh('api', f'repos/{REPO}/contents/prop/widget.json?ref=widget'))['content']))
def open_issue(title=TITLE):
    return next((i['number'] for i in json.loads(gh('api', f'repos/{REPO}/issues?state=open&per_page=100')) if i['title'] == title), None)
def tell(why):
    body = f'{dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC: {why}.\n\nOpen trades keep their stops at the broker. To get it mended, tell Claude: the day trading has stopped.'
    n = open_issue(); gh('api', f'repos/{REPO}/issues/{n}/comments' if n else f'repos/{REPO}/issues', *(() if n else ('-f', f'title={TITLE}')), '-f', f'body={body}')
def nearly_full(pct):
    """2 Jan 2027: the disk of the bot's server. The bot goes on trading when nothing can be saved any more, but not for ever."""
    if not open_issue(FULL): gh('api', f'repos/{REPO}/issues', '-f', f'title={FULL}', '-f', f'body=Only {pct}% of its disk is free. Nothing has stopped yet. To get it mended, tell Claude: the bot\'s server is nearly full.')
def over():
    n = open_issue()
    if n: gh('api', f'repos/{REPO}/issues/{n}/comments', '-f', 'body=The bot is checking every minute again.'); gh('api', '-X', 'PATCH', f'repos/{REPO}/issues/{n}', '-f', 'state=closed')

def watch(until, now=lambda: dt.datetime.now(NY), sleep=time.sleep, read=read, tell=tell, over=over, full=nearly_full):
    from run_days import trading, half_day
    d = now().date()
    if not trading(d) or half_day(d): return print('no rules session today')
    end = dt.datetime.combine(d, dt.time.fromisoformat(until), NY); seen = 0; told = False; disk = False
    while now() < end:
        try: w = read()
        except Exception as e: print('no status:', str(e)[:120]); w = None
        why = judge(w, now()); seen = seen + 1 if why else 0; print(f'{now():%H:%M}', why or 'fine', flush=True)
        try:
            if seen >= 2 and not told: tell(why); told = True                    # twice in a row: about three minutes
            elif told and not why and FIRST <= now().hour * 60 + now().minute <= LAST: over(); told = False
            if not disk and w and w.get('disk_free') is not None and w['disk_free'] < FREE_PCT: full(w['disk_free']); disk = True
        except Exception as e: print('could not tell, again next time:', str(e)[:160])
        sleep(EVERY_S)
if __name__ == '__main__':
    if sys.argv[1] == 'test': print('status file:', read()['updated']); tell('THIS IS ONLY A TEST of the alarm, all is well'); time.sleep(20); over(); print('told and closed; still open:', open_issue())
    else: watch(sys.argv[1])
