"""Proof that the live view of the noise-trend rule (prop/fastbook.py, nt=True) shows exactly the tested trades: past sessions fed
in minute by minute, against analysis/noisetrend.py on the finished day. No false signals, right minute, right side, entry (exact
once its minute is done), stop, exit minute and price. Usage: python prop/noisetrend_parity.py OUT.json DAY [DAY ...]"""
import os, sys, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fastbook as FB, fastbook_parity as FP
def run(day):
    cut = int(dt.datetime.combine(day, dt.time(9, 15), FB.NY).timestamp()); bars = {'NQ': FP.day_bars('NQ', day), 'ES': FP.day_bars('ES', day)}
    fb = FB.FastBook(None, nt=True); r = dict(day=day.isoformat(), minutes=0, diffs=[], trade=None); picks = {m: {'quantlab': 0, 'noiseband': 0} for m in {day.isoformat()[:7]}}
    try:
        if not fb.resume(day, picks, cut): r['diffs'].append(fb.why); return r
        def view(lm):
            end = int(dt.datetime.combine(day, dt.time(lm // 60, lm % 60), FB.NY).timestamp()); fd = {s: [b for b in v if b[0] <= end] for s, v in bars.items()}
            tr, _, inf = fb.compute(day, end + 60, feeds=(fd, {}, 0.0)); return [t for t in tr if t['strategy'] == 'noisetrend'], inf['last_min']
        truth, _ = view(959); r['trade'] = [(t['entry_min'], t['side'], t['exit_min']) for t in truth]
        for lm in sorted(set(range(574, 956, 5)) | {x for t in truth for x in (t['entry_min'] - 1, t['entry_min'], t['entry_min'] + 1, t['exit_min'] - 1, t['exit_min'])}):
            if lm < 570 or lm > 954: continue
            got, lm2 = view(lm); r['minutes'] += 1; want = [t for t in truth if t['entry_min'] <= lm2 + 1]
            ok = len(got) == len(want)
            for g, t in zip(got, want):
                ok = ok and g['id'] == t['id'] and g['side'] == t['side'] and abs(g['risk_pts'] - t['risk_pts']) < 1e-6 and (g['state'] == 'closed') == (t['exit_min'] <= lm2)
                if t['entry_min'] <= lm2: ok = ok and abs(g['entry'] - t['entry']) < 1e-6 and abs(g['stop'] - t['stop']) < 1e-6
                if t['exit_min'] <= lm2: ok = ok and g['exit_min'] == t['exit_min'] and abs(g['exit'] - t['exit']) < 1e-6
            if not ok: r['diffs'].append(dict(at=lm, got=[t['id'] for t in got], want=[t['id'] for t in want]))
        return r
    finally: fb.close()
if __name__ == '__main__':
    out = []
    for d in sys.argv[2:]:
        try: r = run(dt.date.fromisoformat(d))
        except Exception as e: r = dict(day=d, diffs=[f'{type(e).__name__}: {e}'[:300]])
        out.append(r); print(json.dumps(r), flush=True); json.dump(out, open(sys.argv[1], 'w'), indent=1)
    print(sum(not r['diffs'] for r in out), 'of', len(out), 'days identical;', sum(bool(r.get('trade')) for r in out), 'with a trade;', sum(r.get('minutes', 0) for r in out), 'minutes')
