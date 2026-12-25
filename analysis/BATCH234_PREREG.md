# Batch 234: does a closing push give back overnight in six other markets?

Written 25 Dec 2026, 05:14 UK, before any of it was looked at. Batch 232's E3 (the night after a push of 1.5 times its usual size between 15:50 and 16:00 New York goes against it) missed its line on unseen years: Nasdaq +9.7 bp a night over the average night, t 1.64 (2.0 needed), right sign in 2021-23 and 2024-26, the other three US indices +2.3. In 2010-20 it was +11.8 (t 3.3). The published reason is price pressure in the closing auction, and other stock markets have closing auctions too. They were not looked at in looks 22 to 24, so they can decide.

## The test
Free five-minute bars (Dukascopy, dk5 cache) 2012-26: DAX and Euro Stoxx 50 (cash close 17:30 Berlin), FTSE 100 (16:30 London), Nikkei (15:00 Tokyo, 15:30 from 5 Nov 2024), ASX 200 (16:00 Sydney), Hang Seng (16:00 Hong Kong).
- Push: the last ten minutes before the cash close. Size: against its own 20-day average. 1.5 and up counts.
- Trade: against the push, from ten minutes after the cash close (the auctions are over) to the cash open of the next session (09:00 Berlin, 08:00 London, 09:00 Tokyo, 10:00 Sydney, 09:30 Hong Kong). Less the average night of the same market.
- In units of each market's own nightly swing (standard deviation), so that the six weigh the same. Same-day trades of different markets are averaged into one number a day for the t value.
## The answer
- E3 is BACKED if the pooled mean has t >= 2.5 and at least four of the six markets are above 0. Then it goes into an account test next to the version that waits.
- Otherwise E3 is closed for good.
Printed for information: each market, 2012-18 and 2019-26, pushes from 2.5 up, and the same with a 5-minute and a 15-minute push.
