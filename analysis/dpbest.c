/* Batch 221: the best size in every state of the account, solved backwards (dynamic programming). Written apart from
   batch106.py on purpose: it is also a second program for the same account rules.
   gcc -O3 -march=native -fopenmp -shared -fPIC -o dpbest.so dpbest.c -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define M 390
enum { LOST = 1, GOOD = 2, STOP = 4 };
/* What one day does to an account at equity x (1 = the level's start) with core size mc and ticket size mr.
   e1, k1: core and ticket size of that day at multiplier 1; cr, R, tk: the day's core return, rules in R, Tokyo leg (share of the account);
   g: minute grid (core low, core open, rules low, rules open) with sc, sr = shifts from its own end-of-day values to cr and R.
   out: xn = equity after the day, bs = best gain of the day at a minute's close, fl = flags. */
void outcomes(int nd, const double *e1, const double *k1, const double *cr, const double *R, const double *tk, const double *hs, const double *nl, const double *sc, const double *sr, const float *g,
              int nu, const double *UA, const double *UB, int nc, int nx, const double *mc, const double *mr, const double *xs, double carry, double lim, double slip, double srv, float *xn, float *bs, unsigned char *fl) {
#pragma omp parallel for schedule(dynamic, 8)
    for (int j = 0; j < nd; j++) {
        double Ao[M], Bo[M], Al[M], Bl[M]; int mi[M], n = 0; const float *G = g + (size_t)j * M * 4; double ca = carry * e1[j];
        for (int t = 0; t < M; t++) {
            if (isnan(G[4 * t + 1]) || isnan(G[4 * t])) continue;
            Al[n] = e1[j] * (G[4 * t] * hs[j] + sc[j]) - ca; Ao[n] = e1[j] * (G[4 * t + 1] * hs[j] + sc[j]) - ca;
            Bl[n] = k1[j] * (G[4 * t + 2] + sr[j]) + tk[j]; Bo[n] = k1[j] * (G[4 * t + 3] + sr[j]) + tk[j]; mi[n++] = t;
        }
        double An = e1[j] * (nl[j] * hs[j] + sc[j]) - ca;
        for (int c = 0; c < nc; c++) for (int i = 0; i < nx; i++) {
            size_t q = ((size_t)j * nc + c) * nx + i; double x = xs[i], a = mc[c * nx + i] * x, b = mr[c * nx + i] * x, low = 0, v = 0; int st = 0;
            double night = a * An + b * tk[j];
            if (night <= -srv) { v = -srv - .001; low = v; st = 1; }
            else {
                if (night < low) low = night;
                for (int s = 0; s < n; s++) {
                    if (mi[s] >= 1 && mi[s] < 386) { double o = a * Ao[s] + b * Bo[s]; if (o <= -lim) { v = o - slip; if (v < low) low = v; st = 1; break; } }
                    double l = a * Al[s] + b * Bl[s]; if (l < low) low = l;
                }
            }
            double open = a * (e1[j] * cr[j] - ca), clo = b * (k1[j] * R[j] + tk[j]);
            if (!st) { v = open + clo; if (v < low) low = v; }
            double be = -9; for (int u = 0; u < nu; u++) { double z = a * e1[j] * UA[j * nu + u] + b * k1[j] * UB[j * nu + u]; if (z > be) be = z; }
            be -= a * ca; unsigned char f = 0; if (st) { f |= STOP; be = -9; }
            if (low <= -.05 || x + low < .9) f |= LOST;
            double cl = clo - a * ca, dy = open < 0 ? cl + open : cl; if (!st && dy >= .005) f |= GOOD;
            xn[q] = (float)(x + v); bs[q] = (float)be; fl[q] = f;
        }
    }
}
/* Backwards from the last day. Stage 0, 1 = steps, 2 = funded; each has its own outcome set. val = value today, pol = best control.
   fixed: the control is (n >= 3), nothing is chosen. Payout habit: everything stays in until +10% with three good days, then 80% (less 3.5%) comes out and the level grows. */
