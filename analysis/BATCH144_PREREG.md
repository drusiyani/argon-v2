# Batch 144 pre-registration (main session, 22 Dec 2026 ~16:40 UTC) - "noise trend": a stronger intraday trend rule

Written before any result. Research only: engine/, research/, mirror/, prop/ untouched by this batch. New: analysis/noisetrend.py,
analysis/batch144.py, .github/workflows/batch144.yml, and an optional flag `nt` in analysis/challenge.py (absent = unchanged).

Why (Dru, 22 Dec: "heavy research into what can improve this strategy"). Per-rule net R on the live-latency build (b142 r30):
QuantLab +38.7 / +222.6 (2015-20 / 2021-26), expiry +10.0 / +25.5, but noise band -19.7 / +24.3 and ATR band -35.4 / +46.2. Two
of the four rules carry almost no edge of their own; b119 showed they cannot simply be DROPPED (the campaign needs the
trades), so the question is whether a better rule can stand beside or replace them.
Candidate: the published "Noise Band Trend" rule (a viewer's rule shown by Algovibes, Dec 2026; PDF spec as rebuilt in
github.com/Darthh/NasdaqBacktests). Rebuilt by at least three independent parties; designed on 2020+ data, and one rebuild
(thetrademethod.com) reports +0.12R a trade on 2011-19 at 1 tick of slippage and NEGATIVE at 1 point. So 2015-2020 is
out of sample for the rule's author, and costs are the main risk.

The rule (all numbers from the published spec; 0 free parameters here). NQ, 5-minute candles built from the continuous session
(overnight included). At each candle close from 09:40 to before 15:00 New York, long if ALL of: close > EMA16; EMA16 higher
than 3 candles ago; close > highest high of the previous 8 candles; efficiency ratio over 20 candles > 0.40; close >
max(open, previous close) x (1 + m), m = mean over the 14 previous full sessions of |close at this minute / open - 1|. Short
is the mirror image. First signal of the day only. Entry: next minute's open + 1 tick (then the campaign's own latency and
2-tick late-entry slippage). Stop 2 x ATR14 (simple average of the 5-minute true range). Exit: the stop, or 15:55 (the plain
exit both sources found better; the 3.5 x ATR trail is a diagnostic only). Skips as the noise band rule: roll days, bad
days, first 21 sessions, Fed days; Argon's 0.1R cost cap applies.

Arms (all at lagfrac 0.10 = 6 s, the fast entries going live on 23 Dec; G steps, Gotobi 1.00/1.00/0.75, at most 2 Nasdaq
tickets, no opposing tickets, core out during shorts, same 0.9% / 0.5% risk per ticket):
- ref: the four live rules. - nt_add: plus noise trend. - nt_for_nb: noise trend replaces the noise band.
- nt_for_both: noise trend replaces the noise band and the ATR band.
Diagnostics: drop_both (no replacement), so a win can be attributed; trail exit; per year; long / short.

Decision. An arm passes only if ALL of:
(a) the campaign bar vs ref in both eras: funded 1-yr survival >= ref - 1 pt, accounts bought <= ref + 0.10, AND (net path:
    lockbox2010 half edge >= +3%, full edge not lower, databento full >= 90%; OR speed path: funded within 3 months >= +3 pts
    in both eras, lockbox2010 half >= 99%, databento full >= 95%);
(b) the rule's own net R per trade (Argon's costs, its own entries) > 0 in BOTH 2015-20 and 2021-26, and still > 0 in both
    with 1 extra point of cost per trade (the CFD spread is ~1 point);
(c) coin-flip control: its total net R beats at least 95% of 1,000 runs with random directions on the same signals (same
    stops and exits), over 2015-2026 together;
(d) ES holdout: the same rule on ES (never used by its author's tuning on NQ) has gross R per trade > 0 in both eras.
If several arms pass: the highest lockbox2010 half edge wins, unless a simpler arm (nt_add) is within 3%.
Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation. Three judged arms: noted as 3 more trials.
A pass is only flagged for Dru; nothing goes near the live bot without his OK, and it would first need live code + parity.
