# Batch 156 pre-registration (main session, 23 Dec 2026 ~11:15 UTC) - be in before the candle closes, not after

Written before any result of this batch. What is already known (0-trial measurements of this morning, both in the repo):
* analysis/sigsec.json (Dukascopy Nasdaq ticks, 4,874 official signals since Sep 2015): in the FIRST SECOND after the signal candle closes the price moves 0.56 bp in the trade's direction on
  average (t 17.5; 0.022R; QuantLab 0.037R). It then stays there for ~6 s and gives back about a third by 15-20 s (2021-26: 0.65 bp at 1 s, 0.23 bp at 18 s).
* analysis/minopen_*.json: the futures minute bars agree with the ticks (open -> next open: QuantLab +0.047R / +0.015R; ticks at 60 s +0.049R / +0.019R).
* So b141's "3 s instead of 18 s is worth +8-10% net" was an artefact of drawing a straight line between two minute opens. The real path is a jump at second 0-1. 3 s and 18 s are about
  equal; being in BEFORE the close is the only way to miss the jump. This batch measures that, including the signals that would have been wrong.

Method. Candidates = every official QuantLab, noise-trend and ATR-band entry since Sep 2015 (cost <= 0.1R) plus every near miss: a noise-trend candle (before the day's first official
signal) or an ATR-band 15-minute mark (before the day's first official entry) whose rule would have fired if the close had been up to 3 bp different. Ticks around each close from Dukascopy
(Actions only, /tmp). The rule is re-evaluated with the price X seconds before the close as the close (all other inputs are finished candles). Seen early -> filled L seconds after the
decision. Not seen early but true at the close -> filled +3 s after the close, as now. Seen early but false at the close (or the other side) -> closed again at +3 s: its loss plus one round
trip of costs (0.75 bp spread + the 0.75-point allowance) is charged to the arm.
Arms: P2 (primary) = decision at -2.0 s, fill at -0.5 s (the bot's present compute time fits in 1.5 s); P1 = decision at -1.0 s, fill at -0.7 s (needs pre-computed trigger prices);
P5 = decision at -5 s, fill at -3 s. Reference L3 = +3 s (the fast path that went live today); also L18 (the bot until yesterday).

Step 1 (own R, all three rules together, per official signal, false alarms included): P2 passes if its gain over L3 has t >= 3 in 2015-20 and in 2021-26 and is > 0 in 2025-26 alone.
Step 2 (campaign, live setup = noise trend + QuantLab + ATR band + expiry, G steps, core 1.0/0.75, Gotobi leg): entries of the three rules at the measured tick prices instead of
"6 s along a straight line + 2 ticks"; false alarms added as their own small losing trades. P2 passes if, against L3, 2015-20 half edge >= +5%, 2015-20 full, 2021-26 full and half not
lower, 1-year survival >= -1 pt and accounts <= +0.10, at BOTH financing levels (6% and the measured 0.73%). P1, P5 and L18 are reported, not used to pick.
A pass is flagged for Dru; nothing changes in the live bot without his OK.
