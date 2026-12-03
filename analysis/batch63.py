"""Batch 63: commodity carry sleeve on the annualised c.1 / c.2 basis (rules: analysis/BATCH63_PREREG.md)."""
import os, sys, math
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from batch62 import run


def carry_score(m, k, S, dates, ret, roll):
    """ln(c.1 / c.2) x contracts per year (c.1 changes in the last 252 sessions). Positive = backwardation."""
    d = dates[k]
    if not all(d in S[m][i] for i in (1, 2)): return None
    f1, f2 = S[m][1][d][0], S[m][2][d][0]
    if min(f1, f2) <= 0: return None
    n = sum(1 for x in dates[k - 251:k + 1] if x in roll[m])
    if not 3 <= n <= 13: return None
    return math.log(f1 / f2) * n


if __name__ == '__main__': run(63, [('Commodity carry (annualised basis, long backwardated, short contango)', carry_score)])
