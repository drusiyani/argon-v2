"""Prop challenge simulator (FTMO 2-Step $50K) for Argon's book. Rules: analysis/CHALLENGE_PREREG.md.
Run in GitHub Actions:  challenge.py build  (once per private era, ARGON_DATA set)  ->  challenge.py sim
The per-day records built from the private data stay in /tmp; only summary numbers are saved."""
import os, sys, csv, json, math, bisect, random, collections, datetime as dt
import numpy as np

A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
TMP = os.environ.get('CHAL_TMP', '/tmp/chal'); os.makedirs(TMP, exist_ok=True)
_ES = {}; _EXPMED = {}
def _es_close_idx(x):
    """Index of the S&P's last regular-session bar (before 16:00) on day x, or None."""
    a, b = bisect.bisect_left(_ES['days'], x), bisect.bisect_right(_ES['days'], x)
    k = [i for i in range(a, b) if 570 <= _ES['mins'][i] < 960]
    return k[-1] if k else None
NEWS_WIN = ((598, 602), (838, 842))                       # batch 107: the prop bot's no-order windows (09:58-10:02, 13:58-14:02 NY)
def news_windows(d, kind, dl, fomc):
    """Batch 168: the no-order windows on day d. None: batch 107's two, every day; '3': with 09:43-09:47 too, as the live bot; 'cal': the three, but only on
    days with a scheduled release (date rules, analysis/BATCH168_PREREG.md)."""
    if kind is None: return NEWS_WIN
    W = ((583, 587),) + NEWS_WIN
    if kind == '3': return W
    x = dt.date.fromisoformat(d); i = bisect.bisect_left(dl, d); a = bisect.bisect_left(dl, d[:8] + '01'); n = i - a + 1; prev = dl[i - 1] if i else ''
    ten = n in (1, 3) or (x.weekday() == 1 and (x + dt.timedelta(days=7)).month != x.month) or (x.weekday() == 1 and x.day <= 7) or (x.weekday() == 4 and 8 <= x.day <= 14)
    pmi = x.day >= 22 and not (prev[:7] == d[:7] and int(prev[8:]) >= 22); mins_ = (x - dt.timedelta(days=21)).isoformat() in fomc
    return tuple(w for w, on in zip(W, (pmi, ten, mins_)) if on)
ERAS = ('lockbox2010', 'databento')
N_BOOT = int(os.environ.get('CHAL_N', 10000)); BLOCK = 21; T_CH = 504; T_FUND = 252
SPREAD = float(os.environ.get('CHAL_SPREAD', 0.00006)); MARKUP = 0.025; SLIP = 0.0025; FEE_EUR = 345; EURUSD = 1.15; SPLIT = 0.80; SIZE = 50000
DAILY, MAXLOSS, T1, T2, MIN_DAYS = 0.05, 0.10, 0.10, 0.05, 4
CONFIGS = {
    'book_as_is': dict(c=1.0, k=0.5),
    'book_half': dict(c=0.5, k=0.25),
    'book_1pct': dict(c=1.0, k=1.0),
    'capped_1pct': dict(c=0.3, k=1.0),
    'capped_1pct_pause': dict(c=0.3, k=1.0, stop=-0.025, pause=True),
    'capped_1pct_cushion': dict(c=0.3, k=1.0, cushion=True),
    'rules_only_1pct': dict(c=0.0, k=1.0),
    'nasdaq_1x': dict(c=1.0, k=0.0, plain=True),
    'nasdaq_2x': dict(c=2.0, k=0.0, plain=True),
}


