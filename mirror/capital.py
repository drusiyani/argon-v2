"""Capital.com DEMO connection for the Argon mirror. Separate from the book: nothing here changes Argon's rules or ledger.
Secrets (GitHub only): CAPITAL_API_KEY, CAPITAL_LOGIN, CAPITAL_PASSWORD. Never prints them or session tokens.
Usage: python mirror/capital.py check   (read-only: log in, balance, US Tech 100 specs; places no orders)"""
import os, sys, json, urllib.request, urllib.error
BASE = 'https://demo-api-capital.backend-capital.com/api/v1'   # DEMO only. The live URL is deliberately not in this file.

class Capital:
    def __init__(self):
        self.key, self.login, self.pw = (os.environ.get(k, '') for k in ('CAPITAL_API_KEY', 'CAPITAL_LOGIN', 'CAPITAL_PASSWORD'))
        if not all((self.key, self.login, self.pw)): sys.exit('missing CAPITAL_* secrets')
        self.h = {}
    def req(self, method, path, body=None, auth=True):
        h = {'Content-Type': 'application/json', 'X-CAP-API-KEY': self.key, **(self.h if auth else {})}
        r = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
        try:
            with urllib.request.urlopen(r, timeout=30) as resp: return resp.headers, json.loads(resp.read() or b'{}')
        except urllib.error.HTTPError as e:
            sys.exit(f'{method} {path} -> HTTP {e.code}: {e.read()[:300].decode(errors="replace")}')
    def connect(self):
        hd, _ = self.req('POST', '/session', dict(identifier=self.login, password=self.pw, encryptedPassword=False), auth=False)
        self.h = {'CST': hd['CST'], 'X-SECURITY-TOKEN': hd['X-SECURITY-TOKEN']}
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

if __name__ == '__main__':
    if sys.argv[1:2] == ['check']: check()
    else: sys.exit('usage: capital.py check')
