/* Batch 250: plan.c with the currency tickets as a stream of their own (sizes ls / lf, times the account, same multipliers as the tickets), one-step and three-step accounts, a day pause instead of a day limit,
   a second fee once funded, and the best-day rule in the steps. With ls = lf = 0 and the old accounts it is plan.c.
   gcc -O3 -march=native -fopenmp -shared -fPIC -o plan2.so plan2.c -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define M 390
#define MAXA 14
/* one row per account on sale. kind: 0 High Stakes and other growing accounts, 1 Winter, 2 Summer (best day under half of the profit for a payout). ph0: the first stage (0 three steps, 1 two, 2 one); g0 g1 g2: the targets; fee2: paid once funded; pause: the day limit of the funded account only stops the day; best: best day under half of the target's profit in the steps; grow: the scale-up target. lv0..lv1: its rows in the level table. cs, ks: core and tickets in the steps; stop: our own day stop, fs: the server's overnight stop */
typedef struct { double price, kind, lv0, lv1, day, tot, good, need, cs, ks, stop, fs, lockx, step2, cush, buf1, buf2, refund, ls, ph0, g0, g1, g2, fee2, pause, best, grow, pdays, tks; } Type;        /* pdays: good days needed for each payout (-1: the run's rule); tks, tkf: the Tokyo leg's own share (-1: the tickets') */
/* one row per funded level: limits, payout rules, funded core and tickets, stops. cap 0 = none. minpay is the trader's share */
typedef struct { double size, day, tot, cap, minpay, split, cf, kf, stop, fs, lf, tkf; } Level;
typedef struct { int type, ph, n, np, lvl, ptim, npay, hlt, idl, wpd; double x, cu, cum, ewv, eprev, wsum, wmax, wref, dmax; } Acc;
typedef struct { const double *e[2], *k[2], *R[2], *sr[2], *cr, *tk, *hs, *nl, *sc, *wt, *flat; const float *g[2]; int nu[2]; const double *UA[2], *UB[2]; double *mA[2], *mB[2]; const double *fx; const float *gf; double *mF; double carry, spread; } Days;   /* fx: a day's currency tickets at 1x, after costs; gf: their minute path */
/* mA, mB: the lowest minute of the core's and of the tickets' path */
typedef struct { int paydays, cycle, first, rel; double wfee, cap3, deny; } Rules;       /* paydays: good days needed afresh for each payout; cycle / first: sessions between payouts / before the first; rel: the firm's day limit is a share of the day's own start, not of the account's size; cap3: extra cap on every payout, share of the account (0 none); deny: share of payouts refused, the account closed with it */
typedef struct { double pay; int event; } Out;                                     /* 0 nothing, 1 lost, 2 step passed, 3 funded, 4 grew a level */
static double clip(double v, double a, double b) { return v < a ? a : v > b ? b : v; }
static double capped(double share, const Level *q, const Rules *r) { if (q->cap > 0 && share > q->cap) share = q->cap; if (r->cap3 > 0 && share > r->cap3 * q->size) share = r->cap3 * q->size; return share; }
static Out day_of(Acc *a, const Type *t, const Level *L, const Days *D, const Rules *ru, int j) {
    Out o = {0, 0}; int f = a->ph == 3, s = f ? 1 : 0, win = t->kind == 1, sum = t->kind == 2; const Level *q = L + a->lvl; int need = (int)t->need;
    double dl = f ? q->day : t->day, tl = f ? q->tot : t->tot, stop = f ? q->stop : t->stop, fs = f ? q->fs : t->fs, tgt = a->ph == 0 ? t->g0 : a->ph == 1 ? t->g1 : t->g2, m = 1, qc = f ? q->cf : t->cs, qk = f ? q->kf : t->ks;
    if (f) { if (t->cush > 0) m = clip(1 + t->cush * (a->x - 1) / tl, .25, 1.5); }
    else { if (a->x >= 1 + .75 * tgt && a->n >= need) m *= t->lockx; if (a->ph == 2) m *= t->step2; }
    double br = f ? clip(.015 / sqrt(a->ewv), .5, 1) : 1, e = a->hlt ? 0 : m * br * qc * D->e[s][j], k = m * br * qk * D->k[s][j], qt = f ? q->tkf : t->tks, tk = m * (qt < 0 ? qk : qt) * D->tk[j], wt = m * (qt < 0 ? qk : qt) * D->wt[j], l = m * br * (f ? q->lf : t->ls); const float *GF = D->gf + (size_t)j * M;
    if (a->idl > 0) { a->idl--; e = k = tk = wt = l = 0; }
    double x = a->x, ca = e * D->carry + .5 * D->spread * fabs(e - a->eprev), ol = a->cu < 0 ? -a->cu : 0, cr = D->cr[j], R = D->R[s][j], ret = e * cr + k * R + tk - ca + l * D->fx[j], cut = a->eprev > 0 ? clip(1 - e / a->eprev, 0, 1) : 0; a->eprev = e;
    double low = 0, val = x * ret; int hit = 0, lost = 0; if (ru->rel) dl *= x + ol;
    if (e > 0 || k > 0 || tk != 0 || ol > 0 || l > 0) {
        double night = x * (e * (D->nl[j] * D->hs[j] + D->sc[j]) + tk - ca);
        if (ol >= stop - 1e-9) { hit = 1; val = -.001; if (ol >= dl) lost = 1; }                     /* the core loss still open is already our whole day: the evening guard closes it */
        else if (night <= -(fs - ol)) { hit = 1; val = -(fs - ol) - .001; low = val; }              /* the server's stop overnight */
        else {
            const float *G = D->g[s] + (size_t)j * M * 4; if (night < low) low = night;
            double floor = x * (e * (D->mA[s][j] * D->hs[j] + D->sc[j]) + k * (D->mB[s][j] + D->sr[s][j]) + tk - ca + l * D->mF[j]), near = stop < dl ? stop : dl; int quiet = floor > -(near - ol) && x + floor >= 1 - tl;   /* no minute of the day can come near a limit */
            for (int i = 0; i < M && !quiet; i++) {
                if (!isnan(G[4 * i + 1]) && i >= 1 && i < 386) { double op = x * (e * (G[4 * i + 1] * D->hs[j] + D->sc[j]) + k * (G[4 * i + 3] + D->sr[s][j]) + tk - ca + l * GF[i]); if (op <= -(stop - ol)) { hit = 1; val = op - .0005; if (val < low) low = val; break; } }
                if (!isnan(G[4 * i])) { double lo = x * (e * (G[4 * i] * D->hs[j] + D->sc[j]) + k * (G[4 * i + 2] + D->sr[s][j]) + tk - ca + l * GF[i]); if (lo < low) low = lo; }
            }
            double tw = x * (wt - ca); if (tw < low) low = tw; if (!hit && val < low) low = val;
        }
        if (f && t->pause) { if (low <= -(dl - ol) && !hit) { hit = 1; val = -(dl - ol) - .0005; } if (hit ? x + val < 1 - tl : x + low < 1 - tl || x + val < 1 - tl) lost = 1; }          /* everything closed and off for the day, not the end */
        else if (low <= -(dl - ol) || x + low < 1 - tl || x + val < 1 - tl) lost = 1;
    }
    if (lost) { o.event = 1; return o; }
    a->hlt = hit; int fl = 0, can = f && !win && a->lvl < (int)t->lv1; double cflat = 0;
    if (!hit && (!f || can)) {                                                                      /* everything is closed the minute a target is reached */
        double lvl = f ? 1 + t->grow + .0005 - a->cum : 1 + tgt + .0005; int ok = f ? a->cum < t->grow : 1;
        if (ok && x + val < lvl) { double be = -9; int nu = D->nu[s]; for (int u = 0; u < nu; u++) { double z = e * D->UA[s][j * nu + u] + k * D->UB[s][j * nu + u]; if (z > be) be = z; } be -= ca; cflat = lvl - x + a->cu;
            if (x * (1 + be) >= lvl && (a->n >= need || (a->n == need - 1 && cflat >= t->good))) { fl = 1; val = lvl - .5 * D->spread * e * x - x; } }
    }
    double r = val / x; a->ewv = .94 * a->ewv + .06 * r * r;
    double rl = D->flat[j] != 0 ? a->cu : a->cu * cut, closed; a->cu += -rl + x * e * cr; closed = x * (k * R + tk - ca + l * D->fx[j]) + rl; if (hit) { closed = val; a->cu = 0; } if (D->flat[j] == 2) { closed += a->cu; a->cu = 0; }      /* 2 (batch 257): the core is sold at the end of this day, its result is booked */
    double dp = a->cu < 0 ? closed + a->cu : closed; int g = fl ? cflat >= t->good : dp >= t->good; if (fl) { a->cu = 0; dp = cflat; }
    a->x = x + val; if (g) { a->n++; a->np++; }
    if (a->ph < 3) {
        if (dp > a->dmax) a->dmax = dp;
        if (a->x >= 1 + tgt && a->n >= need && (!t->best || a->dmax < .5 * (a->x - 1))) { a->ph++; a->x = 1; a->n = a->np = 0; a->cu = 0; a->eprev = 0; a->idl = 2; a->ptim = 0; a->wref = 1; a->wpd = 0; a->wsum = a->wmax = a->dmax = 0; o.event = a->ph == 3 ? 3 : 2; }
        return o;
    }
    a->ptim++; int wait = a->npay == 0 && ru->first > ru->cycle ? ru->first : ru->cycle;
    if (win ? dp >= .002 : dp > 0) { a->wpd++; a->wsum += dp; if (dp > a->wmax) a->wmax = dp; }
    if (win) {                                                                                      /* Winter: capped payouts that grow with the profitable days, no growth */
        double cap = a->wpd >= 13 ? .03 : a->wpd >= 8 ? .02 : .01, sp = a->wpd >= 13 ? 1 : a->wpd >= 8 ? .9 : .8;
        if (a->ptim >= wait && a->x - a->wref >= .005 && a->x - 1 >= .005 && a->wmax < .5 * a->wsum && a->wpd >= t->buf2) { double amt = a->x - 1 < cap ? a->x - 1 : cap, sh = sp * amt * q->size; if (ru->cap3 > 0 && sh > ru->cap3 * q->size) sh = ru->cap3 * q->size;
            o.pay = sh * ru->wfee; a->npay++; a->x -= amt; a->wref = a->x; a->wpd = 0; a->wsum = a->wmax = 0; a->ptim = 0; a->cu = 0; }
        return o;
    }
    double bf = a->npay == 0 ? t->buf1 : t->buf2, share = q->split * (a->x - 1 - bf) * q->size, back = a->npay == 0 ? t->refund * t->price : 0; int nd_ = t->pdays < 0 ? ru->paydays : (int)t->pdays, days = sum || nd_ == 0 || a->np >= nd_;
    if (a->ptim >= wait && share >= q->minpay && days && (!sum || a->wmax < .5 * a->wsum)) { double c = capped(share, q, ru), amt = c / q->split / q->size; o.pay += c * ru->wfee + back; back = 0; a->npay++; a->cum += amt; a->x -= amt; a->cu = 0; a->ptim = 0; a->np = 0; a->wpd = 0; a->wsum = a->wmax = 0; }
    if (can && a->cum + a->x - 1 >= t->grow - 1e-12 && a->n >= need) {                                  /* scaled up the day the total profit is 10%; what is inside is paid out (to the cap), the clock and the days start again */
        double g1 = capped(q->split * (a->x > 1 ? a->x - 1 : 0) * q->size, q, ru); if (g1 > 0) { o.pay += g1 * ru->wfee + back; a->npay++; }
        a->lvl++; a->x = 1; a->cu = 0; a->ptim = 0; a->n = a->np = 0; a->cum = 0; a->wpd = 0; a->wsum = a->wmax = 0; o.event = 4;
    }
    return o;
}
/* A plan is a list of purchases in order (order[]: rows of the types table; own[]: 1 = the owner pays if the pot cannot, 2 = the same but only once, 0 = only out of the pot of payouts received, when it holds cover x price,
   3 = the owner pays, but only while the first account is still in its steps and at or below trig).
   A lost account frees its place in the list and is bought again before anything later in the list. keep: share of each payout that never goes into the pot. gap: sessions between a payout and the next purchase out of it.
   out, per history and horizon: NOUT numbers, see planlib.COLS */
