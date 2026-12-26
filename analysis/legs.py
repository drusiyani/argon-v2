"""Small extra trades laid over the account simulator's days (planlib): each leg is a list of tickets (day, side, first minute, last minute, stop, size) priced on the futures' minutes; add() puts their minutes into the day records, so the day stop, the firm's limits and the sizes by stage see them as they happen.
A ticket risks `risk` % of the account at its stop (times the VXN factor of the rules), at most `cap` x equity, as the bot's own tickets do. Used by batches 233 on."""
import os, sys
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import daytens as DT, planlib as PL
k = DT.k_of
def zsize(X, x, n=20): x = np.abs(x); return x / DT.lag_mean(np.where(X['ok'], x, np.nan)[:, None], n)[:, 0]
def c1(X, th=1.5, stop=.2, late=0, end=959, skip=None):
    """The closing auction: the first minute from 15:50 at least th times its usual size; with it from 15:51 to 16:00."""
    x = np.log(X['C'][:, k(950)] / X['O'][:, k(950)]); on = X['ok'] & (zsize(X, x) >= th); on &= ~skip if skip is not None else True; return dict(side=np.where(on, np.sign(x), 0.), i0=k(951 + late), i1=k(end), stop=stop * X['atr'] / X['px'])
def d2(X, th=2.5, stop=.45, late=0, m=825, end=915):
    """The big afternoon: the day at 13:45 at least th times its usual size; with it from 13:46 to 15:15. Not on Fed days."""
    x = np.log(X['C'][:, k(m)] / X['px']); on = X['ok'] & ~X['roll'] & ~X['fomc'] & (zsize(X, x) >= th); return dict(side=np.where(on, np.sign(x), 0.), i0=k(m + 1 + late), i1=k(end), stop=stop * X['atr'] / X['px'])
def po(X, a=540, b=568, x_=580, th=1.0, bp=6.5, stop=.3, late=0):
    """The opening overshoot: the push of the half hour before the open, in the night's own direction, at least its usual size and at least bp; against it from 09:28 to 09:40."""
    p = np.log(X['C'][:, k(b - 1)] / X['O'][:, k(a)]); q = np.log(X['C'][:, k(a - 1)] / X['px']); on = X['ok'] & ~X['roll'] & (zsize(X, p) >= th) & (np.abs(p) * 1e4 >= bp) & (np.sign(p) == np.sign(q)); return dict(side=np.where(on, -np.sign(p), 0.), i0=k(b + late), i1=k(x_ - 1), stop=stop * X['atr'] / X['px'])
def path(X, L, cost):
    """-> rows (days with a ticket), frac after costs at each minute's low and open and at the end, as shares of the entry price; stop fraction. Minutes 09:30 ... 15:59 only."""
    r = np.flatnonzero((L['side'] != 0) & np.isfinite(L['stop']) & np.isfinite(X['O'][:, L['i0']])); s = L['side'][r][:, None]; a, b = L['i0'], L['i1']; e = X['O'][r, a][:, None]; O, H, Lo, C = (X[q][r] for q in 'OHLC'); lo = np.where(s > 0, Lo[:, a:b + 1] / e - 1, 1 - H[:, a:b + 1] / e); op = s * (O[:, a:b + 1] / e - 1); fin = (s * (C[:, b][:, None] / e - 1))[:, 0]; st = L['stop'][r]
    hit = lo <= -st[:, None]; any_ = hit.any(1); j = np.where(any_, hit.argmax(1), b - a + 1); fill = np.where(any_, np.minimum(-st, op[np.arange(len(r)), np.minimum(j, b - a)]), fin); n = 390; k0 = k(570); PL_, PO = np.zeros((len(r), n)), np.zeros((len(r), n)); t = np.arange(a - k0, b - k0 + 1); idx = np.arange(b - a + 1)[None, :]; w_ = t >= 0; t, idx, lo, op = t[w_], idx[:, w_], lo[:, w_], op[:, w_]   # (a ticket opened before 09:30 shows from 09:30 on)
    PL_[:, t] = np.where(idx < j[:, None], lo, np.where(idx == j[:, None], np.minimum(lo, fill[:, None]), fill[:, None])); PO[:, t] = np.where(idx <= j[:, None], op, fill[:, None]); tot = fill - cost / 1e4; c_ = cost / 1e4
    PL_[:, t] -= c_; PO[:, t] -= c_; PL_[:, t[-1] + 1:] = tot[:, None]; PO[:, t[-1] + 1:] = tot[:, None]
    return r, PL_, PO, tot, st
