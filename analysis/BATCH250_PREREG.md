# Batch 250: which account suits the bot now that it has the currency tickets?

Written 25 Dec 2026, 17:03 UK, before the code ran on real data.

**Where it comes from.** Dru (16:22): "keep looking like theres gotta be smt analyse everything"; earlier: he wants to scale funded accounts and in the end buy a 50K. Batches 166 and 228 to 230 asked which account and
which order of accounts suits the bot, but BEFORE the currency tickets (batches 239 to 249) existed. Those are a different animal: small, steady, more than twice as much gain per swing as the Nasdaq side. A steady part is worth most
where the account is big and the limits are tight, and the firm sells 100K accounts for $139 to $149 with a 3% day limit that the Nasdaq side alone could not live with (batch 228: 8 to 17% funded as it is).
This is information for the owners of the accounts (Dru's parents), never a reason to buy by itself. Nothing here touches the live bot.

**Rules** (The5ers' catalogue and rule pages, read 25 Dec 2026)

| | price | steps | day / total loss | once funded | payouts |
|---|---|---|---|---|---|
| High Stakes 5K, 10K, 25K, 50K, 100K | $35, 69, 176, 249, 405 | +10%, +5%, 3 days of 0.5% each | 5 / 10% (50K to 200K: 4 / 8%) | grows at +10% | 80%, every 14 days, 50K+ at most $3,000 / 4,000 |
| Winter 50K, 100K (at most two of each) | $89, 139 | +10%, +5% | 3 / 10% | never grows | every 14 days, 0.5% new profit, best day under half; at most 1 / 2 / 3% of the account at 80 / 90 / 100% after 0-7 / 8-12 / 13+ days of 0.2% |
| Summer 50K, 100K, 200K | $99, 149, 299 | +10%, +5% | 3 / 10% | grows (200K not) | 80%, best day under half, at most $1,000 / 2,000 / 3,000 |
| Summer one step 100K | $249 | +10%, best day under half | 3 / 6% | grows at +10% | 75%, best day under half, at most $2,000 |
| Bootcamp 20K, 100K, 250K (one method on one account only) | $22 + 50, 95 + 205, 225 + 350 (second part once funded) | +6% three times (on a quarter / half / three quarters of the size; 250K: on 100K, 150K, 200K) | none / 5% | 3% = pause for the day, 4% total; grows by a quarter at +5% | 50%, from the second level 75%, every 14 days |

**The strategies do not change.** Same day records as the final mix (batch 244): core, Nasdaq tickets, the closing ticket once funded; the currency tickets are now a separate stream (their size does not hang on the Nasdaq tickets' size).
What may change per account: core, Nasdaq tickets (shares of today's sizes) and currency tickets (times the account), in the steps and once funded; our own day stop (60 / 70 / 80% of the firm's); for Winter how many good days to wait for before asking.

**The simulator** `plan2.c` = `plan.c` plus the currency stream, one-step and three-step accounts, a day pause, a second fee and the best-day rule in the steps. It must first repeat `plan.c` on the 5K and the 50K: with currency tickets at 3x
built in (batch 249's way) and as a stream, average money and funded share within 0.5% / 0.3 points. If not, nothing below counts.

**Steps, fixed now** (chosen on Sep 2015-2020, mean of full and half edge; 2021-26 only confirms)
1. *Fitted.* For every account: money a year over three years, a lost account bought again at list price, looked for one size at a time from two starts (currencies only at 6x; the final mix shrunk by day limit / 5%), until nothing gains 0.5%.
   Only settings with at least 60% of bought accounts funded at BOTH edges count (batch 230 asked for 42%). Currencies at most 10x (30 bp stop = 3% of the account).
2. *It holds* if in 2021-26 at least 50% are funded at both edges, money a year is above zero in all four cells, and at least half of the money stays (both eras) with each of: half a basis point dearer; the currencies' edge at two thirds;
   one currency ticket in a thousand losing 200 bp more (a flash crash through the stop). Otherwise the account's setting is the next smaller currency size that holds, and that is what is reported.
3. *The comparison* is with the 5K as it runs from here (final mix, currencies 3x) bought again when lost. An account is called **clearly better for the bot** if per year it makes at least twice as much money at the full AND the half edge in both eras,
   its middle history after two years is above zero in all four cells, and with no edge at all it costs less than $1,000 over three years.
4. *The way there*, for information: from today's real 5K ($5,192, step 1, two good days), over three years, what the next purchases out of payouts would be (an order is allowed to buy only when payouts cover its price twice): 10K > 25K > 50K
   (batch 230 / look 16's ladder), and Winter 100K > Winter 100K > Winter 50K > Winter 50K, 10K > Winter 100K, Summer 100K; and the same with the first Winter 100K paid by the owners at once. Middle, average, unlucky tenth, no edge.

**What this cannot tell**: no currency ticket has had a real fill yet. Everything hangs on the real cost, so whatever comes out is "after about ten real tickets have shown the cost", not before. Winter and Summer are offers for a limited time.

**Note, 17:24 UK, before any result:** the first run stopped at its own check, as written above: with the whole edge both simulators agree to the cent, with half of it one cell was 0.7% apart (3,475 against 3,451). Cause: the old one takes the missing half off the whole day's path from
its first minute, the new one took it off at the ticket. The new one now does it the old way. Nothing else changed; no account had been looked at.