#define NSLOT 5
#define NOUT (15 + 3 * NSLOT)
static double toss(unsigned a, unsigned b, unsigned c) { unsigned long long z = a * 0x9E3779B97F4A7C15ull + b * 0xBF58476D1CE4E5B9ull + c * 0x94D049BB133111EBull + 1; z ^= z >> 30; z *= 0xBF58476D1CE4E5B9ull; z ^= z >> 27; z *= 0x94D049BB133111EBull; z ^= z >> 31; return (z >> 11) / 9007199254740992.0; }
void plans(int np, int T, const int *idx, const double *fx, const float *gf, const double *const *dd, const float *const *gg, const int *nu, double carry, double spread, const double *types, const double *levels, int nl, int no, const int *order, const int *own, double cover, double keep, int gap,
           double x0, int n0, double trig, int paydays, int cycle, int first, int rel, double wfee, double cap3, double deny, int nh, const int *hz, double *out) {
    Days D; int c = 0; for (int s = 0; s < 2; s++) { D.e[s] = dd[c++]; D.k[s] = dd[c++]; D.R[s] = dd[c++]; D.sr[s] = dd[c++]; D.UA[s] = dd[c++]; D.UB[s] = dd[c++]; D.g[s] = gg[s]; D.nu[s] = nu[s]; } D.cr = dd[c++]; D.tk = dd[c++]; D.hs = dd[c++]; D.nl = dd[c++]; D.sc = dd[c++]; D.wt = dd[c++]; D.flat = dd[c++]; D.carry = carry; D.spread = spread; D.fx = fx; D.gf = gf;
    const Type *TY = (const Type *)types; const Level *LV = (const Level *)levels; Rules ru = {paydays, cycle, first, rel, wfee, cap3, deny}; (void)nl;
    int nd = 0; for (size_t i = 0; i < (size_t)np * T; i++) if (idx[i] >= nd) nd = idx[i] + 1;
    for (int s = 0; s < 2; s++) { D.mA[s] = malloc(nd * sizeof(double)); D.mB[s] = malloc(nd * sizeof(double)); for (int j = 0; j < nd; j++) { double a = 9, b = 9; const float *G = D.g[s] + (size_t)j * M * 4; for (int i = 0; i < M; i++) { for (int z = 0; z < 2; z++) { if (G[4 * i + z] < a) a = G[4 * i + z]; if (G[4 * i + 2 + z] < b) b = G[4 * i + 2 + z]; } } D.mA[s][j] = a; D.mB[s][j] = b; } }
    D.mF = malloc(nd * sizeof(double)); for (int j = 0; j < nd; j++) { double a = 0; for (int i = 0; i < M; i++) if (gf[(size_t)j * M + i] < a) a = gf[(size_t)j * M + i]; D.mF[j] = a; }
#pragma omp parallel for schedule(dynamic, 16)
    for (int p = 0; p < np; p++) {
        Acc A[MAXA]; int live[MAXA] = {0}, had[MAXA] = {0}, bought = 0, funded = 0, lostf = 0, hi = 0, t_fund = -1, t50 = -1, tpay = -1, last = -999; double net = 0, pot = 0, best = 0, dip = 0, late = 0, fees = 0; int tb[NSLOT], tf[NSLOT], ts[NSLOT]; for (int i = 0; i < NSLOT; i++) tb[i] = tf[i] = -1, ts[i] = 0;   /* one slot per place in the order */
        for (int t = 0; t < T; t++) {
            if (gap && late > 0 && t - last >= gap) { pot += late; late = 0; }
            for (int i = 0; i < no && i < MAXA; i++) if (!live[i]) {
                const Type *y = TY + order[i]; double pr = y->price; int given = t == 0 && i == 0 && x0 > 0;
                if ((own[i] == 2 && had[i]) || (own[i] == 3 && !(live[0] && A[0].ph < 3 && A[0].x <= trig))) continue;
                if (!own[i] && pot < cover * pr) break;                                              /* in order: nothing later in the list before this one */
                Acc *a = A + i; memset(a, 0, sizeof *a); a->type = order[i]; a->ph = (int)y->ph0; a->x = 1; a->ewv = 1e-4; a->wref = 1; a->lvl = (int)y->lv0; a->idl = t == 0 ? 0 : 2;
                if (given) { a->x = x0; a->n = n0; } else { net -= pr; fees += pr; if (pot >= pr) pot -= pr; bought++; } if (i < NSLOT) { ts[i]++; if (tb[i] < 0) tb[i] = t; }
                live[i] = had[i] = 1; if (net < dip) dip = net;
            }
            for (int i = 0; i < no && i < MAXA; i++) if (live[i]) {
                Acc *a = A + i; Out o = day_of(a, TY + a->type, LV, &D, &ru, idx[(size_t)p * T + t]);
                if (o.pay > 0 && deny > 0 && toss(p, t, i) < deny) { lostf++; live[i] = 0; continue; }
                if (o.pay > 0) { net += o.pay; if (gap) { late += (1 - keep) * o.pay; last = t; } else pot += (1 - keep) * o.pay; if (tpay < 0) tpay = t; }
                if (o.event == 3) { net -= TY[a->type].fee2; fees += TY[a->type].fee2; pot -= TY[a->type].fee2; if (net < dip) dip = net; funded++; if (t_fund < 0) t_fund = t; if (i < NSLOT && tf[i] < 0) tf[i] = t; }
                if (o.event == 1) { if (a->ph == 3) lostf++; live[i] = 0; continue; }
                if (a->ph == 3) { double z = LV[a->lvl].size; if (z > best) best = z; if (z >= 49999 && t50 < 0) t50 = t; }
            }
            while (hi < nh && hz[hi] == t + 1) {
                double cap = 0, sal = 0; int al = 0; for (int i = 0; i < no && i < MAXA; i++) if (live[i] && A[i].ph == 3) { const Level *q = LV + A[i].lvl; int w = TY[A[i].type].kind == 1; double g = q->split * (A[i].x - 1) * q->size, cp = w ? .01 * .8 * q->size : q->cap; cap += q->size; al++; if (g > 0) sal += wfee * (cp > 0 && g > cp ? cp : g); }
                double *w = out + ((size_t)p * nh + hi) * NOUT; w[0] = net + sal; w[1] = dip; w[2] = best; w[3] = bought; w[4] = cap; w[5] = t_fund; w[6] = t50; w[7] = tpay; w[8] = net; w[9] = live[0] ? A[0].x : 0; w[10] = live[0] ? A[0].ph : 0; w[11] = live[0] ? A[0].n : 0; w[12] = funded; w[13] = lostf; w[14] = fees; for (int i = 0; i < NSLOT; i++) { w[15 + 3 * i] = tb[i]; w[16 + 3 * i] = tf[i]; w[17 + 3 * i] = ts[i]; } hi++;
            }
        }
    }
    for (int s = 0; s < 2; s++) { free(D.mA[s]); free(D.mB[s]); }
    free(D.mF);
}
