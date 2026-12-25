/* Batch 226: what a fixed size rule is worth, exactly, for every horizon at once (backwards, days drawn one by one). Uses dpbest.c's outcomes().
   gcc -O3 -march=native -fopenmp -shared -fPIC -o dprule.so dprule.c -lm */
#include "dpbest.c"
#define JX(p, n, i) (((size_t)(p) * 4 + (n)) * nx + (i))
/* fee < 0: a lost account is not replaced. Otherwise a new one is bought for fee and starts after idle days.
   out[h * 9 + ...]: for horizon hz[h]: money, share funded by then, share funded and alive at the end - from (step 1, equity xs0, n0), from a new account, from a just funded one. */
void evalrule(int nd, const double *wt, int nx, double x0, double dx, const float *xn[3], const float *bs[3], const unsigned char *fl[3], const double T_[2], int T, int idle, int nL, const double *L, double usd, double fee, double xs0, int n0, int nh, const int *hz, double *out) {
    int P = 2 + nL, H = idle + 2; size_t S = (size_t)P * 4 * nx; float *V = calloc(S * H, 4), *F = calloc(S * H, 4), *A = calloc(S * H, 4); int one = (int)lround((1 - x0) / dx);
    /* where each day leads, once: index and weight on the grid (LOST = -1) */
    int *ix[3]; float *w[3];
    for (int s = 0; s < 3; s++) { size_t m = (size_t)nd * 2 * nx; ix[s] = malloc(m * sizeof(int)); w[s] = malloc(m * 4);
        for (size_t q = 0; q < m; q++) { double p = (xn[s][q] - x0) / dx; int i = (int)p; if (p <= 0) { i = 0; p = 0; } else if (i >= nx - 1) { i = nx - 2; p = nx - 1; } ix[s][q] = i; w[s][q] = (float)(p - i); } }
    for (int h = 0; h < H; h++) for (int l = 0; l < nL; l++) for (int n = 0; n < 4; n++) for (int i = 0; i < nx; i++) { double x = x0 + dx * i; size_t z = S * h + JX(2 + l, n, i); V[z] = (float)(.8 * .965 * usd * L[l] * (x > 1 ? x - 1 : 0)); A[z] = 1; F[z] = 1; }
    for (int k = 1; k <= T; k++) {                                                     /* k = days still to go */
        float *v0 = V + S * (k % H), *f0 = F + S * (k % H), *a0 = A + S * (k % H); size_t o1 = S * ((k - 1) % H), op = S * ((k - 1 >= idle ? k - 1 - idle : 0) % H); if (k - 1 < idle) op = S * 0; /* fewer days left than the pause: nothing more happens */
        const float *v1 = V + o1, *f1 = F + o1, *a1 = A + o1, *vp = V + op, *fp = F + op, *ap = A + op; float *nv = malloc(S * 4), *nf = malloc(S * 4), *na = malloc(S * 4); int late = k - 1 < idle;
#pragma omp parallel for collapse(2) schedule(dynamic, 1)
        for (int p = 0; p < P; p++) for (int n = 0; n < 4; n++) {
            int s = p < 2 ? p : 2, l = p - 2, l2 = l + 1 < nL ? l + 1 : l; double lvl = p < 2 ? 1 + T_[p] : 1.1, up = lvl + .0005, pv, pf, pa, rv = 0, rf = 0, ra = 0;
            if (p < 2) { pv = late ? 0 : vp[JX(p + 1, 0, one)]; pf = p == 1 ? 1 : late ? 0 : fp[JX(1, 0, one)]; pa = p == 1 ? (late ? 1 : ap[JX(2, 0, one)]) : late ? 0 : ap[JX(1, 0, one)]; } else pv = pf = pa = 0;
            if (fee >= 0 && !late) { rv = vp[JX(0, 0, one)] - fee; rf = fp[JX(0, 0, one)]; ra = ap[JX(0, 0, one)]; }
            for (int i = 0; i < nx; i++) {
                double x = x0 + dx * i, sv = 0, sf = 0, sa = 0; int c = n >= 3;
                for (int j = 0; j < nd; j++) {
                    size_t q = ((size_t)j * 2 + c) * nx + i; unsigned char f = fl[s][q]; double W = wt[j];
                    if (f & LOST) { sv += W * rv; sf += W * (p < 2 ? rf : 1); sa += W * ra; continue; }
                    int m = n + ((f & GOOD) != 0); if (m > 3) m = 3; double y = xn[s][q]; int hit = 0;
                    if (!(f & STOP) && x < up && x + bs[s][q] >= up && (n >= 3 || (n == 2 && up - x >= .005))) { if (y < up) y = up; m = 3; hit = 1; }
                    if (m >= 3 && y >= lvl) {
                        if (p < 2) { sv += W * pv; sf += W * pf; sa += W * pa; } else { sv += W * (.8 * .965 * usd * L[l] * (y - 1) + v1[JX(2 + l2, 0, one)]); sf += W; sa += W * a1[JX(2 + l2, 0, one)]; }
                    } else { (void)hit; size_t b = JX(p, m, 0) + ix[s][q]; float g = w[s][q]; sv += W * (v1[b] * (1 - g) + v1[b + 1] * g); sf += W * (f1[b] * (1 - g) + f1[b + 1] * g); sa += W * (a1[b] * (1 - g) + a1[b + 1] * g); }
                }
                size_t z = JX(p, n, i); nv[z] = (float)sv; nf[z] = (float)sf; na[z] = (float)sa;
            }
        }
        memcpy(v0, nv, S * 4); memcpy(f0, nf, S * 4); memcpy(a0, na, S * 4); free(nv); free(nf); free(na);
        for (int h = 0; h < nh; h++) if (hz[h] == k) {
            double p = (xs0 - x0) / dx; int i = (int)p; p -= i; const float *X[3] = {v0, f0, a0};
            for (int u = 0; u < 3; u++) { out[h * 9 + u] = X[u][JX(0, n0, i)] * (1 - p) + X[u][JX(0, n0, i + 1)] * p; out[h * 9 + 3 + u] = X[u][JX(0, 0, one)]; out[h * 9 + 6 + u] = X[u][JX(2, 0, one)]; }
        }
    }
    for (int s = 0; s < 3; s++) { free(ix[s]); free(w[s]); } free(V); free(F); free(A);
}
