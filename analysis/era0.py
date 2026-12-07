"""Era 0 crash test: Argon's Nasdaq core on 2001-2010 public daily data. Rules: analysis/ERA0_PREREG.md.
Run in GitHub Actions:  era0.py fetch  ->  era0.py real (once per private era, ARGON_DATA set)  ->  era0.py report
Raw downloads and the private-data day series stay in /tmp; only summary numbers are saved to the repo."""
import os, sys, csv, json, math, bisect, datetime as dt, statistics as stt, urllib.request

A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
TMP = os.environ.get('ERA0_TMP', '/tmp/era0'); os.makedirs(TMP, exist_ok=True)
QQQ_FEE = 0.0020
END0 = '2010-12-31'
ARMS = (('core', lambda w: w), ('plain_1x', lambda w: 1.0), ('const_1.5x', lambda w: 1.5), ('demo_2w', lambda w: 2 * w),
        ('prop_0.3w', lambda w: 0.3 * w))


# ------------------------------------------------------------------ step 1: public downloads
def fred(series):
    import time
    raw = None
    for k in range(4):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}',
                                                                headers={'User-Agent': 'Mozilla/5.0'}), timeout=90).read().decode(); break
        except Exception as e: print('FRED', series, 'try', k + 1, 'failed:', e); time.sleep(5 * 2 ** k)
    out = {}
    if raw is None: print('::warning::FRED', series, 'unavailable; the Yahoo fallback is used'); return out
    for r in list(csv.reader(raw.splitlines()))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def fetch():
    import yfinance as yf
    def yahoo(t, start):
        df = yf.download(t, start=start, auto_adjust=True, actions=False, progress=False, threads=False)
        if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
        out = {}
        for idx, row in df.iterrows():
            try: v = dict(o=float(row['Open']), h=float(row['High']), l=float(row['Low']), c=float(row['Close']))
            except (TypeError, ValueError, KeyError): continue
            if all(x == x and x > 0 for x in v.values()): out[idx.strftime('%Y-%m-%d')] = v
        return out
    data = dict(qqq=yahoo('QQQ', '1999-03-01'), ndx=yahoo('^NDX', '1999-01-01'),
                vxn_yahoo={d: v['c'] for d, v in yahoo('^VXN', '2000-01-01').items()},
                irx={d: v['c'] for d, v in yahoo('^IRX', '1999-01-01').items()}, vxn_fred=fred('VXNCLS'), dtb3=fred('DTB3'))
    json.dump(data, open(f'{TMP}/public.json', 'w'))
    for k, v in data.items(): print(k, len(v), min(v) if v else None, max(v) if v else None)


# ------------------------------------------------------------------ step 2: the real NQ core's day moves (private data)
def real():
    sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import common as c, core as CORE
    D, dl, _ = c.daily('NQ'); sk = CORE.skipset(c); rows = []
    for k in range(1, len(dl)):
        d, p = dl[k], dl[k - 1]
        if d in sk['bad'] or p in sk['bad']: rows.append([p, d, 0.0, 'bad']); continue
        r = D[d]['c'] / D[p]['c'] - 1
        if d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15: rows.append([p, d, (D[d]['c'] - D[d]['o']) / D[p]['c'], 'oc'])
        else: rows.append([p, d, r, 'cc'])
    json.dump(dict(era=c.DATA, rows=rows), open(f'{TMP}/real_{c.DATA}.json', 'w')); print(c.DATA, len(rows), rows[0][1], rows[-1][1])


# ------------------------------------------------------------------ step 3: report
def lastbefore(src, keys, d):
    i = bisect.bisect_left(keys, d); return (src[keys[i - 1]], i - 1) if i > 0 else (None, -1)

