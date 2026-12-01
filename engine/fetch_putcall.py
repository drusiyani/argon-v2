"""Download Cboe daily put/call ratios into data/putcall/putcall.csv (date,total,equity). Runs in GitHub Actions only.

Archive CSVs cover Nov 2006 - Oct 2019; later days come from Cboe's daily market statistics (JSON first, page second).
`python engine/fetch_putcall.py probe` fetches a few days and prints what it finds, without writing anything.
"""
import os, sys, csv, io, re, json, time, datetime as dt, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'putcall'); os.makedirs(OUT, exist_ok=True)
ARCH = 'https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/{}pc.csv'
JSONU = 'https://cdn.cboe.com/data/us/options/market_statistics/daily/{}_daily_options'
PAGE = 'https://www.cboe.com/us/options/market_statistics/daily/?dt={}'
UA = {'User-Agent': 'Mozilla/5.0 (research; argon)'}


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            err = e; time.sleep(2 * (k + 1))
    raise err


def archive(kind):
    """{date: ratio} from the old Cboe file (header lines vary, so find the row that starts with DATE)."""
    txt = get(ARCH.format(kind)); out = {}; rows = list(csv.reader(io.StringIO(txt))); h = None
    for r in rows:
        if r and r[0].strip().upper() == 'DATE': h = [x.strip().upper() for x in r]; continue
        if h and len(r) >= len(h):
            try:
                d = dt.datetime.strptime(r[0].strip(), '%m/%d/%Y').date().isoformat()
                out[d] = float(r[h.index('P/C RATIO')])
            except (ValueError, IndexError):
                pass
    return out


def find(obj, want):
    """Search a JSON tree for a ratio entry whose name matches `want`."""
    if isinstance(obj, dict):
        name = str(obj.get('name', '')).upper()
        if name == want and 'value' in obj:
            try: return float(obj['value'])
            except (TypeError, ValueError): return None
        for v in obj.values():
            x = find(v, want)
            if x is not None: return x
    elif isinstance(obj, list):
        for v in obj:
            x = find(v, want)
            if x is not None: return x
    return None


def day(d):
    """(total, equity) for one date, or None if Cboe has no data (holiday) or neither source works."""
    try:
        j = json.loads(get(JSONU.format(d), tries=2))
        t, e = find(j, 'TOTAL PUT/CALL RATIO'), find(j, 'EQUITY PUT/CALL RATIO')
        if t is not None and e is not None: return t, e, 'json'
    except Exception:
        pass
    try:
        h = get(PAGE.format(d), tries=2)
        t = re.search(r'TOTAL PUT/CALL RATIO[^0-9]{0,200}?([0-9]+\.[0-9]+)', h)
        e = re.search(r'EQUITY PUT/CALL RATIO[^0-9]{0,200}?([0-9]+\.[0-9]+)', h)
        if t and e: return float(t.group(1)), float(e.group(1)), 'page'
    except Exception:
        pass
    return None


def main(mode):
    if mode == 'probe':
        for kind in ('total', 'equity'):
            a = archive(kind); ks = sorted(a); print(kind, len(a), ks[:1], ks[-1:], [a[k] for k in ks[-3:]])
        for d in ('2019-10-07', '2023-06-02', '2026-11-12', '2026-11-28'):
            print(d, day(d))
        return
    tot, eq = archive('total'), archive('equity')
    rows = {d: (tot[d], eq[d]) for d in tot if d in eq}
    start = dt.date.fromisoformat(max(rows)) + dt.timedelta(days=1); end = dt.date.today() - dt.timedelta(days=1)
    d = start; got = miss = 0; src = {}
    while d <= end:
        if d.weekday() < 5:
            r = day(d.isoformat())
            if r: rows[d.isoformat()] = r[:2]; got += 1; src[r[2]] = src.get(r[2], 0) + 1
            else: miss += 1
            time.sleep(0.3)
        d += dt.timedelta(days=1)
    with open(os.path.join(OUT, 'putcall.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['date', 'total', 'equity'])
        for k in sorted(rows): w.writerow([k, rows[k][0], rows[k][1]])
    ks = sorted(rows)
    man = dict(rows=len(ks), first=ks[0], last=ks[-1], daily_fetched=got, daily_missing=miss, sources=src)
    json.dump(man, open(os.path.join(OUT, 'MANIFEST.json'), 'w'), indent=1); print(man)
    if miss > 120: sys.exit(f'too many missing days ({miss}); check the source')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'all')
