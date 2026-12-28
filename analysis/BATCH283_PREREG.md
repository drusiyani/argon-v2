# Batch 283: the years nobody has opened, part 1. Our trend tickets and the night rule before 2010 (28 Dec 2026)

Written 28 Dec 2026, 20:50 UTC, before any of these prices has been downloaded. Dru, 19:52 UK: "do a heavy look for strategies without overfitting look deep and hard".

**Why.** After 282 batches every year from June 2010 on has been looked at many times, also the "unseen" ones. The futures and the free index CFDs start in 2010, so no minute of the Nasdaq before that was ever asked. Daily bars of the American index funds (open, high, low, close) go back to 1993 and have never been used for the tickets. They cannot replay the rules minute by minute, but they can answer the two questions the rules rest on.

**The stand-in, fixed here (nothing fitted).** Per fund and day: the line is two thirds of the mean |close - open| of the last 14 days (the average over the day of the noise band's own "usual move by this time"). High beyond open + line = a long ticket from there to the close; low beyond open - line = a short ticket from there to the close; no stop, so the order of high and low does not matter, and if prices were a coin toss a ticket would earn exactly nothing. Score = result divided by the 14-day average true range. The night's side = the sign of the gap (open against the last close, dividends added back). Days with a gap of zero, a gap beyond 15% or an impossible bar are left out.
**Funds:** SPY (1993), QQQ (1999), DIA (1998), IWM (2000); read only: MDY and the nine sector funds. **Years:** OLD = start to 4 June 2010; CONTROL = 7 June 2010 to today, already seen by minute data.

**Questions.**
1. *Night rule* (live since today): tickets with the gap against tickets against the gap, long and short apart, one number for the four funds together, errors by day. First the control: if it is not above 0 with t >= 2 in 2010-26, the stand-in cannot see the rule and OLD says nothing about it. If it can: **CONFIRMED** if OLD is above 0 with t >= 2 and QQQ alone is above 0; **AGAINST** if OLD is 0 or less; anything else = no answer. AGAINST goes to Dru with the offer to switch the rule off.
2. *Trend tickets*: do all tickets together earn more than nothing before costs? Same way: control, then OLD, t >= 2. (Tried on made-up coin-toss prices first: a price that moves in steps jumps a little past the line, which looks like +.02 of a day's range. So .02 is taken off before asking.)
3. Read only, for the always-on Nasdaq: the average return over weekends and holidays, over week nights, by day; on trading days T-8 to T-4 before a month's end, T-3 to T+3, and the others (Etula, Rinne, Suominen, Vaittinen 2020). SPY and QQQ, OLD / 2010-20 / 2021-26.
No other line, fund list, stop or year split will be tried on these bars.
