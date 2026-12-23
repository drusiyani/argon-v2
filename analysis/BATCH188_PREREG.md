# Batch 188 pre-registration (main session, 23 Dec 2026 ~17:05 UTC) - the day stop as it really works, and on the broker's server

Seen before this was written (analysis/leaks.py, 23 Dec 16:42 UTC, both eras): with the simulator's day stop, 4.5 / 4.65% instead of 4% earns +3 to +11% on the bot's sizes and +7 to +15% on b186's. So the LEVEL is not a blind test any more.
Found in the live code after that: the bot looks at its equity ONCE A MINUTE, 1-3 seconds after the minute starts. Every simulation since b86 closed everything the moment a one-minute bar touched -4%, at -4.3%. Really (a) a touch that comes back inside the
minute is not seen, and (b) the look can come late: with 4-8x the account in open trades, equity can go from above -4% to under the firm's -5% inside one minute, and then the account is lost. Nobody has measured either.
Idea: put the day's stop on the broker's server. All rule trades and the core sit on the Nasdaq, so there is one price at which the account is down L% on the day; every position's stop is moved up to that price whenever the set of open trades changes. It
fires at the touch, without the bot. The firm's own line is 5%.
Model: b186's (3 years, lost accounts replaced, every real-life detail on, Tokyo leg 1.00% in every stage), but on days on which a day stop could fire the day is walked minute by minute (new per-minute records: core and rules at each bar's open and worst
price, core out during shorts). Two recipes: F = the bot's sizes with the total stop at the firm's 10% (b184), R = b186's recipe.
Arms: touch40 = the simulator so far; poll40 = THE BOT AS IT IS (equity at each minute's open, 09:31-15:55 New York; -4% or worse closes everything at that price less 0.05%; a bar's worst price under -5% before that loses the account; overnight only the
core's own server stop at -4.6% stands guard); srv40, srv45, **srv46 = the candidate**, srv47: closed at the touch at L + 0.10% slippage (or at the bar's open if it opens beyond); poll45 = once a minute at 4.5%.
Slippage check from ticks (Dukascopy Nasdaq CFD): for every distinct calendar day on which srv46 fires in the plain state (full size, nothing carried), both recipes, both eras: the first tick beyond the level, the price 0.3 s and 1 s later, as % of the
account. If more than 1% of the stops end beyond -5% at 0.3 s, the candidate becomes srv45.
PASSES if, against poll40 on BOTH recipes: score (mean of full and half edge, net $ a year) at least +5% in 2015-20; full and half edge not lower in 2021-26; accounts bought not higher anywhere (+0.1 allowed); funded within 3 months at most 2 points lower
anywhere; srv45 and srv47 both better than poll40 on the score in both eras; still at least +3% on the 2015-20 score with 0.30% slippage; and 20 of the 22 stress cells of b183 (11 per era, full edge) better, none under -3%.
Reported either way: how often poll40 loses an account that srv46 keeps, and what the last seven weeks (2 Nov - 22 Dec, one path and 15 start days) look like with it. That look decides nothing.
Goes live only with Dru's yes. Numbers b190-b199 are taken by the main session from now on; the 3-hourly lab stays on 170-179.
