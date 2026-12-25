/* Batch 226: the best size in every state when there is no last day (every day the game goes on with chance g), lost accounts replaced for fee or not at all.
   Stationary dynamic programming on dpbest.c's outcomes. gcc -O3 -march=native -fopenmp -shared -fPIC -o dpstat.so dpstat.c -lm */
#include "dpbest.c"
#define KX(p, n, i) (((size_t)(p) * 4 + (n)) * nx + (i))
typedef struct { int nd, nc, nx, nL, idle, one; double x0, dx, usd, fee; const double *wt, *T_, *L; const float *xn[3], *bs[3]; const unsigned char *fl[3]; int *ix[3]; float *w[3]; } G;
static void prep(G *g) { int nx = g->nx; g->one = (int)lround((1 - g->x0) / g->dx);
    for (int s = 0; s < 3; s++) { if (s == 1 && g->xn[1] == g->xn[0]) { g->ix[1] = g->ix[0]; g->w[1] = g->w[0]; continue; } size_t m = (size_t)g->nd * g->nc * nx; g->ix[s] = malloc(m * sizeof(int)); g->w[s] = malloc(m * 4);
#pragma omp parallel for
        for (size_t q = 0; q < m; q++) { double p = (g->xn[s][q] - g->x0) / g->dx; int i = (int)p; if (p <= 0) { i = 0; p = 0; } else if (i >= nx - 1) { i = nx - 2; p = nx - 1; } g->ix[s][q] = i; g->w[s][q] = (float)(p - i); } } }
