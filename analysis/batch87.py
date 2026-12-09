"""Batch 87: crypto x2 + guard combined with lock-in / throttle (rules: analysis/BATCH87_PREREG.md). Reuses batch 86."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b
C2 = b.CONFIGS['C crypto2']; B1 = b.CONFIGS['B crypto1 (plan)']
b.RUNS = [('B + guard  <- PLAN', B1, dict(guard=1)), ('C + guard', C2, dict(guard=1)),
          ('C + guard + lock-in', C2, dict(guard=1, lockin=1)), ('C + guard + throttle + lock-in', C2, dict(guard=1, throttle=1, lockin=1))]
_dump = json.dump
def _redirect(obj, fh, **kw):                       # batch 86 writes batch86_*.json: write batch87_* instead
    name = fh.name.replace('batch86', 'batch87'); fh.close(); os.remove(fh.name) if os.path.exists(fh.name) and fh.name != name and os.path.getsize(fh.name) == 0 else None
    with open(name, 'w') as g: _dump(obj, g, **kw)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        E = {e: json.load(open(f'{A}/batch87_{e}.json')) for e in ch.ERAS}
        out = dict(prereg='analysis/BATCH87_PREREG.md', eras=E, verdicts={})
        for name, _, _ in b.RUNS[1:]:
            ok = all(E[e]['results'][name]['half_edge']['expected_usd_per_attempt'] > E[e]['results'][b.PLAN]['half_edge']['expected_usd_per_attempt']
                     and E[e]['results'][name]['half_edge']['funded_pct'] >= E[e]['results'][b.PLAN]['half_edge']['funded_pct'] - 2 for e in E)
            out['verdicts'][name] = 'Better than the plan' if ok else 'Not better (by the pre-registered bar)'
        _dump(out, open(f'{A}/batch87.json', 'w'), indent=1); print(json.dumps(out['verdicts'], indent=1))
    else:
        b.json.dump = _redirect; b.run_era()
