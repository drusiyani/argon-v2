# Batch 268: the opening line as the bot could really run it (prices only)

Written 26 Dec 2026, 04:03 UK. Batch 267 passed: a line on the night's move and the push before the open, each times how busy the night was, tells which way the Nasdaq goes from 09:28 to 09:40; once funded, half size, it adds 17 / 8 and 19 / 17% in the account. But "busy" was the futures' volume, and the bot only sees a broker's prices (look 61: a broker's own tick volume is a poor stand-in). Look 63, 2010-20 only: how far the price travelled in the night is as good (correlation 0.153 / 0.186 on the Nasdaq / S&P 500 against 0.156 / 0.170 with the volume).

**The line, prices only.** As batch 267, with v = log of the night's path (sum of the absolute 5-minute moves from 18:05 to 09:25) over its 20-day average, cut at +-1.5. Fitted once on 2010-20, Nasdaq and S&P 500 futures together (ridge 50, no constant); the line for the strongest third and fifth from the same years.

## Step 1: does the stand-in hold on 2021-26?
(These years were asked once by batch 267; this is about the measure, not a new find.) HOLDS if on the Nasdaq futures 2021-26: correlation at least +0.08, strongest third at least +4 bp before costs with t >= 2 and more than 0.8 bp in both 2021-23 and 2024-26; AND, with every number (night, push, path, averages, result) taken from another broker's Nasdaq CFD alone (Dukascopy): strongest third at least +4 bp with t >= 2 on 2021-26, and on the futures' strong mornings the CFD says the same side at least 90% of the time.
## Step 2: the account, if step 1 holds
As batch 267 step 2 (once funded only, 0.35% at risk, stop 0.3 of a day's range, same reference, same seven lines, days of 2010-20 forecast without their own year). Arms: strongest third, strongest fifth. Stress as there, with the busy measure swapped for one-minute moves, one-minute ranges and the real volume at the same weights.
A pass is what goes to Dru, as a new small trade for the funded stage. It would be built on a branch, switched off, checked on the account's own bars, and only loaded with his OK.