static inline double at(const double *V, int nx, double x0, double dx, double x) { double p = (x - x0) / dx; int i = (int)p; if (p <= 0) return V[0]; if (i >= nx - 1) return V[nx - 1]; p -= i; return V[i] * (1 - p) + V[i + 1] * p; }
void solve(int nd, const double *wt, int nc, int nx, double x0, double dx, const float *xn[3], const float *bs[3], const unsigned char *fl[3], const double T_[2], int T, int idle, int nL, const double *L, double usd, int fixed, int t_pol, double *V0, int *pol, double *Pfund) {
    int S = (2 + nL) * 4 * nx, H = idle + 2; double *W = calloc((size_t)S * H, sizeof(double)); double *F = calloc((size_t)S * H, sizeof(double));   /* rings of the next days' values */
#define IX(p, n, i) (((p) * 4 + (n)) * nx + (i))
    for (int h = 0; h < H; h++) for (int l = 0; l < nL; l++) for (int n = 0; n < 4; n++) for (int i = 0; i < nx; i++) { double x = x0 + dx * i; W[(size_t)S * h + IX(2 + l, n, i)] = .8 * .965 * usd * L[l] * (x > 1 ? x - 1 : 0); }
    int one = (int)lround((1 - x0) / dx);
    for (int t = T - 1; t >= 0; t--) {
        double *Vt = W + (size_t)S * (t % H), *V1 = W + (size_t)S * ((t + 1) % H), *Vp = W + (size_t)S * ((t + 1 + (t + 1 + idle <= T ? idle : 0)) % H);
        double *Ft = F + (size_t)S * (t % H), *F1 = F + (size_t)S * ((t + 1) % H), *Fp = F + (size_t)S * ((t + 1 + (t + 1 + idle <= T ? idle : 0)) % H);
        double *nV = malloc(S * sizeof(double)), *nF = malloc(S * sizeof(double));
#pragma omp parallel for collapse(2) schedule(dynamic, 1)
        for (int p = 0; p < 2 + nL; p++) for (int n = 0; n < 4; n++) {
            int s = p < 2 ? p : 2; double lvl = p < 2 ? 1 + T_[p] : 1.1, up = lvl + .0005; double pv = p < 2 ? Vp[IX(p + 1, 0, one)] : 0, pf = p == 0 ? Fp[IX(1, 0, one)] : 1.0; int l = p - 2, l2 = l + 1 < nL ? l + 1 : l;
            for (int i = 0; i < nx; i++) {
                double x = x0 + dx * i, best = -1, bf = 0; int bc = 0;
                for (int c = 0; c < nc; c++) {
                    if (fixed && c != (n >= 3)) continue;
                    double sum = 0, sf = 0;
                    for (int j = 0; j < nd; j++) {
                        size_t q = ((size_t)j * nc + c) * nx + i; unsigned char f = fl[s][q]; if (f & LOST) continue;
                        double y = xn[s][q]; int m = n + ((f & GOOD) != 0); if (m > 3) m = 3;
                        int lock = !(f & STOP) && x < up && x + bs[s][q] >= up && (n >= 3 || (n == 2 && up - x >= .005));
                        if (lock && y < up) { y = up; m = 3; }
                        if (m >= 3 && y >= lvl) { if (p < 2) { sum += wt[j] * pv; sf += wt[j] * pf; } else sum += wt[j] * (.8 * .965 * usd * L[l] * (y - 1) + V1[IX(2 + l2, 0, one)]); }
                        else { sum += wt[j] * at(V1 + IX(p, m, 0), nx, x0, dx, y); if (p < 2) sf += wt[j] * at(F1 + IX(p, m, 0), nx, x0, dx, y); }
                    }
                    if (sum > best) { best = sum; bc = c; bf = sf; }
                }
                nV[IX(p, n, i)] = best; nF[IX(p, n, i)] = bf; if (pol && t == t_pol) pol[IX(p, n, i)] = bc;
            }
        }
        memcpy(Vt, nV, S * sizeof(double)); memcpy(Ft, nF, S * sizeof(double)); free(nV); free(nF);
    }
    memcpy(V0, W, S * sizeof(double)); memcpy(Pfund, F, S * sizeof(double)); free(W); free(F);
}
