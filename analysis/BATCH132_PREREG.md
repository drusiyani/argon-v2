# Batch 132 pre-registration (Dru's question, 13 Dec): U1 sizing on today's bot

Written 2026-12-13 ~19:00 UK, before any result. Research only (live-bot freeze tonight).
Reference = today's bot (pf + tflat, Step 2 0.85, payout timer fix, Gotobi 1.00/0.75 got_free) + f_tflat (b131).
U1 (b113/b114, last tested on the old simulator without pf / tflat / Gotobi): Steps core 0.75x, rules x1.8 (0.9%),
vol brake 1.5%; funded core 0.5x, rules 0.6. b118 found U1 lost to base on 2010-20 after the entry-timing fix - this is a
re-test on today's bot, not a new idea, so the bar is the standard one, unchanged:
lockbox2010 half-edge net >= +3%, full-edge net not lower, databento full-edge net >= 90%, 1-yr funded survival not more
than 1 point lower in either era, realized size ratios <= 1.30.
Runs: U1 + today; U1 + today + 2% payout buffer (b114's pick; a payout habit); U1 + today with funded core 0.67x
(b114's compliance fix). Gemini's Bitcoin / gold-oil batch becomes b133.
