"""Look 16 (25 Dec 2026; for Dru's table, it decides nothing): the ladder that ends at the 50K he asked for - 5K > 10K > 25K > 50K, every step paid out of payouts once they cover the price twice - with batch 230's settings:
when each step comes, today's bot in the same plan, no second try if the first 5K is lost, no edge, refused payouts, the 3% payout cap. python analysis/look16.py main (needs batch230.py dump first)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch230 as z, planlib as L
hh, ERAS, HZ = L.hh, L.ERAS, z.HZ; key = z.key; N = int(os.environ.get('B230_N', 20000))
def main():
    J = json.load(open(f'{A}/batch230.json')); big = J['A']['taken']; S = z.sets(big); NOW = z.sets(dict(z.RULE, cush=0.), dict(z.SMALL, cush=0.)); out = dict(histories=N, big=big); O = ('', '10K 25K 50K', '10K 25K 100K')
    def each(name, f, orders=O): out[name] = {a: {key(e, h): f(a, e, h) for e in ERAS for h in hh} for a in orders}; print(name, flush=True); [print('   5K >', a, {c: ({y: tuple(v[c][y][k] for k in ('avg', 'mid', 'p10', 'got_50k_pct', 'months_to_50k', 'own_avg', 'own_p95', 'loss_pct')) for y in ('12m', '24m', '36m')} if '12m' in v[c] else v[c]) for c in v}) for a, v in out[name].items()]
    s = lambda o: L.summary(o, HZ); W = O[1:]
    each('plan', lambda a, e, h: s(z.play(S, a, e, h, n=N))); each('when', lambda a, e, h: z.times(z.play(S, a, e, h, n=N), a), W)
    each("today's bot", lambda a, e, h: s(z.play(NOW, a, e, h, now=True, n=N))); each("today's bot, when", lambda a, e, h: z.times(z.play(NOW, a, e, h, now=True, n=N), a), W)
    each('no second try with the first 5K', lambda a, e, h: s(play_once(S, a, e, h))); each("today's bot, no second try", lambda a, e, h: s(play_once(NOW, a, e, h, now=True)))
    each('one payout in ten refused', lambda a, e, h: s(z.play(S, a, e, h, n=N, deny=.1))); each('cap 3% on every payout', lambda a, e, h: s(z.play(S, a, e, h, n=N, cap3=.03))); each('half of every payout kept', lambda a, e, h: s(z.play(S, a, e, h, n=N, keep=.5)))
    out['no edge'] = {a: {e[:4]: s(z.play(S, a, e, 'none', n=N)) for e in ERAS} for a in O}; print('no edge', {a: {e: {y: tuple(v[y][k] for k in ('avg', 'mid', 'p10', 'own_avg', 'own_p95', 'loss_pct')) for y in v} for e, v in x.items()} for a, x in out['no edge'].items()})
    json.dump(out, open(f'{A}/look16.json', 'w'), indent=1)
def play_once(S, order, e, h, now=False):
    """The first 5K is not bought again when it is lost: the parents pay nothing more; everything else out of payouts."""
    f0 = L.run; L.run = lambda *a, **k: f0(*a[:5], [2] + a[5][1:], *a[6:], **k)
    try: return z.play(S, order, e, h, now=now, n=N)
    finally: L.run = f0
if __name__ == '__main__': main()
