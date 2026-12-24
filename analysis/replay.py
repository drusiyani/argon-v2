"""Batch 181, a software check and no strategy test: the live bot's OWN order code (prop/rules.py: reconcile, core_out, core_sync, close_rules) driven minute by
minute through every day of an era with a fake broker, against the trades of the simulator. Every ticket must be taken or skipped by both, at the same size and
for (nearly) the same result; what differs is listed by reason. Prices stay on the runner, only counts and averages are saved.
CHAL_VARIANTS must hold a variant 'rp' with dumptr=1. python analysis/replay.py (ARGON_DATA = era) | combine"""
import os, sys, json, collections, statistics as S
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); K = float(os.environ.get('RP_K', .009)); EQ = 5000.0; CORE = float(os.environ.get('RP_CORE', 1.0)); KW = {'ql_max': float(os.environ['RP_QL'])} if 'RP_QL' in os.environ else {}   # RP_QL, RP_CORE: another stage's settings
NIGHT = os.environ.get('RP_NIGHT') == '1'; PHASE = os.environ.get('RP_PHASE', 'step1')   # batches 204-206: the bot asks for the overnight range itself (rules.py night_fetch / ql_limit), from the futures' own bars

class Broker:
    """cTrader's part: fills at bid / ask (plus the simulator's 2 ticks of entry slippage), server-side stops, hedged positions."""
    def __init__(self, spread, ticks): self.spread, self.ticks = spread, ticks; self.pos = {}; self.n = 0; self.px = {}; self.deals = []; self.m = 0; self.last_fill = None
    def positions(self): return [dict(p) for p in self.pos.values()]
    def quote(self, sid): h = .5 * self.spread * self.px[sid]; return self.px[sid] - h, self.px[sid] + h
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        b, a = self.quote(sid); sg = 1 if side == 'BUY' else -1; px = a if sg == 1 else b; sl = px - sg * rel_stop / 1e5 if rel_stop else None; self.n += 1
        self.pos[self.n] = dict(id=self.n, symbol=sid, volume=vol, side=side, label=label, comment=comment, price=px, sl=sl, slip=sg * 2 * self.ticks[sid] if label == 'argon-rule' else 0.0, at=self.m); return dict(type='ORDER_FILLED', position=self.n, fill=px)
    def out(self, pid, px, why):
        p = self.pos.pop(pid); sg = 1 if p['side'] == 'BUY' else -1; self.deals.append(dict(p, exit=px, why=why, out=self.m, pnl=(px - p['price'] - p['slip']) * sg * p['volume'] / 100)); self.last_fill = px
    def close_position(self, pid, vol): b, a = self.quote(self.pos[pid]['symbol']); self.out(pid, b if self.pos[pid]['side'] == 'BUY' else a, 'market'); return 'ORDER_FILLED'
    def set_stop(self, pid, px): self.pos[pid]['sl'] = px; return 'ORDER_REPLACED'
    def bar(self, sid, o, h, l):
        """The minute's bar against the server stops, triggered on the mid price like the simulator's, one tick worse, half a spread paid."""
        for pid, p in list(self.pos.items()):
            if p['symbol'] != sid or p['sl'] is None or p['label'] != 'argon-rule': continue
            hs = .5 * self.spread * o; sg = 1 if p['side'] == 'BUY' else -1
            if (l <= p['sl']) if sg == 1 else (h >= p['sl']): self.out(pid, (min(p['sl'], o) if sg == 1 else max(p['sl'], o)) - sg * (self.ticks[sid] + hs), 'stop')

def kinds(both, live, sim, df):
    """Result difference (live - simulator) by how the ticket ended: live way out, minutes after the simulator's, simulator's own way out."""
    out = collections.defaultdict(list)
    for i, x in zip(both, df):
        t = sim[i]; k = live[i]['out'] - t['exit_min']; own = 'stop' if t['gross'] < -.9 else 'rule'; out[f"bot {live[i]['why']}, {'same minute' if k == 0 else 'next minute' if k == 1 else 'later' if k > 1 else 'earlier'}, simulator {own}"].append(x)
    return out

