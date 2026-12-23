# Batch 154 pre-registration (main session, 23 Dec 2026 ~01:00 UTC) - fading stretched FX moves at quiet hours

Why. Measured live 11-23 Dec, The5ers charges FX almost nothing: EURUSD, GBPUSD, USDJPY show a zero spread day and night plus $4 a lot round trip
(~0.4 bp); USDCAD ~0.7, EURJPY ~0.9. Every FX idea so far was tested at 0.7-1.5 pips. A reversal effect in quiet hours (dealers paid for absorbing
flow when few others quote) is the classic candidate that only works at this cost, and it would be unrelated to everything we trade.
Trap: bid-only bars fake reversals whenever the spread widens, so bid AND ask minutes are used and every price is the mid.

Step 1, design era only (2010-2014, used by no campaign): analysis/fxmr.py. 8 pairs (EURUSD GBPUSD USDJPY USDCAD AUDUSD USDCHF EURGBP EURJPY), 3 windows
(00-05, 07-15, 17-20 UTC), averages over 30 / 60 / 120 / 240 minutes, entry at 2 / 3 / 4 scaled deviations, out at the average, after 120 minutes, at the
window's end or 2 deviations further out. Cost 0.55 bp a round trip. The rollover hours (20:30-24:00 UTC) are left out on purpose: The5ers bans EAs that
scalp the rollover.
Lock rule: pool the 8 pairs (equal weight, by day). The cell with the highest pooled t is locked only if pooled t >= 3 after costs, at least 5 of 8 pairs
are positive, all neighbouring cells (next L, next Z, same window) are positive too, and n >= 500. If no cell qualifies the idea is closed and the later
eras are never looked at.
Step 2 (only if a cell is locked): that ONE specification on 2015-20 and 2021-26, never re-tuned. Pass needs: net > 0 in both eras, still > 0 at 1.5x cost in
both, pooled t >= 2.5 over 2015-26, at least 5 of 8 pairs positive over 2015-26. Then a separate campaign pre-registration.
