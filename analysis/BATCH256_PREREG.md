# Batch 256: should QuantLab's breakout trades stay on once the account is funded?

Written 25 Dec 2026, 20:09 UK, before any number of it. Dru (20:07): "see any flaws ab our strategy in this period compare it to the old one nd analyse anything to add".

**What the days since 2 November showed** (nov_look4.json, already public): the version now loaded and the old bot were funded one day apart (24 and 23 November). The gap between them opened after that, and more than half of it on one day: on 17 December the old bot made +9.4%, the new one +4.2%, because QuantLab is off once funded. It was a breakout day, the kind the new version does trade in the steps.
**What is known:** batches 205 and 206 kept those trades on once funded at up to 4x and more: worse in 2015-20, better in 2021-26. Never asked at the steps' own limit of 2.5x, nor next to the closing ticket, the cushion and the currency tickets.
So the question comes from one good day, which is the weakest reason there is. **Every day from 1 November 2026 on is therefore left out of the test.**

**Arms** (everything else = the final mix): once funded QuantLab trades openings beyond the overnight range, (a) at most 2.5x the account, (b) at most 1.25x. Ticket 0.7% as for the other rules.
**It is kept if**, against the final mix: money of one account over two years at least +5% (mean of full and half edge) in both eras and no cell more than 1% behind; a lost account bought again not behind in either era; the ladder's middle after three years ahead in at least 3 of 4 cells; at most 2 points fewer accounts alive after two years in any cell; ahead in both eras with half a basis point more per currency ticket.
The pick is made on 2015-20 only; 2021 to October 2026 confirms. If an arm passes, its three neighbours of batch 206 (0.05 of a day's range more, less, the night since 04:00) must be ahead in both eras too before Dru hears of it as a pass.

**For information (no test):** the loaded version since 2 November, part by part and day by day, next to the old bot, and one account started on each day since then with each part left out.
