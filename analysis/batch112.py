"""Batch 112: Gemini's stage split with the b111 core (rules: analysis/BATCH112_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch111 as b11
H = b.H
def cfg(fc, fk): return H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=fc, k=fk, s=0, t=0, p=0))
F = dict(dcr='d_flat_all')
G = dict(kx1=1.8, kx2=1.8, brake_funded_only=1, step2=0.85, ft=1, **F)
CANDS = [('mid+flatall', b6.FM, b6.V(kx1=1.5, kx2=1.5, **F)), ('G', cfg(.35, .6), b6.V(**G)),
         ('G brake', cfg(.35, .6), b6.V(**{k: v for k, v in G.items() if k != 'brake_funded_only'})),
         ('G 0.75', cfg(.35, .5), b6.V(**dict(G, kx1=1.5, kx2=1.5))), ('G core 0.75', cfg(.75, .6), b6.V(**G)),
         ('G no FT', cfg(.35, .6), b6.V(**{k: v for k, v in G.items() if k != 'ft'}))]
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch112_{e}.json'))['results'] for e in ch.ERAS}
        ok = [n for n, _, _ in CANDS[1:] if all(R[e][n]['half_edge']['campaign']['expected_net_usd'] >= 0.85 * R[e]['mid+flatall']['half_edge']['campaign']['expected_net_usd']
              and R[e][n]['edge']['campaign']['accounts_bought'] <= 2.2 for e in R)]
        flag = max(ok, key=lambda n: R['databento'][n]['edge']['campaign']['funded_3m_pct']) if ok else None
        json.dump(dict(prereg='analysis/BATCH112_PREREG.md', results=R, ok=ok, fast_pick=flag), open(f'{A}/batch112.json', 'w'), indent=1); print('FAST PICK', flag, ok)
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS; b.run_era('batch112', b11.hook, suffix='_m8f')
