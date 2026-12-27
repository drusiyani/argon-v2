# Batch 281: the clock book, five small habits of the Nasdaq as one (27 Dec 2026)

Written 27 Dec 2026, 15:14 UTC, before any code of this batch has run on 2021-26. Dru, 13:57 UTC: "look for more on the nasdaq itself use everything weve looked at before try combining strategies". Sizes of what runs stay as they are.

**Why.** Look 35 went through every push of the Nasdaq's day in both eras; about ten different small habits at fixed minutes stood in both. As single tickets each is too small for the steps (b233, b270: +-1 point), so most were left lying. Look 101 put eleven of them side by side on 2010-20, each at 1x and after 1 bp a round trip: they are unrelated to each other (largest .32) and to the live strategy's own days (-.09 to +.03). Chosen on 2010-Aug 2015 alone (Sharpe after costs at least .4), four are left, and asked of Sep 2015-2020 those four made +9.9% a year at a swing of 4.8% (Sharpe 2.05). The fifth is batch 268's opening line, which has had its own two-era test.

**The five, fixed here** ("usual" = mean size of the last 20 sessions at the same minutes, half days, rolls and bad days left out as everywhere):
1. *Six o'clock*: the night so far (last 15:59 close to 06:00 New York) at least its usual size: against it from 06:00 to 07:30.
2. *Opening line*: batch 268's weights, strongest third: with the line from 09:28 to 09:40.
3. *Half past one*: the push from 13:29 to 13:34 at least twice its usual size: with it from 13:34 to 14:19.
4. *Closing push*: the minute 15:50 at least its usual size and 6.5 bp: with it from 15:51 to 16:00. In the steps only (once funded the closing ticket does this already).
5. *After the bell*: the push from 15:58 to 16:00 at least its usual size: with it from 16:01 to 16:45.

**How it would be traded**: always at the size of the always-on Nasdaq of that day and stage, never more. The clock points up: one more ticket of that size, stop at half the 14-day average range. The clock points down: the always-on Nasdaq steps out for those minutes; no short tickets. While a short rule ticket is open the clock does nothing (the always-on Nasdaq is out then, and The5ers wants one direction at a time).

## Step 1 (2021-26, once): do the three that were never used hold?
Seen before on 2021-26: look 35's cells for 3 and 5 on the Nasdaq and the S&P 500 (45 minutes after 13:34 +8.7 / +7.7 bp; 16:00 to 16:45 +4.0 / +1.2), and batch 217's neighbour of 1 (a big night faded from 06:15 to 07:15, t 2.0). Not seen: the Dow and the Russell, another broker's Nasdaq CFD (Dukascopy), the halves, 1 in this shape, 5 from 16:01.
A habit HOLDS if on 2021-26, before costs: the Nasdaq futures make at least +2 bp with t >= 1.5, and more than +.8 bp both in 2021-23 and in 2024-26; at least two of S&P 500, Dow and Russell make more than +1 bp; the CFD makes at least +1.5 bp. Read only: the same on 2010-20 for the Dow and the Russell if that data has them, up and down apart, every year.
## Step 2: what it costs on the real account
Read-only, no orders: the account's own bid and ask ticks (as openticks.py) at the entry and exit minutes of the habits that hold, on signal days since June 2025. A habit stays in if its 2021-26 average minus the middle real spread (half at each end) and .2 bp of slippage leaves at least +.5 bp.
## Step 3: the account
As batch 280: one 5K account from its real state, two years, 2015-20 and 2021-26, full and half edge (what the clock brings is an edge like any other), reference = what runs from Monday (night rule, closing ticket once funded, Tokyo out at 11:25, currency tickets at 1x). Costs as measured in step 2, at least 1 bp a round trip.
Arm (a) = all habits that stay; **(a) PASSES if** in all four cells the money is not below the reference, funded in the end not more than .5 points lower, funded within three months not more than 1 point lower, alive after two years not more than .5 points lower, and on average over the four cells the money is at least +4%. Read only, to be offered as the simpler version only if (a) passes: (b) without six o'clock (everything inside the hours the bot is already up), (c) only the stepping aside, no extra tickets.
Attack, if it passes: 1 bp dearer, a minute late, two thirds of the edge, each habit left out in turn, 2020 left out, other draws, blocks of 5 and 63 days, three years.
Whatever comes out goes to Dru as an option; nothing is loaded without his yes.
