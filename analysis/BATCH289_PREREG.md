# Batch 289: our Nasdaq trades on January 2005 to 4 June 2010, minutes they have never seen

Written 28 Dec 2026, 23:15 UTC. Dru, 23:08 UK: "yh nd look harder" (yes to the public archive FutureSharks/financial-data: Oanda's one-minute prices, 2005 to May 2020). Opened so far: only counts of minutes, holes and jumps (clean: the cash session has a tick in 373 of 390 minutes in 2005, in 388 to 390 from 2006 on; the jumps sit at the minute of the Fed's cuts of 17 August and 18 September 2007 and 22 January 2008). No return of any rule has been computed on it.

**Why it matters.** Every rule that trades the Nasdaq now was found and chosen on June 2010 to 2026. Those years have been looked at from 288 sides. 2005 to June 2010, with the crash of 2008 in the middle, is an exam none of them has sat, and the last one there is.

**Data.** NAS100_USD, SPX500_USD, US2000_USD, turned into the lab's file format by analysis/oanda.py (its rules for holes and half days are written there). Prices times 10, so that the rules' costs in points are today's costs in basis points (the index stood at 1,050 to 2,240 then, at 11,000 to 26,000 since 2021), plus the account's .72 bp on top. Fed days left out, as live. The programs are the ones of the lab, unchanged (look55.tickets, noisetrend, batch280.line, batch281.habit, batch235.ticket).

**Step 1, the control (before anything of 2005-10 is computed).** The same programs on the archive's own June 2010 to 13 May 2020 against the futures of the same days. The archive may be used if, for all tickets as live (below), the daily results have a correlation of .8 or more and the average a day is within a third of the futures' own, and for the noise trend with the night's side the average R has the same sign. If not: no verdict, nothing more is computed.

**Step 2, the exam, once.** % of the account a day at the live sizes of the steps (.9% / .9% / .7% at the stop; QuantLab at most 2.5x, any ticket at most 8x).
- **A. All tickets as live** (QuantLab only when the open leaves the overnight range, the noise trend only with the night's side, ATR band, expiry): HOLDS if above 0 with t >= 1.65; WARNS if 0 or less; between: silent.
- **B. The night rule** (chosen on 2010-26, live since today): the noise trend's trades with the night's side less those against it, in R: HOLDS if above 0 with t >= 1.65; WARNS if 0 or less.
- **C. Near-misses on the shelf**, after 1.1 bp a trade: the opening line (strongest third), six o'clock, half past one, the closing push (live once funded), after the bell. Each HOLDS if above 0 with t >= 2 on the Nasdaq and above 0 before cost on the S&P 500 or the Russell. Five questions: luck alone would pass one in nine times.
- Read only: every rule alone, QuantLab inside the range, years, 2008 alone, the S&P 500's and the Russell's own tickets, the always-on Nasdaq at its VXN weight after financing, the whole mix (yearly result, worst day, deepest hole, Sharpe).

**What follows.** A or B HOLDS: said to Dru as what it is, five more years. A or B WARNS: said just as plainly, and what it means for 2027 (a smaller expected edge), but nothing is switched off by itself, since the sixteen years after it are nearer to today. What holds in C goes to the account test (batch 290). Nothing gets bigger, nothing goes near the live bot without his yes.

---
**Result, 28 Dec 2026, 23:25 UTC (first run), and two corrections made after it (23:35 UTC).** The control: 2,338 common days, correlation .95, average .032 against .047% a day (limit: a third away, met narrowly), every habit the same size as on the futures: usable. **A HOLDS (t 2.26), B HOLDS (+.36R, t 2.6), in C only six o'clock HOLDS.**
Corrections, neither changes a verdict: (1) the ATR band and the expiry short were weighted with .7% at the stop; that is the funded size, in the steps every ticket risks .9%. (2) The list of Fed days held two surprise meetings (22 January and 8 October 2008) that nobody could have known the evening before; the bot would have traded them, so now the test does too. With both: A +.095% a day, t 2.25, B +.37R, t 2.7.
Made-up markets as a check of the programs (coin-toss prices through the same reader, eight worlds of three markets): the tickets lose 10% a year to costs, the night rule's difference is -.01R, every habit is worth 0: the pipeline does not make money by itself.
