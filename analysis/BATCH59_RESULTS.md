# Batch 59 results (2 Dec 2026): European-open overnight drift - REJECTED (real before costs, too small after)

Rules: BATCH59_PREREG.md. Clean pass needs gain >= 0.05 and luck <= 0.10 in BOTH eras.

| Version | 2011-20: windows, gross bp, net bp, gain, luck | 2021-26: windows, gross bp, net bp, gain, luck |
|---|---|---|
| Every day, 01:00-04:00 | 2321, +2.23, -0.31, -0.155, 0.99 | 1195, +1.39, +0.77, -0.013, 0.65 |
| After a down day only | 1050, +1.78, -0.78, -0.082, 0.96 | 561, +2.94, +2.32, +0.026, 0.35 |

The paper's drift is there before costs in both eras (+1.4 to +2.9 bp a window), but a daily round trip costs ~2.5 bp
when NQ traded at 2,000-8,000 (2011-20) and ~0.5 bp now, so it never pays its way. Already captured for free by the core,
which holds through the night. Two trials added (about 356 total).
