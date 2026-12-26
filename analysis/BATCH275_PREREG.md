# Batch 275: no always-on Nasdaq over the night that follows a strong close

Written 26 Dec 2026, 06:23 UK, before 2021-26 was looked at this way.

**Where it comes from.** Orders that must trade at the bell push the price in the last ten minutes, and part of the push comes back overnight (closing price pressure, known from the literature). Looks 77 and 78, 2010-20 only: after a last ten minutes (15:50 to 16:00 New York) that went UP by at least 1.5 times its usual size (20 sessions), the Nasdaq made -2.8 and -10.7 bp from 16:00 to the next 09:30 (125 and 151 nights in 2010-15 and 2015-20), the S&P 500 -7.6 and -10.2, against about +6 on the other nights; from twice the usual size on -14.6 / -16.4 and -15.1 / -6.0. After strong closes down the night made more than usual. The bot's core is always long, so the use is to be out on those nights, about 30 a year: smaller, not bigger. It was found among about a hundred cells, so it may be luck.

## Step 1: one question to 2021-26
Strong close up = last ten minutes / usual size >= 1.5.
HOLDS if on the Nasdaq futures 2021 to October 2026 the night after it (16:00 to 09:30) makes at most 0 bp on average AND at least 8 bp less than all other nights, with a chance of at most 10% when the labels are shuffled; AND the S&P 500, the Dow and the Russell 2000 together make less after it than on other nights.
Read only: 1 and 2 times, the last 20 and 30 minutes, strong closes down, until 02:00, 10:30 and the next 16:00, by year, without the five worst nights.

## Step 2: the account, only if step 1 holds
The core out from 16:00 to 09:30 on those nights (one more round trip each), in both stages; next to what runs from Tuesday and next to the night rule. The lines of batch 266: money of one account over two years at least +3% in both eras (mean of full and half edge), no cell more than 1% behind, funded at most 1 point lower, at most 1 point fewer alive, bought again not behind in either era, the ladder not behind in 3 of 4 cells; and ahead in both eras at 1.25 and 1.75 times, decided on 15:45 to 15:55 (what the bot's evening job can see), and with a round trip of 1.5 bp.
Nothing goes live from this.
