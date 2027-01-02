"""The bot's memory, so that nothing small can take it away (2 Jan 2027, out of the failure drill in tests/test_prop_drill.py).
Every saved file is written in one stroke, and a second time outside the repo's folder on the bot's own server; it is read back from the newest copy that can be read, and nothing here ever raises.
Why: a garbled file ended the session, a missing one made the bot forget its good days and the day's start, a full disk ended the day, and when GitHub could not take the morning's files the afternoon began with yesterday's."""
import os, json, datetime as dt

def folder():
    """Where the second copies live: ARGON_KEEP, else the home folder of the bot's own server; on any other machine there are none."""
    return os.environ.get('ARGON_KEEP') or (os.path.expanduser('~/.argon-keep') if os.environ.get('RUNNER_ENVIRONMENT') == 'self-hosted' else None)
def second(path):
    d = folder(); return os.path.join(d, os.path.basename(path)) if d else None
def _put(path, text):
    try:
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        with open(path + '.tmp', 'w') as f: f.write(text)
        os.replace(path + '.tmp', path); return True
    except OSError as e: print(f'NOT SAVED {os.path.basename(path)}: {e}'[:200]); return False
def _get(path):
    try:
        with open(path) as f: s = json.load(f)
        return s if isinstance(s, dict) else None
    except (OSError, ValueError): return None
def save(path, obj):
    """Both copies. A disk that takes neither does not end the day: the program goes on from memory. -> is it saved somewhere?"""
    obj['saved_at'] = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ'); text = json.dumps(obj, indent=1); q = second(path)
    return any([_put(path, text), q is not None and _put(q, text)])
def load(path, same=()):
    """The newest copy that can be read; {} if there never was one; None if there are copies and none can be read. `same`: fields in which the second copy must agree with the file itself to be used for being newer,
    so that a change made by hand in the repo (a new account, a new stage) wins; so does a file without a date."""
    a, q = _get(path), second(path); b = _get(q) if q else None
    if a is not None:
        if b is not None and a.get('saved_at') and str(b.get('saved_at') or '') > str(a['saved_at']) and all(a.get(k) == b.get(k) for k in same): print(f'{os.path.basename(path)}: the second copy is newer ({b["saved_at"]}), used'); return b
        return a
    if b is not None: print(f'{os.path.basename(path)} cannot be read: the second copy is used ({b.get("saved_at")})'); return b
    return None if os.path.exists(path) or (q and os.path.exists(q)) else {}
def add(path, line):
    """One line to a log, on a line of its own even if the last one was cut off. Never raises."""
    gap = ''
    try:
        with open(path, 'rb') as f: f.seek(-1, 2); gap = '' if f.read(1) == b'\n' else '\n'
    except OSError: pass                                     # no file yet, or an empty one
    try:
        with open(path, 'a') as f: f.write(gap + line + '\n')
        return True
    except OSError as e: print(f'NOT LOGGED in {os.path.basename(path)}: {e}'[:200]); return False
