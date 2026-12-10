# Batch 110: fixing the core (pre-registered 10 Dec 2026)

Dru: the core is the problem (Oct 2026 core -8.3%, 2 Nov - 9 Dec -6.0%, while the rules made +18%; core -28.8% in 2022).
Three structural changes, two from Gemini's audit (10 Dec), one from Claude; none is in lab/TRIED.md. Rules unchanged.
1. `anchor`: core weight clip(20 / VXN, 0.25, 1.5) instead of min(1.5, 1-year median VXN / VXN). The rolling median
   follows a long high-VXN stretch up, so the core goes back to ~1x through a long bear (2022) (Gemini).
2. `expanding`: min(1.5, median of ALL VXN prints so far / VXN) - same idea, no fixed number.
3. `S&P 30%` / `S&P 50%`: core is 70/30 or 50/50 Nasdaq / S&P (same total weight). The S&P fell far less in 2022.
   (Its worst point is taken as if both lows came at the same moment - conservative. Half edge removes half of the
   Nasdaq's average, more than the blend's - also conservative.)
4. `flat in shorts`: the core is out while a noise-band or ATR-band SHORT Nasdaq trade is open (Gemini B2). This also
   ends the long-core / short-rule overlap that The5ers' rules may frown on. Pre-check printed first: the Nasdaq's
   move inside those short trades, by era.
Combos: `anchor + flat in shorts`, `anchor + S&P 30%`.
All on the middle setup with b107's bot-like trades. **Discovery rule (lab lesson 4):** a change must first raise the
core's own Sharpe in 2010-2020 (lockbox2010) - printed for every variant; then, in BOTH prop eras, half-edge campaign
net $ >= mid's, median months to funded <= mid's + 0.1, single-attempt funded % >= mid's - 3, November replay at least
as good. Among those, highest 2021-26 half-edge net wins. None: core unchanged.
