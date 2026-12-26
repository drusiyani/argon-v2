"""Read-only check of the opening line (prop/opening.py) on the account's own minutes: for each session from the first day given on, the bot's own steps - history() as of 09:16, tonight() as of 09:28 - against analysis/openticks.json, which walked the same bars another way. No orders. python prop/opening_parity.py <first day> <a file in the analysis folder> (workflow flow-parity.yml)"""
import os, sys, json, time, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ctrader as CT, opening as K
def main(first, folder):
    J = {x['d']: x for x in json.load(open(os.path.join(folder, 'openticks.json')))['days']}; days = [dt.date.fromisoformat(d) for d in sorted(J) if d >= first]; c = CT.connect_from_env(); sid = c.symbols()['NAS100']; bad, side, secs = 0, 0, []; K.BAR_TRIES = 1
    try:
        for d in days:
            t = time.time(); H, px = K.history(c, sid, d); u, k = K.usual(H); t1 = time.time(); v = K.tonight(c, sid, d); x = K.inputs(v, px); f = K.forecast(x, u) if x and u else None; secs.append((t1 - t, time.time() - t1)); w = J[d.isoformat()]['f']; off = f is None or abs(f - w) > 2e-3; bad += off; side += f is not None and K.decide(f) == (0 if abs(w) < K.LINE else 1 if w > 0 else -1)
            if off: print(d, 'bot', None if f is None else round(f, 4), 'check', w, 'sessions', k, flush=True)
    finally: c.close()
    print(f'{len(days)} sessions, forecasts apart {bad}, the same decision {side}; seconds to read the history {max(s[0] for s in secs):.1f} at most, to read the night at 09:28 {sum(s[1] for s in secs) / len(secs):.2f} on average, {max(s[1] for s in secs):.2f} at most')
if __name__ == '__main__': main(sys.argv[1], os.path.dirname(os.path.abspath(sys.argv[2])))
