# Batch 258: does the night's side matter for a trend trade on stock markets nobody here has asked yet?

Written 25 Dec 2026, 20:47 UK, before any number of it. Dru (20:43): "dont do bigger we need look for smt else analyse everything".

**The question left open.** Batch 214's rule takes the noise trend only in the direction of the half of the overnight range the opening candle closed in. On the Nasdaq the trades it drops lost money, it needs no bigger size, its code is written and switched off - but one of its checks failed (the range counted from 04:00), so it was never loaded. The Nasdaq's years are used up. What can still decide it is other markets.
**Seen already:** Nasdaq, S&P 500, Dow, Russell (batches 210, 214, 216). **Never looked at:** the same split anywhere else. The noise trend itself earns nothing outside the US indices (batch 149); that does not matter here, only the gap between the two halves of its trades does.

**Markets that decide** (stock indices, own cash open = 09:30 on the shifted clock, night 18:00 to 09:29 of that clock, exactly batch 209's loader): DAX, FTSE 100, Euro Stoxx 50, CAC 40, Nikkei 225, ASX 200, Hang Seng. Dukascopy one-minute bid bars, 2010 (or their first year) to 2026. Read only: gold, silver, oil, EURUSD, GBPUSD, USDJPY.
Rule code, costs and cut-offs as in batch 214; result in R a trade; "towards" = position in the night's range on the trade's side at least one half, "against" = under one half.
**It holds if** the seven together have towards minus against above 0.05R with less than 5% luck (days drawn with replacement, all markets of a day together), at least five of the seven are above 0, and both halves of the years (to 2018, from 2019) are above 0.
**If it holds** the rule goes to Dru as an addition, provided it also keeps every line in the final mix (batch 257's information part). **If not** it is closed for good: no other nights, lines, markets or sizes.
