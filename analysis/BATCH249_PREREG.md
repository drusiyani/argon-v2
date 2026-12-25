# Batch 249: the balance between the Nasdaq and the currencies

Written 25 Dec 2026, 12:32 UK, before any number of it. The final mix (batch 244) keeps every Nasdaq size as it was before the currency tickets existed and puts them on top at 3x a ticket. The two have nothing to do with each other (correlation by day about 0) and the currencies are the steadier half (Sharpe 2.3 to 2.6 against 1.2 to 1.5). An account that dies at -10% should then hold less of the wilder half and more of the steadier one. Known already: with the Nasdaq unchanged 6x a ticket makes more and fails when a ticket costs half a basis point more or the edge is halved (batch 243). Not known: anything with a smaller Nasdaq side beside it.

**Arms** (Nasdaq = core, rule tickets, Tokyo leg and closing ticket; steps and funded alike unless said; the currency size is the real one, not shrunk with the rest):
1. Nasdaq x0.85, currencies 3x
2. Nasdaq x0.7, currencies 3x
3. Nasdaq x0.85, currencies 6x
4. Nasdaq x0.7, currencies 6x
5. Nasdaq x0.5, currencies 6x
6. in the steps Nasdaq x0.7 and currencies 6x, once funded as now (x1, 3x)
Reference: the final mix (Nasdaq x1, currencies 3x). From the real account's state (Step 1, $5,192.20, two good days).

**Lines, against the final mix:** the six of batch 233, with the money line at +5%: the average after two years of one account that is not replaced up by at least 5% in both eras (mean of full and half edge); no cell more than 1% lower; funded within two years not more than half a point lower in any cell; funded within three months not more than 2 points lower; the account that is replaced not lower; the ladder's middle after three years not lower in at least three of four cells. And with the currency tickets half a basis point dearer, and at two thirds of their edge, still not below the final mix under the same stress.
A second question, only reported: which arm has the highest share of accounts funded and the highest middle result, since this one account is the one there is.

**What it is for:** nothing now. The currency tickets start at 1x and have never had a real fill. If an arm passes, it is the size to put to Dru after about thirty real tickets whose costs match, instead of going back to 3x beside a full Nasdaq side. Nothing goes near the live bot without his OK.