def main():
    sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), os.path.join(ROOT, 'mirror'), os.path.join(ROOT, 'prop'), A]
    import common as c, challenge as ch
    import rules as R, bot as B
    J = json.load(open(f"{ch.TMP}/tr_{c.DATA}_{os.environ.get('RP_VAR', 'rp')}.json")); first = os.environ.get('RP_FIRST', '2015-09-01' if c.DATA == 'lockbox2010' else '2000'); R.event = lambda rec: None; B.save_state = lambda s: None
    bars = {}
    for sid, s in ((1, 'NQ'), (5, 'ES')):
        T, O, H, L, C, n, mins, days, wd = c.prep(s); x = collections.defaultdict(dict)
        for i in range(n):
            if 570 <= mins[i] < 960: x[days[i]][mins[i]] = (O[i], H[i], L[i], C[i])
        bars[sid] = x
    by = collections.defaultdict(list); sim = {t['id0']: t for t in J['sim'] if t['date'] >= first}
    for t in J['official']:
        if t['date'] >= first: by[t['date']].append(t)
    syms = {'NQ': dict(name='NAS100', id=1), 'ES': dict(name='SP500', id=5)}; si = {i: dict(digits=2, lot=100, min_vol=1, step=1, max_vol=10**7) for i in (1, 5)}; info = dict(feeds={'NQ': dict(offset=0.0), 'ES': dict(offset=0.0)}, last_min=0)
    live = {}; reasons = collections.Counter(); order = []; bwhy = {}
    if NIGHT:
        import bisect, datetime as dt
        T, O, H, L, C, n = c.prep('NQ')[:6]; ts = [int(x) for x in T]; outs = collections.Counter()
        class Feed:
            def trendbars(self, sid, a, b): i, j = bisect.bisect_left(ts, a // 1000), bisect.bisect_right(ts, b // 1000); return [(ts[k], O[k], H[k], L[k], C[k]) for k in range(i, j)]
            def close(self): pass
    for d in sorted(by):
        nq = bars[1].get(d); es = bars[5].get(d, {})
        if not nq or 571 not in nq: reasons['day without bars'] += 1; continue
        if d not in J['w']: reasons['short day: the bot does not run'] += 1; continue   # half days: rules.loop() returns at once, the simulator has no such day either
        ks = sorted(x for x in bars[1] if x < d); prev = bars[1][ks[-1]]; pc = prev[max(prev)][3]; w = J['w'].get(d, 1.0); rk = K * R.vxn_mult(w); f = Broker(J['spread'], {1: c.SL['NQ'], 5: c.SL['ES']}); f.px = {1: pc, 5: 1.0}; st = dict(date=d, trades={}, carried=[])
        f.market(1, 'BUY', int(round(CORE * w * EQ / pc * 100)), label='argon-core'); f.pos[1]['price'] = pc; tr = []
        for t in sorted(by[d], key=lambda t: t['entry_min']): tr.append(dict(id=t['id0'], strategy=t['strat'], sym=t['sym'], side=t['side'], entry_min=t['entry_min'], exit_min=t['exit_min'], entry=t['entry'], stop=t['stop'], risk_pts=t['risk_pts'], exit=t['exit'] if t['exit'] is not None else t['entry']))
        if NIGHT: day_ = dt.date.fromisoformat(d)
        for m in range(571, 957):
            f.m = m
            if m == 956:                                                         # 15:56: the bot closes every rule ticket
                f.px = {1: nq[max(nq)][3], 5: es[max(es)][3] if es else 1.0}; R.close_rules(f, st, m, 'end of day (15:56)'); break
            if m not in nq: continue
            for sid, x in ((1, nq), (5, es)):
                if m in x: f.px[sid] = x[m][0] + .1 * (x[m + 1][0] - x[m][0]) if m + 1 in x else x[m][0]
            vis = [dict(t, state='closed' if t['exit_min'] < m else 'open') for t in tr if t['entry_min'] <= m]
            if NIGHT and m <= 575: R.night_fetch(Feed, st, {'US100': 1}, day_); R._BARS.clear(); R.ct_bars(Feed, {'US100': 1}, 'US100', day_, R.night_bounds(day_)[1] + 60 * (m - 570))   # what the broker would show at this minute
            if vis or st.get('core_off'): R.reconcile(f, vis, st, m, info, EQ, rk, syms, si, True, **(R.ql_limit(st, vis, day_, PHASE) if NIGHT else KW))
            for sid, x in ((1, nq), (5, es)):
                if m in x: f.bar(sid, x[m][0], x[m][1], x[m][2])
        dl = {x['comment']: x for x in f.deals if x['label'] == 'argon-rule'}
        for t in by[d]:
            v = st['trades'].get(t['id0']) or {}; x = dl.get(t['id0'])
            live[t['id0']] = dict(R=x['pnl'] / (rk * EQ), at=x['at'], out=x['out'], why=x['why'], size=x['volume'] / 100 * t['risk_pts'] / (rk * EQ), x=x['volume'] / 100 * x['price'] / EQ) if x else None
            if not x: reasons['bot: ' + (v.get('reason') or v.get('status') or 'never seen').split(' (')[0].replace(str(v.get('id')), '')[:60]] += 1
            bwhy[t['id0']] = (v.get('reason') or v.get('status') or 'never seen').split(' (')[0][:40]
        if any(p['label'] == 'argon-rule' for p in f.pos.values()): reasons['LEFT OPEN OVERNIGHT'] += 1
        core = [p for p in f.pos.values() if p['label'] == 'argon-core']
        if len(core) != 1 and not st.get('core_off'): reasons['core missing or double at the close'] += 1
        if NIGHT: outs[str((st.get('night') or {}).get('out'))] += 1
        order.append(d)
    out = dict(days=len(order), official=sum(len(by[d]) for d in order)); per = {}
    if NIGHT: out['QuantLab day: did the open break the night?'] = dict(outs)
    for s in sorted({t['strat'] for ts in by.values() for t in ts}):
        ids = [t['id0'] for d in order for t in by[d] if t['strat'] == s]; q = lambda i: (sim[i]['gross'] - J['spread'] * sim[i]['entry'] / sim[i]['risk_pts']) * (sim[i]['scale'] or 1.0); sc = lambda i: sim[i]['scale'] or 1.0
        both = [i for i in ids if i in sim and live[i]]; os_ = [i for i in ids if i in sim and not live[i]]; ol = [i for i in ids if i not in sim and live[i]]; df = [live[i]['R'] - q(i) for i in both]; ds = [live[i]['size'] - sc(i) for i in both]
        per[s] = dict(official=len(ids), both=len(both), only_sim=len(os_), only_live=len(ol), neither=len(ids) - len(both) - len(os_) - len(ol), simR=round(sum(map(q, both)), 1), liveR=round(sum(live[i]['R'] for i in both), 1), mean_diff=round(S.mean(df), 4) if df else None,
                      median_abs_diff=round(S.median(map(abs, df)), 4) if df else None, over_0_25R=sum(abs(x) > .25 for x in df), size_diff_mean=round(S.mean(ds), 4) if ds else None, size_off_5pct=sum(abs(x) > .05 for x in ds), only_simR=round(sum(map(q, os_)), 1), only_liveR=round(sum(live[i]['R'] for i in ol), 1),
                      only_live_why=dict(collections.Counter(J['why'].get(i, '?') for i in ol)), only_sim_why=dict(collections.Counter(bwhy.get(i, '?') for i in os_)),
                      diff_by_exit={str(k): dict(n=len(v), mean=round(S.mean(v), 4), big=sum(abs(x) > .25 for x in v)) for k, v in kinds(both, live, sim, df).items()},
                      other_minute=sum(live[i]['at'] != sim[i]['entry_min'] for i in both), exits=dict(collections.Counter((live[i]['why'], 'same' if live[i]['out'] == sim[i]['exit_min'] else 'next' if live[i]['out'] == sim[i]['exit_min'] + 1 else 'other').__str__() for i in both)))
    day = collections.defaultdict(lambda: [0.0, 0.0])
    for i, t in sim.items(): day[t['date']][0] += (t['gross'] - J['spread'] * t['entry'] / t['risk_pts']) * (t['scale'] or 1.0)
    for i, v in live.items():
        if v: day[i.split('|')[2]][1] += v['R']
    a, b_ = zip(*[day[d] for d in order]); ma, mb = S.mean(a), S.mean(b_); cv = sum((x - ma) * (y - mb) for x, y in zip(a, b_)); r = cv / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b_)) ** .5
    out.update(day_correlation=round(r, 4), day_R_sim=round(sum(a), 1), day_R_live=round(sum(b_), 1), days_off_by_more_than_0_5R=sum(abs(x - y) > .5 for x, y in zip(a, b_)), reasons=dict(reasons.most_common()), rules=per)
    json.dump(out, open(f'{A}/replay_{c.DATA}{os.environ.get("RP_TAG", "")}.json', 'w'), indent=1); print(json.dumps(out, indent=1)); print('SHORT', c.DATA, os.environ.get('RP_TAG', ''), {k: out[k] for k in ('days', 'official', 'day_correlation', 'day_R_sim', 'day_R_live')}, {k: v for k, v in out['reasons'].items() if v > 2}, flush=True)
    for r_, v in per.items(): print('SHORT  ', r_, {k: v[k] for k in ('official', 'both', 'only_sim', 'only_live', 'neither', 'simR', 'liveR', 'mean_diff', 'size_off_5pct', 'only_live_why', 'only_sim_why')}, f"same decision {100 * (v['both'] + v['neither']) / max(1, v['official']):.1f}%")
if __name__ == '__main__': main()
