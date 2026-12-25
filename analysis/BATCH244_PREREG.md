# Batch 244: the final mix, and the size of a currency ticket

Written 25 Dec 2026, 09:37 UK, before any number of it.

Batch 243 passed with every currency ticket at 3 times the account. Look 47 showed that what a ticket makes rises step by step with what the recipe expects of it (0.4 bp where it expects 0.5 to 0.75, 2.9 where it expects more than 2.5). So the obvious next question: should a ticket be larger when more is expected? And what does the whole bot look like with everything that has passed?

## A. The size
Ticket = 3 x (expected gain / the average expected gain of 2010 to August 2015), never under 1 and never over 6 times the account, gold half. Counted on the years after that average: Sharpe after costs above the flat size in Sep 2015-2020 and in 2021-26, also with half a basis point more cost. Else it stays flat.

## B. The account, from where it stands today (Step 1, 5,192 dollars, two profitable days)
On top of the waiting version with the closing ticket once funded (batch 237), without and with the night side: currencies in every stage at 1x (the first weeks, to see real fills), 3x, and by expected gain if A holds.
Batch 233's six lines against the same without currencies, on both. By expected gain replaces 3x only if it makes more money in both eras, is not less often funded in any cell, and also at half a basis point more cost and two thirds of the edge.
Information: today's live bot from the same day; each start day since 2 November 2026.
A pass is flagged for Dru; nothing goes near the live bot without his OK.
