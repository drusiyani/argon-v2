# Batch 251: more places to look for the same thing (currency tickets)

Written 25 Dec 2026, 17:09 UK, before any number of it. Dru: "keep looking like theres gotta be smt analyse everything".

Nine ways to make a currency ticket BETTER have failed today (batches 245 to 247). This batch asks whether there are more tickets of the same kind that the machine of batch 243 leaves out, in four ways that all follow from how it is built, not from results:
1. **Every pair.** Batch 243 left out the pairs that cost more than 1.6 bp, although the rule itself (share x push - cost > 0.5 bp) already takes care of the cost. In: AUDCHF, GBPCHF, EURNZD, AUDJPY, GBPNZD, AUDNZD, AUDCAD, NZDJPY at the account's
   measured cost (1.83, 1.82, 1.93, 2.08, 2.08, 2.22, 2.23, 3.36 bp all in; minutes since 2012, AUDJPY since 2005).
2. **Each currency's own minutes.** The machine finds minutes in thirteen pairs taken together; an order flow of one currency alone (Toronto's or Sydney's day, a Swiss fixing) is thinned out there. So after the usual choice (at most eight), the same choice is made for each of the eight
   currencies in the pairs that hold it (25 pairs with data): |t| >= 5, the strongest first, 20 minutes from every minute already taken, at most eight more. A ticket there is in one of the seventeen pairs, and it holds that currency.
3. **Chosen every quarter** instead of every 1 January, from the five years before.
4. **Three lengths of push.** The machine run with pushes of 3, 5 and 10 minutes side by side, each with its own minutes and shares; the ticket with the largest expected gain first, never two at once.

**Lines, against batch 243's tickets, all of them** (the same as batch 247's): at least 10% more bp a year in Sep 2015-2020 and in 2021-26; Sharpe not lower in either; more in both with half a basis point more cost; at least 16 of 17 years above 0; the daily difference over all
years t >= 2. If two or more pass, their sum is one more version with the same lines against the better of them. What passes goes to the account in a later batch. If none passes, the machine stays as it is. Nothing goes near the live bot without Dru's OK.