# ------------------------------------------------------------------ step 1: per-day records from the private data
def weight(V, vk, p):
    """engine/core.py inputs(): VXN print before the previous session, median of the last 252 prints (60 minimum), cap 1.5."""
    i = bisect.bisect_left(vk, p)
    if i == 0: return 1.0
    i -= 1; v = V[vk[i]]
    if (dt.date.fromisoformat(p) - dt.date.fromisoformat(vk[i])).days > 10: return 1.0
    h = sorted(V[x] for x in vk[max(0, i - 251):i + 1]); med = h[len(h) // 2] if len(h) >= 60 else v
    return min(1.5, med / v)

def lower_hull(P):
    """Lower convex hull of (a, b) points, cut at the lowest b: min over these of e*a + k*b equals min over all points for e, k >= 0."""
    P = sorted(set((round(a, 7), round(b, 6)) for a, b in P)); h = []
    for q in P:
        while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0: h.pop()
        h.append(q)
    j = min(range(len(h)), key=lambda i: (h[i][1], h[i][0])); return h[:j + 1]

def build():
    sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine')]
    import common as c, core as CORE
    from portfolio import CONFIG
    KW = CONFIG['strategies']; CAP = CONFIG['cost_cap_R']
    D, dl, _ = c.daily('NQ'); T, O, H, L, C, n, mins, days, wd = c.prep('NQ'); sk = CORE.skipset(c)
    TE, OE, HE, LE, CE, nE, minsE, daysE, wdE = c.prep('ES')
    _ES.update(C=CE, L=LE, mins=minsE, days=daysE)                                  # batch 110: S&P core legs
    V = {}
    for r in csv.DictReader(open(os.path.join(A, 'vxn.csv'))):
        try: V[r['date']] = float(r['vxn'])
        except ValueError: pass
    vk = sorted(V)
    tr = (c.walkforward(c.quantlab('NQ', **KW['quantlab']), 1.0) + c.walkforward(c.noiseband('NQ', **KW['noiseband']), 1.0)
          + c.atrband('NQ', **KW['atrband']) + c.opex('NQ', **KW['expiry']) + c.opex('ES', **KW['expiry']))
    import collections as _co; print('strategies:', dict(_co.Counter(t['strat'] for t in tr)))
    # CHAL_VARIANTS (batch 89): ';'-separated name:filters, filters 'hold=N' (drop trades held under N minutes) and
    # 'drop=a+b' (drop those strategies). Each variant writes days_<era>_<name>.json; no variable = the usual single file.
    variants = [('', {})]
    if os.environ.get('CHAL_VARIANTS'):
        variants = []
        for v in os.environ['CHAL_VARIANTS'].split(';'):
            name, _, spec = v.partition(':'); f = {}
            for kv in filter(None, spec.split(',')):
                k, _, x = kv.partition('='); f[k] = x
            variants.append(('_' + name, f))
    NBV = {}
    def nb_trades(mode):                                                       # batch 120 (Gemini): noise band with TWAP instead of VWAP.
        if mode in NBV: return NBV[mode]                                       # VWAP with every bar's volume = 1 IS the TWAP, so the official
        D_, RL_ = c.nb_load('NQ')                                              # code runs unchanged on a copy of the bars (volume -> 1)
        if not NBV:
            rows_ = [x for v in D_.values() for x in v]
            print('noise band bars with volume 0:', sum(1 for x in rows_ if not x[5]), 'of', len(rows_), flush=True)
        if mode in ('tw8', 'twc'): c._NB['NQ'] = ({d: [(m, o, h, l, cc, 1.0) for m, o, h, l, cc, v in r_] for d, r_ in D_.items()}, RL_)
        try:
            if mode == 'tw8': NBV[mode] = c.walkforward(c.noiseband('NQ', **KW['noiseband']), 1.0)   # same 8 variants + monthly re-pick
            else: NBV[mode] = c.noiseband('NQ', freqs=(30,), mults=(1.0,), stops=('vwap',))    # one canonical spec: 30 min, 1.0x, (T/V)WAP stop
        finally: c._NB['NQ'] = (D_, RL_)
        print('noise band', mode, len(NBV[mode]), 'trades', flush=True); return NBV[mode]
    if any(f.get('esnr') == '1' for _, f in variants):                         # batch 142: NR4 holdout on a market it was not found on
        out_ = {}
        try:
            DE, dlE, _ = c.daily('ES'); rgE = {d_: DE[d_]['h'] - DE[d_]['l'] for d_ in dlE}
            NR4E = {dlE[k]: rgE[dlE[k - 1]] < min(rgE[dlE[k - 2]], rgE[dlE[k - 3]], rgE[dlE[k - 4]]) for k in range(4, len(dlE))}
            tES = c.walkforward(c.noiseband('ES', **KW['noiseband']), 1.0)
            for f_ in (True, False):
                xs = [t['gross'] - t['cost'] for t in tES if NR4E.get(t['date']) is f_]
                out_['ES noiseband|' + ('NR4' if f_ else 'other')] = dict(n=len(xs), netR=round(sum(xs) / max(1, len(xs)), 4))
            out_['ES nr4_share_of_days'] = round(sum(NR4E.values()) / max(1, len(NR4E)), 4)
            out_['ES years'] = sorted({t['date'][:4] for t in tES})
        except Exception as e: out_['error'] = str(e)[:400]
        print('batch 142 ES holdout', out_, flush=True)
        json.dump(out_, open(os.path.join(A, f"{os.environ.get('DIAG_TAG', 'batch142')}_esholdout_{c.DATA}.json"), 'w'), indent=1)
    for suffix, flt in variants:
        hold = int(flt.get('hold', 0)); drop = set(filter(None, flt.get('drop', '').split('+'))); delay = int(flt.get('delay', 0))
        confirm = float(flt['confirm']) if 'confirm' in flt else None; nofomc = flt.get('nofomc') == '1'
        delayonly = set(filter(None, flt.get('delayonly', '').split('+'))) or None
        cfdcap = float(flt['cfdcap']) if 'cfdcap' in flt else None; openx = float(flt.get('openx', 1.0))
        slipcap = float(flt['slipcap']) if 'slipcap' in flt else None
        live = dict(news=flt.get('news') == '1', expo=float(flt['expo']) if 'expo' in flt else None,
                    expor=float(flt.get('expor', 0.005)), fit=flt.get('fit') == '1',          # batch 107
                    minstop=float(flt['minstop']) if 'minstop' in flt else None, openspr=float(flt.get('openspr', 1.0)),
                    samebar=flt.get('samebar') == '1', flipx=float(flt.get('flipx', 2.0)), maxopen=int(flt['maxopen']) if 'maxopen' in flt else None,
                    lagfix=flt.get('lagfix') == '1', qcap=flt.get('qcap') == '1', noopp=flt.get('noopp') == '1', esout=flt.get('esout') == '1',   # batch 117
                    lagfrac=float(flt.get('lagfrac', 0.0)), slipql=flt.get('slipql') == '1',
                    maxlong=int(flt['maxlong']) if 'maxlong' in flt else None, cb945=flt.get('cb945') == '1',
                    cutoff=int(flt['cutoff']) if 'cutoff' in flt else None, shortx=float(flt['shortx']) if 'shortx' in flt else None,   # batch 130
                    shortsma=float(flt['shortsma']) if 'shortsma' in flt else None, qlrvol=flt.get('qlrvol') == '1',
                    prio=flt.get('prio'),   # batch 139: which rule wins a long/short clash (None = the newcomer is skipped, as before)
                    nrtilt=float(flt['nrtilt']) if 'nrtilt' in flt else None, nbpaper=flt.get('nbpaper') == '1',   # batch 140
                    diagr=flt.get('diagr') == '1',                                 # batch 141: per-rule net R of the trades taken
                    xlag=float(flt['xlag']) if 'xlag' in flt else None, srvtrail=flt.get('srvtrail') == '1',   # batch 142: exit latency
                    tickfill=flt.get('tickfill'),                                  # batch 156: entries at the measured tick price of this arm
                    expoall=float(flt['expoall']) if 'expoall' in flt else None, qlmax=float(flt['qlmax']) if 'qlmax' in flt else None, dumptr=flt.get('dumptr') == '1', qlstrong=float(flt['qlstrong']) if 'qlstrong' in flt else None, qlnight=float(flt['qlnight']) if 'qlnight' in flt else None, qlnightk=flt.get('qlnightk', ''), qlnightinv=flt.get('qlnightinv') == '1', **{k_: (float(flt[k_]) if k_ in flt else None) for k_ in ('ntbrk', 'ntinn', 'abbrk', 'abinn', 'esbrk', 'nthalf', 'abhalf')}, brkm=float(flt.get('brkm', 0)), brkk=flt.get('brkk', ''), midm=float(flt.get('midm', .5)), qlin=float(flt['qlin']) if 'qlin' in flt else None, qladd=float(flt['qladd']) if 'qladd' in flt else None, ntsub=float(flt['ntsub']) if 'ntsub' in flt else None, corex=float(flt.get('corex', 1.0)), tkmax=float(flt['tkmax']) if 'tkmax' in flt else None,   # batches 165, 169
                    path=flt.get('path') == '1', ntfirst=int(flt.get('ntfirst', 0)), nwin=flt.get('nwin'), late=int(flt['late']) if 'late' in flt else None, ocx=tuple(float(x) for x in flt['ocx'].split('/')) if 'ocx' in flt else None,   # batch 157
                    cdown=float(flt['cdown']) if 'cdown' in flt else None, cdowna=int(flt.get('cdowna', 585)), cdownb=int(flt.get('cdownb', 955)), cdownr=float(flt['cdownr']) if 'cdownr' in flt else None, ntlot=float(flt['ntlot']) if 'ntlot' in flt else None, ntseed=flt.get('ntseed', '1'), nrstrats=flt.get('nrstrats'), atrx=float(flt['atrx']) if 'atrx' in flt else None, ntx=float(flt['ntx']) if 'ntx' in flt else None, qlx=float(flt['qlx']) if 'qlx' in flt else None, noes=flt.get('noes') == '1')                                 # batch 142: NR4 tilt on these rules only ('a+b')   # batch 135   # batch 127   # batch 118: the order goes in this far into the entry minute
        tr_v = tr if not flt.get('nb') else [t for t in tr if t['strat'] != 'noiseband'] + nb_trades(flt['nb'])
        if flt.get('nt'):                                                      # batch 144: + the published noise-trend rule ('plain' or 'trail')
            import noisetrend as NTR
            tr_v = tr_v + NTR.trades(c, 'NQ', 'trail' if flt['nt'] == 'trail' else 'plain')
            if flt['nt'] == 'twice': tr_v = tr_v + NTR.second_trades(c, 'NQ')            # batch 147
            if flt['nt'] == 'es': tr_v = tr_v + NTR.trades(c, 'ES')                      # batch 147
        ghost = None
        if flt.get('nbcore'):                                                  # batch 121 arm A: no noise-band tickets at all; the core
            tr_v = [t for t in tr if t['strat'] != 'noiseband']                # just steps aside while the single-spec noise band is short
            ghost = collections.defaultdict(list)
            for t in nb_trades(flt['nbcore']):
                if t['side'] == -1: ghost[t['date']].append((t['entry_min'], t['exit_min']))
        if flt.get('nbplacebo'):                                               # batch 121 arm C: today's noise band + the single spec's EXTRA
            import random as _rnd                                              # trades, each with a coin-flip direction (same timing and
            rg_ = _rnd.Random(int(flt['nbplacebo'])); have = {(t['date'], t['entry_min']) for t in tr if t['strat'] == 'noiseband'}   # stop width)
            extra = []
            for t in nb_trades('vwc'):
                if (t['date'], t['entry_min']) in have: continue
                if rg_.random() < 0.5: t = dict(t, side=-t['side'], stop=2 * t['entry'] - t['stop'], gross=-t['gross'])
                extra.append(t)
            print('placebo trades added', len(extra), flush=True); tr_v = tr + extra
        if live is not None: live = dict(live, ghost=ghost)
        _build_rows(c, D, dl, T, O, H, L, C, mins, days, H, L, HE, LE, minsE, daysE, V, vk, sk, tr_v, CAP, hold, drop, suffix, delay, OE, confirm, nofomc, delayonly, cfdcap, openx, slipcap, live)

def _build_rows(c, D, dl, T, O, H, L, C, mins, days, H_, L_, HE, LE, minsE, daysE, V, vk, sk, tr, CAP, hold, drop, suffix, delay=0, OE=None, confirm=None, nofomc=False, delayonly=None, cfdcap=None, openx=1.0, slipcap=None, live=None):
    def rth(sym, d):
        """{minute: bar index} for the regular session of d."""
        if sym == 'NQ': return {mins[i]: i for i in D[d]['r']} if d in D else {}
        a, b = bisect.bisect_left(daysE, d), bisect.bisect_right(daysE, d)
        return {minsE[i]: i for i in range(a, b) if 570 <= minsE[i] < 960}
    XK = collections.Counter()
    def exit_adj(t):                                                           # batch 142: exits as the live bot executes them
        sym = t['sym']; side = t['side']; TKs = c.SL[sym]; m = t['exit_min']; rr = rth(sym, t['date']); i = rr.get(m)
        OO = O if sym == 'NQ' else OE; st = t['strat']
        if i is None: XK['no bar'] += 1; return t
        if m >= 955: XK['time (15:55, close_rules)'] += 1; return t
        def px(mm, xl):                                                        # xl of the way into minute mm (linear between opens)
            a = rr.get(mm); b_ = rr.get(mm + 1)
            if a is None: return None
            return OO[a] + (xl * (OO[b_] - OO[a]) if b_ is not None else 0.0)
        at_stop = abs(t['exit'] - t['stop']) <= 3.5 * TKs + 1e-9
        if st in ('quantlab', 'atrband', 'expiry') and at_stop: XK['initial stop (server)'] += 1; return t
        xl = live['xlag']
        if st == 'noiseband' or (st == 'expiry' and m >= 720): new = px(m + 1, xl); k_ = 'close-based'
        elif st == 'quantlab' and abs(t['exit'] + side * TKs - OO[i]) < 1e-6: new = px(m, xl); k_ = 'close-based (QuantLab EMA)'
        elif st == 'quantlab':
            if live.get('srvtrail'): XK['trailing stop (server)'] += 1; return t
            new = px(m + 1, xl); k_ = 'trailing touch (book)'
        else: XK['other ' + st] += 1; return t
        if new is None: XK['no next bar'] += 1; return t
        new -= side * TKs; XK[k_] += 1
        return dict(t, exit=new, gross=t['gross'] + side * (new - t['exit']) / t['risk_pts'])
    STRONG = {}                                                                # batch 201: distance of the opening candle's close from its 12-bar average in day's ranges; missing when the candle points the other way
    if live and live.get('qlstrong') is not None:
        mi_, dy_ = c.prep('NQ')[6], c.prep('NQ')[7]; b5_, EM_, _, dr_ = c.bars5('NQ', 12)
        for j_, b_ in enumerate(b5_):
            if mi_[b_[1]] == 570 and dr_.get(dy_[b_[1]]) and (b_[6] - b_[3]) * (1 if b_[6] > EM_[j_] else -1) > 0: STRONG[dy_[b_[1]]] = abs(b_[6] - EM_[j_]) / dr_[dy_[b_[1]]]
    NIGHT = {}                                                                 # batch 205: how far the opening candle closes beyond the overnight high (long) / low (short), in average day's ranges
    if live and live.get('qlnight') is not None:
        import ql_look; Z_ = ql_look.night('NQ'); mi_, dy_ = c.prep('NQ')[6], c.prep('NQ')[7]; b5_, EM_, _, dr_ = c.bars5('NQ', 12); k_ = live['qlnightk']
        for j_, b_ in enumerate(b5_):
            if mi_[b_[1]] == 570 and dr_.get(dy_[b_[1]]) and dy_[b_[1]] in Z_: z_ = Z_[dy_[b_[1]]]; NIGHT[dy_[b_[1]]] = ((b_[6] - z_[k_ + 'hi']) if b_[6] > EM_[j_] else (z_[k_ + 'lo'] - b_[6])) / dr_[dy_[b_[1]]]
    BRK = {}                                                                   # batch 208: did the opening candle close beyond the overnight high (+1) / low (-1)? For the other rules' ticket sizes
    if live and any(live.get(k_) is not None for k_ in ('ntbrk', 'ntinn', 'abbrk', 'abinn', 'esbrk')):
        import ql_look; k_ = live['brkk']
        for s_ in ('NQ', 'ES') if live.get('esbrk') is not None else ('NQ',):
            Z_ = ql_look.night(s_); mi_, dy_ = c.prep(s_)[6], c.prep(s_)[7]; b5_, _, _, dr_ = c.bars5(s_, 12); BRK[s_] = {}
            for b_ in b5_:
                d0_ = dy_[b_[1]]
                if mi_[b_[1]] == 570 and dr_.get(d0_) and d0_ in Z_: z_ = Z_[d0_]; BRK[s_][d0_] = 1 if (b_[6] - z_[k_ + 'hi']) / dr_[d0_] > live['brkm'] else -1 if (z_[k_ + 'lo'] - b_[6]) / dr_[d0_] > live['brkm'] else 0
    POS = {}                                                                   # batch 210: where in the overnight range the opening candle closed (0 = at its low, 1 = at its high)
    if live and any(live.get(k_) is not None for k_ in ('nthalf', 'abhalf', 'cdown')):
        import ql_look; k_ = live['brkk']; Z_ = ql_look.night('NQ'); mi_, dy_ = c.prep('NQ')[6], c.prep('NQ')[7]
        for b_ in c.bars5('NQ', 12)[0]:
            if mi_[b_[1]] == 570 and dy_[b_[1]] in Z_: z_ = Z_[dy_[b_[1]]]; w_ = z_[k_ + 'hi'] - z_[k_ + 'lo']; POS[dy_[b_[1]]] = (b_[6] - z_[k_ + 'lo']) / w_ if w_ > 0 else .5
    RVOL = {}
    if live and live.get('qlrvol'):                                            # batch 135 (Gemini): QuantLab size x clip(opening 5-min
        D_, _ = c.nb_load('NQ'); ov = {}                                       # NQ volume / its 14-day mean, 0.5, 1.5); 09:30-09:34 bars,
        for d_, r_ in D_.items():                                              # known before QuantLab's 09:35 entry
            bars = r_.values() if isinstance(r_, dict) else r_
            v_ = sum(x[5] for x in bars if 570 <= x[0] < 575)
            if v_ > 0: ov[d_] = v_
        ko = sorted(ov)
        for i_ in range(14, len(ko)):
            mu = sum(ov[ko[q]] for q in range(i_ - 14, i_)) / 14
            RVOL[ko[i_]] = min(1.5, max(0.5, ov[ko[i_]] / mu))
        print('quantlab RVOL days', len(RVOL), 'mean', round(sum(RVOL.values()) / max(1, len(RVOL)), 3), flush=True)
    ABOVE50 = {dl[k]: D[dl[k - 1]]['c'] >= sum(D[dl[q]]['c'] for q in range(k - 50, k)) / 50 for k in range(50, len(dl))}   # batch 130: NQ close[t-1] >= SMA50 (t-1)
    MULT = {}                                                                  # batch 140: per-trade size multipliers, mean 1 per era
    if live and (live.get('nrtilt') or live.get('nbpaper')):
        dg140 = {}
        net_ = lambda t: t['gross'] - t['cost']
        if live.get('nrtilt'):                                                 # Crabel NR4: the previous session's range is the
            rg_ = {d_: D[d_]['h'] - D[d_]['l'] for d_ in dl}                   # narrowest of the last 4 sessions
            NR4 = {dl[k]: rg_[dl[k - 1]] < min(rg_[dl[k - 2]], rg_[dl[k - 3]], rg_[dl[k - 4]]) for k in range(4, len(dl))}
            S4 = tuple(live['nrstrats'].split('+')) if live.get('nrstrats') else ('quantlab', 'noiseband', 'atrband')   # batch 142
            cand = [t for t in tr if t['strat'] in S4 and t['date'] in NR4]
            raw = [live['nrtilt'] if NR4[t['date']] else 1.0 for t in cand]; mu = sum(raw) / max(1, len(raw))
            for t, r_ in zip(cand, raw): MULT[id(t)] = MULT.get(id(t), 1.0) * r_ / mu
            for st_ in S4:
                for f_ in (True, False):
                    xs = [net_(t) for t in cand if t['strat'] == st_ and NR4[t['date']] == f_]
                    dg140[f'{st_}|{"NR4" if f_ else "other"}'] = dict(n=len(xs), netR=round(sum(xs) / max(1, len(xs)), 4))
            dg140['nr4_share_of_days'] = round(sum(NR4.values()) / max(1, len(NR4)), 4); dg140['nr_norm'] = round(mu, 4)
        if live.get('nbpaper'):                                                # Zarattini et al. 2024: one notional per day
            M30 = list(range(629, 930, 30)); mp_ = {d_: {mins[i]: i for i in D[d_]['r']} for d_ in dl}; sref = {}
            for k in range(14, len(dl)):
                acc = []
                for m in M30:
                    v = [abs(C[mp_[q][m]] / D[q]['o'] - 1) for q in dl[k - 14:k] if m in mp_[q]]
                    if v: acc.append(sum(v) / len(v))
                if acc: sref[dl[k]] = sum(acc) / len(acc)
            cand = [t for t in tr if t['strat'] == 'noiseband' and sref.get(t['date'])]
            raw = [min(3.0, max(1 / 3, (t['risk_pts'] / D[t['date']]['o']) / sref[t['date']])) for t in cand]; mu = sum(raw) / max(1, len(raw))
            for t, r_ in zip(cand, raw): MULT[id(t)] = MULT.get(id(t), 1.0) * r_ / mu
            for nm, lo_, hi_ in (('before 12:00', 0, 720), ('12:00-14:00', 720, 840), ('after 14:00', 840, 9999)):
                ix = [j for j, t in enumerate(cand) if lo_ <= t['entry_min'] < hi_]
                dg140[f'noiseband|{nm}'] = dict(n=len(ix), netR=round(sum(net_(cand[j]) for j in ix) / max(1, len(ix)), 4),
                                                mult=round(sum(raw[j] for j in ix) / max(1, len(ix)) / mu, 4))
            dg140['nb_norm'] = round(mu, 4)
        print(suffix, 'batch 140 diagnostics', dg140, flush=True)
        json.dump(dg140, open(os.path.join(A, f"{os.environ.get('DIAG_TAG', 'batch140')}_nrdiag_{c.DATA}{suffix}.json"), 'w'), indent=1)
    AFTER = {}; ocn = [0, 0]; laten = [0, 0.0]
    if live and live.get('late'):                                              # batch 157: minutes after the cash close (the firm's day ends at 17:00)
        at_ = {}
        for i in range(len(mins)):
            if 960 <= mins[i] <= live['late']: AFTER.setdefault(days[i], []).append((mins[i], i))
            if mins[i] == 955: at_[days[i]] = i
        def longer(t):
            i0 = at_.get(t['date'])
            if t['sym'] != 'NQ' or t['strat'] not in ('noisetrend', 'atrband') or t['exit_min'] != 955 or i0 is None or t['date'] not in AFTER: return t
            sd = t['side']; x = i0; px = None
            for i in range(i0 + 1, AFTER[t['date']][-1][1] + 1):
                if days[i] != t['date']: break
                x = i
                if (L[i] <= t['stop']) if sd == 1 else (H[i] >= t['stop']):
                    px = (min(t['stop'], O[i]) if sd == 1 else max(t['stop'], O[i])) - sd * c.SL['NQ']; break
            if px is None: px = C[x]
            laten[0] += 1; laten[1] += sd * (px - C[i0]) / t['risk_pts']
            return dict(t, exit=px, exit_min=mins[x], gross=t['gross'] + sd * (px - C[i0]) / t['risk_pts'])
        tr = [longer(t) for t in tr]; print(suffix, 'later exits', laten[0], 'extra R', round(laten[1], 1), flush=True)
    OCS = {}
    if live and live.get('ocx'):                                               # batch 157: the opening 5-minute candle's side (QuantLab's direction)
        b5_, E12_, _, _ = c.bars5('NQ', 12); OCS = {days[b_[1]]: (1 if b_[6] > E12_[j_] else -1) for j_, b_ in enumerate(b5_) if mins[b_[1]] == 570}
    TF = {}; tfn = 0
    if live and live.get('tickfill'):                                          # batch 156: {rule|date|minute: move from the minute's open to our fill}
        J_ = json.load(open(next(f for f in ('/tmp/fills_%s.json' % c.DATA, os.path.join(A, f'tickfills_{c.DATA}.json')) if os.path.exists(f)))); TF = J_['fills'][live['tickfill']]
        for k_, d_, m_, s_, lossR, rbp in J_['false'].get(live['tickfill'], []):   # in early, wrong at the close: out again seconds later
            i = rth('NQ', d_).get(m_)
            if i is None: continue
            rp = rbp * 1e-4 * O[i]; tr = tr + [dict(strat='falsealarm', sym='NQ', date=d_, month=d_[:7], variant=0, side=s_, entry_min=m_, exit_min=m_, entry=O[i], exit=O[i], stop=O[i] - s_ * rp, risk_pts=rp, gross=-lossR, cost=c.COST['NQ'] / rp)]
    NWD = collections.defaultdict(list); WHY = {}
    if live and live.get('dumptr'):                                            # batch 181: the trades handed to the live bot's own code (stay in /tmp)
        tr = [dict(t, id0=f"{t['strat']}|{t['sym']}|{t['date']}|{t['entry_min']}|{t['side']}") for t in tr]
        official_ = [t for t in tr if t['cost'] <= CAP and 'entry' in t and t['strat'] != 'noiseband' and not (nofomc and t['date'] in c.FOMC)]   # also rules this variant drops: the bot must skip them itself
    byday = collections.defaultdict(list); kept = 0; gone = 0; newsgone = [0]; expogone = [0]; expofit = [0]; samegone = [0]; minstopgone = [0]; oppgone = [0]; prioc = [0]
    for t in tr:
        if not (t['cost'] <= CAP and 'entry' in t and t['strat'] not in drop and t['exit_min'] - t['entry_min'] >= hold): continue
        if live and live.get('cutoff') and t['strat'] in ('noiseband', 'atrband') and t['entry_min'] > live['cutoff']: continue   # batch 130: no new
                                                                                # noise/ATR-band entries after the cutoff (minutes of day)
        if MULT and id(t) in MULT: t = dict(t, scale=t.get('scale', 1.0) * MULT[id(t)])   # batch 140
        if live and live.get('qlstrong') is not None and t['strat'] == 'quantlab' and not STRONG.get(t['date'], -1.0) >= live['qlstrong']: continue   # batch 201: only on strong mornings
        if live and live.get('qlnight') is not None and t['strat'] == 'quantlab':   # batch 205: only when the open breaks out of the night (qlnightinv: only when it does not)
            out_ = NIGHT.get(t['date'], -9.0) > live['qlnight']
            if out_ and live.get('qlnightinv'): continue
            if not out_ and not live.get('qlnightinv'):
                if live.get('qlin') is None: continue
                t = dict(t, qlin=1)
        if live and live.get('qladd') and t['strat'] == 'quantlab': t = dict(t, gross=t['gross'] + live['qladd'])   # batch 182: what if QuantLab's edge is better than history says
        if live and live.get('ntsub') and t['strat'] == 'noisetrend': t = dict(t, gross=t['gross'] - live['ntsub'])   # batch 183: ... or the noise trend's worse
        if OCS and t['strat'] == 'noisetrend' and t['date'] in OCS:            # batch 157
            k_ = 0 if OCS[t['date']] == t['side'] else 1; ocn[k_] += 1
            if live['ocx'][k_] <= 0: continue
            t = dict(t, scale=t.get('scale', 1.0) * live['ocx'][k_])
        if live and live.get('atrx') is not None and t['strat'] == 'atrband': t = dict(t, scale=t.get('scale', 1.0) * live['atrx'])   # batch 147
        if live and live.get('ntx') is not None and t['strat'] == 'noisetrend': t = dict(t, scale=t.get('scale', 1.0) * live['ntx'])   # batch 198
        if live and live.get('noes') and t['strat'] == 'expiry' and t['sym'] == 'ES': continue   # batch 295: the expiry short on the Nasdaq only
        if live and live.get('qlx') is not None and t['strat'] == 'quantlab': t = dict(t, scale=t.get('scale', 1.0) * live['qlx'])   # batch 295
        if BRK and t['strat'] in ('noisetrend', 'atrband'):                    # batch 208
            y_ = BRK.get(t['sym'], {}).get(t['date'], 0) == t['side']; x_ = (live.get('esbrk') if y_ else 0.0) if t['sym'] == 'ES' else live.get(('nt' if t['strat'] == 'noisetrend' else 'ab') + ('brk' if y_ else 'inn'))
            if x_ is not None:
                if x_ <= 0: continue
                t = dict(t, scale=t.get('scale', 1.0) * x_)
        if POS and t['strat'] in ('noisetrend', 'atrband') and t['sym'] == 'NQ' and t['date'] in POS:   # batch 210: a ticket against the side of the night the open stood on
            p_ = POS[t['date']] if t['side'] == 1 else 1 - POS[t['date']]; x_ = live.get('nthalf' if t['strat'] == 'noisetrend' else 'abhalf')
            if x_ is not None and p_ < live['midm']:
                if x_ <= 0: continue
                t = dict(t, scale=t.get('scale', 1.0) * x_)
        if live and live.get('ntlot') and t['strat'] == 'noisetrend' and random.Random(f"{t['date']}|{t['side']}|{live['ntseed']}").random() < live['ntlot']: continue   # batch 259's placebo: as many noise-trend tickets as the night's side drops, drawn by lot
        if nofomc and t['date'] in c.FOMC: continue                          # batch 91: no rule trades on Fed decision days
        if cfdcap is not None and t['cost'] + SPREAD * t['entry'] / t['risk_pts'] > cfdcap: continue   # batch 102: Argon's cost cap on the CFD's costs
        lfr = (live or {}).get('lagfrac', 0.0); mv_ = TF.get(f"{t['strat']}|{t['date']}|{t['entry_min']}") if TF else None
        if mv_ is not None:                                                    # batch 156
            i = rth(t['sym'], t['date']).get(t['entry_min'])
            if i is None: gone += 1; continue
            e2 = O[i] * (1 + mv_); run_ = t['side'] * (e2 - t['entry']) / t['risk_pts']; dR = t['side'] * (e2 - t['stop']) / t['risk_pts']; tfn += 1
            if dR <= 0 or (slipcap is not None and not (live.get('slipql') and t['strat'] == 'quantlab') and run_ > slipcap): gone += 1; continue
            t = dict(t, entry=e2, gross=t['gross'] - run_)
            if live.get('qcap') and dR > 1.0: t = dict(t, scale=t.get('scale', 1.0) / dR)
        elif t['strat'] != 'falsealarm' and (delay or lfr) and (not delayonly or t['strat'] in delayonly):   # batch 90: enter `delay` minutes late, at that minute's open; same stop and exit
            em = t['entry_min'] + delay; i = rth(t['sym'], t['date']).get(em)
            lf = live and live.get('lagfix')                                   # batch 117 (Gemini): the bot is in from em's open, so a
            if i is None or (t['exit_min'] < em if lf else t['exit_min'] <= em): gone += 1; WHY[t.get('id0')] = 'over before we are in'; continue   # stop-out IN bar em is a loss, not a miss
            OO = O if t['sym'] == 'NQ' else OE; e2 = OO[i] + (t['side'] * 2 * c.SL[t['sym']] if lf else 0.0)   # and the late entry pays the open slippage
            i1 = rth(t['sym'], t['date']).get(em + 1)
            if lfr and i1 is not None: e2 += lfr * (OO[i1] - OO[i])                  # batch 118: ~25 s into the minute (linear between opens)
            if t['side'] * (e2 - t['stop']) <= 0: gone += 1; WHY[t.get('id0')] = 'price beyond the stop'; continue          # price already beyond the stop
            if confirm is not None and t['side'] * (e2 - t['entry']) / t['risk_pts'] < -confirm: gone += 1; continue   # batch 91: already going against
            if slipcap is not None and not ((live or {}).get('slipql') and t['strat'] == 'quantlab') and t['side'] * (e2 - t['entry']) / t['risk_pts'] > slipcap: gone += 1; WHY[t.get('id0')] = 'ran past the entry'; continue   # batch 105: the bot's skip when price already ran past the entry
            t = dict(t, entry=e2, entry_min=em, gross=t['gross'] + t['side'] * (t['entry'] - e2) / t['risk_pts'])
            dR = t['side'] * (e2 - t['stop']) / t['risk_pts']
            if live and live.get('qcap') and dR > 1.0: t = dict(t, scale=t.get('scale', 1.0) / dR)   # batch 117: size off the real stop distance
        NW = news_windows(t['date'], live.get('nwin'), dl, c.FOMC) if live and live['news'] else ()
        if any(a <= t['entry_min'] <= b for a, b in NW):                       # batch 107: the bot waits out The5ers' news windows
            em = next(b for a, b in NW if a <= t['entry_min'] <= b) + 1; i = rth(t['sym'], t['date']).get(em); g0_ = (t['strat'], em, t['gross'])
            lf = live.get('lagfix')
            if i is None or (t['exit_min'] < em if lf else t['exit_min'] <= em): newsgone[0] += 1; WHY[t.get('id0')] = 'news window: over by then'; continue
            e2 = (O if t['sym'] == 'NQ' else OE)[i] + (t['side'] * 2 * c.SL[t['sym']] if lf else 0.0); mv = t['side'] * (e2 - t['entry']) / t['risk_pts']
            if t['side'] * (e2 - t['stop']) <= 0 or (mv > 0.5 and t['strat'] != 'quantlab'): newsgone[0] += 1; WHY[t.get('id0')] = 'news window: ran or stopped'; continue
            t = dict(t, entry=e2, entry_min=em, gross=t['gross'] - mv)
            dR = t['side'] * (e2 - t['stop']) / t['risk_pts']
            if live.get('qcap') and dR > 1.0: t = dict(t, scale=t.get('scale', 1.0) / dR)
            if live.get('nwin'): NWD[f'{g0_[0]} {g0_[1]}'].append((g0_[2] - t['cost'], (t['gross'] - t['cost']) * t.get('scale', 1.0)))   # batch 168
        if live and live.get('xlag') is not None and t.get('exit') is not None and t.get('stop') is not None: t = exit_adj(t)   # batch 142
        if live and live.get('samebar') and t['strat'] != 'quantlab' and t['exit_min'] <= t['entry_min']:   # batch 109: over within its
            samegone[0] += 1; continue                                       # entry bar - the bot first sees it closed and misses it
        if live and live.get('minstop') is not None:                         # batch 109: the bot's 'stop within 3 spreads' skip
            spr = SPREAD * t['entry'] * (live['openspr'] if t['entry_min'] < 585 else 1.0)
            if t['risk_pts'] < live['minstop'] * spr: minstopgone[0] += 1; continue
        if live and live['expo'] is not None:                                # batch 107: the bot's exposure cap (core w + this trade)
            kd = bisect.bisect_left(dl, t['date']); w0 = weight(V, vk, dl[kd - 1]) if kd > 0 else 1.0
            sc0 = t.get('scale', 1.0); nl = sc0 * live['expor'] * min(2.0, max(0.5, 1.0 / max(w0, 1e-6))) * t['entry'] / t['risk_pts']
            room = live['expo'] - w0
            if nl > room:
                if not live['fit'] or room / nl < 0.1: expogone[0] += 1; continue
                t = dict(t, scale=sc0 * room / nl); expofit[0] += 1
        if live and (live.get('shortx') is not None or live.get('shortsma') is not None) and t['side'] == -1 and t['strat'] in ('quantlab', 'noiseband', 'atrband'):
            kx_ = live['shortx'] if live.get('shortx') is not None else (live['shortsma'] if ABOVE50.get(t['date']) else 1.0)   # batch 130: smaller
            t = dict(t, scale=t.get('scale', 1.0) * kx_)                       # short tickets; the core still steps out (ticket kept)
        if live and live.get('qlrvol') and t['strat'] == 'quantlab': t = dict(t, scale=t.get('scale', 1.0) * RVOL.get(t['date'], 1.0))
        byday[t['date']].append(t); kept += 1
    if delay: print(suffix, 'delay', delay, 'min: trades gone before entry', gone)
    if live and live.get('nwin'):                                              # batch 168: entries a news window delayed: at once against 3 minutes later
        w_ = {k: dict(n=len(v), at_once=round(sum(x[0] for x in v) / len(v), 4), waited=round(sum(x[1] for x in v) / len(v), 4)) for k, v in sorted(NWD.items())}; w_['gone'] = newsgone[0]
        json.dump(w_, open(os.path.join(A, f"{os.environ.get('DIAG_TAG', 'batch168')}_win_{c.DATA}{suffix}.json"), 'w'), indent=1); print(suffix, 'delayed by news windows', w_, flush=True)
    if OCS: print(suffix, 'noise trend with / against the opening candle', ocn, flush=True)
    if TF: print(suffix, 'tick fills used', tfn, 'false alarms', sum(t['strat'] == 'falsealarm' for v_ in byday.values() for t in v_), 'gone', gone, flush=True)
    HO = [0, 0.0, 0.0]
    def handover(u, m_):                                                       # batch 189: ticket u closed at the open of minute m_ (a market close pays 2 ticks)
        i_ = rth(u['sym'], u['date']).get(m_)
        if i_ is None: return None
        px = (O if u['sym'] == 'NQ' else OE)[i_] - u['side'] * 2 * c.SL[u['sym']]; g_ = u['side'] * (px - u['entry']) / u['risk_pts']
        HO[0] += 1; HO[1] += u.get('scale', 1.0) * (g_ - u['cost']); HO[2] += u.get('scale', 1.0) * (u['gross'] - u['cost']); return dict(u, exit_min=m_, exit=px, gross=g_, cut=1)
    if live:                                                                   # batch 116: The5ers' 'bulk trading' - how often several
        conc = collections.Counter()                                           # Nasdaq rule tickets are open at once; optional cap
        for d_, ts_ in byday.items():
            nq = sorted((t['entry_min'], t['exit_min']) for t in ts_ if t['sym'] == 'NQ'); kept_ = []
            mx = 0
            for a_, b_ in nq:
                mx = max(mx, 1 + sum(1 for x, y in kept_ if x <= a_ < y)); kept_.append((a_, b_))
            conc[mx] += 1
            if live.get('noopp'):                                              # batch 117: The5ers bans opposing positions on the same or
                keep, opened = [], []                                          # highly correlated instruments - a rule trade against an
                for t in sorted(ts_, key=lambda t: t['entry_min']):            # open Nasdaq/S&P rule ticket is skipped
                    clash = [k_ for k_, u in enumerate(keep) if u['entry_min'] <= t['entry_min'] < u['exit_min'] and u['side'] != t['side']]
                    if clash:
                        pr = live.get('prio')                                      # batch 139: the newcomer may win the clash - the open
                        win = pr == 'new' or (pr == 'ql' and t['strat'] == 'quantlab')   # tickets are closed at its entry minute's open
                        cut = []
                        if win:
                            for k_ in clash:
                                u = keep[k_]; i_ = rth(u['sym'], u['date']).get(t['entry_min'])
                                if i_ is None: cut = None; break
                                px = (O if u['sym'] == 'NQ' else OE)[i_] - u['side'] * 2 * c.SL[u['sym']]   # market close pays 2 ticks
                                cut.append((k_, dict(u, exit_min=t['entry_min'], gross=u['side'] * (px - u['entry']) / u['risk_pts'], cut=1)))
                        if not win or cut is None: oppgone[0] += 1; WHY[t.get('id0')] = 'opposite ticket open'; continue
                        for k_, u2 in cut: keep[k_] = u2; prioc[0] += 1
                    keep.append(t)
                byday[d_] = ts_ = keep
            if live.get('maxopen'):
                keep, opened = [], []
                nf_ = live.get('ntfirst')                                          # batch 189: a noise-trend signal takes the place of a weaker ticket (QuantLab first)
                for t in sorted(ts_, key=lambda t: t['entry_min']):
                    if nf_ and t['sym'] == 'NQ' and t['strat'] == 'noisetrend':
                        on_ = [k_ for k_, u in enumerate(keep) if u['sym'] == 'NQ' and u['entry_min'] <= t['entry_min'] < u['exit_min']]
                        ql_ = [k_ for k_ in on_ if keep[k_]['strat'] == 'quantlab']; k_ = None
                        if nf_ == 3 and ql_: k_ = ql_[0]
                        elif len(on_) >= live['maxopen']: k_ = min(on_, key=lambda q_: ('quantlab', 'atrband', 'expiry', 'noisetrend').index(keep[q_]['strat']))
                        cu_ = handover(keep[k_], t['entry_min']) if k_ is not None else None
                        if cu_ is not None: keep[k_] = cu_; opened = [(u['entry_min'], u['exit_min'], u['side']) for u in keep if u['sym'] == 'NQ']
                    if t['sym'] == 'NQ':
                        if sum(1 for x, y, _ in opened if x <= t['entry_min'] < y) >= live['maxopen']: WHY[t.get('id0')] = 'two tickets open'; continue
                        if live.get('maxlong') and t['side'] == 1 and sum(1 for x, y, sd in opened if sd == 1 and x <= t['entry_min'] < y) >= live['maxlong']: continue
                        opened.append((t['entry_min'], t['exit_min'], t['side']))
                    keep.append(t)
                byday[d_] = keep
        print(suffix, 'days by most Nasdaq rule tickets open at once:', dict(sorted(conc.items())))
        if live.get('expoall'):                                                # batch 165: the cap as the bot counts it - the core plus every open
            ex = collections.Counter(); slip = []                              # ticket (core left out while a short is on), shrunk to fit, skipped under a tenth
            for d_, ts_ in byday.items():
                kd = bisect.bisect_left(dl, d_); w0 = weight(V, vk, dl[kd - 1]) if kd > 0 else 1.0; rvm = min(1.5, max(0.5, 1.0 / max(w0, 1e-6))); keep = []; op_ = []
                for t in sorted(ts_, key=lambda t: t['entry_min']):
                    sc0 = t.get('scale', 1.0); nl = sc0 * live['expor'] * rvm * t['entry'] / t['risk_pts']; on_ = [o for o in op_ if o[0] <= t['entry_min'] < o[1]]
                    short = t['side'] == -1 or any(o[2] == -1 for o in on_); room = live['expoall'] - (0.0 if short else w0 * live['corex']) - sum(o[3] for o in on_); ex['n ' + t['strat']] += 1
                    if (live.get('ntfirst') or 0) >= 2 and t['strat'] == 'noisetrend' and nl > room:   # batch 189: no room under the cap - QuantLab's ticket goes
                        k_ = next((z for z, u in enumerate(keep) if u['strat'] == 'quantlab' and u['entry_min'] <= t['entry_min'] < u['exit_min']), None); cu_ = handover(keep[k_], t['entry_min']) if k_ is not None else None
                        if cu_ is not None: keep[k_] = cu_; room += op_[k_][3]; op_[k_] = (op_[k_][0], t['entry_min']) + tuple(op_[k_][2:])
                    if live.get('qlmax') and t['strat'] == 'quantlab': room = min(room, live['qlmax'])
                    if t.get('qlin'): room = min(room, live['qlin'])          # batch 205: inside the night, a smaller ticket
                    if live.get('tkmax'): room = min(room, live['tkmax'])           # batch 169: any rule's ticket
                    if nl > room:
                        if room <= 0 or room / nl < 0.1: ex['skipped ' + t['strat']] += 1; WHY[t.get('id0')] = 'cap'; continue
                        t = dict(t, scale=sc0 * room / nl); ex['shrunk ' + t['strat']] += 1; ex['share left ' + t['strat']] += room / nl; nl = room
                    op_.append((t['entry_min'], t['exit_min'], t['side'], nl)); keep.append(t)
                byday[d_] = keep; slip.append(max([0.0] + [sum(o[3] for o in op_ if o[0] <= q[0] < o[1]) + (0.0 if any(o[2] == -1 and o[0] <= q[0] < o[1] for o in op_) else w0 * live['corex']) for q in op_]))
            slip.sort(); pc = lambda q: round(slip[min(len(slip) - 1, int(q * len(slip)))], 2) if slip else 0
            rp_ = {k_: round(v_, 1) for k_, v_ in sorted(ex.items())}; rp_['exposure x: median / 95% / 99% / 99.5% / max'] = [pc(.5), pc(.95), pc(.99), pc(.995), round(slip[-1], 2) if slip else 0]
            if HO[0]: rp_['handed over: n / R at the hand-over / R if kept'] = [HO[0], round(HO[1], 1), round(HO[2], 1)]
            print(suffix, 'batch 165 cap', rp_, flush=True); json.dump(rp_, open(os.path.join(A, f"{os.environ.get('DIAG_TAG', 'batch165')}_cap_{c.DATA}{suffix}.json"), 'w'), indent=1)
        if live.get('dumptr'):
            g_ = lambda t: {k_: t.get(k_) for k_ in ('id0', 'strat', 'sym', 'date', 'side', 'entry_min', 'exit_min', 'entry', 'exit', 'stop', 'risk_pts', 'gross', 'cost', 'scale')}
            json.dump(dict(official=[g_(t) for t in official_], sim=[g_(t) for ts_ in byday.values() for t in ts_], w={d_: weight(V, vk, dl[k_ - 1]) for k_, d_ in enumerate(dl) if k_}, spread=SPREAD, why={k_: v_ for k_, v_ in WHY.items() if k_}), open(f'{TMP}/tr_{c.DATA}{suffix}.json', 'w'))
        if live.get('diagr'):                                                  # batch 141 diagnostic: changes no number
            dr = collections.defaultdict(lambda: dict(n=0, sumR=0.0, riskR=0.0))
            for d_, ts_ in byday.items():
                for t in ts_:
                    for k_ in (t['strat'], 'all'):
                        x_ = dr[k_]; x_['n'] += 1; x_['sumR'] += t['gross'] - t['cost']; x_['riskR'] += t.get('scale', 1.0) * (t['gross'] - t['cost'])
            out = {k_: dict(n=v['n'], meanR=round(v['sumR'] / max(1, v['n']), 4), sumR=round(v['sumR'], 1), riskR=round(v['riskR'], 1)) for k_, v in dr.items()}
            print(suffix, 'batch 141 per-rule', out, flush=True)
            if XK: out['exit_kinds'] = dict(XK)                               # batch 142
            json.dump(out, open(os.path.join(A, f"{os.environ.get('DIAG_TAG', 'batch141')}_diag_{c.DATA}{suffix}.json"), 'w'), indent=1)
        json.dump(dict(sorted(conc.items())), open(os.path.join(A, f'diag_concurrent_{c.DATA}{suffix}.json'), 'w'))
    if live: print(suffix, 'news windows: trades lost', newsgone[0], '| exposure cap: skipped', expogone[0], 'shrunk', expofit[0], '| same-bar missed', samegone[0], '| min-stop skipped', minstopgone[0], '| opposing skipped', oppgone[0], '| clash winners (open tickets cut)', prioc[0])
    PATH = []
    rows = []; maxh = 0; diag = collections.defaultdict(lambda: [0, 0.0, 0])          # batch 113 diagnostics: (strat, side, year) -> n, R, wins
    for k in range(1, len(dl)):
        d, p = dl[k], dl[k - 1]; w = weight(V, vk, p); cp = D[p]['c']; r = D[d]['c'] / cp - 1
        # the rules' running result (R) at each regular-session minute: open trades at the bar's worst price, closed ones realised
        bmin = collections.defaultdict(float); Rn = Rx = 0.0; nt = 0
        for t in byday.get(d, []):
            mp = rth(t['sym'], d); Hs, Ls = (H, L) if t['sym'] == 'NQ' else (HE, LE)
            x = SPREAD * t['entry'] / t['risk_pts'] * (openx if t['entry_min'] < 585 else 1.0)   # batch 102: openx = costlier spread before 9:45
            sc = t.get('scale', 1.0)                                                       # batch 107: shrunk to fit the exposure cap
            fin = (t['gross'] - t['cost'] - x) * sc; Rn += (t['gross'] - t['cost']) * sc; Rx += x * sc; nt += 1
            dg = diag[(t['strat'], t['side'], d[:4])]; dg[0] += 1; dg[1] += fin; dg[2] += fin > 0
            for m, i in mp.items():
                if m < t['entry_min']: continue
                if m >= t['exit_min']: bmin[m] += fin
                else: bmin[m] += sc * t['side'] * ((Ls[i] if t['side'] > 0 else Hs[i]) - t['entry']) / t['risk_pts']
        ext = []                                                               # batch 157: (index, the rules' result) after the cash close
        for m, i in (AFTER.get(d, ()) if any(t['exit_min'] >= 960 for t in byday.get(d, [])) else ()):
            v_ = 0.0
            for t in byday[d]:
                sc = t.get('scale', 1.0); fin = (t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']) * sc
                v_ += fin if m >= t['exit_min'] else sc * t['side'] * ((L[i] if t['side'] > 0 else H[i]) - t['entry']) / t['risk_pts']
            ext.append((i, v_))
        pts = []; gp = 0.0
        if d in sk['bad'] or p in sk['bad']:
            cr = 0.0; pts += [(0.0, v) for v in bmin.values()]
        elif d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15:
            o = D[d]['o']; cr = (D[d]['c'] - o) / cp
            pts += [((L[i] - o) / cp, bmin.get(mins[i], 0.0)) for i in D[d]['r']]
        else:
            cr = r; a, b = D[p]['r'][-1] + 1, D[d]['r'][-1] + 1; r0 = D[d]['r'][0]
            for i in range(a, b):
                pts.append((L[i] / cp - 1, bmin.get(mins[i], 0.0) if i >= r0 else 0.0))
                if T[i] - T[i - 1] > 1800: gp = min(gp, O[i] / cp - 1)
            pts += [(L[i] / cp - 1, v_) for i, v_ in ext]
        pts.append((cr, Rn - Rx)); hull = lower_hull(pts); maxh = max(maxh, len(hull))
        up = 1 if k < 200 else int(cp >= sum(D[x]['c'] for x in dl[k - 200:k]) / 200)     # batch 94: yesterday's close vs its 200-day average (incl. it)
        # batch 102: core held only overnight (bought at the close, sold at the 9:30 open): its return and joint worst path
        if d in sk['bad'] or p in sk['bad'] or d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15:
            on = 0.0; pts2 = [(0.0, v) for v in bmin.values()]
        else:
            on = D[d]['o'] / cp - 1; a, b = D[p]['r'][-1] + 1, D[d]['r'][-1] + 1; r0 = D[d]['r'][0]
            pts2 = [((L[i] / cp - 1, 0.0) if i < r0 else (on, bmin.get(mins[i], 0.0))) for i in range(a, b)]
        pts2.append((on, Rn - Rx)); hull2 = lower_hull(pts2)
        # batch 110: core-structure inputs - the VXN print behind w, its expanding median, the S&P's close-to-close return
        # and its worst point since the previous close, and the Nasdaq move inside short noise-band / ATR-band trades
        vi = bisect.bisect_left(vk, p) - 1; vx = V[vk[vi]] if vi >= 0 else 0.0
        if vi >= 0 and vi not in _EXPMED: _EXPMED[vi] = float(np.median([V[x] for x in vk[:vi + 1]]))
        em_ = _EXPMED.get(vi, 0.0)
        es_r = es_w = 0.0
        if _ES and not (d in sk['bad'] or p in sk['bad'] or d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15):
            ip, idd = _es_close_idx(p), _es_close_idx(d)
            if ip is not None and idd is not None and idd > ip:
                cE = _ES['C'][ip]; es_r = _ES['C'][idd] / cE - 1; es_w = min(0.0, float(min(_ES['L'][ip + 1:idd + 1])) / cE - 1)
        rem = rem_all = rest = 0.0
        if not (d in sk['bad'] or p in sk['bad'] or d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15):
            mp = rth('NQ', d)
            def _rem(ivs):
                out_, last = 0.0, -1
                for a_, b_ in sorted(ivs):
                    a_ = max(a_, last)
                    if b_ <= a_ or a_ not in mp or b_ not in mp: continue
                    out_ += (C[mp[b_]] - C[mp[a_]]) / cp; last = b_
                return out_
            sh = [(t['entry_min'], t['exit_min'], t['strat']) for t in byday.get(d, []) if t['sym'] == 'NQ' and t['side'] == -1]
            if live and live.get('ghost'): sh += [(a_, b_, 'ghost') for a_, b_ in live['ghost'].get(d, [])]   # batch 121 arm A
            if live and live.get('cdown') is not None and POS.get(d, 1.0) < live['cdown']: sh.append((live['cdowna'], live['cdownb'], 'down'))   # batch 222: the core steps out of the day when the open stands low in the night's range
            if live and live.get('cdownr') and random.Random(d).random() < live['cdownr']: sh.append((live['cdowna'], live['cdownb'], 'down'))   # batch 222's placebo: as many mornings, drawn by lot
            if live and live.get('esout'):                                     # batch 117: the core also steps aside during S&P shorts
                sh += [(t['entry_min'], t['exit_min'], 'es_' + t['strat']) for t in byday.get(d, []) if t['sym'] == 'ES' and t['side'] == -1]
            if AFTER: sh = [(a_, min(b_, 959), s_) for a_, b_, s_ in sh]          # batch 157: the core counts as back at the cash close
            if live and live.get('cb945'): sh = [(a_, max(b_, 585) if a_ < 585 else b_, s_) for a_, b_, s_ in sh]   # batch 127: core back no
                                                                               # earlier than 09:45 if it went out before (open spreads)
            rem = _rem([(a_, b_) for a_, b_, s_ in sh if s_ in ('noiseband', 'atrband')])
            rem_all = _rem([(a_, b_) for a_, b_, s_ in sh])                                   # batch 111: every Nasdaq short
            fs = [a_ for a_, b_, s_ in sh if s_ in ('noiseband', 'atrband') and a_ in mp]
            if fs and mp: rest = (C[mp[max(mp)]] - C[mp[min(fs)]]) / cp                       # batch 111: out from the first short to the close
        # batch 113 (Gemini audit): the joint worst path with the core really out during every Nasdaq short, and the cost of
        # taking the core out and back (a round-trip spread per block of shorts, 2x before 9:45)
        hull3, flip, es_rem = hull, 0.0, 0.0; segs = []
        if not (d in sk['bad'] or p in sk['bad'] or d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15):
            segs, last = [], -1
            for a_, b_, s_ in sorted(sh):
                a_ = max(a_, last)
                if b_ <= a_ or a_ not in mp or b_ not in mp: continue
                if segs and segs[-1][1] == a_: segs[-1] = (segs[-1][0], b_)
                else: segs.append((a_, b_)); flip += 2 * SPREAD * ((live or {}).get('flipx', 2.0) if a_ < 585 else 1.0)
                last = b_
            if segs:
                a, b = D[p]['r'][-1] + 1, D[d]['r'][-1] + 1; r0 = D[d]['r'][0]; pts3 = []
                for i in range(a, b):
                    m_ = mins[i] if i >= r0 else -1; ri = 0.0
                    for sa, sb in segs:
                        if sb <= m_: ri += (C[mp[sb]] - C[mp[sa]]) / cp
                        elif sa <= m_ < sb: ri += (L[i] - C[mp[sa]]) / cp
                    pts3.append((L[i] / cp - 1 - ri, bmin.get(mins[i], 0.0) if i >= r0 else 0.0))
                pts3 += [(L[i] / cp - 1 - rem_all, v_) for i, v_ in ext]
                pts3.append((cr - rem_all, Rn - Rx)); hull3 = lower_hull(pts3)
            if segs and _ES:                                                   # batch 115 holdout: the S&P's move inside the same Nasdaq-short blocks
                ea, eb = bisect.bisect_left(_ES['days'], d), bisect.bisect_right(_ES['days'], d)
                emap = {_ES['mins'][i]: i for i in range(ea, eb) if 570 <= _ES['mins'][i] < 960}; ipE = _es_close_idx(p)
                if ipE is not None:
                    for sa, sb in segs:
                        if sa in emap and sb in emap: es_rem += (_ES['C'][emap[sb]] - _ES['C'][emap[sa]]) / _ES['C'][ipE]
        if live and live.get('path'):                                              # batch 188: the day minute by minute - core and rules (R) at each bar's
            bad_ = d in sk['bad'] or p in sk['bad']; rol_ = d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15; g_ = np.full((390, 4), np.nan)   # worst price and at its open
            mpN = {mins[i]: i for i in D[d]['r']}
            for i in D[d]['r']:
                m_ = mins[i]
                if not 570 <= m_ < 960: continue
                rl_ = ro_ = 0.0
                if not (bad_ or rol_):
                    for sa, sb in segs:
                        if sb <= m_: v_ = (C[mpN[sb]] - C[mpN[sa]]) / cp; rl_ += v_; ro_ += v_
                        elif sa <= m_ < sb: rl_ += (L[i] - C[mpN[sa]]) / cp; ro_ += (O[i] - C[mpN[sa]]) / cp if m_ > sa else 0.0
                b0 = D[d]['o'] if rol_ else cp
                cl_, co_ = (0.0, 0.0) if bad_ else ((L[i] - b0) / cp - rl_, (O[i] - b0) / cp - ro_); vo = 0.0
                for t in byday.get(d, []):
                    if m_ < t['entry_min']: continue
                    i2 = i if t['sym'] == 'NQ' else rth('ES', d).get(m_)
                    if m_ > t['exit_min'] or i2 is None: vo += (t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']) * t.get('scale', 1.0)
                    else: vo += t.get('scale', 1.0) * t['side'] * ((O if t['sym'] == 'NQ' else OE)[i2] - t['entry']) / t['risk_pts']
                g_[m_ - 570] = (cl_, co_, bmin.get(m_, 0.0), vo)
            nl_ = 0.0 if bad_ or rol_ else min([0.0] + [L[i] / cp - 1 for i in range(D[p]['r'][-1] + 1, D[d]['r'][0])])
            PATH.append((d, g_, nl_, cr, Rn - Rx))
        # batch 119 (Gemini 6th): the race core's pre-FOMC leg (previous close -> 13:55, clear of the 13:58 news ban), and the day's
        # BEST point (regular session, minute closes, core out during shorts) - to flatten the minute a step's target is reached
        r_pf = 0.0; ok_ = not (d in sk['bad'] or p in sk['bad'] or d in sk['roll'] or p in sk['roll'] or abs(r) > 0.15)
        if ok_ and d in c.FOMC:
            i2 = [i for i in D[d]['r'] if mins[i] <= 834]
            if i2: r_pf = C[i2[-1]] / cp - 1
        up3 = [(cr - rem_all, Rn - Rx)]
        if ok_:
            for i in D[d]['r']:
                m_ = mins[i]; ri = 0.0
                for sa, sb in segs:
                    if sb <= m_: ri += (C[mp[sb]] - C[mp[sa]]) / cp
                    elif sa <= m_ < sb: ri += (C[i] - C[mp[sa]]) / cp
                up3.append((C[i] / cp - 1 - ri, bmin.get(m_, 0.0)))
            up3 += [(C[i] / cp - 1 - rem_all, v_) for i, v_ in ext]
        uh3 = [(-x, -y) for x, y in lower_hull([(-x, -y) for x, y in up3])]
        rows.append([d, round(w, 6), cr, gp, Rn, Rx, nt, hull, up, round(on, 7), hull2, vx, round(em_, 4), round(es_r, 7), round(es_w, 7), round(rem, 7), round(rem_all, 7), round(rest, 7), hull3, round(flip, 8), round(es_rem, 7), round(r_pf, 7), uh3])
    json.dump(dict(era=c.DATA, rows=rows, trades=kept, trades_all=len(tr)), open(f'{TMP}/days_{c.DATA}{suffix}.json', 'w'))
    if PATH: np.savez_compressed(f'{TMP}/path_{c.DATA}{suffix}.npz', d=np.array([x[0] for x in PATH]), g=np.array([x[1] for x in PATH], np.float32), nl=np.array([x[2] for x in PATH]), cr=np.array([x[3] for x in PATH]), R=np.array([x[4] for x in PATH]))   # stays in /tmp
    json.dump({f'{a}|{"long" if sd == 1 else "short"}|{y}': dict(n=v[0], R=round(v[1], 2), win=round(v[2] / max(1, v[0]), 3)) for (a, sd, y), v in sorted(diag.items())},
              open(os.path.join(A, f'diag_trades_{c.DATA}{suffix}.json'), 'w'), indent=0)
    print(c.DATA, suffix or '(all trades)', len(rows), rows[0][0], rows[-1][0], 'trades kept', kept, 'of', len(tr), 'max hull', maxh)


# ------------------------------------------------------------------ step 2: the simulator
def load(era, suffix=''):
    J = json.load(open(f'{TMP}/days_{era}{suffix}.json')); R = J['rows']
    f = lambda i: np.array([r[i] for r in R], float); Hm = max(len(r[7]) for r in R)
    HA = np.array([[v[0] for v in r[7]] + [r[7][-1][0]] * (Hm - len(r[7])) for r in R])
    HB = np.array([[v[1] for v in r[7]] + [r[7][-1][1]] * (Hm - len(r[7])) for r in R])
    up = np.array([r[8] if len(r) > 8 else 1 for r in R], float)
    out = dict(d=[r[0] for r in R], w=f(1), cr=f(2), gp=f(3), Rn=f(4), R=f(4) - f(5), n=f(6), HA=HA, HB=HB, up=up, trades=J['trades'])
    if all(len(r) > 15 for r in R):                                        # batch 110: core-structure inputs
        out.update(vxn=f(11), vxn_expmed=f(12), cr_es=f(13), es_worst=f(14), short_rem=f(15))
    if all(len(r) > 17 for r in R): out.update(short_rem_all=f(16), rest_rem=f(17))      # batch 111
    if all(len(r) > 19 for r in R):                                        # batch 113: flat-core hull and flip cost
        H3 = max(len(r[18]) for r in R)
        out['HA_fa'] = np.array([[v[0] for v in r[18]] + [r[18][-1][0]] * (H3 - len(r[18])) for r in R])
        out['HB_fa'] = np.array([[v[1] for v in r[18]] + [r[18][-1][1]] * (H3 - len(r[18])) for r in R]); out['flip_fa'] = f(19)
    if all(len(r) > 20 for r in R): out['es_rem'] = f(20)                  # batch 115
    if all(len(r) > 22 for r in R):                                        # batch 119: pre-FOMC leg, best-point hull
        out['r_pf'] = f(21); U = max(len(r[22]) for r in R)
        out['UA_fa'] = np.array([[v[0] for v in r[22]] + [r[22][-1][0]] * (U - len(r[22])) for r in R])
        out['UB_fa'] = np.array([[v[1] for v in r[22]] + [r[22][-1][1]] * (U - len(r[22])) for r in R])
    if all(len(r) > 10 for r in R):                                        # batch 102: overnight-only core
        H2 = max(len(r[10]) for r in R)
        out['on'] = f(9)
        out['OA'] = np.array([[v[0] for v in r[10]] + [r[10][-1][0]] * (H2 - len(r[10])) for r in R])
        out['OB'] = np.array([[v[1] for v in r[10]] + [r[10][-1][1]] * (H2 - len(r[10])) for r in R])
    return out

def boot_idx(n, N, TT, rng):
    """Stationary bootstrap of day indices: each step starts a new block with probability 1/BLOCK, otherwise the next day."""
    idx = np.empty((N, TT), np.int64); idx[:, 0] = rng.integers(0, n, N)
    new = rng.random((N, TT)) < 1.0 / BLOCK; jump = rng.integers(0, n, (N, TT))
    for t in range(1, TT): idx[:, t] = np.where(new[:, t], jump[:, t], (idx[:, t - 1] + 1) % n)
    return idx

def simulate(day, cfg, idx, valid=None):
    N, TT = idx.shape
    ph = np.ones(N, np.int64)                  # 1, 2 = challenge phases; 3 funded; 4 failed challenge; 5 funded stage over; 0 unfinished
    eq = np.ones(N); nd = np.zeros(N, np.int64); half = np.zeros(N, bool); streak = np.zeros(N, np.int64)
    t_fund = np.full(N, -1); fdays = np.zeros(N, np.int64); payout = np.zeros(N); paid = np.zeros(N, bool)
    kind = np.zeros(N, np.int64); fphase = np.zeros(N, np.int64); lost = np.zeros(N, bool); trunc = np.zeros(N, bool)
    for t in range(TT):
        if valid is not None:
            end = ~valid[:, t]
            ph[end & ((ph == 1) | (ph == 2))] = 0; m = end & (ph == 3); trunc |= m; ph[m] = 5
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; w = day['w'][j]; cr = day['cr'][j]; gp = day['gp'][j]; R = day['R'][j]
        size = np.where(half, 0.5, 1.0)
        if cfg.get('cushion'): size = size * np.clip((eq - 0.92) / 0.08, 0.25, 1.0)
        e = cfg['c'] * (1.0 if cfg.get('plain') else w) * size; kk = cfg['k'] / 100 * size
        carry = e * (MARKUP / 252 + SPREAD); ret = e * cr + kk * R - carry
        worst = np.minimum((e[:, None] * day['HA'][j] + kk[:, None] * day['HB'][j]).min(axis=1) - carry, ret)
        if 'stop' in cfg:
            hit = worst <= cfg['stop']; fill = np.minimum(e * gp - carry, cfg['stop'] - SLIP)
            ret = np.where(hit, fill, ret); worst = np.where(hit, fill, worst)
        bd = eq * worst < -DAILY; bm = eq * (1 + worst) < 1 - MAXLOSS; br = act & (bd | bm)
        kind[br] = np.where(bd[br], 1, 2); fphase[br] = ph[br]
        lost |= br & (ph == 3); ph[br & (ph == 3)] = 5; ph[br] = np.where(ph[br] == 5, 5, 4)
        ok = act & ~br
        eq = np.where(ok, eq * (1 + ret), eq); nd = np.where(ok, nd + 1, nd)
        streak = np.where(ok, np.where(ret < 0, streak + 1, 0), streak)
        if cfg.get('pause'): half = half | (ok & ((eq <= 0.95) | (streak >= 4)))
        f = ok & (ph == 3)
        fdays[f] += 1; pay = f & (fdays % 21 == 0) & (eq > 1.0)
        payout[pay] += SPLIT * (eq[pay] - 1); paid |= pay; eq[pay] = 1.0
        ph[f & (fdays >= T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + T1) & (nd >= MIN_DAYS); p2 = ok & (ph == 2) & (eq >= 1 + T2) & (nd >= MIN_DAYS)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2] = t + 1; rs = p1 | p2
        eq[rs] = 1.0; nd[rs] = 0; half[rs] = False; streak[rs] = 0
        if t + 1 == T_CH: ph[(ph == 1) | (ph == 2)] = 0
    fu = t_fund >= 0; fails = ph == 4; fee = FEE_EUR * EURUSD
    tf = t_fund[fu]
    out = dict(paths=int(N), funded_pct=round(100 * fu.mean(), 1), failed_phase1_pct=round(100 * (fails & (fphase == 1)).mean(), 1),
               failed_phase2_pct=round(100 * (fails & (fphase == 2)).mean(), 1), unfinished_pct=round(100 * (ph == 0).mean(), 1),
               funded_of_finished_pct=round(100 * fu.sum() / max(1, fu.sum() + fails.sum()), 1),
               failures_by_daily_limit_pct=round(100 * (fails & (kind == 1)).sum() / max(1, fails.sum()), 1),
               sessions_to_funded=dict(median=int(np.median(tf)), p25=int(np.percentile(tf, 25)), p75=int(np.percentile(tf, 75))) if fu.any() else None)
    if fu.any():
        out.update(funded_survive_12m_pct=round(100 * (fu & ~lost & ~trunc).sum() / fu.sum(), 1),
                   funded_any_payout_pct=round(100 * (fu & paid).sum() / fu.sum(), 1),
                   payout_per_funded_usd=round(float(SIZE * payout[fu].mean())))
    out['expected_usd_per_attempt'] = round(float(np.mean(SIZE * payout + np.where(paid, fee, 0.0)) - fee))
    out['fee_usd'] = round(fee)
    return out

def book_stats(day):
    r = day['w'] * day['cr'] + 0.005 * day['Rn']                     # the main book at 0.5%, futures costs only, no interest
    eq = np.cumprod(1 + r); pk = np.maximum.accumulate(eq)
    return dict(days=len(r), first=day['d'][0], last=day['d'][-1], cagr_pct=round(100 * (eq[-1] ** (252 / len(r)) - 1), 1),
                sharpe=round(float(r.mean() / r.std() * math.sqrt(252)), 2), worst_drop_pct=round(float(100 * (eq / pk - 1).min()), 1),
                rules_trades=day['trades'], days_worst_below_minus5pct_main_book=int(((day['w'][:, None] * day['HA'] + 0.005 * day['HB']).min(axis=1) < -0.05).sum()))

def sim():
    rng = np.random.default_rng(20261207); out = dict(prereg='analysis/CHALLENGE_PREREG.md', configs=CONFIGS, eras={})
    for era in ERAS:
        f = f'{TMP}/days_{era}.json'
        if not os.path.exists(f): out['eras'][era] = 'missing'; continue
        day = load(era); n = len(day['cr']); TT = T_CH + T_FUND
        bi = boot_idx(n, N_BOOT, TT, rng)
        st = np.arange(n); hi = st[:, None] + np.arange(TT)[None, :]; hv = hi < n; hi = np.minimum(hi, n - 1)
        E = dict(book_check=book_stats(day), results={})
        muR = float(day['R'].sum() / max(1.0, day['n'].sum())); mucr = float(day['cr'].mean())
        dh = dict(day, R=day['R'] - 0.5 * muR * day['n'], cr=day['cr'] - 0.5 * mucr, HA=day['HA'] - 0.5 * mucr,
                  HB=day['HB'] - 0.5 * muR * day['n'][:, None])           # the backtest's average edge halved, rules and core
        E['haircut'] = dict(rules_R_per_trade=round(muR, 3), core_daily_pct=round(100 * mucr, 4))
        for name, cfg in CONFIGS.items():
            E['results'][name] = dict(madeup=simulate(day, cfg, bi), real_starts=simulate(day, cfg, hi, hv), madeup_half_edge=simulate(dh, cfg, bi))
            m = E['results'][name]['madeup']
            print(era, name, 'funded', m['funded_pct'], 'EV', m['expected_usd_per_attempt'], flush=True)
        out['eras'][era] = E
    ok = []
    for name in CONFIGS:
        ev = [out['eras'][e]['results'][name]['madeup']['expected_usd_per_attempt'] for e in ERAS if isinstance(out['eras'][e], dict)]
        if len(ev) == len(ERAS) and min(ev) > 0: ok.append((min(ev), name))
    out['verdict'] = (f"Worth paying for: {', '.join(n for _, n in sorted(ok, reverse=True))}; best worse-era value: {max(ok)[1]}"
                      if ok else 'Not yet: no sizing clears the bar')
    if ok:
        b = max(ok)[1]; hv = [out['eras'][e]['results'][b]['madeup_half_edge']['expected_usd_per_attempt'] for e in ERAS]
        out['verdict'] += (' (still positive with half the backtest edge)' if min(hv) > 0 else ' (fragile: negative if the edge is half the backtest\'s)')
    json.dump(out, open(os.path.join(A, 'challenge.json'), 'w'), indent=1)
    write_md(out); print(out['verdict'])

def write_md(o):
    L = ['# Prop challenge simulator (FTMO 2-Step $50K): results', '', f"Rules: `{o['prereg']}` (committed before this ran).", '',
         f"**Verdict: {o['verdict']}**", '']
    for era, E in o['eras'].items():
        if not isinstance(E, dict): L += [f'## {era}: {E}', '']; continue
        b = E['book_check']
        L += [f"## {era} ({b['first']} to {b['last']})", '',
              f"Book check (main book at 0.5%, futures costs, no interest): CAGR {b['cagr_pct']}%, Sharpe {b['sharpe']}, worst drop {b['worst_drop_pct']}%, "
              f"{b['rules_trades']} rules trades, {b['days_worst_below_minus5pct_main_book']} days the main book's worst point was below -5%.", '',
              '| Sizing | Funded (made-up) | Funded (real starts, of finished) | Failed P1 / P2 | Daily-limit share | Sessions to funded (median, middle half) | 12-month survival | Payout per funded | $ per EUR 345 attempt | Same, half the edge |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for name, R in E['results'].items():
            m, h, hf = R['madeup'], R['real_starts'], R['madeup_half_edge']
            s = m['sessions_to_funded']
            L.append(f"| {name} | {m['funded_pct']}% | {h['funded_of_finished_pct']}% | {m['failed_phase1_pct']}% / {m['failed_phase2_pct']}% | "
                     f"{m['failures_by_daily_limit_pct']}% | {s['median'] if s else '-'} ({s['p25'] if s else '-'}-{s['p75'] if s else '-'}) | "
                     f"{m.get('funded_survive_12m_pct', '-')}% | ${m.get('payout_per_funded_usd', 0):,} | ${m['expected_usd_per_attempt']:,} | ${hf['expected_usd_per_attempt']:,} ({hf['funded_pct']}% funded) |")
        L.append('')
    L += ["The day's worst point uses 1-minute bars: the core's low (overnight included) plus each rules trade at its bar's worst price."]
    open(os.path.join(A, 'CHALLENGE_RESULTS.md'), 'w').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    dict(build=build, sim=sim)[sys.argv[1]]()
