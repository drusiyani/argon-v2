"""Capital.com DEMO connection for the Argon mirror. Separate from the book: nothing here changes Argon's rules or ledger.
Secrets (GitHub only): CAPITAL_API_KEY, CAPITAL_LOGIN, CAPITAL_PASSWORD. Never prints them or session tokens.
Usage: python mirror/capital.py check   (read-only: log in, balance, US Tech 100 specs; places no orders)"""
import os, sys, json, time, urllib.request, urllib.error
BASE = 'https://demo-api-capital.backend-capital.com/api/v1'   # DEMO only. The live URL is deliberately not in this file.

class CapitalError(Exception): pass

class Capital:
    def __init__(self):
        self.key, self.login, self.pw = (os.environ.get(k, '') for k in ('CAPITAL_API_KEY', 'CAPITAL_LOGIN', 'CAPITAL_PASSWORD'))
        if not all((self.key, self.login, self.pw)): raise CapitalError('missing CAPITAL_* secrets')
        self.h = {}
    def _raw(self, method, path, body, auth):
        h = {'Content-Type': 'application/json', 'X-CAP-API-KEY': self.key, **(self.h if auth else {})}
        r = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
        try:
            with urllib.request.urlopen(r, timeout=30) as resp: return resp.headers, json.loads(resp.read() or b'{}')
        except urllib.error.HTTPError as e:
            raise CapitalError(f'{method} {path.split("?")[0]} -> HTTP {e.code}: {e.read()[:300].decode(errors="replace")}') from None
    def req(self, method, path, body=None, auth=True):
        """One request. Logs in again only if the session was rejected (401), once, then retries the request.
        (Fix 1 Dec 2026: the loop used to log in afresh every minute; Capital.com rate-limits logins and answered
        'invalid api key' / 'too many requests', which blocked 32 checks and the 15:56 core rebalance.)"""
        try: return self._raw(method, path, body, auth)
        except CapitalError as e:
            if not auth or path == '/session' or 'HTTP 401' not in str(e): raise
            self.connect(); return self._raw(method, path, body, auth)
    def connect(self):
        """Log in (a new session). On 429 / 401 from the login itself, back off and try again (up to ~1 minute)."""
        for k in range(4):
            try:
                hd, _ = self._raw('POST', '/session', dict(identifier=self.login, password=self.pw, encryptedPassword=False), auth=False); break
            except CapitalError as e:
                if k == 3 or not any(x in str(e) for x in ('HTTP 429', 'HTTP 401')): raise
                time.sleep(5 * 2 ** k)
        self.h = {'CST': hd['CST'], 'X-SECURITY-TOKEN': hd['X-SECURITY-TOKEN']}; self.logins = getattr(self, 'logins', 0) + 1
        return self

def check():
    c = Capital().connect()
    _, acc = c.req('GET', '/accounts')
    for a in acc.get('accounts', []):
        b = a.get('balance', {})
        print('account:', a.get('accountType'), a.get('currency'), 'balance', b.get('balance'), 'available', b.get('available'), 'preferred', a.get('preferred'))
    _, s = c.req('GET', '/markets?searchTerm=US%20Tech%20100')
    eps = [(m.get('epic'), m.get('instrumentName'), m.get('instrumentType')) for m in s.get('markets', [])][:8]
    print('search:', eps)
    epic = next((e for e, n, t in eps if e and 'US100' in e.upper()), eps[0][0] if eps else 'US100')
    _, m = c.req('GET', f'/markets/{epic}')
    ins, rules, snap = m.get('instrument', {}), m.get('dealingRules', {}), m.get('snapshot', {})
    print('epic:', epic, '| name:', ins.get('name'), '| type:', ins.get('type'), '| currency:', ins.get('currency'), '| lotSize:', ins.get('lotSize'))
    print('min deal size:', rules.get('minDealSize'), '| size step:', rules.get('minSizeIncrementalMovement') or rules.get('minStepDistance'))
    print('max deal size:', rules.get('maxDealSize'), '| margin factor:', ins.get('marginFactor'), ins.get('marginFactorUnit'))
    print('overnight fee:', json.dumps(ins.get('overnightFee'))[:300])
    print('bid/offer:', snap.get('bid'), snap.get('offer'), '| status:', snap.get('marketStatus'))
    _, pos = c.req('GET', '/positions'); print('open positions:', len(pos.get('positions', [])))

