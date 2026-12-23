# Batch 150 pre-registration (main session, 23 Dec 2026 ~00:45 UTC) - the core steps out while the market is shut

Written before any campaign result. Dru, 23 Dec 00:10: "keep looking for more ideas hypercharge it". b149: the two strong rules work ONLY on
the US index in the US session (all 18 transfers failed), so this batch looks at what the biggest position costs instead of at signals.

The core (always-long Nasdaq, 1.0x in the steps, 0.75x funded) is held through every 17:00-18:00 New York break and every weekend.
The5ers charges a swap each night at 17:00 New York (NAS100 long -3.575 points a night, 1.30 bp, three nights at once on Friday: 3.9 bp),
while one extra round trip costs about 0.74 bp (live spreads, 16:40 and 19:26 New York).
Measured first, no campaign (analysis/breakgap.py, 0 trials): the future's own move from 16:54 to 18:05-18:15 is NOT positive in any era.
NQ weeknights -0.8 / -1.1 / +0.5 bp (2010-14 / 2015-20 / 2021-26), weekends and holidays +2.9 / -5.4 / -0.4 bp with worst gaps of -3.8% and
-4.6%; ES the same picture (-0.4 / -1.0 / +0.1 and +1.3 / -7.0 / -0.9). So holding through the break pays financing and carries gap risk for no
reward. This is NOT b89's "weekend core at half" (that halved the whole Monday session, drift included) nor b102's "overnight only".

Arms (N = the live setup from 23 Dec; nothing else changes):
- long: the core is out only over breaks of 20 hours or more (weekends, holidays). About one extra round trip a week.
- all: the core is out over every break. About one extra round trip a day.
Out = the last minute that starts 10+ minutes before the break (16:50 New York), in = 15 minutes after the reopening (18:15).
Costs: 1.0 bp per extra round trip (0.74 live + a wider reopening); stress 2.0 bp. Financing: 6% a year as in every batch, charged per calendar
night for nights held. Core returns, worst and best intraday path all shift by the move missed (analysis/breakdays.py, official loader).
No credit is taken for core profit being closed more often (profitable days are still counted as if the core stayed open).

Decision. An arm passes only if ALL of these hold against N:
1. the raised bar: funded 1-yr survival >= N - 1 pt, accounts bought <= N + 0.10 in both eras; lockbox2010 half edge >= +5%; lockbox2010 full not
   lower; databento full and half not lower;
2. stress (2.0 bp a round trip): floor, and nothing lower than N in either era, half or full;
3. zero gap: the average move missed set to zero inside each era (only the financing and the risk removed count): same test as 2;
4. measured financing: the same test as 2 with the financing measured live by analysis/carry_check.py (swap minus what the CFD gains on the
   future, and how much of that gain falls inside the break). That measurement runs at 01:31 UTC; its numbers go into carry_live.json by formula:
   net_pct_yr = 365 x (swap - gain per night), bonus = the part of the nightly gain that falls outside the break. Decision 4 is added then.
Pick: 'long' if its lockbox2010 half edge is at least 95% of 'all' (one close a week is simpler and cannot be mistaken for The5ers' item 17,
splitting one trade idea over days to make profitable days); otherwise 'all'.
A pass is only flagged for Dru; before anything goes live the reopening spread must be measured (18:00-18:20 New York).
