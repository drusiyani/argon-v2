"""Look 117 (analysis/LOOK117_PLAN.md): the live settings and their neighbours on January 2005 to 4 June 2010. ARGON_DATA=oanda2005 python analysis/look117.py"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ARGON_FULL'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import ql_look as Q, noisetrend as NTR, batch289 as b9
st = b9.st; LIVE = dict(er=.40, brk=8, ema=16, slope=3, look=14, mult=1.0); EXTRA = dict(stopk=2.0, flat=955)
G = dict(er=(.30, .35, .45, .50), brk=(4, 6, 10, 12), ema=(8, 12, 24, 32), slope=(1, 2, 4, 5), look=(7, 10, 20, 28), mult=(.6, .8, 1.2, 1.4), stopk=(1.5, 1.75, 2.5, 3.0), flat=(900, 930))
def main():
    c = Q.c; c.FOMC |= set(b9.FED); c.SL.update(RTY=.1); c.COST.update(RTY=.3); net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; out = dict(plan='analysis/LOOK117_PLAN.md', data=c.DATA)
    q, _ = Q.load('NQ'); N = Q.night('NQ'); P = {r['d']: (r['cl'] - N[r['d']]['lo']) / (N[r['d']]['hi'] - N[r['d']]['lo']) for r in q if r['d'] in N and N[r['d']]['hi'] > N[r['d']]['lo']}
    def tr(line=.5, **k):
        g = {**LIVE, **{a: v for a, v in k.items() if a in LIVE}}; e = {**EXTRA, **{a: v for a, v in k.items() if a in EXTRA}}; T = [t for t in (NTR.one(c, 'NQ', *x, **e) for x in NTR.signals(c, 'NQ', **g)) if t and t['cost'] <= .1 and t['date'] in P]
        w = [net(t) for t in T if (P[t['date']] >= line if t['side'] == 1 else P[t['date']] < line)]; a = [net(t) for t in T if not (P[t['date']] >= line if t['side'] == 1 else P[t['date']] < line)]; return w, a
    w, a = tr(); out['live'] = dict(with_the_night=st(w), against=st(a)); print('noise trend as live', out['live'], flush=True); V = {}
    for s, vs in G.items():
        for v in vs: w_, a_ = tr(**{s: v}); V[f'{s} {v}'] = dict(with_the_night=st(w_), against=st(a_)); print('  ', s, v, V[f'{s} {v}'], flush=True)
    L = {}
    for l in (.40, .45, .55, .60): w_, a_ = tr(line=l); L[f'line {l}'] = dict(with_the_night=st(w_), against=st(a_)); print('   line', l, L[f'line {l}'])
    m = [v['with_the_night'][1] for v in V.values()]; out['neighbours'] = V; out['lines'] = L; out['noise trend, neighbours'] = dict(n=len(m), above_0=sum(x > 0 for x in m), average=round(float(np.mean(m)), 3), over_live=round(float(np.mean(m) / out['live']['with_the_night'][1]), 2), with_beats_against=sum(v['with_the_night'][1] > v['against'][1] for v in V.values() if v['against'][1] is not None)); print('NOISE TREND', out['noise trend, neighbours'])
    E = {}
    for te0, a0 in ((571, '09:31'), (576, '09:36'), (586, '09:46')):
        for te1, a1 in ((660, '11:00'), (690, '11:30'), (720, '12:00'), (750, '12:30'), (780, '13:00'), (840, '14:00')):
            z = {}
            for s in ('NQ', 'ES', 'RTY'):
                T, O, H, L_, C, n, mins, days, wd = c.prep(s); D, dl, sm = c.daily(s)
                for t in c.opex(s, **OP(te0, te1)):
                    if t['cost'] <= .1 and t['date'] not in c.FOMC: z.setdefault(t['date'], []).append(net(t))
            E[f'{a0} to {a1}'] = st([float(np.mean(v)) for v in z.values()]); print('   expiry', a0, a1, E[f'{a0} to {a1}'], flush=True)
    z = {}
    for s in ('NQ', 'ES', 'RTY'):
        for t in c.opex(s, placebo=True):
            if t['cost'] <= .1 and t['date'] not in c.FOMC: z.setdefault(t['date'], []).append(net(t))
    out['other Fridays'] = st([float(np.mean(v)) for v in z.values()]); print('   the same short on other Fridays', out['other Fridays'])
    out['expiry, three markets averaged by day'] = E; live = E['09:31 to 12:00'][1]; m = [v[1] for k, v in E.items() if k != '09:31 to 12:00']; out['expiry, neighbours'] = dict(n=len(m), above_0=sum(x > 0 for x in m), average=round(float(np.mean(m)), 3), over_live=round(float(np.mean(m) / live), 2)); print('EXPIRY', out['expiry, neighbours'])
    json.dump(out, open(f'{A}/look117.json', 'w'), indent=0)
OP = lambda a, b: dict(em=a, xm=b)
if __name__ == '__main__': main()