def add(era, tag, X, legs, cost=1.3, cap=2.5, ref='', edge=1.0):
    """legs: [(ticket dict, risk % in the steps, risk % once funded)]. Writes days_<era><tag>_<h>.npz next to the reference's; returns what each leg did on its own (full edge). edge: share of each leg's average kept in the full arm (stress)."""
    T = PL.TMP; pos = {d: i for i, d in enumerate(X['days'])}; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); rows = np.array([pos.get(str(d), -1) for d in F['d']]); inv = np.full(len(X['days']), -1); inv[rows[rows >= 0]] = np.flatnonzero(rows >= 0); info = []
    for n_, (L, rs, rf) in enumerate(legs):
        if not ((L['side'] != 0) & np.isfinite(L['stop']) & np.isfinite(X['O'][:, L['i0']])).any(): info.append(dict(leg=n_, n=0)); continue
        r, lo, op, tot, st = path(X, L, cost); j = inv[r]; ok = j >= 0; r, lo, op, tot, st, j = r[ok], lo[ok], op[ok], tot[ok], st[ok], j[ok]
        if edge != 1.0: d = tot.mean() * (1 - edge); t0 = max(0, L['i0'] - k(570)); tot = tot - d; lo[:, t0:] -= d; op[:, t0:] -= d
        for s, rk in (('s', rs), ('f', rf)):
            if rk <= 0: continue
            kk = F[s + 'k'][j]; rv = kk / KK[s]; lev = np.minimum(cap, rk / 100 * rv / st); u = lev / kk; F[s + 'R'][j] += u * tot; F[s + 'g'][j, :, 2] += (u[:, None] * lo).astype(np.float32); F[s + 'g'][j, :, 3] += (u[:, None] * op).astype(np.float32); d = tot.mean() / 2
            H[s + 'R'][j] += u * (tot - d); H[s + 'sr'][j] -= u * d; p_ = lev * tot; info.append(dict(leg=n_, stage=s, n=len(j), pct=round(float(p_.sum() * 100), 2), lev=round(float(lev.mean()), 2), sd=round(float(p_.std() * 100), 3), worst=round(float(p_.min() * 100), 2)))
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H); return info
KK = dict(s=.9 / 100, f=.7 / 100)                                                              # the reference's ticket risk by stage (batch 206): k = KK x the VXN factor
SPR = 0.73 / 1e4                                                                               # the CFD's spread, one round trip, as a share of the price
def add_bot(era, tag, X, L, rf, cost=1.3, cap=2.5, ref='', edge=1.0, keep=True, core_x=1.0):
    """The closing ticket once funded, exactly as the bot can do it (one direction at a time, The5ers): at its entry an open rule ticket the other way is closed; one the same way is held to 16:00 and counts towards the size, only the rest is bought or sold anew;
    for a short the long core steps out for those minutes and comes back at 16:00 (one more spread). The open tickets' size is read off the minute path: how the rules' R moves with the price between 15:51 and 15:54."""
    T = PL.TMP; pos = {d: i for i, d in enumerate(X['days'])}; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); rows = np.array([pos.get(str(d), -1) for d in F['d']]); inv = np.full(len(X['days']), -1); inv[rows[rows >= 0]] = np.flatnonzero(rows >= 0)
    r, lo, op, tot, st = path(X, L, cost); j = inv[r]; ok = j >= 0; r, lo, op, tot, st, j = r[ok], lo[ok], op[ok], tot[ok], st[ok], j[ok]; s = 'f'; a, b = L['i0'] - k(570), L['i1'] - k(570); G = F['fg']; O, C = X['O'][r][:, k(570):k(570) + 390], X['C'][r][:, k(570):k(570) + 390]; sd = L['side'][r]
    if edge != 1.0: d_ = tot.mean() * (1 - edge); tot = tot - d_; lo[:, a:] -= d_; op[:, a:] -= d_
    kk = F['fk'][j]; T_ = np.minimum(cap, rf / 100 * kk / KK['f'] / st); w = slice(a, a + 4); v = G[j][:, w, 3].astype(float); P = O[:, w]; P0, v0 = P - P.mean(1, keepdims=True), v - v.mean(1, keepdims=True); E = np.where((P0 ** 2).sum(1) > 1e-6, (P0 * v0).sum(1) / np.maximum((P0 ** 2).sum(1), 1e-9), 0.0); fit = np.abs(v0 - E[:, None] * P0).max(1)
    lev = kk * E * O[:, a]; lev = np.where(np.isfinite(lev) & (np.abs(lev) > .05), lev, 0.0); e_core = F['fe'][j] * core_x; opp, same = lev * sd < 0, lev * sd > 0; dR = np.zeros(len(j)); drift = tot.mean() / 2; n_new = 0; half = np.zeros(len(j))
    for i in range(len(j)):
        g = G[j[i]]; q = 0.0
        if opp[i]: end = g[a, 3] - abs(lev[i]) * SPR / kk[i]; q += end - (F['fR'][j[i]] - F['fsr'][j[i]]); g[a:, 2] = end; g[a:, 3] = end                      # the other way: out at 15:51 instead of 15:55
        new = T_[i] - (abs(lev[i]) if same[i] else 0.0)
        if same[i] and keep: x = sd[i] * (C[i, b] / O[i, 385] - 1) * abs(lev[i]) / kk[i]; q += x; m_ = np.arange(385, b + 1); y = sd[i] * (O[i, m_] / O[i, 385] - 1) * abs(lev[i]) / kk[i]; g[m_, 2] += y.astype(np.float32); g[m_, 3] += y.astype(np.float32); half[i] += 0.0   # the same way: held on from 15:55 to 16:00
        if new >= .1 * T_[i]: u = new / kk[i]; n_new += 1; q += u * tot[i]; g[a:, 2] += (u * lo[i, a:]).astype(np.float32); g[a:, 3] += (u * op[i, a:]).astype(np.float32); half[i] += u * drift
        if sd[i] < 0 and e_core[i] > 0: c_ = (C[i, b] / O[i, a] - 1 + SPR) * e_core[i] / kk[i]; q -= c_; y = (O[i, a:b + 1] / O[i, a] - 1) * e_core[i] / kk[i]; g[a:b + 1, 2] -= y.astype(np.float32); g[a:b + 1, 3] -= y.astype(np.float32); g[b + 1:, 2:4] -= np.float32(c_)
        dR[i] = q; G[j[i]] = g
    F['fR'][j] += dR; F['fg'] = G; H['fR'][j] += dR - half; H['fsr'][j] -= half
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H)
    return dict(signals=len(j), other_way=int(opp.sum()), same_way=int(same.sum()), none_open=int((~opp & ~same).sum()), new_tickets=n_new, shorts=int((sd < 0).sum()), path_misfit_R=round(float(np.nanpercentile(fit, 95)), 4), open_size=round(float(np.abs(lev[lev != 0]).mean()), 2) if (lev != 0).any() else None, pct=round(float((dR * kk).sum() * 100), 2), simple_pct=round(float((T_ * tot).sum() * 100), 2))
