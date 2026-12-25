# Batch 228: can the waiting version cope with bigger accounts, and at what sizes?

Written 25 Dec 2026, 03:00 UK, before the code ran on real data.

**Where it comes from.** Dru (02:46): he wants to scale his funded accounts and in the end buy a 50K; (02:49) think hard about whether the strategy could cope
with that, make a plan and adjust it. The live bot stays as it is (he said no to loading the waiting version). Everything here is on paper.

**What is different on a bigger account** (The5ers' catalogue and rule pages, read 25 Dec 2026)

| family | sizes on sale | day limit | total limit | payout | grows |
|---|---|---|---|---|---|
| H5 | High Stakes 5K $35, 10K $69, 25K $176 | 5% | 10% | 80% every 14 days, from $150 | +10% and 3 good days: 5-7.5-10-12.5-15-20-25-30-40-50-60-70-80-100-125-150-175-200-250-300... |
| H4 | High Stakes 50K $249, 100K $405, and every level from 50K to 200K an account grows into | 4% | 8% | same, at most $3,000 / $4,000 a time | same ladder |
| W | Winter Plan 50K $89, 100K $139 | 3% | 10% | at most 1 / 2 / 3% of the account at 80 / 90 / 100% after 0-7 / 8-12 / 13+ days of 0.2%, best day under half | no |
| S | Summer Plan 50K $99, 100K $149, 200K $299 | 3% | 10% | at most $1,000 / 2,000 / 3,000 at 80%, best day under half | 50-60-70, 100-125-150-175, 200 not |

High Stakes payouts need 3 profitable days: counted afresh for every payout here (the strict reading of the firm's FAQ; the older batches had no such rule).
The bot's own day stop (4%) and its overnight server stop (4.6%) are written for a 5% limit.

**The strategies do not change.** Same day records as batch 225's reference (steps: core 1.0x, tickets 0.9%; funded: core 0.75x, tickets 0.7%; the cushion of
batch 213; QuantLab in the steps only). What may change per family: the share of the core and of the tickets in the steps and once funded, the bot's own day
stop (the server stop sits 0.4 points inside the firm's limit), how much profit stays in after a payout, the strength of the cushion.

**The simulator** is new (`plan.c`): several accounts on the same days, each under its own rules, minute by minute. It must first agree with `batch106.py` on the
5K: 40 single histories per era and edge, day by day (equity within 0.02%, same step) until the account is lost, and the averages over two years within 3%
(one account) and 5% (lost accounts bought again). If not, nothing below counts.

**Steps, fixed now** (choose on Sep 2015-2020, mean of full and half edge; 2021-26 only confirms)
1. *As it is.* The waiting version with nothing changed on H5 25K, H4 50K and 100K, W 50K and 100K, S 50K, 100K and 200K: how often a bought account is funded, how long
   it takes, money a year with a lost account bought again over three years.
2. *Simple rule.* All sizes, own stop and server stop shrunk by day limit / 5%.
3. *Fitted.* Money a year over three years, lost accounts bought again at list price: first the funded shares (core x tickets, 0.25 to 1.15), then the shares in
   the steps (0.4 to 1.15), then the own stop (60 / 70 / 80 / 85% of the day limit), then the profit left in (0, 4, 8, 20% after the first payout; the first in full or not) and the
   cushion (0, 0.5, 1), and the shares once more.
4. A family takes the fitted set if it makes at least 5% more than the simple rule in 2015-20 and is not more than 3% behind it in any cell of 2021-26. Otherwise the simple rule. H5 keeps its sizes
   unless a set makes at least 5% more in 2015-20 and is ahead in both cells of 2021-26 (batches 221, 225 and 227 already looked there).

**"It can cope" means**, with the setting taken, in all four cells (both eras, full and half edge): at least 40% of the bought accounts get funded, money a year is above zero, and
the money is at least 1.5 times what a replaced 5K makes in the same cell. Per account size, not per family.

Read as well: no edge at all (what the fees cost if the strategies stop working), the account's typical size after three years.
Nothing here touches the live bot. What copes goes into batch 229 (the way there).