static void drop(G *g) { for (int s = 0; s < 3; s++) if (!(s == 1 && g->ix[1] == g->ix[0])) { free(g->ix[s]); free(g->w[s]); } }
/* one day: value of control c in state (p, n, i); v1 = values tomorrow, vp = after the pause (both already carry the chance that the game goes on), rv = value after a loss */
static inline double day1(const G *g, int p, int n, int i, int c, const float *v1, const float *vp, double rv, const float *f1, const float *fp, double rf, double *pf_) {
    int nx = g->nx, nc = g->nc, s = p < 2 ? p : 2, l = p - 2, l2 = l + 1 < g->nL ? l + 1 : l; double lvl = p < 2 ? 1 + g->T_[p] : 1.1, up = lvl + .0005, x = g->x0 + g->dx * i, sv = 0, sf = 0, pv = p < 2 ? vp[KX(p + 1, 0, g->one)] : 0, pa = p < 2 && fp ? fp[KX(p + 1, 0, g->one)] : 0;
    for (int j = 0; j < g->nd; j++) {
        size_t q = ((size_t)j * nc + c) * nx + i; unsigned char f = g->fl[s][q]; double W = g->wt[j];
        if (f & LOST) { sv += W * rv; sf += W * rf; continue; }
        int m = n + ((f & GOOD) != 0); if (m > 3) m = 3; double y = g->xn[s][q];
        if (!(f & STOP) && x < up && x + g->bs[s][q] >= up && (n >= 3 || (n == 2 && up - x >= .005))) { if (y < up) y = up; m = 3; }
        if (m >= 3 && y >= lvl) { if (p < 2) { sv += W * pv; sf += W * pa; } else { sv += W * (.8 * .965 * g->usd * g->L[l] * (y - 1) + v1[KX(2 + l2, 0, g->one)]); if (f1) sf += W * f1[KX(2 + l2, 0, g->one)]; } }
        else { size_t b = KX(p, m, 0) + g->ix[s][q]; float u = g->w[s][q]; sv += W * (v1[b] * (1 - u) + v1[b + 1] * u); if (f1) sf += W * (f1[b] * (1 - u) + f1[b + 1] * u); }
    }
    if (pf_) *pf_ = sf; return sv;
}
/* policy iteration: outer rounds of (best control everywhere, then m sweeps under it). pol, val: P x 4 x nx */
void best(int nd, const double *wt, int nc, int nx, double x0, double dx, const float *xn[3], const float *bs[3], const unsigned char *fl[3], const double T_[2], int idle, int nL, const double *L, double usd, double fee, double g_, int outer, int m, int *pol, double *val) {
    G g = {nd, nc, nx, nL, idle, 0, x0, dx, usd, fee, wt, T_, L, {xn[0], xn[1], xn[2]}, {bs[0], bs[1], bs[2]}, {fl[0], fl[1], fl[2]}}; prep(&g); int P = 2 + nL; size_t S = (size_t)P * 4 * nx; float *V = calloc(S, 4), *V1 = malloc(S * 4), *Vp = malloc(S * 4), *N = malloc(S * 4); double gp = pow(g_, idle + 1);
    for (int o = 0; o < outer; o++) for (int k = 0; k <= m; k++) {
        for (size_t z = 0; z < S; z++) { V1[z] = (float)(g_ * V[z]); Vp[z] = (float)(gp * V[z]); } double rv = fee >= 0 ? Vp[KX(0, 0, g.one)] - fee : 0;
#pragma omp parallel for collapse(2) schedule(dynamic, 1)
        for (int p = 0; p < P; p++) for (int n = 0; n < 4; n++) for (int i = 0; i < nx; i++) {
            size_t z = KX(p, n, i); if (k) { N[z] = (float)day1(&g, p, n, i, pol[z], V1, Vp, rv, 0, 0, 0, 0); continue; }
            double b = -1e18; int bc = 0; for (int c = 0; c < nc; c++) { double v = day1(&g, p, n, i, c, V1, Vp, rv, 0, 0, 0, 0); if (v > b + 1e-9) { b = v; bc = c; } } N[z] = (float)b; pol[z] = bc;
        }
        float *t = V; V = N; N = t;
    }
    for (size_t z = 0; z < S; z++) val[z] = V[z]; free(V); free(V1); free(Vp); free(N); drop(&g);
}
/* the same policy over a fixed number of days: money and share funded-and-alive for each horizon, from (step 1, xs0, n0), a new account, a just funded one */
void evalpol(int nd, const double *wt, int nc, int nx, double x0, double dx, const float *xn[3], const float *bs[3], const unsigned char *fl[3], const double T_[2], int T, int idle, int nL, const double *L, double usd, double fee, const int *pol, double xs0, int n0, int nh, const int *hz, double *out) {
    G g = {nd, nc, nx, nL, idle, 0, x0, dx, usd, fee, wt, T_, L, {xn[0], xn[1], xn[2]}, {bs[0], bs[1], bs[2]}, {fl[0], fl[1], fl[2]}}; prep(&g); int P = 2 + nL, H = idle + 2; size_t S = (size_t)P * 4 * nx; float *V = calloc(S * H, 4), *A = calloc(S * H, 4), *nv = malloc(S * 4), *na = malloc(S * 4), *Z = calloc(S, 4);
    for (int l = 0; l < nL; l++) for (int n = 0; n < 4; n++) for (int i = 0; i < nx; i++) { double x = x0 + dx * i; V[KX(2 + l, n, i)] = (float)(.8 * .965 * usd * L[l] * (x > 1 ? x - 1 : 0)); A[KX(2 + l, n, i)] = 1; }
    float *Z1 = calloc(S, 4); for (int l = 0; l < nL; l++) for (int n = 0; n < 4; n++) for (int i = 0; i < nx; i++) Z1[KX(2 + l, n, i)] = 1;
    for (int k = 1; k <= T; k++) {
        const float *v1 = V + S * ((k - 1) % H), *a1 = A + S * ((k - 1) % H); int late = k - 1 < idle; const float *vp = late ? Z : V + S * ((k - 1 - idle) % H), *ap = late ? Z1 : A + S * ((k - 1 - idle) % H); double rv = fee >= 0 && !late ? vp[KX(0, 0, g.one)] - fee : 0, ra = fee >= 0 && !late ? ap[KX(0, 0, g.one)] : 0;
#pragma omp parallel for collapse(2) schedule(dynamic, 1)
        for (int p = 0; p < P; p++) for (int n = 0; n < 4; n++) for (int i = 0; i < nx; i++) { size_t z = KX(p, n, i); double a; nv[z] = (float)day1(&g, p, n, i, pol[z], v1, vp, rv, a1, ap, ra, &a); na[z] = (float)a; }
        memcpy(V + S * (k % H), nv, S * 4); memcpy(A + S * (k % H), na, S * 4);
        for (int h = 0; h < nh; h++) if (hz[h] == k) { double p = (xs0 - x0) / dx; int i = (int)p; p -= i; out[h * 6] = nv[KX(0, n0, i)] * (1 - p) + nv[KX(0, n0, i + 1)] * p; out[h * 6 + 1] = na[KX(0, n0, i)] * (1 - p) + na[KX(0, n0, i + 1)] * p; out[h * 6 + 2] = nv[KX(0, 0, g.one)]; out[h * 6 + 3] = na[KX(0, 0, g.one)]; out[h * 6 + 4] = nv[KX(2, 0, g.one)]; out[h * 6 + 5] = na[KX(2, 0, g.one)]; }
    }
    free(V); free(A); free(nv); free(na); free(Z); free(Z1); drop(&g);
}