def add_open(era, tag, X, L, rf, cost=1.3, cap=2.5, ref='', edge=1.0):
    """The opening ticket once funded, as the bot can do it: in at 09:28, out at 09:40; no rule of the funded stage opens before 09:40. For a short the long core steps out for those twelve minutes and comes back (one more spread)."""
    T = PL.TMP; pos = {d: i for i, d in enumerate(X['days'])}; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); rows = np.array([pos.get(str(d), -1) for d in F['d']]); inv = np.full(len(X['days']), -1); inv[rows[rows >= 0]] = np.flatnonzero(rows >= 0)
    r, lo, op, tot, st = path(X, L, cost); j = inv[r]; ok = j >= 0; r, lo, op, tot, st, j = r[ok], lo[ok], op[ok], tot[ok], st[ok], j[ok]; sd = L['side'][r]; e0 = X['O'][r, L['i0']]; b = L['i1'] - k(570)
    if edge != 1.0: d_ = tot.mean() * (1 - edge); tot = tot - d_; lo = lo - d_; op = op - d_
    kk, core = F['fk'][j], F['fe'][j]; lev = np.minimum(cap, rf / 100 * kk / KK['f'] / st); u = lev / kk; drift = tot.mean() / 2; O, C = X['O'][r][:, k(570):k(570) + 390], X['C'][r][:, k(570):k(570) + 390]; G = F['fg']; dR = np.zeros(len(j))
    for i in range(len(j)):
        g = G[j[i]]; q = u[i] * tot[i]; g[:, 2] += (u[i] * lo[i]).astype(np.float32); g[:, 3] += (u[i] * op[i]).astype(np.float32)
        if sd[i] < 0 and core[i] > 0: c_ = (C[i, b] / e0[i] - 1 + SPR) * core[i] / kk[i]; q -= c_; y = (O[i, :b + 1] / e0[i] - 1) * core[i] / kk[i]; g[:b + 1, 2] -= y.astype(np.float32); g[:b + 1, 3] -= y.astype(np.float32); g[b + 1:, 2:4] -= np.float32(c_)
        dR[i] = q; G[j[i]] = g
    F['fR'][j] += dR; F['fg'] = G; H['fR'][j] += dR - u * drift; H['fsr'][j] -= u * drift
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H)
    return dict(tickets=len(j), shorts=int((sd < 0).sum()), pct=round(float((dR * kk).sum() * 100), 2), ticket_only_pct=round(float((lev * tot).sum() * 100), 2), lev=round(float(lev.mean()), 2))
