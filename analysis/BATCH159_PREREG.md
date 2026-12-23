# Batch 159 pre-registration (main session, 23 Dec 2026 ~11:35 UTC) - how the stops are executed

Written before any result. (b28 was about switching rules off after losses, not about stop orders; b136 / b142 tested break-even stops and exit delay. How a stop itself is triggered has not been
tested on any rule, and the noise trend is new.) Question: is it better to leave when a candle CLOSES beyond the stop than when the price touches it? Short spikes through obvious levels often come
straight back (Osler 2005 on stop clusters), but a real break costs more by then. For a random walk the two are equal, so the sign is an empirical question.
Same entries, same stop levels, same size (1R = the original stop distance), costs as always (1 tick of slippage on every stop exit):
  touch = today: out at the stop price the moment it trades;
  s1 (primary) = out at the next minute's open after a 1-MINUTE close beyond the stop; a hard server stop at 1.5R from the entry catches crashes;
  s1h2 = the same with the hard stop at 2R;   s5 = after a 5-MINUTE close beyond the stop, hard stop at 2R.
QuantLab: applies to its first stop and its trailing stop alike, monthly variant re-pick redone on the changed trades. ATR band: later re-entries of the day redone. Noise trend: as is.
Step 1 (own R, all days): s1 passes if the total net R of the three NQ rules together is higher in 2015-20 AND in 2021-26, the pooled NQ day-by-day difference has t >= 2.5 over 2015-26, and the
same total on ES is not lower in either era. 2010-15 is reported. s1h2 and s5 are reported and can be used only if s1 passes and they beat it in every one of these numbers.
Step 2 (only if step 1 passes): campaign against N at both financing levels, b147's bar as in b157. Flagged for Dru only.
