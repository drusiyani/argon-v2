"""Where the money leaks (a look, 0 trials, both eras): which signals are blocked and by what, what the day stop costs, what lost accounts lost on,
which days cost money, and what one more unrelated leg would be worth. python analysis/leaks.py variants | run (one era per process, ARGON_DATA)"""
import os, sys, json, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
q.V += ',dumptr=1'
for s, x in (('base', ''), ('q25', ',qlmax=2.5'), ('q0', '+quantlab')):
    d = ',drop=noiseband' + (x if x[:1] == '+' else ''); e = x if x[:1] == ',' else ''
    q.SET[s + 'M'] = e + ',maxopen=9' + d; q.SET[s + 'F'] = e + ',nofomc=0' + d
T1 = ('d_gR', 1.0, 1.0, 1.0)                                                       # the Tokyo leg as loaded: 1.00% in every stage
g = lambda t=None, **k: dict(cl=1, halt=1, idle=2, x2=T1, **({'tguard': t} if t else {}), **k)
q.ARMS = {'today': ('base', .9, 'base', .7, g(.085)), 'fixed': ('base', .9, 'base', .7, g()), 'both': ('q25', 1.1, 'q0', .9, g()),
          'fixed stop 4.5%': ('base', .9, 'base', .7, g(guard_level=.045)), 'fixed stop 4.65%': ('base', .9, 'base', .7, g(guard_level=.0465)), 'both stop 4.5%': ('q25', 1.1, 'q0', .9, g(guard_level=.045)), 'both stop 4.65%': ('q25', 1.1, 'q0', .9, g(guard_level=.0465)),
          'fixed any number of tickets': ('baseM', .9, 'baseM', .7, g()), 'both any number of tickets': ('q25M', 1.1, 'q0M', .9, g()), 'both trading Fed days': ('q25F', 1.1, 'q0F', .9, g())}
r4 = lambda x: round(float(x), 4)
def trades(TMP, era, name):
    J = json.load(open(f'{TMP}/tr_{era}_{name}.json')); net = lambda t: t['gross'] - t['cost']; sim = {t['id0']: t for t in J['sim'] if t.get('id0')}; day = collections.defaultdict(list)
    for t in J['sim']: day[t['date']].append(t)
    out = {}
    for s in sorted({t['strat'] for t in J['official']}):
        O = [t for t in J['official'] if t['strat'] == s and t['date'] >= '2015-09-01']; got = [t for t in O if t['id0'] in sim]; why = collections.defaultdict(list)
        for t in O:
            if t['id0'] not in sim: why[J['why'].get(t['id0'], 'rule dropped / other')].append(t)
        x = dict(signals=len(O), R_per_signal=r4(np.mean([net(t) for t in O])) if O else None, taken=len(got), R_taken_unscaled=r4(np.mean([net(sim[t['id0']]) for t in got])) if got else None, mean_size=r4(np.mean([sim[t['id0']].get('scale') or 1.0 for t in got])) if got else None,
                 R_booked=r4(sum((sim[t['id0']].get('scale') or 1.0) * net(sim[t['id0']]) for t in got)), R_lost_to_size=r4(sum((1 - (sim[t['id0']].get('scale') or 1.0)) * net(sim[t['id0']]) for t in got)))
        x['skipped'] = {}
        for w, v in why.items():
            b = collections.Counter()
            for t in v:
                for u in day.get(t['date'], []):
                    if u['sym'] == t['sym'] and u['entry_min'] <= t['entry_min'] < u['exit_min']: b[f"{u['strat']} {'same' if u['side'] == t['side'] else 'other'} side"] += 1
            x['skipped'][w] = dict(n=len(v), R_each=r4(np.mean([net(t) for t in v])), R_total=r4(sum(net(t) for t in v)), open_then=dict(b.most_common(5)))
        out[s] = x
    return out, J
