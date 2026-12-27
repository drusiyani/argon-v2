# Argon on a prop firm account (The5ers High Stakes $5K, cTrader)

Plan from `analysis/batch85.py` (Classic $39, `crypto1_then_half`): during the challenge the Nasdaq core at 1 x Argon's
`w` plus BTC/ETH trend x1; once funded, both at half. Separate from the book and from the Capital.com demo mirror.

| Part | File | Status |
|---|---|---|
| cTrader connection | `ctrader.py` | built, offline-tested; not yet run against a real account |
| Core + crypto, daily at ~15:50 New York | `bot.py` (`trade`) | built; manual runs only |
| Loss guards (4% a day; in total the firm's own 10% floor; the firm's day limit is 5%) + server-side stops | `bot.py` (`guard`) | built; manual runs only |
| Intraday rules (0.9% risk in the steps, 0.7% funded; QuantLab only on opens that break out of the overnight range, at most 2.5x equity, off once funded), stop sent with each order | `rules.py` + `prop-rules.yml` | built 9 Dec, offline-tested (16 tests); manual runs only, `--dry` by default |

**Secrets** (GitHub only, never in chat or files): `CTRADER_CLIENT_ID`, `CTRADER_CLIENT_SECRET`, `CTRADER_ACCESS_TOKEN`,
optional `CTRADER_ACCOUNT` (the cTrader login number). From an app registered at openapi.ctrader.com by the account holder.

**Switching on, in order:** run `check` (account, symbols, minimum sizes) -> `dry` -> one `trade` by hand -> add the
schedule (15:50 NY daily + guard every 30 min) only with Dru's explicit OK.

