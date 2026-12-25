"""Batch 106: sprint fixes and aligned sizes (rules: analysis/BATCH106_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch101 as b1, batch103 as b3
H = b.H
def cfg(fc, fk): return H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=fc, k=fk, s=0, t=0, p=0))
BASE = dict(b1.N_OPT, pd=0.005, lq=1, fund_x=1.0)
def V(**kw): return dict(BASE, **kw)
SP = dict(kx1=2.0, kx2=2.0, brake_funded_only=1)
F0, FA, FM = cfg(.75, .375), cfg(.75, .75), cfg(.75, .5)
CANDS = [('current', F0, V()),
         ('sprint', F0, V(**SP)), ('sprint+T', F0, V(throttle=1, **SP)), ('sprint+B', F0, V(kx1=2.0, kx2=2.0)),
         ('sprint+S1', F0, V(kx1=2.0, brake_funded_only=1)), ('sprint+G3', F0, V(guard_level=0.03, **SP)),
         ('sprint+T+G3', F0, V(throttle=1, guard_level=0.03, **SP)), ('sprint+T+S1', F0, V(throttle=1, kx1=2.0, brake_funded_only=1)),
         ('sprint+T A', FA, V(throttle=1, **SP)), ('sprint+T+S1 A', FA, V(throttle=1, kx1=2.0, brake_funded_only=1)),
         ('mid', FM, V(kx1=1.5, kx2=1.5)), ('mid+T', FM, V(throttle=1, kx1=1.5, kx2=1.5)), ('mid A', FA, V(kx1=1.5, kx2=1.5))]
def gap(cfg_, o): return round(0.5 * o.get('kx1', 1.0) / cfg_['fund']['k'], 2)

def campaign(day, cfg, idx, opt, retry=True):
    import challenge as ch
    N, TT = idx.shape; fu = cfg['fund']; T1, T2 = b.T1, b.T2; pdm = opt.get('pd'); GL = opt.get('guard_level', b.GUARD)
    ph = np.ones(N, np.int64); eq = np.ones(N); prof = np.zeros(N, np.int64); macc = np.ones(N); cum = np.zeros(N)
    ewv = np.full(N, opt.get('volt', 0.01) ** 2); nacc = np.ones(N); fails = np.zeros(N, np.int64)
    t_fund = np.full(N, -1); t_pay = np.full(N, -1); fdays = np.zeros(N, np.int64); paid = np.zeros(N); npay = np.zeros(N, np.int64); lost = np.zeros(N, bool)
    fage = np.zeros(N)                                                                 # batch 134: funded days of the current account
    hlt = np.zeros(N, bool); idl = np.zeros(N, np.int64)                                # batch 185: core out for a day after a day stop; days lost between accounts / steps
    RB = [0, 0]                                                                        # batch 187: days a core loss was booked / all days
    CL = [0] * 5                                                                       # batch 182: account-days with a carried core loss over 1% / 2%, day stops then / in all
    RZ = [0.0] * 6; eprev = np.zeros(N); ptim = np.zeros(N, np.int64); cturn = opt.get('cturn'); sfx = opt.get('scale_fix')
    nb = opt.get('nobook'); cu = np.zeros(N)                                      # batch 117: no core booking - core profit is unrealized
    wp = opt.get('wp'); wpd = np.zeros(N, np.int64); wsum = np.zeros(N); wmax = np.zeros(N); wref = np.ones(N)   # batch 166: the Winter Plan's payouts
    rec = opt.get('rec'); RL = []                                                 # leaks.py: every account-day as it was (changes no number)
    if rec is not None: rec.append(RL)
    if opt.get('start'): eq[:] = opt['start']['eq']; prof[:] = opt['start']['prof']; cu[:] = opt['start'].get('cu', 0.0)   # now_look.py: the first account as it stands today (balance = eq - cu)
    dg = opt.get('dg'); DG = np.zeros(6)                                              # batch 188: (how the day stop fires, level, slippage); account-days, stops, accounts lost by the day's 5%, of these no stop seen, sum of the stops' results, lost at the server's midnight
    two = opt.get('two')                                                          # batch 165: the funded stage has its own day records (R2, HA_fa2, ...)
    rn = opt.get('renew'); T_END = TT if rn else b1.T_CAMP; nref = np.zeros(N); fday_all = 0; npay_all = 0   # batch 160: a lost funded account is replaced too, to the horizon
    for t in range(TT):
        act = (ph == 1) | (ph == 2) | (ph == 3)
        if not act.any(): break
        j = idx[:, t]; f3 = ph == 3
        pick = lambda key: np.where(f3, fu[key], cfg[key]).astype(float)
        m = np.ones(N)
        if opt.get('throttle'): m *= np.clip(0.25 + 0.75 * (eq - (1 - b.MAXLOSS)) / b.MAXLOSS, 0.25, 1.0)
        if opt.get('ft'): m *= np.where(f3, np.clip(0.25 + 0.75 * (eq - (1 - b.MAXLOSS)) / b.MAXLOSS, 0.25, 1.0), 1.0)   # batch 108: funded-only throttle
        cu_ = opt.get('cush')                                                          # batch 211: everything sized with the cushion: (slope below the start, slope above it, least, most, 'all' | 's' steps | 'f' funded)
        if cu_: cm_ = np.clip(1.0 + np.where(eq < 1, cu_[0], cu_[1]) * (eq - 1.0) / b.MAXLOSS, cu_[2], cu_[3]); m *= cm_ if cu_[4] == 'all' else np.where(f3 if cu_[4] == 'f' else ~f3, cm_, 1.0)
        if opt.get('sz'): m *= np.where(f3, opt['sz'][1], opt['sz'][0])                  # batch 225: everything at a fixed share of its size (steps, funded)
        la = opt.get('lock_at', 0.75)
        lc = ((ph == 1) & (eq >= 1 + la * T1)) | ((ph == 2) & (eq >= 1 + la * T2))
        if opt.get('lq'): lc &= prof >= b.MIN_PROF
        if opt.get('near_taper'):                                                      # batch 135 (Gemini): instead of the lock-in cliff,
            tg = np.where(ph == 1, T1, T2); rem = (1.0 + tg + 0.0005) - eq                # shrink linearly inside the last 2.5% once the
            m *= np.where(((ph == 1) | (ph == 2)) & (prof >= b.MIN_PROF) & (rem < 0.025), np.clip(rem / 0.025, 0.45, 1.0), 1.0)   # 3 days are in
        else: m *= np.where(lc, opt.get('lock_x', 0.3), 1.0)
        m *= np.where(ph == 2, opt['step2'], 1.0)
        fl_ = opt.get('flv'); u2 = f3                                                    # batch 180: funded size by account level and room above the floor:
        if fl_:                                                                          # (start multiple, exponent on the account multiple, 1 = shrink near the floor)
            fm = fl_[0] * macc ** (-fl_[1]) * (np.clip(.4 + .6 * (eq - .9) / .1, .4, 1.2) if fl_[2] else 1.0); m *= np.where(f3, fm, 1.0); u2 = f3 & (fm < (fl_[3] if len(fl_) > 3 else 1.15))   # near steps size: their day records
        m_nb = m.copy()                                                                  # batch 127: size before the vol brake
        br_ = np.clip(opt['volt'] / np.sqrt(ewv), 0.5, 1.0)
        if opt.get('volt_f'): br_ = np.where(f3, np.clip(opt['volt_f'] / np.sqrt(ewv), 0.5, 1.0), br_)   # batch 114: funded brake target
        if opt.get('brake_funded_only') and opt.get('dd98'):                           # batch 135 (Gemini): Steps brake only while under 98%
            m *= np.where(f3 | (eq < 0.98), br_, 1.0)
        else: m *= np.where(f3, br_, 1.0) if opt.get('brake_funded_only') else br_
        po = opt.get('pol')                                                             # batch 221: core and ticket multipliers from a table (stage, three good days in or not, equity)
        if po:                                                                          # in place of lock-in, step 2 and cushion; the vol brake stays on top
            st_ = np.clip(ph, 1, 3) - 1; g3_ = prof >= b.MIN_PROF; mcp = np.ones(N); m_nb = np.ones(N); bb_ = np.where(f3, br_, 1.0) if opt.get('brake_funded_only') else br_
            for a_ in range(3):
                for n_ in (0, 1):
                    z_ = (st_ == a_) & (g3_ == bool(n_)); mcp[z_] = np.interp(eq[z_], po['x'], po['mc'][a_][n_]); m_nb[z_] = np.interp(eq[z_], po['x'], po['mr'][a_][n_])
            m = m_nb * bb_
        kx = np.where(ph == 1, opt.get('kx1', 1.0), np.where(ph == 2, opt.get('kx2', 1.0), 1.0))
        e = (mcp * bb_ if po else m) * pick('c') * day[opt.get('wc', 'w')][j]                              # batch 110: optional other core weight
        if opt.get('corelow'): e = e * np.where(day[opt['corelow'][0]][j] > 0, 1.0, opt['corelow'][1])   # batch 224: the core at x times its size while yesterday's close is below its own average
        rv = np.clip(1.0 / np.maximum(day[opt.get('rvw', 'w')][j], 1e-6), *opt['rules_vxn'])   # batch 131: rvw = weight from another VXN print
        if opt.get('rvabs'): rv = np.clip(day['vxn'][j] / opt['rvabs'][0], *opt['rvabs'][1:])   # batch 119: absolute VXN level, not vs its median
        kk = m * kx * rv * pick('k') / 100
        if opt.get('kdiv'): kk = kk * np.where(f3, opt['kdiv'][1], opt['kdiv'][0])     # batch 211: day records built for bigger tickets than the ones sized here
        x2 = opt.get('x2')                                                             # batch 122: a second, non-Nasdaq sleeve (key, risk % step1/
        kg = (m_nb if opt.get('got_free') else m) * np.where(f3, x2[3], np.where(ph == 2, x2[2], x2[1])) / 100 if x2 else 0.0   # step2/funded): own size, no VXN
        if opt.get('taper'):                                                           # batch 134 (Dru): once funded, slide from Step 1's
            sg = np.where(f3, np.clip(1.0 - fage / opt['taper'], 0.0, 1.0), 0.0)       # sizing to the funded sizing over taper funded days
            bs = np.ones(N) if opt.get('brake_funded_only') else np.clip(opt['volt'] / np.sqrt(ewv), 0.5, 1.0)
            bfz = np.clip(opt.get('volt_f', opt['volt']) / np.sqrt(ewv), 0.5, 1.0)
            wj = day[opt.get('wc', 'w')][j]
            e = np.where(f3, m_nb * (sg * cfg['c'] * bs + (1 - sg) * fu['c'] * bfz) * wj, e)
            kk = np.where(f3, m_nb * rv * (sg * cfg['k'] * opt.get('kx1', 1.0) * bs + (1 - sg) * fu['k'] * bfz) / 100, kk)
            if x2: kg = np.where(f3, (m_nb if opt.get('got_free') else m_nb * bfz) * (sg * x2[1] + (1 - sg) * x2[3]) / 100, kg)
                                                                                       # scaling (got_free, b127: no Nasdaq vol brake either)
        if opt.get('halt'): e = np.where(hlt, 0.0, e)                                    # batch 185: the bot only buys the core back at the next day's 15:56
        if opt.get('idle'): wt_ = idl > 0; e = np.where(wt_, 0.0, e); kk = np.where(wt_, 0.0, kk); kg = np.where(wt_, 0.0, kg) if x2 else kg; idl = np.maximum(idl - 1, 0)
        rg = kg * day[x2[0]][j] if x2 else 0.0; wg = kg * day['w_' + x2[0][2:]][j] if x2 else 0.0
        if x2 and opt.get('gcouple'):                                                  # batch 126: a Gotobi loss earlier in the same server
            kk = kk * np.where(rg < 0, np.clip((0.04 + rg) / 0.04, 0.5, 1.0), 1.0)      # day shrinks the US rule risk (Gemini 10th)
        carry = e * (b.MARKUP / 252) + 0.5 * ch.SPREAD * np.abs(e - eprev) if cturn else e * (b.MARKUP / 252 + ch.SPREAD)   # batch 115: spread on what is traded
        crj = day['cr'][j] + (day[opt['dcr']][j] if opt.get('dcr') else 0.0)          # batch 110: core return change (S&P blend, flat-in-shorts)
        HAj = day['HA'][j] + (opt.get('es', 0.0) * (day['es_worst'][j][:, None] - day['HA'][j]) if opt.get('es') else 0.0)
        HBj = day['HB'][j]
        if opt.get('hull') == 'fa': HAj, HBj = day['HA_fa'][j], day['HB_fa'][j]          # batch 113: core really out during shorts
        Rj = np.where(u2, day['R2'][j], day['R'][j]) if two else day['R'][j]
        if two: HAj, HBj = np.where(u2[:, None], day['HA_fa2'][j], HAj), np.where(u2[:, None], day['HB_fa2'][j], HBj)
        if opt.get('hscale'): HAj = HAj * day[opt['hscale']][j][:, None]                 # batch 119: extra core legs widen the worst point
        ret = e * crj + kk * Rj + rg - carry
        rflag = act & (prof < b.MIN_PROF) & (eq * ret >= 0.0048) if (cturn and not nb) else None   # batch 115: book the core only on days that make
        if rflag is not None: ret = ret - ch.SPREAD * e * rflag                                   # a profitable day still needed (round-trip spread)
        if nb: cut = np.where(eprev > 0, np.clip(1.0 - e / np.maximum(eprev, 1e-12), 0.0, 1.0), 0.0)   # share of the core sold at the size change
        eprev = np.where(act, e, eprev)
        worst = np.minimum((e[:, None] * HAj + kk[:, None] * HBj).min(axis=1) + wg - carry, ret)   # (sleeve's worst added: conservative)
        if rec is not None: q0_ = [x_.astype(np.float32) for x_ in (ph, eq, prof, macc, ret, worst, cu)]
        stp = act & ~f3; fnd = act & f3                                              # batch 113: realized sizes by stage
        RZ[0] += e[stp].sum(); RZ[1] += kk[stp].sum(); RZ[2] += stp.sum(); RZ[3] += e[fnd].sum(); RZ[4] += kk[fnd].sum(); RZ[5] += fnd.sum()
        ol = np.maximum(0.0, -cu) if nb and opt.get('cl') else 0.0                    # batch 182: the day's limit runs from the higher of balance and equity, so
        if dg: q188 = (ret, worst)
        hit = act & (eq * worst < -(GL - ol))                                        # a core loss still open from earlier days is already used up of it
        ret = np.where(hit, -(np.maximum(GL - ol, 0.0) + b.GUARD_SLIP) / eq, ret); worst = np.where(hit, ret, worst)
        br = act & ((eq * worst < -(b.DAILY - (np.minimum(ol, GL) if opt.get('cl') else 0.0))) | (eq * (1 + worst) < 1 - b.MAXLOSS))
        if dg:                                                                         # batch 188: the day walked minute by minute where a stop could fire
            md_, LV, sl_ = dg; ret = q188[0].copy(); worst = q188[1].copy(); olv = ol if np.ndim(ol) else np.zeros(N); FS = 0.046   # FS: the core's own stop on the broker's server overnight
            hit = np.zeros(N, bool); brk = np.zeros(N, bool); cd = np.flatnonzero(act & ((eq * worst < -(min(LV, FS) - olv)) | (eq * (1 + worst) < 1 - b.MAXLOSS) if opt.get('dgt') else eq * worst < -(min(LV, FS) - olv)))   # dgt (b190): the total floor is walked too
            for f_, key in ((False, 'pm'), (True, 'pm2')):
                h = cd[u2[cd] == f_] if two else (cd if not f_ else cd[:0])
                if not len(h): continue
                pm = day[key]; jj = j[h]; G_ = pm['g'][jj]; hs_ = day[opt['hscale']][jj][:, None] if opt.get('hscale') else 1.0
                sc_c = (day['cr'][jj] - pm['cr'][jj])[:, None]; sc_r = (Rj[h] - pm['R'][jj])[:, None]; E1, e1, k1_ = eq[h][:, None], e[h][:, None], kk[h][:, None]
                bs_ = ((rg[h] if np.ndim(rg) else rg) - carry[h])[:, None]; o1 = olv[h]
                XL = E1 * (e1 * (G_[:, :, 0] * hs_ + sc_c) + k1_ * (G_[:, :, 2] + sc_r) + bs_); XO = E1 * (e1 * (G_[:, :, 1] * hs_ + sc_c) + k1_ * (G_[:, :, 3] + sc_r) + bs_)
                XL = np.where(np.isnan(XL), 1.0, XL); XO = np.where(np.isnan(XO), 1.0, XO); Xn = (E1 * (e1 * (pm['nl'][jj][:, None] * hs_ + sc_c) + bs_))[:, 0]; n_ = len(h); ar = np.arange(n_)
                if md_ == 'poll': T_ = XO <= -(LV - o1)[:, None]; T_[:, 0] = False; T_[:, 386:] = False; ng = Xn <= -(FS - o1); rn_ = -(FS - o1) - 0.001
                else: T_ = XL <= -(LV - o1)[:, None]; ng = Xn <= -(LV - o1); rn_ = -(LV - o1) - sl_
                tr_ = T_.any(axis=1); k0 = np.where(tr_, T_.argmax(axis=1), 390); lowb = np.where(np.arange(390)[None, :] < k0[:, None], XL, 1.0).min(axis=1)
                val = (XO[ar, np.minimum(k0, 389)] if md_ == 'poll' else np.minimum(-(LV - o1), XO[ar, np.minimum(k0, 389)])) - sl_
                pre = o1 >= LV - 1e-9                                                   # the open core loss is already that far under the balance at the server's midnight: the evening
                val = np.where(ng, rn_, val); lowb = np.where(ng, 1.0, np.minimum(lowb, Xn)); st_ = tr_ | ng | pre; val = np.where(pre, -0.001, val); lowb = np.where(pre, 1.0, lowb)   # guard closes it; at 5% the firm has closed
                bk = (np.where(st_, np.minimum(val, lowb), lowb) <= -(b.DAILY - o1)) & ~pre | (o1 >= b.DAILY); DG[5] += (o1 >= b.DAILY).sum(); w_ = (np.minimum(np.where(st_, np.minimum(val, lowb), lowb), eq[h] * ((wg[h] if np.ndim(wg) else wg) - carry[h])) if opt.get('dgt') else np.where(st_, np.minimum(val, lowb), lowb)) / eq[h]
                hit[h] = st_; brk[h] = bk; ret[h] = np.where(st_, val / eq[h], ret[h]); worst[h] = np.minimum(w_, ret[h])
                DG += [0, st_.sum(), bk.sum(), (bk & ~st_).sum(), val[st_].sum(), 0]
            DG[0] += act.sum(); br = act & (brk | (eq * (1 + worst) < 1 - b.MAXLOSS))
        if opt.get('cl'): CL[0] += (act & (ol > 0.01)).sum(); CL[1] += (act & (ol >= 0.02)).sum(); CL[2] += (hit & (ol > 0.01)).sum(); CL[3] += hit.sum(); CL[4] += act.sum()
        if opt.get('tguard'): br = br | (act & (eq * (1 + worst) < 1 - opt['tguard']))   # batch 182: the live bot closes everything and stops for good there
        hlt = hit & ~br
        fl = np.zeros(N, bool)
        if opt.get('tflat'):                                                           # batch 119: flatten everything the minute a step's
            best = (e[:, None] * day['UA_fa'][j] + kk[:, None] * day['UB_fa'][j]).max(axis=1) - carry   # target + 0.05% is reached
            lvl = 1.0 + np.where(ph == 1, T1, T2) + 0.0005                             # (minute closes, regular session; a breach or the
            cflat = lvl - eq + (cu if nb else 0.0)                                     # guard on the same day wins - order unknown)
            fl = act & ~f3 & ~hit & ~br & (eq * (1 + best) >= lvl) & (eq * (1 + ret) < lvl) & ((prof >= b.MIN_PROF) | ((prof == b.MIN_PROF - 1) & (cflat >= pdm)))
            ret = np.where(fl, (lvl - 0.5 * ch.SPREAD * e * eq) / eq - 1, ret)
        if opt.get('f_tflat') and sfx:                                                 # batch 131 (Gemini): funded - flatten the minute the
            bfx = opt.get('buf', 0.0)                                                  # profit reaches the scale-up (+10.05% since the last
            if opt.get('buf_seq'): bfx = np.where(npay == 0, 0.0, opt['buf_seq'])      # scale, counting paid-out profit), when today's payout
            if opt.get('buf_prog'): bfx = np.asarray(opt['buf_prog'])[np.minimum(npay, len(opt['buf_prog']) - 1)]   # would then happen
            UAx, UBx = [np.where(u2[:, None], day[z + '2'][j], day[z][j]) if two else day[z][j] for z in ('UA_fa', 'UB_fa')]
            bestf = (e[:, None] * UAx + kk[:, None] * UBx).max(axis=1) - carry
            lvf = 1.0 + bfx + (b.SCALE_AT + 0.0005 - cum)
            cff = lvf - eq + (cu if nb else 0.0)
            if opt.get('scale_true'): lvf = 1.0 + (b.SCALE_AT + 0.0005 - cum); cff = lvf - eq + (cu if nb else 0.0)   # batch 161: any day, total profit
            okf = ((cum < b.SCALE_AT) & ((prof >= b.MIN_PROF) | ((prof == b.MIN_PROF - 1) & (cff >= pdm)))) if opt.get('scale_true') else (cum < b.SCALE_AT) & (ptim + 1 >= b.PAY_EVERY) & (b.SPLIT * (lvf - 1 - bfx) * b.SIZE * macc >= b.MIN_PAY) & ((prof >= b.MIN_PROF) | ((prof == b.MIN_PROF - 1) & (cff >= pdm)))
            ff = act & f3 & ~hit & ~br & okf & (eq * (1 + bestf) >= lvf) & (eq * (1 + ret) < lvf)
            ret = np.where(ff, (lvf - 0.5 * ch.SPREAD * e * eq) / eq - 1, ret)
            fl = fl | ff; cflat = np.where(ff, cff, cflat) if opt.get('tflat') else np.where(ff, cff, 0.0)
        if rec is not None: RL.append(q0_ + [x_.astype(np.float32) for x_ in (ret, e * np.ones(N), kk * np.ones(N), rg * np.ones(N), carry * np.ones(N))] + [hit.copy(), br.copy(), fl.copy(), act.copy(), j.astype(np.int32)])
        bu = opt.get('brake_unit')                                                     # batch 111: brake on unit-size returns
        ru = ret / np.maximum(m, 0.25) if bu else ret
        if opt.get('ewv_down'): ewv = np.where(act, 0.94 * ewv + 0.06 * 2 * np.minimum(ret, 0.0) ** 2, ewv)   # batch 127: downside semi-variance, actual ret
        else: ewv = np.where(act, 0.94 * ewv + 0.06 * (2 * np.minimum(ru, 0.0) ** 2 if bu == 'down' else ru ** 2), ewv)
        fb = br & f3; lost |= fb; ph[fb] = 5
        if rn:                                                                         # batch 160: start again with a new $5K account the next day
            ag = fb & (t + 1 < TT); npay_all += int(npay[ag].sum()); nacc[ag] += 1; ph[ag] = 1; eq[ag] = 1.0; macc[ag] = 1.0; fday_all += int(f3.sum())
            for z_ in (prof, cum, npay, ptim, fdays, fage, cu, eprev, wpd, wsum, wmax): z_[ag] = 0
            wref[ag] = 1.0
            if opt.get('ewv_reset'): ewv[ag] = opt['volt'] ** 2
        cb = br & ~f3
        if retry:
            again = cb & (t + 1 < T_END); fails[cb] += 1; nacc[again] += 1
            ph[again] = 1; eq[again] = 1.0; prof[again] = 0; ph[cb & ~again] = 4; eprev[again] = 0.0; cu[again] = 0.0
            if opt.get('ewv_reset'): ewv[again] = opt['volt'] ** 2                     # batch 135 (Gemini): a new account starts fresh
        else: ph[cb] = 4; fails[cb] += 1
        ok = act & ~br
        if nb:                                                                         # closed P&L = rules + spread paid + core profit realized
            flat = day['short_rem_all'][j] != 0                                        # by a size cut or by the core going out for a short
            rl = np.where(flat, cu, cu * cut); cu = np.where(act, cu - rl + eq * e * crj, cu)    # (yesterday's carried profit; today's stays open - conservative)
            closed = eq * (kk * Rj + rg - carry) + rl
            closed = np.where(hit, eq * ret, closed); cu = np.where(hit, 0.0, cu)      # the guard closes everything
            dayp = np.minimum(closed, closed + cu); good = dayp >= pdm                 # The5ers: min(midnight balance, equity) - prev balance
        else: good = (eq * ret >= pdm) & (rflag if rflag is not None else True)
        if fl.any():
            good = np.where(fl, cflat >= pdm, good)
            if nb: cu = np.where(fl, 0.0, cu)
        eq = np.where(ok, eq * (1 + ret), eq); prof = np.where(ok & good, prof + 1, prof)
        if nb and opt.get('rebook'):                                                    # batch 187: at 15:56 a core loss still open beyond this share is booked (closed and
            rb_ = ok & (cu < -opt['rebook']); eq = np.where(rb_, eq * (1 - ch.SPREAD * e), eq); cu = np.where(rb_, 0.0, cu); RB[0] += rb_.sum(); RB[1] += ok.sum()   # reopened for one spread)
        if opt.get('abandon') and retry:                                                # batch 111: give up a deep Step 1, buy a new one
            ab = ok & (ph == 1) & (eq <= 1 - opt['abandon']) & (t + 1 < T_END)
            fails[ab] += 1; nacc[ab] += 1; eq[ab] = 1.0; prof[ab] = 0; ok = ok & ~ab; cu[ab] = 0.0
        f = ok & (ph == 3); fdays[f] += 1; ptim[f] += 1
        fage[ph == 3] += 1
        if wp:                                                                         # batch 166: capped payouts that grow with the profitable days
            g_ = f & (dayp >= 0.002); wpd[g_] += 1; wsum[g_] += dayp[g_]; wmax = np.where(g_, np.maximum(wmax, dayp), wmax)
            cap = np.where(wpd >= 13, 0.03, np.where(wpd >= 8, 0.02, 0.01)); sp = np.where(wpd >= 13, 1.0, np.where(wpd >= 8, 0.9, 0.8))
            pw = f & (ptim >= b.PAY_EVERY) & (eq - wref >= 0.005) & (eq - 1 >= 0.005) & (wmax < 0.5 * wsum) & (wpd >= wp['need']); amt = np.minimum(cap, eq - 1)
            t_pay[pw & (t_pay < 0)] = t + 1; paid[pw] += (sp * amt)[pw] * b.SIZE * (1 - b.WFEE); npay[pw] += 1; eq[pw] -= amt[pw]; wref[pw] = eq[pw]
            for z_ in (wpd, wsum, wmax, ptim, cu): z_[pw] = 0
            f = f & False                                                              # none of the High Stakes payout / scaling rules below
        bf = opt.get('buf', 0.0)                                                     # batch 108: leave bf of profit in the account
        if opt.get('buf_seq'): bf = np.where(npay == 0, 0.0, opt['buf_seq'])           # batch 127: 0% on payout 1, then buf_seq
        if opt.get('buf_prog'): bf = np.asarray(opt['buf_prog'])[np.minimum(npay, len(opt['buf_prog']) - 1)]   # batch 131: buffer by payout number
        share = b.SPLIT * (eq - 1 - bf) * b.SIZE * macc
        if opt.get('ptfix'): pay = f & (ptim >= b.PAY_EVERY) & (share >= b.MIN_PAY)   # batch 127: 14 days since funding / the last payout
        else: pay = f & ((ptim if sfx else fdays) % b.PAY_EVERY == 0) & (share >= b.MIN_PAY)
        t_pay[pay & (t_pay < 0)] = t + 1
        if opt.get('ptfix'): ptim[pay] = 0
        nref[pay & (npay == 0)] += 1; paid[pay] += share[pay] * (1 - b.WFEE); npay[pay] += 1; bfp = bf[pay] if np.ndim(bf) else bf; cum[pay] += eq[pay] - 1 - bfp; eq[pay] = 1.0 + bfp; cu[pay] = 0.0   # a payout is taken flat
        sc = pay & (cum >= b.SCALE_AT) & ((prof >= b.MIN_PROF) if sfx else True)
        if opt.get('scale_true'):                                                      # batch 161: scaled the day total profit is 10%; what is still
            sc = f & (cum + eq - 1 >= b.SCALE_AT) & (prof >= b.MIN_PROF); g_ = b.SPLIT * np.maximum(eq - 1, 0.0) * b.SIZE * macc * (1 - b.WFEE); g1 = sc & (g_ > 0)   # inside is paid out
            nref[g1 & (npay == 0)] += 1; paid[g1] += g_[g1]; npay[g1] += 1; t_pay[g1 & (t_pay < 0)] = t + 1; eq[sc] = 1.0; cu[sc] = 0.0
        if sfx:                                                                       # batch 115: The5ers' $5K ladder 5-7.5-10-12.5-15-20K,
            old_m = macc[sc].copy(); macc[sc] += np.where(macc[sc] >= 3, 1.0, 0.5); ptim[sc] = 0; prof[sc] = 0
            if opt.get('buf_fix'): eq[sc] = 1.0 + (eq[sc] - 1.0) * old_m / macc[sc]    # batch 116: the kept buffer is dollars, not a %
        else: macc[sc] += b.SCALE_STEP                                                   # 3 profitable days to scale, payout clock restarts
        cum[sc] = 0.0
        if not rn: ph[f & (fdays >= b.T_FUND)] = 5
        p1 = ok & (ph == 1) & (eq >= 1 + T1) & (prof >= b.MIN_PROF); p2 = ok & (ph == 2) & (eq >= 1 + T2) & (prof >= b.MIN_PROF)
        ph[p1] = 2; ph[p2] = 3; t_fund[p2 & (t_fund < 0)] = t + 1; fage[p2] = 0; rs = p1 | p2; eq[rs] = 1.0; prof[rs] = 0; cu[rs] = 0.0; wref[rs] = 1.0
        if wp: wpd[rs] = 0; wsum[rs] = 0; wmax[rs] = 0; ptim[rs] = 0
        if opt.get('idle'): idl[rs | cb | fb] = opt['idle']                              # batch 185: waiting for the next step's account, or for a new one
        if opt.get('trace') is not None and N == 1:                                    # 16 Dec quick look: the day-by-day path of one run
            opt['trace'].append(dict(t=t, j=int(j[0]), ret=float(ret[0]), eq_after=float(eq[0]), phase=int(ph[0]), passed=bool(rs[0]),
                                     failed=bool(br[0]), guard=bool(hit[0]), flat=bool(fl[0]), prof=int(prof[0])))
        if nb: eprev[rs] = 0.0                                                         # the next account opens its core from flat
        if opt.get('ewv_reset'): ewv[p1] = opt['volt'] ** 2; ewv[p2] = opt.get('volt_f', opt['volt']) ** 2   # batch 135: new account, fresh swing
        if t + 1 == b1.T_CAMP and not rn: ph[(ph == 1) | (ph == 2)] = 0
    net = paid + (nref * b.REFUND_CASH if rn else np.where(npay > 0, b.REFUND_CASH, 0.0)) - b.FEE * nacc
    if opt.get('salvage'): net = net + np.where((ph == 3) | (ph == 5), np.maximum(0.0, b.SPLIT * (eq - 1) * b.SIZE * macc) * (1 - b.WFEE), 0.0)   # batch 130
                                                                                   # diagnostic: a live funded account's profit at the horizon counts as withdrawn
    out = b3.summary(t_fund, t_pay, net, b.FEE * nacc, nacc, lost)
    sc_, sr_, fc_, fr_ = RZ[0] / max(1, RZ[2]), RZ[1] / max(1, RZ[2]), RZ[3] / max(1, RZ[5]), RZ[4] / max(1, RZ[5])
    out['realized'] = dict(core_steps=round(sc_, 3), core_funded=round(fc_, 3), rule_risk_steps_pct=round(100 * sr_, 3), rule_risk_funded_pct=round(100 * fr_, 3),
                           core_ratio=round(sc_ / fc_, 2) if fc_ > 0 else None, rule_ratio=round(sr_ / fr_, 2) if fr_ > 0 else None)
    if rn: npay_all += int(npay.sum())
    if opt.get('ends') and not rn: al_ = ((ph == 3) | (ph == 5)) & ~lost; out.update(alive_end_pct=round(100 * float(al_.mean()), 1), end_account_alive=round(float(macc[al_].mean()) * b.SIZE, 0) if al_.any() else None, net_median=round(float(np.median(net)), 0), net_p10=round(float(np.percentile(net, 10)), 0))   # batch 225
    if dg: out['day_stop'] = dict(per_100_account_days=round(100 * DG[1] / DG[0], 3), lost_to_daily_5_per_100_stops=round(100 * DG[2] / max(1, DG[1]), 2), of_these_never_seen=round(100 * DG[3] / max(1, DG[1]), 2), avg_result_pct=round(100 * DG[4] / max(1, DG[1]), 3), lost_at_midnight=round(100 * DG[5] / max(1, DG[1]), 2))
    if opt.get('rebook'): out['rebooked_per_year'] = round(252 * float(RB[0]) / max(1, RB[1]), 1)
    if opt.get('cl'): out['carried'] = dict(over_1pct=round(CL[0] / CL[4], 4), over_2pct=round(CL[1] / CL[4], 4), day_stops_with=round(CL[2] / CL[4], 5), day_stops=round(CL[3] / CL[4], 5))
    if rn: out.update(years=round(TT / 252, 2), net_per_year=round(float(net.mean()) / (TT / 252), 1), net_p10=round(float(np.percentile(net, 10)), 0), net_median=round(float(np.median(net)), 0), payouts=round(float(npay_all) / N / (TT / 252), 2), net_p90=round(float(np.percentile(net, 90)), 0),
                      losing_pct=round(100 * float((net < 0).mean()), 1), funded_days_pct=round(100 * fday_all / (N * TT), 1), end_account=round(float(np.where(ph == 3, macc, 0).sum() / max(1, (ph == 3).sum())) * b.SIZE, 0))
    if N == 1: out.update(steps_passed=int(2 if t_fund[0] >= 0 else (1 if ph[0] == 2 else 0)), failures=int(fails[0]), final_eq=round(float(eq[0]), 4))
    return out

def evaluate(day, cfg_, idx, opt):
    single = campaign(day, cfg_, idx, opt, retry=False); camp = campaign(day, cfg_, idx, opt)
    ds = day['d']; i0 = next((i for i, d in enumerate(ds) if d >= '2026-11-02'), None)
    nov = campaign(day, cfg_, np.array([list(range(i0, len(ds)))]), opt) if i0 is not None else None
    return dict(single_funded_pct=single['funded_pct'], campaign=camp, november=nov)

if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch106_{e}.json'))['results'] for e in ch.ERAS}
        G = {n: gap(c, o) for n, c, o in CANDS}; chk = {}
        for n, c, o in CANDS:
            if n == 'current': continue
            w = [] if G[n] <= 1.5 else [f'size gap {G[n]}x > 1.5x']
            for e in R:
                if R[e][n]['half_edge']['campaign']['expected_net_usd'] < 0.8 * R[e]['current']['half_edge']['campaign']['expected_net_usd']: w.append(f'{e}: half-edge net < 80% of current')
                if R[e][n]['edge']['single_funded_pct'] < R[e]['current']['edge']['single_funded_pct'] - 10: w.append(f'{e}: single pass >10 pts lower')
            chk[n] = w
        el = [n for n, w in chk.items() if not w]
        k = lambda n: (R['databento'][n]['edge']['campaign']['funded_3m_pct'], R['lockbox2010'][n]['edge']['campaign']['funded_3m_pct'])
        dec = max(el, key=k) if el else 'current'
        json.dump(dict(prereg='analysis/BATCH106_PREREG.md', gaps=G, results=R, checks=chk, decision=dec), open(f'{A}/batch106.json', 'w'), indent=1)
        print('DECISION', dec); [print('CHECK', n, w) for n, w in chk.items()]
    else:
        b.simulate = evaluate; b.RUNS = CANDS; b.run_era('batch106', None, suffix='_qd1nf')