def account(RL, day, RS, RF):
    """Average make-up of a lost account since its last fresh start (new account, payout or scale-up), in % of the account; day stops; waiting for profitable days."""
    K = sorted(RS); N = len(RL[0][0]); cols = ['core', 'tokyo', 'day stop'] + K; C = np.zeros((N, len(cols))); peak = np.ones(N); age = np.zeros(N); L = {2: [], 3: []}; ds = collections.defaultdict(float); act_days = {'steps': 0, 'funded': 0}; wait = 0; waitd = 0; kinds = collections.Counter()
    for t, (ph, eq, prof, macc, ret0, worst, cu, ret, e, kk, rg, carry, hit, br, fl, act, j) in enumerate(RL):
        f3 = ph == 3; st = act & ~f3; act_days['steps'] += int(st.sum()); act_days['funded'] += int((act & f3).sum()); crj = day['cr'][j] + day['d_fa_pf'][j]
        tg = np.where(ph == 1, .10, .05); w_ = st & (eq >= 1 + tg - 1e-6) & (prof < 3); wait += int(w_.sum())
        C[:, 0] += eq * (e * crj - carry); C[:, 1] += eq * rg; C[:, 2] += eq * (ret - ret0) * hit
        for z, s in enumerate(K): C[:, 3 + z] += eq * kk * np.where(f3, RF[s][j], RS[s][j])
        age += act
        for nm, m in (('steps', hit & st), ('funded', hit & f3)):
            ds[nm + ' n'] += float(m.sum()); ds[nm + ' day without the stop'] += float((eq * ret0)[m].sum()); ds[nm + ' day with it'] += float((eq * ret)[m].sum()); ds[nm + ' would have broken 5%'] += float((eq * worst < -.05)[m].sum()); ds[nm + ' ended above 0'] += float((ret0 > 0)[m].sum())
        for i in np.flatnonzero(br):
            L[3 if f3[i] else 2].append(np.r_[C[i], peak[i], age[i], eq[i] * worst[i]]); kinds[('funded ' if f3[i] else 'steps ') + ('daily 5%' if eq[i] * worst[i] < -.05 else 'total 10%') + (', day stop that day' if hit[i] else '')] += 1
        nx = RL[t + 1] if t + 1 < len(RL) else None
        if nx is None: break
        new = br | (nx[0] != ph) | (nx[1] < eq * (1 + ret) - 2e-3); C[new] = 0; peak = np.where(new, 1.0, np.maximum(peak, nx[1])); age = np.where(new, 0, age)
    yr = lambda s: max(1, act_days[s]) / 252
    out = dict(account_days=act_days, waiting_for_profitable_days_pct_of_step_days=r4(100 * wait / max(1, act_days['steps'])), kinds={k: r4(v / sum(kinds.values())) for k, v in kinds.most_common()})
    out['day_stops'] = {s: dict(per_year=r4(ds[s + ' n'] / yr(s)), avg_day_without_pct=r4(100 * ds[s + ' day without the stop'] / max(1, ds[s + ' n'])), avg_day_with_pct=r4(100 * ds[s + ' day with it'] / max(1, ds[s + ' n'])), would_have_broken_5_pct=r4(100 * ds[s + ' would have broken 5%'] / max(1, ds[s + ' n'])), ended_above_0_pct=r4(100 * ds[s + ' ended above 0'] / max(1, ds[s + ' n']))) for s in ('steps', 'funded')}
    for k, nm in ((2, 'steps'), (3, 'funded')):
        M = np.array(L[k]) if L[k] else np.zeros((1, len(cols) + 3)); out['lost ' + nm] = dict(n=len(L[k]), since_fresh_start_pct={c: r4(100 * M[:, i].mean()) for i, c in enumerate(cols)}, last_day_pct=r4(100 * M[:, -1].mean()), days=r4(np.median(M[:, -2])), had_been_up_3pct=r4(100 * (M[:, -3] >= 1.03).mean()), had_been_up_5pct=r4(100 * (M[:, -3] >= 1.05).mean()), had_been_up_8pct=r4(100 * (M[:, -3] >= 1.08).mean()))
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'variants': print(q.variants(q.ARMS, ['']))
    else:
        import batch86 as b, batch106 as b6, challenge as ch
        era = os.environ.get('ARGON_DATA', 'databento'); go = q.runner(era, 'leaks_tmp'); OUT = dict(trades={}, account={}, money={}, days={}, extra_leg={}); TR = {}
        need = sorted({q.rec(x[0], x[1], 's') for x in q.ARMS.values()} | {q.rec(x[2], x[3], 'f') for x in q.ARMS.values()})
        for n in need: OUT['trades'][n], TR[n] = trades(ch.TMP, era, n)
        def byrule(day, n):
            ix = {d: i for i, d in enumerate(day['d'])}; Z = {}
            for t in TR[n]['sim']:
                if t['date'] in ix: Z.setdefault(t['strat'], np.zeros(len(ix)))[ix[t['date']]] += (t.get('scale') or 1.0) * (t['gross'] - t['cost'])
            return Z
        keep = {}
        def sim(day, c, idx, o):
            half = 'full' in keep; r = None
            if keep.get('syn') is not None:
                sd, sh, seed = keep['syn']; n = len(day['d']); x = np.random.default_rng(seed).standard_normal(n); x = (x - x.mean()) / x.std(); mu = sh / np.sqrt(252) * (.5 if half else 1); z = sd * (x + mu)
                day = dict(day, d_gR=day['d_gR'] + z, w_gR=day['w_gR'] + np.minimum(z, 0) - .5 * sd)
            rec = [] if keep.get('rec') and not half else None; r = b6.campaign(day, c, idx, dict(o, rec=rec) if rec is not None else o)
            if rec is not None:
                a = q.ARMS[keep['arm']]; RS, RF = byrule(day, q.rec(a[0], a[1], 's')), byrule(day, q.rec(a[2], a[3], 'f')); K = set(RS) | set(RF); zero = np.zeros(len(day['d'])); RS = {k: RS.get(k, zero) for k in K}; RF = {k: RF.get(k, zero) for k in K}
                OUT['account'][keep['arm']] = account(rec[0], day, RS, RF)
                if keep['arm'] == 'fixed': OUT['days'] = dayt(day, RS)
            keep['full' if not half else 'half'] = 1; return r
        def dayt(day, RS):
            sys.path[:0] = [os.path.join(os.path.dirname(A), 'research'), os.path.join(os.path.dirname(A), 'engine')]; import common as c
            D, dl, _ = c.daily('NQ'); ds = day['d']; eff = np.array([abs(D[d]['c'] - D[d]['o']) / max(1e-9, D[d]['h'] - D[d]['l']) for d in ds]); rng = np.array([(D[d]['h'] - D[d]['l']) / D[d]['o'] for d in ds]); tot = sum(RS.values()); o = {}
            for nm, x in (('how directional the day was', eff), ('how big the day was', rng)):
                qs = np.quantile(x, [.2, .4, .6, .8]); b5 = np.digitize(x, qs)
                o[nm] = [dict(fifth=k + 1, days=int((b5 == k).sum()), core_bp_a_day=r4(1e4 * (day['cr'] + day['d_fa_pf'])[b5 == k].mean()), rules_R_a_day=r4(tot[b5 == k].mean()), **{s: r4(v[b5 == k].mean()) for s, v in RS.items()}) for k in range(5)]
            ok = np.sort(tot)[::-1]; o['best 5% of days share of all R'] = r4(ok[:len(ok) // 20].sum() / tot.sum()); o['days with a rule loss'] = r4((tot < 0).mean()); o['days without a rule trade'] = r4((tot == 0).mean())
            M = np.array([day['cr'] + day['d_fa_pf']] + [RS[s] for s in sorted(RS)] + [day['d_gR']]); o['correlation'] = dict(names=['core'] + sorted(RS) + ['tokyo'], m=np.round(np.corrcoef(M), 2).tolist())
            return o
        def row(r): return {h: {k: r[z].get(k) for k in q.KEEP} for h, z in (('full', 'edge'), ('half', 'half_edge'))}
        b.simulate = sim
        for a in q.ARMS:
            keep.clear(); keep.update(arm=a, rec=a in ('today', 'fixed', 'both')); OUT['money'][a] = row(go(a, q.CELLS[0])); print(era, a, {h: (v['net_per_year'], v['funded_3m_pct'], v['accounts_bought']) for h, v in OUT['money'][a].items()}, flush=True)
        for a in ('fixed', 'both'):
            for sd in (.3, .6):
                for sh in (.5, 1.0, 1.5):
                    X = []
                    for seed in (1, 2, 3): keep.clear(); keep.update(arm=a, syn=(sd, sh, seed)); X.append(row(go(a, q.CELLS[0])))
                    OUT['extra_leg'][f'{a} vol {sd}% a day sharpe {sh}'] = {h: {k: round(float(np.mean([x[h][k] for x in X])), 1) for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')} for h in ('full', 'half')}
            print(era, a, 'extra leg', {k: (v['full']['net_per_year'], v['half']['net_per_year']) for k, v in OUT['extra_leg'].items() if k.startswith(a)}, flush=True)
        json.dump(OUT, open(f'{A}/leaks_{era}.json', 'w'), indent=1)