def add_line(era, tag, X, L, risk, cost=1.3, cap=2.5, ref='', edge=1.0, core_x=1.0, stage='f'):
    """The opening ticket (batch 270): as add_open, for either stage ('s' steps, 'f' once funded), with the core at core_x of the reference's size; risk 0 = no ticket, the long core only steps aside on short mornings.
    What stepping aside brings is part of the edge: the half-edge day loses half of the whole average, and `edge` cuts the whole average before costs (add_open cut only the ticket's own, after costs). A dearer ticket makes the core's trip dearer too."""
    T = PL.TMP; pos = {d: i for i, d in enumerate(X['days'])}; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); rows = np.array([pos.get(str(d), -1) for d in F['d']]); inv = np.full(len(X['days']), -1); inv[rows[rows >= 0]] = np.flatnonzero(rows >= 0); s = stage
    r, lo, op, tot, st = path(X, L, cost); j = inv[r]; ok = j >= 0; r, lo, op, tot, st, j = r[ok], lo[ok], op[ok], tot[ok], st[ok], j[ok]; sd = L['side'][r]
    if risk <= 0: z = sd < 0; r, lo, op, tot, st, j, sd = r[z], lo[z], op[z], tot[z], st[z], j[z], sd[z]
    e0 = X['O'][r, L['i0']]; b = L['i1'] - k(570); kk, core = F[s + 'k'][j], F[s + 'e'][j] * core_x; lev = np.minimum(cap, risk / 100 * kk / KK[s] / st); u = lev / kk; O, C = X['O'][r][:, k(570):k(570) + 390], X['C'][r][:, k(570):k(570) + 390]; G = F[s + 'g']; dR = np.zeros(len(j)); spr = SPR + (cost - 1.3) / 1e4
    for i in range(len(j)):
        g = G[j[i]]; q = u[i] * tot[i]; g[:, 2] += (u[i] * lo[i]).astype(np.float32); g[:, 3] += (u[i] * op[i]).astype(np.float32)
        if sd[i] < 0 and core[i] > 0: c_ = (C[i, b] / e0[i] - 1 + spr) * core[i] / kk[i]; q -= c_; y = (O[i, :b + 1] / e0[i] - 1) * core[i] / kk[i]; g[:b + 1, 2] -= y.astype(np.float32); g[:b + 1, 3] -= y.astype(np.float32); g[b + 1:, 2:4] -= np.float32(c_)
        dR[i] = q; G[j[i]] = g
    m = float((dR * kk).mean()); gross = m + float((lev * cost / 1e4 + np.where((sd < 0) & (core > 0), core * spr, 0.)).mean())
    if edge != 1.0: w = (1 - edge) * gross / kk; dR = dR - w; G[j, :, 2] -= w[:, None].astype(np.float32); G[j, :, 3] -= w[:, None].astype(np.float32); m = float((dR * kk).mean())
    F[s + 'R'][j] += dR; F[s + 'g'] = G; H[s + 'R'][j] += dR - .5 * m / kk; H[s + 'sr'][j] -= .5 * m / kk
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H)
    return dict(stage=s, tickets=len(j), shorts=int((sd < 0).sum()), pct=round(float((dR * kk).sum() * 100), 2), ticket_only_pct=round(float((lev * tot).sum() * 100), 2), lev=round(float(lev.mean()), 2))
