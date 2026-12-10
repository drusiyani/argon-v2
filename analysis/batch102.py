"""Batch 102: CFD cost cap, overnight-only core, turn-of-month tilt, on batch 101's pick (rules: analysis/BATCH102_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch101 as b1
def base():
    try: d = json.load(open(f'{A}/batch101.json'))['decision']
    except Exception: d = 'N'
    name = d if d in dict(b1.CANDS) else 'N'
    return name, dict(b1.CANDS)[name]
def hook(day):
    ds = day['d']; mon = [d[:7] for d in ds]
    # simple and explicit: first three sessions of each month + its last session
    tom = np.zeros(len(ds), bool); seen = {}
    for k, m in enumerate(mon):
        seen[m] = seen.get(m, 0) + 1
        if seen[m] <= 3: tom[k] = True
        if k + 1 < len(ds) and mon[k + 1] != m: tom[k] = True
    day['tom'] = tom; print('turn-of-month sessions', int(tom.sum()), 'of', len(ds), flush=True)
VARIANTS = ['qd1nf', 'qd1nf_cc10', 'qd1nf_cc15', 'qd1nf_open2']
def runs(v, P, C0):
    if v == 'qd1nf': return [('P', C0, P), ('core overnight', C0, dict(P, core_on=1)), ('TOM', C0, dict(P, tom=(1.5, 0.8)))]
    return [({'qd1nf_cc10': 'cc10', 'qd1nf_cc15': 'cc15', 'qd1nf_open2': 'open costs x2'}[v], C0, P)]
if __name__ == '__main__':
    import challenge as ch
    pname, P = base()
    if sys.argv[1:] == ['combine']:
        R = {e: {} for e in ch.ERAS}
        for e in ch.ERAS:
            for v in VARIANTS: R[e].update(json.load(open(f'{A}/batch102_{v}_{e}.json'))['results'])
        def chk(n):
            why = []
            for e in R:
                c, cp = R[e][n]['edge']['campaign'], R[e]['P']['edge']['campaign']
                if c['median_months_to_funded'] is None or (cp['median_months_to_funded'] is not None and c['median_months_to_funded'] > cp['median_months_to_funded']): why.append(f'{e}: slower')
                if R[e][n]['half_edge']['campaign']['expected_net_usd'] < R[e]['P']['half_edge']['campaign']['expected_net_usd']: why.append(f'{e}: less half-edge net')
                if R[e][n]['edge']['single_funded_pct'] < R[e]['P']['edge']['single_funded_pct'] - 3: why.append(f'{e}: single pass rate >3 pts lower')
            nv, npv = R['databento'][n]['edge']['november'], R['databento']['P']['edge']['november']
            if nv and npv and b1.score(nv) < b1.score(npv): why.append('November replay worse')
            return why
        checks = {n: chk(n) for n in ('cc10', 'cc15', 'core overnight', 'TOM')}
        elig = [n for n, w in checks.items() if not w]
        pick = max(elig, key=lambda n: R['databento'][n]['half_edge']['campaign']['expected_net_usd']) if elig else 'no change'
        json.dump(dict(prereg='analysis/BATCH102_PREREG.md', base=pname, results=R, failed_checks=checks, eligible=elig, decision=pick), open(f'{A}/batch102.json', 'w'), indent=1)
        print('BASE', pname, '| DECISION', pick); [print('CHECK', n, w) for n, w in checks.items()]
    else:
        print('base from batch 101:', pname, flush=True)
        b.simulate = b1.evaluate
        for v in VARIANTS:
            b.RUNS = runs(v, P, b1.C0); b.run_era(f'batch102_{v}', hook, suffix=f'_{v}')
