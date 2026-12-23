"""Batches 150 / 151: what the Nasdaq future does between "core out" and "core back in" around every market break (17:00-18:00 New York,
weekends, holidays), per session row of the simulator. Same official loader as analysis/challenge.py. Writes /tmp/brk_<era>.json:
{session: [g_long, nights_long, trips_long, g_all, nights_all, trips_all, nights_total]}; g = move missed, as a share of the last close
(0 on contract-roll and bad days, where the simulator leaves the night out anyway). long = breaks of 20 hours or more (weekend, holiday).
Out = close of the last minute that starts 10+ minutes before the break; in = open of the first minute 15+ minutes after it."""
import os, sys, json, bisect, datetime as dt, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine')]
def breaks(T, mins, a, b):
    """(index of the last bar before, index of the first bar after) for every market break among bars a-1 .. b."""
    return [(i - 1, i) for i in range(a, b + 1) if T[i] - T[i - 1] >= 1500 and (1075 <= mins[i] <= 1110 or T[i] - T[i - 1] >= 3 * 3600)]
def rows(c, core):
    D, dl, _ = c.daily('NQ'); T, O, H, L, C, n, mins, days, wd = c.prep('NQ'); sk = core.skipset(c); out = {}
    for k in range(1, len(dl)):
        d, p = dl[k], dl[k - 1]; cp = D[p]['c']; r = D[d]['c'] / cp - 1; tot = (dt.date.fromisoformat(d) - dt.date.fromisoformat(p)).days
        dead = d in sk['bad'] or p in sk['bad'] or d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15
        a, r0 = D[p]['r'][-1], D[d]['r'][0]; v = [0.0, 0, 0, 0.0, 0, 0, tot]
        for x, y in breaks(T, mins, a + 1, r0):
            i = x
            while i > a and T[i] > T[x] - 600: i -= 1                      # out: minute that starts 10+ minutes before the break
            j = y
            while j < r0 and T[j] < T[y] + 900: j += 1                     # in: 15+ minutes after it
            g = 0.0 if dead else (O[j] - C[i]) / cp
            nights = (dt.date.fromisoformat(days[j]) - dt.date.fromisoformat(days[i])).days + (1 if mins[j] >= 1020 else 0)
            v[3] += g; v[4] += nights; v[5] += 1
            if T[y] - T[x] >= 20 * 3600: v[0] += g; v[1] += nights; v[2] += 1
        out[d] = v
    return out
if __name__ == '__main__':
    os.environ['ARGON_FULL'] = '1'
    import common as c, core
    R = rows(c, core); json.dump(R, open(f'/tmp/brk_{c.DATA}.json', 'w')); V = [v for d, v in R.items() if d >= '2015-09-01']
    f = lambda xs: dict(n=len(xs), mean_bp=round(1e4 * st.mean(xs), 2), sd_bp=round(1e4 * st.pstdev(xs), 1), worst_bp=round(1e4 * min(xs), 0), best_bp=round(1e4 * max(xs), 0)) if xs else {}
    print(c.DATA, 'rows', len(V), 'nights', sum(v[6] for v in V), 'of which out: long', sum(v[1] for v in V), 'all', sum(v[4] for v in V), '| trips long', sum(v[2] for v in V), 'all', sum(v[5] for v in V))
    s = dict(long=f([v[0] for v in V if v[2]]), all=f([v[3] for v in V if v[5]]), weeknight_only=f([v[3] - v[0] for v in V if v[5] > v[2]]), rows=len(V), nights=sum(v[6] for v in V), nights_long=sum(v[1] for v in V), nights_all=sum(v[4] for v in V), trips_long=sum(v[2] for v in V), trips_all=sum(v[5] for v in V))
    json.dump(s, open(f'{A}/breakdays_{c.DATA}.json', 'w'), indent=1); print(json.dumps(s))
