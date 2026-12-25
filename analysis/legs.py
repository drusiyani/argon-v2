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
def path(X, L, cost):
    """-> rows (days with a ticket), frac after costs at each minute's low and open and at the end, as shares of the entry price; stop fraction. Minutes 09:30 ... 15:59 only."""
    r = np.flatnonzero((L['side'] != 0) & np.isfinite(L['stop']) & np.isfinite(X['O'][:, L['i0']])); s = L['side'][r][:, None]; a, b = L['i0'], L['i1']; e = X['O'][r, a][:, None]; O, H, Lo, C = (X[q][r] for q in 'OHLC'); lo = np.where(s > 0, Lo[:, a:b + 1] / e - 1, 1 - H[:, a:b + 1] / e); op = s * (O[:, a:b + 1] / e - 1); fin = (s * (C[:, b][:, None] / e - 1))[:, 0]; st = L['stop'][r]
    hit = lo <= -st[:, None]; any_ = hit.any(1); j = np.where(any_, hit.argmax(1), b - a + 1); fill = np.where(any_, np.minimum(-st, op[np.arange(len(r)), np.minimum(j, b - a)]), fin); n = 390; k0 = k(570); PL_, PO = np.zeros((len(r), n)), np.zeros((len(r), n)); t = np.arange(a - k0, b - k0 + 1); idx = np.arange(b - a + 1)[None, :]
    PL_[:, t] = np.where(idx < j[:, None], lo, np.where(idx == j[:, None], np.minimum(lo, fill[:, None]), fill[:, None])); PO[:, t] = np.where(idx <= j[:, None], op, fill[:, None]); tot = fill - cost / 1e4; c_ = cost / 1e4
    PL_[:, t] -= c_; PO[:, t] -= c_; PL_[:, t[-1] + 1:] = tot[:, None]; PO[:, t[-1] + 1:] = tot[:, None]
    return r, PL_, PO, tot, st
def add(era, tag, X, legs, cost=1.3, cap=2.5, ref='', edge=1.0):
    """legs: [(ticket dict, risk % in the steps, risk % once funded)]. Writes days_<era><tag>_<h>.npz next to the reference's; returns what each leg did on its own (full edge). edge: share of each leg's average kept in the full arm (stress)."""
    T = PL.TMP; pos = {d: i for i, d in enumerate(X['days'])}; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); rows = np.array([pos.get(str(d), -1) for d in F['d']]); inv = np.full(len(X['days']), -1); inv[rows[rows >= 0]] = np.flatnonzero(rows >= 0); info = []
    for n_, (L, rs, rf) in enumerate(legs):
        r, lo, op, tot, st = path(X, L, cost); j = inv[r]; ok = j >= 0; r, lo, op, tot, st, j = r[ok], lo[ok], op[ok], tot[ok], st[ok], j[ok]
        if edge != 1.0: d = tot.mean() * (1 - edge); t0 = L['i0'] - k(570); tot = tot - d; lo[:, t0:] -= d; op[:, t0:] -= d
        for s, rk in (('s', rs), ('f', rf)):
            if rk <= 0: continue
            kk = F[s + 'k'][j]; rv = kk / KK[s]; lev = np.minimum(cap, rk / 100 * rv / st); u = lev / kk; F[s + 'R'][j] += u * tot; F[s + 'g'][j, :, 2] += (u[:, None] * lo).astype(np.float32); F[s + 'g'][j, :, 3] += (u[:, None] * op).astype(np.float32); d = tot.mean() / 2
            H[s + 'R'][j] += u * (tot - d); H[s + 'sr'][j] -= u * d; p_ = lev * tot; info.append(dict(leg=n_, stage=s, n=len(j), pct=round(float(p_.sum() * 100), 2), lev=round(float(lev.mean()), 2), sd=round(float(p_.std() * 100), 3), worst=round(float(p_.min() * 100), 2)))
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H); return info
KK = dict(s=.9 / 100, f=.7 / 100)                                                              # the reference's ticket risk by stage (batch 206): k = KK x the VXN factor
