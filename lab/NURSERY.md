# The waiting room: near-misses that only new prices can settle

Written 28 Dec 2026, 21:35 UTC (main session; Dru 19:52 UK: "do a heavy look for strategies without overfitting look deep and hard").

After 288 batches every price up to December 2026 has been looked at from many sides. What is left on the shelf cannot be settled by one more look at the same years: that is how overfitting is made. So the near-misses are frozen here, to the minute, as their code stood at commit 6baa73bf, and are judged **only on prices from 29 December 2026 on**. Nothing here trades, nobody has to do anything for it.

| | Habit | Frozen as | Cost a trade | Tested mean after cost |
|---|---|---|---|---|
| A | EURUSD sold 06:30, bought back 08:00 New York, every weekday | batch285.py H1 | .54 bp | +.93 bp (2005-26), +.2 in 2024-26 |
| B | EURJPY bought 11:00, sold 16:50 New York, every weekday | batch285.py H2 | 1.02 bp | +1.9 bp |
| C | USDJPY sold 09:55, bought back 11:25 Tokyo, weekdays that are no Gotobi day | batch285.py H3, look91.gotobi() | .62 bp | +1.4 bp (all weekdays, 2005-26) |
| D | Nasdaq, the opening line, 09:28 to 09:40 New York, strongest third | batch280.line(), batch268_line.json | 1.1 bp | +2.2 bp (look 109, picked from the past only) |
| E | Nasdaq, six o'clock: the night's move faded 06:00 to 07:30 | batch281.book() | 1.1 bp | +1.8 bp |
| F | Nasdaq, half past one: the push followed 13:34 to 14:19 | batch281.book() | 1.1 bp | +7.1 bp |
| G | Gold's 20-day break: with it for two hours, stop at twice the usual two-hour move | batch263.py, pick (120, 2.0) | 1.2 bp | +5.9 bp (2019-26) |

**Exam days:** 31 March, 30 June, 30 September, 31 December 2027. Each time, for each habit: trades, mean after cost, t, share of the tested mean, all from 29 December 2026 on. No setting is changed on the way, no habit is added after seeing a result (a new near-miss starts its own count on the day it is written in here).
**Out:** mean after cost 0 or less on 31 December 2027, or on any exam day a mean that is more than two standard errors under half of the tested mean.
**Up:** from 30 June 2027 on, mean after cost at least half of the tested one and t of 1.3 or more (on 31 December: 1.0). Seven habits without any edge would send up about one by luck, so "up" means an offer to Dru at the smallest size, with this sentence in it, never a switch by itself.

**Seen since, on old years only (batch 289, 29 Dec 2026; the rules above do not change for it):** on January 2005 to June 2010 E held (+4.2 bp after cost, t 2.8), F did not (-3.2), D did not (+1.5, t .8). The exam stays the one above, on prices from 29 December 2026 on.