def probe():
    """Read-only: account preferences (hedging mode), US500 specs, and the format of 1-minute price bars."""
    c = Capital().connect()
    _, pref = c.req('GET', '/accounts/preferences'); print('preferences:', json.dumps(pref)[:400])
    for epic in ('US100', 'US500'):
        _, m = c.req('GET', f'/markets/{epic}'); ins, r = m['instrument'], m['dealingRules']
        print(epic, '| lotSize', ins.get('lotSize'), '| min', r.get('minDealSize'), '| step', r.get('minSizeIncrementalMovement'),
              '| minStop', r.get('minStopOrProfitDistance'), '| maxStop', r.get('maxStopOrProfitDistance'), '| bid', m['snapshot'].get('bid'))
    _, p = c.req('GET', '/prices/US100?resolution=MINUTE&max=3')
    print('prices keys:', list(p)[:6]); print('bar sample:', json.dumps(p.get('prices', [])[:2])[:700])
    _, pos = c.req('GET', '/positions'); print('position sample:', json.dumps(pos.get('positions', [])[:1])[:700])

def history(frm='2026-11-30T00:00:00', to=None):
    """Read-only: every money movement (trades, overnight fees, etc.) and deal activity since `frm`, to explain equity changes."""
    import datetime as _dt
    c = Capital().connect(); to = to or _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S')
    _, tx = c.req('GET', f'/history/transactions?from={frm}&to={to}')
    rows = tx.get('transactions', []); tot = {}
    for t in rows:
        typ = t.get('transactionType'); amt = float(t.get('size') or 0); tot[typ] = round(tot.get(typ, 0) + amt, 2)
        print('tx', t.get('dateUtc') or t.get('date'), typ, amt, t.get('currency'), t.get('instrumentName'), t.get('note') or '')
    print('totals by type:', tot, '| count', len(rows))
    d0, d1 = _dt.datetime.fromisoformat(frm), _dt.datetime.fromisoformat(to)
    while d0 < d1:                                               # the activity endpoint takes at most a day at a time
        e = min(d1, d0 + _dt.timedelta(days=1))
        try: _, act = c.req('GET', f'/history/activity?from={d0:%Y-%m-%dT%H:%M:%S}&to={e:%Y-%m-%dT%H:%M:%S}&detailed=true')
        except CapitalError as ex: print('activity', d0.date(), 'unavailable:', ex); act = {}
        for a in act.get('activities', []):
            d = a.get('details') or {}
            print('act', a.get('dateUTC') or a.get('date'), a.get('type'), a.get('status'), a.get('source'), a.get('epic'),
                  'size', d.get('size'), 'level', d.get('level'), 'dir', d.get('direction'), 'stop', d.get('stopLevel'))
        d0 = e

def positions_cmd():
    """Read-only: the account's balance and every open position (size, open level, price now, open profit/loss)."""
    c = Capital().connect()
    _, acc = c.req('GET', '/accounts'); a = next(x for x in acc['accounts'] if x.get('preferred')); b = a['balance']
    print('balance', b.get('balance'), '| deposit', b.get('deposit'), '| open P/L', b.get('profitLoss'), '| available', b.get('available'), '|', a.get('currency'))
    _, p = c.req('GET', '/positions'); tot = 0.0
    for x in p.get('positions', []):
        q, m = x['position'], x['market']; tot += float(q.get('upl') or 0)
        print('pos', m.get('epic'), q.get('direction'), 'size', q.get('size'), 'contract', q.get('contractSize'), 'open', q.get('level'),
              'now', m.get('bid'), m.get('offer'), 'upl', q.get('upl'), q.get('currency'), 'since', q.get('createdDateUTC') or q.get('createdDate'),
              'id ..' + str(q.get('dealId'))[-6:])
    print('positions', len(p.get('positions', [])), '| sum of upl', round(tot, 2))

if __name__ == '__main__':
    if sys.argv[1:2] == ['check']: check()
    elif sys.argv[1:2] == ['probe']: probe()
    elif sys.argv[1:2] == ['history']: history(*sys.argv[2:4])
    elif sys.argv[1:2] == ['positions']: positions_cmd()
    else: sys.exit('usage: capital.py check|probe|history [from] [to]|positions')