def weight(V, vk, p):
    """engine/core.py inputs(): VXN print before the previous session, median of the last 252 prints (60 minimum), cap 1.5."""
    v, i = lastbefore(V, vk, p)
    if v is None or (dt.date.fromisoformat(p) - dt.date.fromisoformat(vk[i])).days > 10: return 1.0
    h = sorted(V[x] for x in vk[max(0, i - 251):i + 1]); med = h[len(h) // 2] if len(h) >= 60 else v
    return min(1.5, med / v)

def local_csv(fn, col):
    out = {}
    for r in csv.DictReader(open(os.path.join(A, fn))):
        try: out[r['date']] = float(r[col])
        except (ValueError, KeyError): pass
    return out

def summary(days, x, rf):
    """x = excess day returns (what the futures earn); the account adds T-bill interest rf."""
    acct = [a + b for a, b in zip(x, rf)]; eq = pk = 1.0; dd = 0.0; cur = longest = 0; curve = []
    for r in acct:
        eq *= 1 + r; curve.append(eq)
        if eq >= pk: pk, cur = eq, 0
        else: cur += 1; longest = max(longest, cur)
        dd = max(dd, 1 - eq / pk)
    def worst(n):
        c0 = [1.0] + curve; return min(c0[i + n] / c0[i] - 1 for i in range(len(c0) - n)) if len(c0) > n else None
    yrs = len(acct) / 252; sd = stt.pstdev(x)
    return dict(sessions=len(acct), start=days[0], end=days[-1], total_pct=round((eq - 1) * 100, 1),
                cagr_pct=round((eq ** (1 / yrs) - 1) * 100, 2), sharpe_excess=round(stt.mean(x) / sd * math.sqrt(252), 3) if sd else 0.0,
                worst_drop_pct=round(-dd * 100, 1), longest_under_water_sessions=longest,
                still_under_water_at_end=bool(eq < pk), worst_day_pct=round(min(acct) * 100, 2),
                worst_week_pct=round(worst(5) * 100, 1), worst_month_pct=round(worst(21) * 100, 1))

def by_year(days, x, rf):
    g = {}
    for d, a, b in zip(days, x, rf): g[d[:4]] = g.get(d[:4], 1.0) * (1 + a + b)
    return {y: round((v - 1) * 100, 1) for y, v in sorted(g.items())}

def report():
    P = json.load(open(f'{TMP}/public.json')); Q = P['qqq']; qk = sorted(Q)
    T, tsrc = (P['dtb3'], 'FRED DTB3') if sum(1 for d in P['dtb3'] if d <= END0) >= 2000 else (P.get('irx', {}), 'Yahoo ^IRX (FRED DTB3 unavailable)')
    tk = sorted(T)
    vf, vy = P['vxn_fred'], P['vxn_yahoo']
    early = lambda S: sum(1 for d in S if d <= END0)
    if early(vf) >= 2000: V, vsrc = vf, 'FRED VXNCLS'
    else: V, vsrc = vy, 'Yahoo ^VXN (FRED had too few early prints)'
    vk = sorted(V)
    both = [d for d in vk if d in vy and d <= END0]
    vchk = dict(source=vsrc, tbill_source=tsrc, first_print=vk[0], fred_vs_yahoo_days=len(both),
                fred_vs_yahoo_share_off_by_over_0p1=round(sum(abs(vf.get(d, 0) - vy[d]) > 0.1 for d in both) / max(1, len(both)), 3))
    Vcsv = local_csv('vxn.csv', 'vxn'); ck = sorted(Vcsv); ov = [d for d in ck if d in V]
    vchk.update(vs_repo_vxn_csv_days=len(ov), vs_repo_share_off_by_over_0p1=round(sum(abs(V[d] - Vcsv[d]) > 0.1 for d in ov) / max(1, len(ov)), 3))

    def rf_of(d):
        tb, _ = lastbefore(T, tk, d); return (tb or 0.0) / 100 / 252
    def proxy(p, d, how='cc'):
        """(futures-like excess return, low-from-previous-close excess) for the session pair p -> d, from QQQ."""
        if p not in Q or d not in Q: return None
        qp, qd = Q[p], Q[d]; carry = -rf_of(d) + QQQ_FEE / 252
        if how == 'bad': return 0.0, 0.0
        r = qd['c'] / qp['c'] - 1
        if how == 'oc' or abs(r) > 0.15: return (qd['c'] - qd['o']) / qp['c'] + carry, (qd['l'] - qd['o']) / qp['c'] + carry
        return r + carry, qd['l'] / qp['c'] - 1 + carry

    out = dict(prereg='analysis/ERA0_PREREG.md', vxn=vchk, note='QQQ total return minus T-bill plus fee = futures-like return; '
               'no intraday rules or pre-FOMC leg in Era 0')

    # ---- proxy check against the real core (2011-2026, both private eras), same w from the repo's vxn.csv
    pc = {}
    for era in ('lockbox2010', 'databento'):
        f = f'{TMP}/real_{era}.json'
        if not os.path.exists(f): pc[era] = 'missing'; continue
        rows = json.load(open(f))['rows']; a = []; b = []; ds = []; rfs = []
        for p, d, r, how in rows:
            if bisect.bisect_left(ck, p) < 300: continue                     # need a full VXN year in the repo file
            px = proxy(p, d, how)
            if px is None: continue
            w = weight(Vcsv, ck, p); a.append(w * r); b.append(w * px[0]); ds.append(d); rfs.append(rf_of(d))
        if len(a) < 200: pc[era] = f'too few days ({len(a)})'; continue
        ma, mb = stt.mean(a), stt.mean(b)
        corr = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
        sa, sb = summary(ds, a, rfs), summary(ds, b, rfs)
        pc[era] = dict(days=len(a), first=ds[0], last=ds[-1], daily_corr=round(corr, 4), real=sa, proxy=sb,
                       cagr_gap_pts=round(sb['cagr_pct'] - sa['cagr_pct'], 2),
                       passes=bool(corr >= 0.98 and abs(sb['cagr_pct'] - sa['cagr_pct']) <= 2.0))
    out['proxy_check'] = pc
    trusted = all(isinstance(v, dict) and v['passes'] for v in pc.values())
    out['proxy_trusted'] = trusted

    # ---- the sessions the rule can run on
    sess = [d for d in qk if d <= END0]
    first_ok = next(d for d in qk if bisect.bisect_left(vk, d) > 0)                 # first previous-session with a VXN print before it
    def run(start, end, arms=ARMS, no_vxn_w1=False):
        ix = [k for k in range(1, len(qk)) if start <= qk[k] <= end]
        days, rf, w_, low, xr = [], [], [], [], []
        for k in ix:
            p, d = qk[k - 1], qk[k]; px = proxy(p, d)
            if px is None: continue
            w = weight(V, vk, p) if (not no_vxn_w1 or bisect.bisect_left(vk, p) > 0) else 1.0
            days.append(d); rf.append(rf_of(d)); w_.append(w); xr.append(px[0]); low.append(px[1])
        res = {}
        for name, f in arms:
            m = [f(w) for w in w_]; x = [a * b for a, b in zip(m, xr)]
            s = summary(days, x, rf); s['by_year'] = by_year(days, x, rf)
            s['days_low_below_minus5pct'] = sum(1 for a, b in zip(m, low) if a * b < -0.05)
            s['days_low_below_minus3pct'] = sum(1 for a, b in zip(m, low) if a * b < -0.03)
            s['avg_exposure'] = round(stt.mean(m), 3); res[name] = s
        return res, days, w_

    e0, d0, w0 = run(qk[qk.index(first_ok) + 1], END0)
    out['era0'] = e0
    out['era0_full_window'] = run('2002-02-01', END0)[0]
    out['dotcom_leg'] = run(d0[0], '2002-10-09')[0]
    out['crash_2008'] = run('2007-10-31', '2009-03-09')[0]
    out['worst_timed_start_2000_03_10'] = run('2000-03-10', END0, no_vxn_w1=True)[0]
    out['proxy_2011_2026_same_footing'] = run('2011-01-03', qk[-1])[0]
    wy = {}
    for d, w in zip(d0, w0): wy.setdefault(d[:4], []).append(w)
    out['avg_w_by_year'] = {y: round(stt.mean(v), 3) for y, v in sorted(wy.items())}
    fc = [k for k in range(1, len(qk)) if qk[k] == '2010-05-06']
    if fc:
        k = fc[0]; px = proxy(qk[k - 1], qk[k]); w = weight(V, vk, qk[k - 1])
        out['flash_crash_2010_05_06'] = dict(w=round(w, 3), core_close_pct=round(w * px[0] * 100, 2), core_low_pct=round(w * px[1] * 100, 2))

    c0, p0 = e0['core'], e0['plain_1x']
    if c0['worst_drop_pct'] <= p0['worst_drop_pct']: verdict = 'Fails: the core fell at least as far as plain Nasdaq'
    elif c0['sharpe_excess'] >= 0: verdict = 'Holds up: shallower worst drop than plain Nasdaq and a Sharpe of at least 0'
    else: verdict = 'Shallower but loses: smaller worst drop than plain Nasdaq, but a Sharpe below 0'
    out['verdict'] = verdict if trusted else 'Proxy not trusted (see proxy_check); numbers shown for reference only. ' + verdict
    out['demo_2x_flag'] = e0['demo_2w']['worst_drop_pct'] < -60
    json.dump(out, open(os.path.join(A, 'era0.json'), 'w'), indent=1)
    write_md(out); print(out['verdict']); print(json.dumps(pc)[:1500])

def write_md(o):
    L = ['# Era 0 crash test: results', '', f"Rules: `{o['prereg']}` (committed before this ran). {o['note']}.", '',
         f"**Verdict: {o['verdict']}**", '']
    if o['demo_2x_flag']: L += ["**Flag:** the demo's 2x setting would have been close to a wipe-out in a 2000s-style market.", '']
    L += ['## Proxy check (2011-2026, same weights, vs the real NQ core)', '', '| Era | Days | Daily corr | Real CAGR | Proxy CAGR | Gap | Pass |', '|---|---|---|---|---|---|---|']
    for e, v in o['proxy_check'].items():
        if isinstance(v, dict): L.append(f"| {e} | {v['days']} | {v['daily_corr']} | {v['real']['cagr_pct']}% | {v['proxy']['cagr_pct']}% | {v['cagr_gap_pts']} | {v['passes']} |")
        else: L.append(f'| {e} | {v} | | | | | |')
    L += ['', f"VXN: {o['vxn']}", '']
    def table(title, R):
        nonlocal L
        k0 = next(iter(R.values()))
        L += [f'## {title} ({k0["start"]} to {k0["end"]})', '', '| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for n, s in R.items():
            L.append(f"| {n} | {s['cagr_pct']}% | {s['total_pct']}% | {s['sharpe_excess']} | {s['worst_drop_pct']}% | {s['longest_under_water_sessions']} sessions"
                     f"{' (not back)' if s['still_under_water_at_end'] else ''} | {s['worst_day_pct']}% | {s['worst_month_pct']}% | {s['days_low_below_minus5pct']} | {s['avg_exposure']} |")
        L.append('')
    table('Era 0', o['era0']); table('Era 0, full VXN window', o['era0_full_window']); table('Dot-com leg', o['dotcom_leg'])
    table('2008 crash', o['crash_2008']); table('Worst-timed start at the March 2000 top', o['worst_timed_start_2000_03_10'])
    table('Same proxy on 2011-2026, for comparison', o['proxy_2011_2026_same_footing'])
    L += ['## Year by year, Era 0 (account, % )', '', '| Year | ' + ' | '.join(n for n, _ in ARMS) + ' | avg w |', '|---' * (len(ARMS) + 2) + '|']
    for y in o['era0']['core']['by_year']:
        L.append(f'| {y} | ' + ' | '.join(str(o['era0'][n]['by_year'].get(y, '')) for n, _ in ARMS) + f" | {o['avg_w_by_year'].get(y, '')} |")
    if 'flash_crash_2010_05_06' in o: L += ['', f"Flash crash, 6 May 2010: {o['flash_crash_2010_05_06']}"]
    open(os.path.join(A, 'ERA0_RESULTS.md'), 'w').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    dict(fetch=fetch, real=real, report=report)[sys.argv[1]]()
