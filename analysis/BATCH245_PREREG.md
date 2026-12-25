# Batch 245: can the currency machine be made stronger? Three changes, each judged only on the years after its choice

Written 25 Dec 2026, 12:02 UK, before any number of it. Dru, 12:00: look extremely deep into what to add.

The machine of batch 243 (17 pairs, minutes chosen every 1 January from the five years before, one ticket a minute, everything at this account's measured costs) made 511 / 435 / 395 bp a year at 1x (2010-Aug 2015 / Sep 2015-2020 / 2021-26), Sharpe 2.2 / 2.3 / 2.6. Everything below uses the same data, costs, clocks, five years of past, |t| >= 5, at most eight minutes, 20 minutes apart, and the same forbidden hours.

## A. Longer pushes
Big orders also work for half an hour or an hour before a set time. The same machine with a push of 15 minutes held 20, 30 held 30, 60 held 60 (against it or with it, as the past says), each on its own. Entries at least as far apart as the hold.
Kept if, after costs, by day: t >= 2 in Sep 2015-2020 and in 2021-26, above 0 with half a basis point more cost in both, and the sum with batch 243's tickets has a higher Sharpe than batch 243 alone in both eras (a ticket that starts while another one is open is skipped if they share a currency on opposite sides, or start within 60 seconds of each other).

## B. A learned expectation instead of one share
At batch 243's own minutes: what the pair does in the next ten minutes, in units of its usual five-minute size, is fitted on the five years before, thirteen pairs together, to: the last minute's move; the four before it; the ten before those; the forty-five before those; the five-minute push once more where it is at least twice its usual size; and the five-minute push times how lively the last hour was against its usual. Ridge (penalty 1% of the number of rows). The pair with the largest |expected| - cost, above 0.5 bp, in the expected direction; ten minutes; stop 30 bp.
Kept instead of the plain share if bp a year is at least 10% higher in both eras, the Sharpe not lower in either, and also higher in both with half a basis point more cost.

## C. Set times without any push
For each of the 17 pairs and gold alone: does it simply tend to rise or fall for 10, 30 or 60 minutes from a set minute? |t| >= 5 on the five years before and a mean of at least its cost + 0.5 bp; at most eight windows a year, no two of the same pair overlapping. Kept by the lines of A.

Three changes, seven machines; luck would let less than one through all lines. What is kept goes to the account in batch 246. A pass is flagged for Dru; nothing goes near the live bot without his OK.