**Everything in, as of 9 Dec (batches 85-96):** crypto x2 (signal weekly, size daily), guard 4% / 8.5%, throttle,
lock-in, Step 2 x0.6, vol brake, funded legs x1.5, rule risk x VXN multiplier (0.5-2), quantlab enters a minute late,
no rule trades on Fed days, no orders in the 10:00 / 14:00 news windows.
**Sizing (batch 88 lead, pre-registered):** core 1x Argon's w, crypto trend x2 (capped at 1x equity), rules 0.5% risk;
funded: core 0.5, crypto x1, rules 0.25%. On top, for every leg: throttle (x0.25..1 as equity nears the 10% floor),
lock-in (x0.3 once 75% of the step's target is made), Step 2 x0.6.
**Phase:** `state.json` -> `"phase": "step1"`, `"step2"` or `"funded"` (set by hand at each new account, with its login
and start balance; the old name "challenge" means step 1).
`STOP` = kill switch (written by the total guard; delete by hand to restart).

**Safety (each one has a test that fails if it is removed - checked by breaking each in turn, 8 Dec 2026):**
equity = balance + net open P/L counted once (the Capital.com double-count bug); today's loss measured from the higher of
balance and equity at the day's first look (as the firm does); day guard 4%, total guard 10%, the firm's own floor, + `STOP` (was 8.5% until 23 Dec: b182); server-side
stops on every position so that all stopping at once still leaves the account above the firm's limits less 0.4%; refuses
a different account than `state.json`, a non-USD account, a balance >20% from the start, exposure > 2.5x equity, or any
broker whose name lacks "5ers" (so a real-money account on the same cTrader ID is never touched); waits for its own fill
(not another position's stop-out); answers heartbeats; reads Yahoo/VXN before opening the session; logs every error
(never a secret). Offline tests: `tests/test_prop.py` (29, incl. the wire protocol against a fake server).

**Rules safety:** signals from the official book code via the demo mirror's machinery (only the broker side is new);
hedging accounts only; no order 09:58-10:02 or 13:58-14:02 New York (The5ers' news rule); lateness and slippage limits as
the demo, except that quantlab's tested 1-minute-late entry is taken whatever the run-up (batch 105); a trade that would
pass the 8x exposure cap is shrunk to fit, not skipped (batch 107); while a noise-band or ATR-band rule is short
the Nasdaq the long core is closed and comes back (same size and stop distance) when the last such short ends (batch 110); exposure <= 8x equity; rule positions carry label `argon-rule`, and the daily bot leaves them alone (never nets
them, never moves their stops, and leaves room for their worst case in its own stops); all rule positions closed at
15:56, then the daily legs re-set; the bot's guard runs every minute of the loop; 5 failed cycles in a row -> rules
closed and the loop stops.

**Setup from 10 Dec (batch 106, Dru's choice):** core 1x w and rules 0.75% risk in both steps; funded core 0.75x w and
rules 0.5% (challenge vs funded size 1.5x, inside The5ers' sizing rule); lock-in x0.3 at 75% of a step's target only once
the step has its 3 profitable days (batch 103); vol brake, Step 2 x0.6, guard, VXN multiplier as before.

**Funded stage from 23 Dec (batches 137, 158, 160, 161, 163; Dru's OK 23 Dec 12:19):** core 0.75x w, rules 0.7% (was 0.5%), vol brake at a 1.5%
daily swing (was 1%), Tokyo leg 1.00% (was 0.75%). Steps unchanged (rules 0.9%, no brake). Profit left in the account at a payout is a
cushion: `reset-cycle` keeps the start balance at the level's own size ($5,000, $7,500, ...), so the loss floor and the +10% scale-up stay
where The5ers has them. How much to leave in is the account owner's choice (first payout in full, then about 4%, or nothing out until the
scale-up: both beat taking everything in every test).
**Locked at +10% once funded (`FUNDED_LOCK`, 23 Dec; batches 131, 161, 191):** the minute the level's total profit - what was paid out plus what is still
inside - reaches 10.05% with 3 profitable days, everything is closed and `prop/STOP` is written, exactly as in the steps. Then the account owner asks The5ers for
the next level; once it is there run `reset-cycle` (works while the bot is stopped) and delete `prop/STOP`. After an ordinary payout `reset-cycle` needs
`paid` = the whole profit that left the account, before the split, so that it still counts towards the +10%.

**QuantLab and the total stop from b182-b206 (28 Dec):** QuantLab trades only when its opening candle (09:30-09:34 New York) closes beyond the overnight high (a long) or low (a short) of 18:00-09:29, read from the broker's own
one-minute bars; one ticket holds at most 2.5x equity (`rules.py` `QL_NIGHT_MAX`); on every other day (`QL_EXPO_MAX`), and once funded, there is no QuantLab. If the overnight bars are missing it is not a breakout day. Ticket sizes stay at 0.9% in the steps and
0.7% once funded. The bot no longer stops for good at -8.5% but trades on to the firm's own floor at -10%. Day stop 4%, 8x exposure cap, two tickets at most, every ticket's own stop: unchanged. The check itself is proved against the simulator by `night_parity.py` (3,913 of 3,914 days). After every change to `rules.py` run the replay of the live order code against the simulator (`analysis/replay.py`, workflow batch181).

**The noise trend only with the night's side (`rules.py` `NT_NIGHT` = 0; batches 210, 214, 216, 257, 258, 270, 271; on with Dru's OK, None = off):** a noise-trend ticket only towards the half of the overnight range (18:00-09:29 New York, the broker's own bars) in which the opening candle closed: long after an open in the upper half, short after one in the
lower half. 0 = no ticket the other way, 0.5 = half of one, None = off. About one signal in four would be left out. It missed one check in each of two tests (the range since 04:00 cost money in 2015-20; 4 of 7 unseen stock markets where 5 were asked), so it went live only with Dru's own yes. If the overnight bars are missing nothing changes. `night_parity.py` checks the answer (3,911 of 3,914 days).

**Once funded, sizes follow the cushion (`bot.py` `FUNDED_CUSHION`, batches 211 / 213; 28 Dec):** core, tickets and Tokyo leg x 1 + 0.5 x (equity / the level's start balance - 1) / 10%, never under x0.25 or over x1.5: x0.75 at -5%, x1 at the start, x1.4 with 8% left inside. The vol brake works on top. The steps do not use it.

**Profitable days (batch 103, 10 Dec):** The5ers counts a step's day only if its CLOSED result is at least 0.5% of the
start balance ($25 on $5K), as min(midnight balance, midnight equity) minus the previous day's balance; 3 such days per
step. A core held open for weeks books nothing (and an under-water core drags every day down), so the daily run now
closes the core and re-opens it at the new size (`REALIZE_DAILY`; costs one spread a day, which every simulation since
b86 already charged). The guard's first look after server midnight scores the day that ended and keeps the count in
`state.json` (`prof_days`, reset at each new phase); the log notes when a step's target is booked.

**Schedule when switched on:** trade at 15:50 New York; guard at :15 and :45 (never on the hour/half hour - US news
times, when The5ers forbids executing orders), plus one run just after server midnight to set the day reference.

**Known limits:** small account -> the broker's minimum sizes may round the legs (shown by `check`); The5ers forbids
executing orders 2 minutes either side of high-impact news (the 15:50 job avoids the usual times); access tokens
expire after about 30 days and must be renewed in the secret.

**Booking (batch 115, Gemini's 3rd audit):** the core is closed and re-opened only on a day up >= 0.48% of the start
balance since the server day began, while the phase still needs profitable days; every other day only the size change
is traded (10% dead band). No daily BUY-only close-and-reopen streak in the log, and far less spread.

**Where live runs must come from (Gemini's 4th pass, 11 Dec):** GitHub's own runners (`ubuntu-latest`) get a different
US data-centre IP every job. The5ers watches for logins from several IPs and has restricted US access, so live orders
must NOT run there. Before switching on: register ONE self-hosted GitHub Actions runner on a computer at home in the UK
(always on, wired, same IP Dru logs in from), label it `argon-uk`, and change `runs-on:` in prop.yml / prop-rules.yml to
`[self-hosted, argon-uk]`. Steps: repo Settings -> Actions -> Runners -> New self-hosted runner (Linux) -> run the
config + `sudo ./svc.sh install && sudo ./svc.sh start` (systemd, starts on boot). Keep its clock on NTP. Check runs
(`check`, `spreads`, `dry`) can stay on GitHub's runners - they only read.
**Its updates (26 Dec):** Ubuntu's daily update restarted the runner on 24 Dec at 06:01 UTC, which kills the job on it. `server-updates.yml` leaves the runner out of such
restarts and holds the updates at 03:40 / 04:00 UTC, when no job runs; run it once on any new server. `server-check.yml` prints when the runner last restarted and why.
**Who watches it:** `prop-watch.yml`, started by the alarm chain after every job: server not answering, login key older than 24 days, `prop/STOP`, refused logins -> an issue assigned to the owner. After a new login key change `LOGIN_MADE` in it.

**Sessions:** the rules loop now keeps ONE cTrader connection all day (pinged every ~10s, reconnected only after an
error, backs off on REQUEST_FREQUENCY_EXCEEDED), and reads the symbol list once. **Half days** (Christmas Eve, day after
Thanksgiving): no rule trades; the daily run moves to 12:35-12:55 New York. **Crypto off:** BTC / ETH symbols and quotes
are no longer needed. **New modes:** `spreads` (read-only: bid / ask, min size, swaps - run it at 09:31, 09:40, 12:00,
15:50 to measure real costs) and `reset-cycle` (after a funded payout or scale-up: start balance = the account level, profitable-day
count cleared).

## Batch 117 changes (Gemini's 5th audit, The5ers' prohibited-practices page of 30 Nov 2026)

- **No core booking** (`REALIZE_DAILY = False`). The5ers bans closing and reopening the same trade idea across days to log
  profitable days. Profitable days now come only from closed rule trades, size cuts and the core stepping aside.
  Measured cost: about nothing (net within $1-8).
- **No opposing positions.** A rule trade against an open Nasdaq/S&P rule ticket is skipped, and the core also steps
  aside during S&P shorts (expiry), not just Nasdaq shorts. This slightly *helped* net.
- **At most 2 Nasdaq rule tickets open** (bulk trading). Costs ~6-11% of net.
- **Rule VXN multiplier tops out at 1.5** (was 2.0). Costs ~1-3%.
- **Size off the real stop distance** (`max(Argon's risk, fill-to-stop distance)`), so a late quantlab entry after a
  run-up never loses more than 1R at the stop (was up to 2.7R).
- Exposure cap checked before the core goes out, so a skipped short never closes and reopens the core.
- Server data clone: token passed as a one-off header (never written to disk); private data removed after every job.

## Batch 118: enter as soon as the signal is complete

Every rule enters at a minute's open in the backtest, from finished bars only. The mirror used to release a trade only
after its entry minute had finished, so live entries were ~80-86 s late. Now (`EARLY_ENTRY = True`) the mirror releases
a trade whose entry minute has just started (`run_book(..., ahead=1)`), and quantlab no longer waits a minute. Orders go
in ~20-25 s after the backtest's price (the check's compute time). Worth +$34-58 a campaign; a ~6 s check would add
~$90-110 more.

## Batch 119: pre-FOMC leg, 3rd-Friday leg, flatten at target

- **Pre-FOMC leg** (`PRE_FOMC`): the daily run before a Fed decision day buys an extra 1x core (stage size x size_mult,
  not x w) - the race core's own pre-FOMC leg. On the Fed day the rules loop runs in watch mode (no rule trades) and
  sells it at 13:55, clear of the 13:58-14:02 news ban. If that is missed, the Fed day's daily run sets the core back.
- **3rd-Friday leg** (`THIRD_FRIDAY`): the 3rd Thursday's daily run holds 1.5 x w; the rules loop sells the extra 0.5 x w
  in its first check on Friday (09:31), before the expiry short takes the core out.
- **Flatten at target** (`TARGET_FLAT`): in Steps 1-2 the rules loop closes every position the first minute equity
  reaches start x (1 + target + 0.05%) and the step has (or today makes) its 3 profitable days, then writes prop/STOP.
  Delete STOP only after The5ers has moved the account on and the new account is set up.
- Together (b119b): 2015-20 half-edge net $348 -> $418, funded within 3 months 12% -> 18%; 2021-26 flat on net,
  18% -> 24% within 3 months.

## USDJPY Gotobi leg (prop/gotobi.py; batches 122-123)

Sell USDJPY just after the 09:55 JST Tokyo fix on Gotobi days (5/10/15/20/25/30 + end of Feb; weekend / Japanese
holiday -> previous Tokyo business day): order sent 00:54:59.8 UTC (fills on the fix second), server-side stop 0.25 x ATR14 (UTC-day bars, Sundays out),
flat 02:25 UTC = 11:25 Tokyo (`LATE`; until then 01:30 UTC, see below). Risk 1.00% in every stage x size_mult. Skips: Bank of Japan decision days, prop/STOP, the daily
guard, equity already 2.5% of start under the day reference, spread > 1.0 pip until 00:55:18. Position
label `argon-rule-gotobi` (the daily bot treats it as a rule position and leaves it alone). Workflow
prop-gotobi.yml: manual (dry / trade / spreads); its schedule is commented out until Dru says go. b123: bot 2015-20
$659 -> $798, funded within 3 months 16.9% -> 19.7%. Live gate: The5ers all-in cost <= ~1.3 pips at 00:55 UTC.

**Out at 11:25 Tokyo instead of 10:30 (`gotobi.py` `LATE`, batch 278, looks 91 to 93; only with Dru's own OK, False = as before):** the same trade, size and stop, closed 55 minutes later. On real highs and lows since 2005 it made more in 18 of 22 years and never lost a year (+0.04R a trade, t 3.4; 14.3 against 11.3 R a year in 2005-09, 10.8 against 6.9 in Sep 2015-2020, 8.9 against 6.5 since 2021).
In the account test (one account, two years) +23 / +16% money in 2015-20 and +6 / +4% since 2021 (full / half edge), funded +0.3 to +2.3 points. It missed one of eight checks written down beforehand: its own Sharpe since 2021 is 1.40 against 1.47, because it swings more. The log keeps the 01:30 price, so what the old exit would have made can be read off every trade.

**The load of 25 December 2026, first session 28 December (batches 200 to 244; Dru's OK 25 Dec 16:22, "load it"; the currency tickets watch on the 28th and trade at a third of the tested size from the 29th if that log is right):** QuantLab only on opens that break out of the overnight range, at most 2.5x, off once funded; sizes follow the cushion once funded; limits by account size;
**the closing ticket** (`closing.py`, batches 231, 235, 237): once funded, when the minute 15:50 New York is at least its usual size, with it from 15:51 to 16:00, stop 0.2 of a daily range, 0.7% at risk, at most 2.5x;
**the currency tickets** (`flows.py`, batches 239 to 244): at a few set minutes of the day (`flow_minutes.json`, chosen every 1 January from the five years before by `analysis/walkmin.py`) the one pair that was pushed at least twice as far
as usual in the last five minutes, against the push, out after ten minutes, stop 30 bp. One at a time (The5ers: no several trades opened at once), none on a Gotobi day at the Tokyo fix, none within two minutes of that currency's own news times.
`MODE` = 'watch' writes down the real bid and ask without an order, 'trade' sends them; `LEV` = times the account a ticket (tested: 3; the first weeks: 1). It runs beside the rules loop on its own connection and, for the night's minutes, as
`prop-flows.yml` (started by the alarm ten minutes before). Whatever happens to the line, an open ticket is held to the end of its ten minutes and closed; the rules loop and the daily jobs close anything left over. Log: `flows_log.jsonl`.
Reviewed line by line on 25 Dec, then broken on purpose (`tests/test_prop_flows_chaos.py`: thousands of nights with lost lines, lost answers, refused orders, part fills, a server that is away, a job killed at any second) and rehearsed on the account's own past
minutes (`flow_replay.py`, read-only). What came out of it: a job that starts late does nothing instead of waiting for the next day; the account's state is read again before every ticket; history is asked for at the server's pace; the size follows the same
multipliers as every other ticket; no tickets at Christmas and New Year (from 17:00 UTC on the eves) nor over a New Zealand rate decision; the job ends with a step of its own that closes what a crash left open (`flows.py finish`); the program goes back to
watching by itself once its real tickets are 200 bp under their best point (the deepest hole in 17 tested years: 159), or when the server's quotes come more than a second late. In the rules loop: a breakout ticket whose overnight range is not there at 09:35
gets one more minute; the 15:56 clear-out leaves a running currency ticket alone.
Starting and starting again: every program tries for minutes to reach the server before it gives up (one refused connection used to end a whole session); the job starts a rules loop that crashed again, up to six times (exit 3 = refused on purpose, stays off);
the state file is written right after every order, and a ticket found on the account that the file does not know is taken over, never sent twice (`tests/test_prop_rules_chaos.py` kills the session at random moments).
The daily job repairs itself: a run that broke halfway no longer counts as "already done today", it goes again over a new line, and a core without a stop is a failed run (`tests/test_prop_daily_chaos.py`). The alarm chain tries again when GitHub refuses a start and catches up on what fell into a gap of up to eight minutes.

**The clock book (`opening.py` and `sixoclock.py`, batches 268, 280, 281, looks 100 to 105; both OFF until Dru's own OK, `ON = True` in each file; either works without the other).** Two moments of the New York day at which the Nasdaq tends to give back, each traded at exactly the size the always-on Nasdaq has at that moment:
*six o'clock*: when the night so far (last 15:59 close to 06:00) is at least its usual size (20 sessions), against it from 06:00 to 07:30, about 98 nights a year; *the opening line*: when the line of batch 268 is beyond its strongest third, with it from 09:28 to 09:40, about 88 mornings a year.
Up = one more ticket as big as the always-on Nasdaq, server stop half the 14-day range; down = the always-on Nasdaq steps out and comes back. Never a short, nothing on Fed days and half days, nothing while the always-on Nasdaq is out anyway; a short rule ticket (QuantLab, 09:35) goes first: the extra ticket is closed for it.
In the account test (look 107; one 5K, two years, 1.1 bp a round trip, average of 2015-20 / 2021-26 at full and half edge) +19% money with every line met; two thirds of the edge +10%, a third 0, none at all -8%. Walked through the real days in their real order: funded within three months 57 -> 62%, money after one year +29%, after two years level.
That is +6 to +7% of the account a year in the tests, about +3% on this account's own minutes since July 2025 (the program itself, `clock_replay.py`: 132 and 124 trades, +1.1 and +2.7 bp each after the spread). 2024 lost 4%, November and December 2026 1.8%. Six o'clock is the weaker of the two (+1.0 bp before costs in 2024-26). Expect less than the test.
`sixoclock.py` is its own job (`prop-six.yml`, started by the alarm at 05:45 New York while it is ON): what it is about to do is written to `six_state.json` before the order goes, `sixoclock.py finish` ends in the same job whatever a crash left, the rules session looks once more at 08:26 (`sweep`), and the daily run sets the always-on Nasdaq to its size anyway.
Tests: `tests/test_prop_six.py` (lost answers, refused orders, a program killed at any second, 60 random nights; 2,700 more by hand), `tests/test_prop_opening.py`, the opening line inside the broken days of `tests/test_prop_rules_chaos.py`. Dress rehearsal on the account's own past minutes, read-only: `clock_replay.py` through `flow-parity.yml`.

