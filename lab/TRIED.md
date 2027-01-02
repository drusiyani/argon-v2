# Everything Argon has already tested (read this before proposing anything)

About 364 trials so far (multiple-testing count from batch 34 plus later batches). Every new idea raises the bar.
Data: NQ and ES futures, 1-minute prices (2010-2020 DOES have volume, look 53 of 26 Dec corrected this line; it has NO order book, NO options data), daily VIX/VXN,
T-bills, FOMC/macro calendar. Test eras: 2011-2020 (discover) and 2021/22-2026 (confirm once). Costs are real ticks.

## The live book (Amendment 13) — the thing any idea must improve
- Nasdaq core: long MNQ close to close, size = min(1.5, 1-year median VXN / VXN), plus pre-FOMC long, plus T-bill interest.
- Four intraday rules at 0.5% risk: QuantLab/Opening Drive (09:30-09:35 breakout), noise band (Zarattini 2024),
  ATR band, options-expiry rule. Fed-day skip. Cost cap 0.1R.
- AI desk sizes the rules 0-2x in a shadow book. Argon-1 (small transformer) is a shadow forecaster.

## Passed, waiting for Dru (do NOT propose close variants either)
- GC + ZN trend sleeve, 12-month sign, 5% vol each, monthly (b42, issue #2): full-book Sharpe +0.09 in both eras,
  but PASS (weak, could be luck): bootstrap share of gain <= 0 is 0.27 / 0.25. Not in the live book.

## Rejected (do NOT propose these or close variants)
**Pairs / spreads:** NQ-ES spread reversion (b8, b40).
**Fades / mean reversion:** calm-day fade (b8); prior-day VWAP rejection (b41).
**Momentum add-ons:** last half-hour momentum (b40); gap-continuation trade (b15); long-only breakouts (b4);
pyramiding (b6); QuantLab second chance (b18); QuantLab hold leg (b21).
**Sizing / regime tilts of the rules:** regime tilt (b9); overnight-after-down-day (b9); vol-managed package (b9);
opening-volatility sizing (b5); short gate by VXN (b5); day-after-win/loss reallocation (b12); gap-direction
reallocation / skip against gap (b11); gap-and-yesterday (b12); 8:30 news-shock and pre-market reallocation (b10);
reweighting rules (b6); long/short balance (b29).
**Filters / skips on the rules:** S&P confirmation (b10); expansion bar, VVG, GTBR dead zone, wick (b24);
stop-inside-noise, remaining range, path efficiency, dynamic friction (b25); mega-cap earnings freeze, 10:00 release
collision (b26); kill switches CUSUM / rolling PSR / Bayesian changepoint (b26); candle-shape facts (b29);
minimum stop (b35); noise-band gate on QuantLab (b6).
**Stops / exits:** every stop rule tried (b28); intraday stop on the core (b39).
**Core changes:** downside-vol core, recovery floor (b6); trend/200-day filter on core (b38); overnight-only core
(b40); day vs night split (b29); pre-settlement overnight leg (b31).
Halloween / sell-in-May core, FOMC-cycle even/odd weeks core (Cieslak-Morse-Vissing-Jorgensen 2019), option-expiry-week
long (Stivers-Sun 2013): all three fail both eras (analysis/edges3.py, 11 Nov 2026; were missing from this list).
**Calendar:** turn of month (b40, nearest miss); pre-holiday (b40); plumbing calendar flags (b29); month-end
stock-bond rebalancing trade, short NQ after stocks beat bonds / long after bonds won, last 5 sessions (b43: +0.17 in
2011-20, -0.15 in 2022-26).
**Models:** meta-labelling variants, recalibration, recency weighting, sibling labels, 4 alternative models,
two-stage model, growing ridge, faster skip line, overconfidence fixes (b13-b33). G3 itself was not proven after
counting trials (b34).
**Other markets:** S&P rules (friction kills it), other futures (round 1); the four intraday rules on gold, Oct 2023-Sep 2026
(research/gold_test.py: book Sharpe -1.21, lost even before costs); gold vs 3-month change in the 10y real yield
(b46: worked 2011-20 mostly as a copy of gold trend, Sharpe 0.02 since 2022); long ZN in the 3-day FOMC window
(b47: weak pass, +0.002 / +0.016 Sharpe, luck 0.47 / 0.40, worse drawdown: effectively nothing); dollar trend on 6E/6J/6B/6A/6C (b44: -0.021 in 2011-20, money only in 2014-15
and 2022); currency carry from futures basis (b45: -0.030 in 2011-20, corr 0.39 with the core, a risk-on bet); Treasury month-end T-3..T0 (b48: own Sharpe 1.0 in 2011-20, luck 0.006, then 0.00 since 2022 -
likely arbitraged after the 2019 paper; do not retry close variants); 10y auction cycle (b49: fails both eras); 2y-vs-30y curve steepener/flattener on the 2y's 3-month direction
(b50: -0.056 in 2011-20, the 30y leg loses in both eras); 60/40 rebalancing on the ZN side (b51, Gemini: weak pass,
+0.019 / +0.007, luck 0.28 / 0.41); 10Y-3M curve carry on ZN (b52, Gemini: -9.7% in 2022, fails era 2); dollar carry on the average forward discount
(b53: -0.145 in 2011-20, short USD through the 2014-15 rally); gold night minus day on spot 1-minute (b54: weak pass,
+0.012 / +0.188, luck 0.45 / 0.008; real before costs, costs eat era 1).
**Social-media setups:** SMC + fair value gap, two-candle 4H sweep (64% wins, ~0R) (b41); intraday VWAP bounce
(time-weighted, 10:00-14:00) and ICT Judas swing (fade a sweep of the overnight range, 09:30-10:30, 2R or other side) (b55:
all ~0R, Judas loses since 2021).
**Event / session trades:** Fed-day afternoon drift, trade the 14:00-14:30 move to 15:55 (b57: -0.43R a trade since
2021); Asia overnight reversal, fade a 0.5 ATR move from the 16:00 close at 03:00, exit 09:25 (b57: weak pass, +0.13R /
+0.12R, luck 0.29 / 0.38, only ~9 trades a year; do not retry close variants). Mega-cap earnings reaction, trade the
next-morning gap's direction at 10:00 if it holds (b57b, Yahoo dates: weak pass, +0.16R a trade in BOTH eras, luck 0.27 / 0.35, ~8-16 trades a year).
**Regime / macro overlays (b58):** conditional Treasury hedge, long ZN at 5% vol when the 63-day NQ-ZN correlation < 0
(+0.22 clean in 2011-20, -0.12 since 2021); VRP tilt on the core, VXN^2 minus 21-day realised variance, 80/20 percentiles (-0.14 in
2011-20, +0.10 since 2021); credit-stress cut on the core, BAA10Y 21-day change above its 90th percentile (fails both).
**Overnight drift (b59):** extra long NQ 01:00-04:00 around the European open (Boyarchenko, Larsen & Whelan 2023), every day
or after a down day: real before costs (+1.4 to +2.9 bp) but net negative in 2011-20; the core already holds that window.
**Sector momentum (b60):** 9 sector SPDRs, long top 3 / short bottom 3 on 12-1 month returns, 5% vol (Moskowitz &
Grinblatt 1999): own Sharpe +0.14 / -0.26, fails both eras.
**Betting against beta (b61):** 9 sector SPDRs, long 3 lowest-beta levered to beta 1 / short 3 highest-beta, 252-day beta
vs SPY, 5% vol, monthly (Frazzini & Pedersen 2014): +0.15 book Sharpe in 2011-20 (luck 0.04), -0.02 since 2022 (the short
leg became tech; lost 8% in 2023). One-era idea; no close variants (other windows, low-vol, more sectors).
**Commodity term structure (b61, 14 CME commodities, data in argon-data/commod):** basis-momentum, long top 4 / short
bottom 4 by 12-month c.1 minus c.2 return (own Sharpe -0.39 / +0.09); relative basis, approximate (~0 both eras).
**Commodity skewness and carry (b62, b63, same 14 commodities):** long 4 lowest / short 4 highest 252-day skewness
(Fernandez-Perez et al. 2018): book gain -0.099 in 2011-20, +0.078 since 2022 (luck 0.18); carry, long 4 most backwardated /
short 4 most contangoed on ln(c.1/c.2) x contracts a year (Koijen et al. 2018): -0.099 / +0.010. Both lost in 2014. With
b61 that is four commodity cross-section signals failing; treat the commodity cross-section as dry (no momentum, value,
seasonally adjusted carry or skew variants).
**Goldman roll front-run (b99, short c.0 / long c.1 of CL HO RB NG from business day 1 to day 9, 4% vol per spread):** loses
before costs in both eras (-2.8 / -15.3 bp a trade gross), book gain -0.232 / -0.117, luck 1.00 / 0.96; NG worst. The index
roll flow is arbitraged. No close variants (other days, other markets or roll schedules, flipped sign, contango filter).
**Post-FOMC drift (b64):** trade ZN in the direction of its FOMC-day move for 20 sessions, 5% vol (Brooks, Katz &
Lustig 2018): book gain -0.108 in 2011-20 (luck 0.94, lost 8 of 10 years), +0.002 since 2022. No close variants
(other holds, 2-year note, Fed-funds surprise, thresholds, gold).
**Earnings-surprise drift on stocks (b65, Yahoo EPS vs estimate, 5%+ surprise, hold 20 sessions, 5% vol each):** trades
make money (+1.1% / +1.4% a trade, 57-61% wins, own Sharpe 0.39 / 0.54) but 83-86% are LONG (most firms beat estimates),
so it stacks on the core: book Sharpe -0.03 / +0.01, luck 0.55 / 0.48, worst drop 23 -> 31% in 2010-20. Rejected as built.
**Multi-market trend (b66, 22 futures: rates, FX, metals, energy, grains, meats; 21/63/126/252-day signs, 2% vol each, weekly):**
weak pass, +0.096 / +0.109 book Sharpe, luck 0.35 / 0.35, corr -0.16 / -0.11, +2.3% / +1.8% in the book's 10 worst months,
but worst drop 23 -> 28% in 2011-20; on top of the b42 sleeve only +0.025 / +0.059. Same family as b42; waiting for Dru with it.
**Bitcoin risk gauge on the core (b67, core only while BTC > 50-day average and 20-day return > 0):** +0.28 since 2021 but
-0.25 in 2014-20 (luck 0.88). One-era idea; no close variants (other averages, lookbacks, BTC as sizing).
**VIX curve switch (b68, core out when VIX/VIX3M >= 1):** fails both eras (-0.12 / -0.16, luck 0.97 / 0.96); inversions are
usually the best days to hold. No close variants.
**Overnight gap fade on NQ (b69, against a 0.5%+ gap, 09:31-15:55, 0.5 ATR stop):** clean since 2021 (+0.091, luck 0.099) but
nothing in 2011-20 (-0.004, avg +0.013R). One-era; do not retry thresholds/exits.
**Trend portfolio in 2001-2010 (b70, Yahoo futures, proxy NOT trusted: rolls cost ~4 pts a year):** even handicapped it made
+7.5% a year, +45% in the 2008 leg (core + trend -14% vs core -41%), but only +7.6% in 2001-02: too small to offset the core.
**Trend in the FTMO simulator (b71, the 12 b66 markets FTMO lists: FX, metals, energy):** own Sharpe only 0.16 / 0.17 (bonds and
grains carried b66); lowers $ per attempt in both eras, with and without full-then-half. Not for the prop account.
**Crypto trend sleeve (b72, BTC + ETH, 21/63/126/252-day signs, 5% vol each, 5%/yr financing):** positive in BOTH eras and
every year: CLEAN 2015-20 (+0.467, luck 0.00, own Sharpe 1.89) but weak 2021-26 (+0.091, luck 0.36, own 0.50); edge shrinking
as crypto matured. Weak pass overall; best trend-family result so far. Waiting for Dru (shadow it / FTMO check).
**Hedged earnings drift (b73, b65 minus beta x QQQ):** clean 2010-20 (+0.069, luck 0.10) but -0.113 since 2021 (avg -0.8% a
trade). One-era; earnings drift is closed.
**Wider crypto trend (b75, 8 coins at 2.5% vol each):** no better than b72's BTC + ETH (swap vs b72 +0.011 since 2021, -0.144 in
2015-20) and a deeper book drop since 2021 (20.5 -> 26.1%). Keep b72 as is; no coin-list variants.
**World index trend (b76, DAX FTSE Nikkei HSI ASX Stoxx50, b66 rules):** loses in both eras (-0.152 / -0.188, luck 0.95 / 0.98).
Equity-index trend is dead here; do not retry other index sets or speeds.
**Robust-version sizing (b77-b81):** risk parity adds nothing over equal weights at the same size (b78); rules at 0.5% beat 1%;
crypto x2-x3 lifts the weaker-era Sharpe (1.23 -> 1.41-1.52) but in 2021-26 only adds return and drop (b79); realistic
crypto CFD costs (22%/yr on longs) barely matter (b80); in the FTMO simulator only crypto x1 helps, x2/x3 lower funded %
and survival since 2021 (b81). Bigger futures-trend multiples deepen drops: closed.
**Fed net liquidity switch (b82A, core off when WALCL - TGA - RRP 13-week change < 0):** +0.01 since 2021, -0.06 in 2010-20
(luck 0.50 / 0.69). The forum favourite does nothing. **CFTC leveraged-fund positioning (b82B, core off at the 90th
percentile net long, Nasdaq E-mini):** -0.01 both eras. Positioning and liquidity timing: closed.
**PutWrite sleeve (b83, Cboe PUT minus T-bill, 5% vol):** own Sharpe 0.63 / 0.69 but adds only +0.02 / +0.04 (luck 0.37 / 0.23):
it moves with the core. **Industry momentum long-short (b84, 20 ETFs, 12-1 month, top 4 vs bottom 4):** +0.03 in 2010-20,
-0.02 since 2021 (own Sharpe 0.48 -> 0.10). Neither passes; closed.
**Options sentiment:** Cboe put/call ratio tilt on the core, equity/total, fear/complacency (b56: fails both eras;
~80% of fear days already have high VXN). Data saved in argon-data/putcall.
**Other:** European-session noise band (b9); front-running the noise band's clock (b29); news-candle trades (b29);
dealer gamma regime (b18).

## Lessons (what kept killing ideas)
1. Costs: anything with many small trades dies after real ticks, especially 2010-2017.
2. Filters on the rules mostly cut big winners. Skipping helps a little; pressing doesn't.
3. Anything long-Nasdaq stacks onto the core's risk and fails the "both eras" bar.
4. Ideas tuned on 2021-26 fail on 2011-20. Discover on 2011-20 only.
5. Social-media patterns had no edge after costs.

**The5ers High Stakes $5K (b85):** same simulator, The5ers rules (8%/5% Classic or 10%/5% New, 3 profitable days, 80%
split every 14 days with $150 minimum, 70% fee refund, account doubles per 10%). All configs worth the $35-39 fee in both
eras even at half edge and 6% carry. Planned crypto x1 then half, Classic, 6% carry, 2021-26: 45% funded in ~2 months,
61% of funded survive 12 months, median $755 paid per funded, +$506 per attempt (+$136 at half edge). Full size throughout
pays more on average but blows ~97% of funded accounts. Classic slightly beats New. Verdict: buy Classic, crypto x1 then half.

**b86-b88 (The5ers $5K High Stakes 10%, real scaling ladder, $45 fee, 3.5% withdrawal fee):** the guard (-4% day
cut) makes crypto x2 viable; lock-in (x0.3 once 75% of a step's target is made) is a small free gain; throttle (smaller
near the 10% floor) lifts funded % ~9 pts and 12-month survival 62% -> 91% (2021-26). Honest crypto intraday risk
(daily high/low) costs ~2 pts of funded %. Step 2 at 0.6 size lifts funded % ~10 pts (slower: ~4-5 months).
Pre-registered lead (b88): crypto x2 + guard + throttle + lock-in + Step 2 at 0.6 - 2021-26: 57% funded, 86% survive,
48% any payout, +$393 per attempt (+$91 half edge); 2015-20: 80% funded, +$698 (+$158). The x1 version is close in
2021-26 (62.5% funded, +$399) but loses 2015-20 (+$448). Risk parity + crypto great 2021-26, poor 2015-20 (not used).

**b89-b90 (lead L = crypto x2 + guard + throttle + lock-in + Step 2 x0.6):** every rule earns its place (quantlab most
in 2021-26); weekend core at half not adopted (-8% profit). Trades held < 2 min are mostly instant stop-outs. Entering
every rule trade 1 minute late (next minute's open; already over / past stop = skipped) is the best realistic live
estimate and BETTER than the backtest's own entries: 2021-26 66% funded, 93% survive, 59% any payout, +$549 per attempt
(+$113 half edge); 2015-20 84%, +$848 (+$201). Waiting 2-3 minutes is worse than 1 (not adopted). Prop bot now waits
for the minute after the signal (ENTRY_WAIT_MIN = 1).

**b91 (on L with 1-minute-late rule entries):** account volatility brake (size x clip(1% / EWMA daily swing, 0.5, 1))
ADOPTED - 2021-26 73% funded, 66% any payout, +$622 per attempt (+$150 half edge); 2015-20 89%, +$905. No rule trades
on FOMC days ADOPTED (small gain, also The5ers' news rule). Confirmation filter (skip if 0.25R against after 1 min) and
paying every 28 days instead of 14: not adopted. Combination tested in b92.

**b92-b94:** vol brake + Fed-day skip together kept (b92). b93 on that base: quantlab-only 1-minute delay, two-sided
brake (to 1.25x) and funded x1.5 each passed; peak brake and a 3% guard failed. b94 combined: by the pre-registered rule
funded x1.5 adopted (2021-26 74% funded, +$851 per attempt / +$199 half edge, but 12-month funded survival 94% -> 66%;
2015-20 90%, +$1,409). Year-by-year (diag_years): all four rules profitable every year 2021-26; the 2021-26 weak spot is
the core in 2022 (-28.8%); quantlab's < 2-minute stop-outs cost 24-57R a year. 200-day trend filter on the core improved
2021-26 (+$702 vs +$650) but lowered 2015-20 (+$854 vs +$957): rejected (Dru's bar: no lowering 2015-20).

**b95-b96 (on the bot as it stood, funded x1.5):** trend sleeve on the 8 batch-66 markets The5ers offers (FX, gold,
silver, oil) hurt both eras at x1 and x2: rejected. Rule risk x clip(VXN / its 1-year median, 0.5, 2) passed Dru's bar
(better 2021-26, no lower 2015-20): 2021-26 +$889 per attempt (+$220 half edge) vs +$851 (+$199); 2015-20 +$1,441
(+$374) vs +$1,409 (+$337); funded % unchanged. Adopted in the prop bot.

**b97 (current setup + risk parity + crypto):** rejected by Dru's bar. Half core + risk-parity rules + crypto x2:
2021-26 +$1,082 (77% funded) but 2015-20 +$620 (71%) vs the setup's +$1,441 (88%). No core + risk parity + crypto x2:
2021-26 +$1,089 (78%) but 2015-20 +$456 (66%). Rules weighted by risk parity with the core kept: worse in both. (Risk
parity's intraday worst not modelled - flattering.) Same pattern as every 2022 fix: dropping the core helps 2021-26,
costs 2015-20.

**b98 (crypto at The5ers' real swaps, read by prop check 9 Dec: BTC ~50.5%/yr long, 44% short; ETH ~101%/yr both):**
2021-26: no crypto +$892 per attempt (82% funded, 81% survive) vs crypto x1 +$723 vs x2 +$491; 2015-20: x2 +$1,119 vs x1
+$931 vs none +$671. No config won both eras -> pre-registered tie-break (2021-26 half-edge $) -> NO CRYPTO on The5ers.
Every crypto result since b81 assumed 22%/yr on longs and nothing on shorts.

**b99 (leave-one-out, no crypto):** throttle removed by the pre-registered rule (half-edge $ up in both eras: 2021-26
+$260 vs +$201, 2015-20 +$215 vs +$181) - but at full edge funded % falls 82% -> 74% (2021-26) and 12-month funded
survival 81% -> 52%. Lock-in, Step 2 x0.6, vol brake, funded x1.5 and the VXN multiplier all still earn their place.

**b100 (passing faster):** nothing passed. Rules risk x2 in the steps: 2021-26 3.3 months (vs 5.0) but funded 68% (vs 75%),
2015-20 3.5 months but 55% (vs 69%); x1.5: 4.0 months, 72% / 61%; brake at 1.5%: 4.2 months, 68%, survival 36%; lock-in
at 90%: 4.7 months, about the same pass rate, a little less money. Speed is bought with pass rate, every time.

**b101 (campaigns with restarts, $45 per account):** with restarts the expected net $ is almost the same for every
setup (2021-26 ~$1,190-1,224; 2015-20 ~$880-941), so speed is nearly free in money. Rules x2 in both steps: median
months to funded 3.9 (vs 5.7) / 5.0 (vs 7.2), funded within 3 months 34% (vs 15%), +0.1-0.3 accounts, November replay
+5.3% (vs +2.8%) - failed only the pre-set single-attempt check in 2015-20 (55% vs 69%, limit 10 pts). Fastest: rules x2
with no vol brake in the steps: 3.0 / 3.7 months, 52% / 41% funded within 3 months, 1.8 / 2.1 accounts, net -$27 / -$57;
November replay passes Step 1. Pre-registered decision: no change (every candidate failed a check).

**b102 (on N, campaign framing):** nothing adopted. CFD cost cap 0.10R / 0.15R: slower and less money in both eras (the
skipped small-stop trades were net winners after all). Core held only overnight: much worse (2021-26 net $991 vs $1,221,
median 7.0 vs 5.7 months; 2015-20 $630 vs $937). Turn-of-month tilt (x1.5 / x0.8): a hair better in 2015-20 ($436 vs $411
half edge), a hair worse 2021-26 ($492 vs $495) - fails. Robustness: doubling the spread charge before 9:45 costs ~$75-130
of net in both eras - the open's real CFD spread matters; measure it live before trusting the rules' edge.

**b103 (The5ers' real profitable-day rule; bot now books the core daily):** a step's day counts only with >= 0.5% CLOSED
profit (min(midnight balance, equity) - previous balance). With the core booked at each daily run the rule barely binds
(N: median 5.7 months to funded either way; November replay 7 real profitable days vs 14 counted the old way). Lock-in
that waits for the 3 profitable days (LQ): passes for N (tiny gain), fails for the sprint. RSI(2) reversal tilt on the
core (Connors 10/90, REV1 boost only, REV2 boost + cut): both fail - core Sharpe +0.07 since 2021 but -0.01 / -0.11 in
2010-15 (lesson 4 again); no close variants (other RSI lengths, thresholds, IBS, n-day lows). Next account (on the
sprint): Classic 8% is ~0.2-0.4 months faster for the same net; a $10K account gets the first payout ~0.7 months sooner
than a $5K (the $150 minimum is half the %) for 2x the fee and 2x the money; two staggered $5Ks barely beat one $5K on
time to first payout. Rules-only fallback (if the always-long core is disallowed): x2 2021-26 4.3 months, net $1,166, half
edge $571 (best of all), funded survival 84%; 2015-20 net $538 (vs ~$935 with the core).

**b104 (funded-stage mix only; steps N+LQ or R2+LQ):** no change by the pre-set rule - every rules-heavier funded mix
pays more in 2021-26 but gets the first payout 0.2-1.1 months later in 2015-20. Nearest miss F1 (core 0.5 / rules 0.5%
vs now 0.75 / 0.375%): 2021-26 net $1,532 vs $1,222 (half edge $614 vs $495), survival 60% vs 52%; 2015-20 net $923 vs
$938, half edge $450 vs $412, first payout 11.0 vs 10.7 months. Rules at 0.75%+ in the funded stage (F2-F4) pay more
while alive but only 7-38% of funded accounts last 12 months. A x1.5 boost until the first payout (B0, B3): no help.

**b105 (found in the 10 Dec dry run):** the bot skipped any rule entry more than 0.5R past Argon's entry (a Capital.com
demo rule); the prop simulations since b90 took quantlab's 1-minute-late entry at that price. The skip removes ~100-200
quantlab trades - the fastest breakouts - and costs N+LQ $60-67 of half-edge net per campaign in both eras (2021-26 $436
vs $495, 2015-20 $345 vs $412; full edge -$104 / -$186) and ~0.4-1.1 months to funded. A 1R cap helps 2021-26 ($541) but
hurts 2015-20 ($372). Pre-set rule -> the bot now takes quantlab's 1-2-minute-late entry whatever the run-up (Argon's
stop and size); the 0.5R skip stays for the other rules and for stale (3+ minutes late) quantlab signals.

**b106 (sprint fixes; size gap Step 1 / funded rule risk <= 1.5x required, after The5ers' 30 Nov prohibited list):**
pick `mid` - rules 0.75% in both steps (vol brake on), funded core 0.75 / rules 0.5%: 2021-26 funded within 3 months
25% (current 15%), median 4.6 months (5.7), single pass 72% (75%), net $1,437 (half edge $584 vs $495); 2015-20 17%
(9%), 5.9 months (7.2), single 61% (69%), net $992 ($478 vs $412); funded 12-month survival 46% / 37% (52% / 47%).
Sprint fixes: throttle lifts single pass ~+10 pts and funded survival to ~80% but costs a lot of money; vol brake on =
rules x2 (68% / 55%); Step 1 only and a 3% day guard help little. Fastest within the gap: sprint+throttle with funded
rules 0.75% (36% / 27% within 3 months, 2021-26 net $1,631) but single pass 63% / 50% - fails the 10-point check.

**b107 (bot realism):** news windows (wait to 10:03 / 14:03) cost almost nothing (1-3 trades). The exposure cap (8x
equity) is NOT harmless: tight-stop rule trades are big notionals, and skipping them removes big winners - current
sizing 2021-26 net $1,104 vs $1,222 (5 trades!), middle setup $1,115 vs $1,425 (109 trades), 2015-20 $821 vs $981. A 4x
cap is far worse (mid 2021-26 $802 skip / $1,138 fit). Shrinking the trade to fit the cap instead of skipping recovers
nearly all of it (mid $1,389 / $980). Bot now shrinks to fit; the 4x idea is dropped.
**b108 (tuning mid):** nothing beats mid by the pre-set rule. Funded-only throttle lifts 12-month funded survival to
65-76% (with a 2% payout buffer 72-83%) but costs $80-110 of half-edge net; Step 2 x0.8 is faster (29% vs 25% funded
within 3 months) but single pass -4 pts in 2021-26; lock-in at 90% a touch faster, a touch less money.

**b109 (bot realism 2):** the bot's 3-spread minimum stop and same-minute trades never bind - Argon's own 0.1R cost cap
already removes tight-stop trades, and no trade exits in its entry minute. Bot and simulator now agree on every skip
we know of. **Bot switched to the middle setup (b106) with LQ (b103), 10 Dec, on Dru's say-so.**

**b110 (fixing the core; Gemini's audit + Claude):** ADOPTED `flat in shorts` - the core is out while a noise-band or
ATR-band rule is short the Nasdaq. Prop campaigns (middle setup, bot-like trades): 2021-26 net $1,584 vs $1,389, half
edge $719 vs $568, median 4.3 vs 4.6 months, funded within 3 months 28% vs 24%, November replay +7.9% vs +4.2%; 2015-20
$1,076 vs $980, half edge $566 vs $487, 5.6 vs 6.0 months. Core-only Sharpe 2010-20 +0.04 (0.68 -> 0.72) but -0.13 in
2010-15 (the shorts lost then: Nasdaq +15.5% inside them) and +0.23 / +0.35 in 2015-20 / 2021-26 - mostly a post-2015
effect; watch it. Also ends the long-core / short-rule overlap on those two rules. Rejected: VXN fixed anchor 20/VXN and
expanding-median VXN (core Sharpe -0.04 in 2010-20, worse 2021-26 too - Gemini's "median amnesia" fix does not help);
S&P 30% / 50% blends (core Sharpe -0.06 / -0.10 in 2010-20, less money everywhere). Side note (Gemini, confirmed in
code): with no volume in 2010-20 data, noise band's 'vwap' stop silently equals its 'band' stop in that era.

**b111 (on mid + flat):** ADOPTED `flat all shorts` - the core is out during EVERY rule short on the Nasdaq (quantlab and
expiry too): core Sharpe 2010-20 0.72 -> 0.82 (2010-15 0.36 -> 0.48, so no longer a post-2015-only effect), 2021-26
0.57 -> 0.76; prop 2021-26 net $1,686 vs $1,584 (half edge $792 vs $719), funded within 3 months 30% vs 28%; 2015-20
$1,096 vs $1,076 (half $590 vs $566). Rejected: core out for the rest of the day after a short; unit-size vol brake (sym
and downside) - slower, less money; Step 1 abandonment at -5% / -6% - a bit faster (31% vs 28% within 3 months) but
less half-edge net; Gemini's stage split (steps rules 0.9% no brake, Step 2 x0.85; funded core 0.35 / rules 0.6% with
throttle) - by far the fastest (2021-26 57% funded within 3 months, median 2.7 months; 2015-20 43%, 3.4) with 84% / 56%
funded survival, but single pass 51% / 46% and half-edge net -$113 / -$134: fails the pre-set rule.

**b112 (Gemini's stage split + b111 core):** flagged fast pick `G no FT` (steps rules 0.9%, no vol brake, Step 2 x0.85;
funded core 0.35x, rules 0.6%, no funded throttle): 2021-26 59% funded within 3 months (bot now 30%), median 2.6 months,
first payout 5.1, net $1,690 (= bot $1,686), half edge $746 (94%), 1.9 accounts, single pass 53%; 2015-20 44% (21%),
3.4 months, net $900 vs $1,096, half $534 (90%), 2.2 accounts. November replay: both steps passed. Caveat: the core is
1x in the steps and 0.35x funded (2.9x gap) - may read as The5ers' "much smaller once funded"; funded core 0.75x
(`G core 0.75`, with throttle) keeps 59% / 44% within 3 months but half edge only 83% / 82% of the bot's.

**b113 (Gemini's 2nd audit; simulator fixed: half edge now also halves core-return changes, real flat-core hull, a
round-trip spread each time the core steps out - 2-3% a year at core 1x - and realized size ratios):** the bot now
(mid + flat all shorts) re-measured: 2021-26 net $1,529 (was $1,686), half edge $595, 27.5% funded within 3 months;
2015-20 $1,033, half $540 - still ahead of mid without the flat core. G no FT fails compliance once measured: realized
core 3.3x / rules 1.8x bigger in the steps than funded. Pre-set pick `U2 vt1.8` (steps core 1x, rules 0.9%, Step 2
x0.85; funded core 0.75x, rules 0.6%; vol brake in both stages at 1.8%; realized ratios 1.1x / 1.25x): 2021-26 53%
funded within 3 months, median 2.9 months, first payout 5.1, net $1,561, half $555 (93%), 1.7 accounts; 2015-20 39%,
3.7 months, net $1,120, half $602, 2.1 accounts - BUT funded accounts surviving 12 months only 16% / 15% (base 46% / 33%).
`U1 vt1.5` (steps core 0.75x / rules 0.9%, funded 0.5x / 0.6%, brake 1.5%): 46% / 34% within 3 months, best money
(2021-26 net $1,720, half $679; 2015-20 $1,029, half $589), survival 31% / 19%. Diagnostics: every rule lost in 2010-15
except expiry; quantlab shorts strong since 2015; noise band per year 2023 +20R, 2024 +1R, 2025 +10R, 2026 +2R (fading).

**b114 (Dru: U2 before funded, U1 after):** U2-then-U1 is as fast as U2 (2021-26 53% funded within 3 months, 2015-20
39%) with U1's money and survival (net $1,737 / $1,027, survival 31% / 19%) - but its real core size falls 1.7-1.8x when
funded: fails the 1.5x compliance check. With funded core 0.67x it passes (ratios 1.31-1.35): same speed, net $1,676 /
$1,083, survival 25% / 18%. Pre-set pick `U1 + buf 2%` (U1, leave 2% of profit in at each payout): 46% / 34% within 3
months, net $1,861 / $1,055 (best 2021-26), half edge $707 / $584, funded survival 46% / 28% (U1 alone 31% / 19%).
The 2% buffer is a payout habit (withdraw only profit above +2%), not a bot setting. U1 + funded throttle: survival
68% / 40% but fails the ratio check (1.5-1.6x) and loses money in 2015-20.

**b115 (Gemini's 3rd audit, diagnostics only; scaling as published, booking only on counting days):** base 2021-26 net
$1,580 / 2015-20 $1,078. U1 + payout buffer: buf 4% best for money and survival (2021-26 $1,965, survival 60%; 2015-20
$1,074, 37%); over a 2-year funded stage the buffer matters far more (2021-26 net $5,191 buf 4% vs $3,217 no buffer).
The5ers' payout FAQ confirms profit can be left in the account. Same sizes challenge and funded (1.0x): funded survival
6-10% - not viable. Noise band removed: 2021-26 unchanged or better (U1 $1,843), 2015-20 much worse (base $889 vs $1,078)
- the bot doesn't depend on noise band going forward. Open spreads 2x / 4x on rules and core flips: base 2021-26 -10% /
-35% net - measure the real spread live. HOLDOUT (S&P core, same "out during Nasdaq rule shorts" timing, never used to
choose): Sharpe 2010-15 0.17 -> 0.04, 2015-20 0.46 -> 0.45, 2021-26 0.14 -> 0.41; Nasdaq core with flip costs 0.50 ->
0.38, 0.86 -> 1.04, 0.22 -> 0.59. The flat-core gain is a post-2015 / mostly post-2020 effect on BOTH indices, and it
hurt in 2010-15: regime-dependent, not Nasdaq-only. Keep it, watch it, and don't build more on it.

**b116 (Gemini's 4th pass):** buffer fixed at scale-ups (kept dollars, not %): over 1 funded year the buffer no longer
adds money (U1 2021-26 $1,768 / buf 2% $1,815 / buf 4% $1,768; 2015-20 $1,056 / $1,023 / $962) but lifts survival (32%
-> 47% -> 58%); over 2 years it still pays (2021-26 $3,217 -> $4,044 -> $4,539). U1 vs base: 2021-26 net $1,768 vs
$1,580, 47% vs 28% funded within 3 months; 2015-20 net $1,056 vs $1,078 (-2%), half edge $608 vs $567, 34% vs 21% -
fails the pre-set "ahead on net $ in both eras" by $22, so U1 is Dru's call, not automatic. Bulk trading: days with 3+
Nasdaq rule tickets open together ~4% (2010-20) / ~10% (2021-26). Cap of 2 open rule tickets on U1 + buf 4%: -$40 to
-$200 net; cap of 1: -$340 to -$430 - too costly.

**b117 (Gemini's 5th audit):** the simulator had 60 s of lookahead on the 1-minute-late quantlab entry - it dropped every
trade stopped out inside the entry bar, and gave the late entry a free 2 ticks. Fixed (`lagfix`): net falls ~30% in both
eras (base 2010-20 $1,078 -> $759, 2021-26 $1,580 -> $1,194). Late quantlab goes from +69R to -4R over 2010-20 and from
+230R to +134R over 2021-26. With the fix, all rule trades together are NEGATIVE over 2010-20 (about -49R) and the core
carries that era. Compliance-clean bot (no booking, no opposing positions, core out during S&P shorts, risk off the real
stop, cap 2 Nasdaq tickets, VXN cap 1.5): base 2010-20 $693 / half $399, 2021-26 $1,150 / $491; funded within 3 months
13% / 18%; median 7.0 / 5.3 months to funded; funded survival 30% / 45%. U1 + buf 2% on the same: $555 / $372 and
$1,195 / $491, funded within 3 months 23% / 32%. U1 now loses on net in 2010-20 on full AND half edge: by the
pre-registered rule, BASE stays. No booking cost ~nothing; no-opposing + S&P core-out helped slightly (+$25 / +$70).
Next question: should the rules (or late quantlab) be on at all, given 2010-20?

**b118 (enter when the signal is complete):** every rule enters at a minute's OPEN in the backtest, but the live mirror
only released a trade once its entry minute had FINISHED, and each check takes ~20 s - so every rule went in ~80-86 s
late (dry run 10 Dec: orders at hh:mm:21-26), while the simulator only delayed quantlab. Honest today's-bot numbers
(`_now`): base 2010-20 $536 / half $315, 2021-26 $956 / $414 (b117 said $694 / $1,120). Releasing the trade as its
entry minute starts (~24 s late, `_early`): $594 / $348 and $990 / $436 - ADOPTED (EARLY_ENTRY = True). A ~6 s check
(`_early1`): $705 / $408 and $1,080 / $471 (+17% half edge on 2010-20) - pre-set rule says build a faster check.
Argon's own entries (unreachable): $815 / $454 and $1,160 / $496. Every 10 s of latency is worth ~$50 a campaign.
U1 still loses to base on 2010-20 (both edges): base stays. Rules over 2010-20 are net negative even at Argon's own
entries (-12R; noise-band shorts -22R, ATR-band shorts -31R): they earn their place via profitable days and the core
stepping aside, not their own R.

**b119 / b119b (Gemini's 6th pass, on the b118 bot):** PASSED and adopted - the race core's own pre-FOMC leg (+1x from
the previous close, sold 13:55 for The5ers' news ban; never in the prop bot before), the 3rd-Friday up-leg (+0.5 x w
Thursday close -> Friday open; Baltussen/Terstegge/Whelan's 3rd-Friday spike), and flatten-at-target (close everything
the first minute equity >= target + 0.05% with the 3 profitable days). Confirmed together (b119b): 2015-20 net $594 ->
$673, half edge $348 -> $418, funded within 3 months 11.6% -> 17.6%, median 7.5 -> 6.3 months; 2021-26 $984 -> $987,
$439 -> $435, 18.4% -> 24.4%. Without the 3rd-Friday leg: $407 half edge (2.6% less, outside the pre-set 1% tie) - but our
own data shows little 3rd-Friday overnight effect on the Nasdaq (2015-20 +0.068% vs +0.058% all days; 2021-26 -0.041% vs
+0.028%): watch it. FAILED - absolute-VXN rule sizing (clip(VXN/20, .35, 1.35)), and dropping ATR band, noise band or
both (-$50 to -$200: the rules lose R over 2010-20 but the campaign needs them - profitable days, core stepping aside).
Stress: open spreads x2 costs ~$65-150. Not tested: Gemini's TWAP noise band (needs research/ changes).

**b120 (noise band TWAP stop, Gemini's 6th pass; research/ untouched - volume -> 1 copy of the bars):** Gemini's
premise is wrong: 0 of 1,026,801 (2010-20) and 0 of 577,590 (2021-26) noise-band bars have volume 0, so the VWAP is
fine. TWAP instead of VWAP (same 8 variants + re-pick): no help (2015-20 $673 -> $665, 2021-26 $987 -> $981). Gemini's
single spec (30 min, 1.0x, TWAP, no re-pick): campaign net up ($736 / half $438, 2021-26 $1,006 / $437) but noise band
loses MORE over 2010-20 (-76R vs -42R) - fails Gemini's own "must be positive" bar. The same single spec with VWAP does
as well ($756 / $444, -62R): the campaign gain comes from trading more often (more shorts = core steps aside more, more
closed days), not from TWAP and not from edge. Not adopted; noise band stays as the race book trades it.

**3rd-Friday diagnostic (0 trials, 12 Dec; bar set before running: ES leg only if ES beats other nights by >= +8 bp over
2010-20):** Thursday close -> 3rd-Friday open vs all other nights. NQ: 2010-14 +15.8 bp (t 2.2), 2015-20 -0.3 bp,
2021-26 -8.1 bp. ES: +18.5 bp (t 2.7), -2.0 bp, -8.1 bp; 2010-20 +6.9 bp - below the bar, no ES leg. The spike died after
2014. The 3rd-Friday core leg is switched OFF (bot runs pf + tflat, which also passed b119b); its b119b gain (+2.6% half
edge 2015-20) was ordinary overnight drift on 12 extra nights, not the effect.

**Faster check, step 1 (12 Dec, mirror/speedtest.json):** instead of Gemini's hand-written rule engine (parity risk),
the official book runs on a shorter history. On 18 past 2026 sessions, full root vs last-270-days root: identical trades
on 17/17 days with trades (id, side, entry/exit minute, entry, stop, risk, contracts, state); book run 11.7s -> 5.0s on
average (Dec: 15.5s -> 5.0s; the full root grows all year). 200 days broke parity on 4 days, so the bot uses 300.
Yahoo fetched in parallel (0.49s -> 0.16s on Actions). Prop bot only (the Capital.com demo mirror is unchanged).
Expected: check ~24s -> ~12-15s; Monday's dry run measures it (rules_log `at`).

**b121 / b122 (12 Dec; results saved from the run log - the save step failed on a git pull, workflow fixed):**
Bot = pf + tflat (3rd-Friday off): 2015-20 $659 / half $407, funded within 3 months 16.9%; 2021-26 $988 / $436, 24.5%.
- b121 noise-band side effect: single spec traded ($742 / $433; 2021-26 $1,003 / $437); core-out-ONLY switch, no
  tickets ($586 / $310 - much worse 2015-20; 2021-26 $1,076 / $445); coin-flip placebo ($584 / $382; $917 / $434).
  Arm A NOT adopted. The placebo did worse than the single spec, so by the pre-set test b120's gain is not just
  "more trades" - but the single spec still loses more R (b120), so it stays out.
- b122 USDJPY Gotobi (Dukascopy 1-min, 2010-26; 1.0 pip): leg A (buy 00:00->00:55 UTC) -3.4R 2010-14, +19.0R 2015-20,
  -6.7R 2021-26 - fails. Leg B (sell 00:55->01:15 UTC) +14.9R (t 1.8), +25.9R (t 2.7), +52.1R (t 5.6); 2010-20 +40.8R
  (t 3.3), +16.1R at 1.5 pips; 13 of 17 years positive. A real edge - but at 0.40% / 0.30% risk it adds only +2.8% half
  edge on 2015-20 ($407 -> $418; full $659 -> $697) vs the pre-set +5%: NOT adopted. 2021-26 +8% half ($436 -> $471).
  A+B +5.8% half but leg A fails its own test. Live gate (The5ers USDJPY cost at 00:55 UTC) not yet measured.

**b123 / b124 (12 Dec; Gemini's 8th pass; sizes picked after b122 - see the pre-registration note):**
- b123 Gotobi leg B with a Japanese holiday calendar (Sunday stub bars out of ATR): USDJPY 2010-14 +12.0R (t 1.6),
  2015-20 +24.9R (t 2.8), 2021-26 +44.1R (t 5.3); 2010-20 +37.0R (t 3.2), +14.9R at 1.5x cost; 2026 +10.5R. PASSED and
  ADOPTED (pending the live spread gate): 1.00% steps / 0.75% funded, exit 01:30 UTC. Bot 2015-20 $659 -> $798 (half
  $407 -> $452, +11%), funded within 3 months 16.9% -> 19.7%; 2021-26 $1,020 -> $1,190 (half $442 -> $506). Exit 01:15
  was better in 2021-26 ($1,259) but 01:30 won on 2015-20, the ranking era. 0.75/0.50: $728 / $431. EURJPY split
  rejected (EURJPY alone t 1.95 over 2010-20, under 2.0). Stress 1.5x cost: $704 / $423 - still ahead of the bot.
- b124 WTI post-EIA momentum: 2010-20 +0.3R (t 0.04) over 98 trades, 2021-26 -3.6R. DEAD.
- (2021-26 bot is $1,020 here vs $988 in b121: the private data gained the latest days.)

**b125 (12 Dec; Gemini's 9th pass; reference = bot + USDJPY Gotobi leg B 1.00/0.75, exit 01:30):** reference 2015-20
$793 / half $450, funded within 3 months 19.8%; 2021-26 $1,189 / $504. ALL THREE FAILED:
- Gotobi JPY basket: only GBPJPY passed alone (2010-20 +23.8R, t 2.1); AUDJPY -15.2R, CADJPY -7.1R, CHFJPY t 1.0.
  USDJPY + GBPJPY: $771 / $443 - worse than USDJPY alone. USDJPY stays alone.
- Month-end FX into the London fix: 2010-14 +9.7R, 2015-20 -7.1R, 2021-26 -2.4R (119 trades 2010-20) - died after the
  2015 WMR reform. Campaign $738 / $438.
- 60/40 month-end core tilt (SPY-IEF MTD gap >= 3%): $792 / $449 (no lift), 2021-26 $1,210 / $497. No.

**b126 (13 Dec; Gemini's "base-fast"; ref = bot + USDJPY Gotobi 1.00/0.75, exit 01:30):** ref 2015-20 $798 / half $452,
funded within 3 months 19.7%, 1-yr funded survival 27.8%; 2021-26 $1,190 / $506, 28.0%. Base-fast (Step 2 0.6 -> 0.85,
eval vol target 1.0% -> 1.4%): $779 / $460, funded within 3 months 32.7% (!), survival 28.8%; 2021-26 $1,182 / $502,
43.2%. FAILED the pre-set test (half edge +1.8% < +3%, full edge lower, rule ratio 1.41 > 1.30). Diagnostic: Step 2
0.85 alone keeps net identical ($798 / $452; 2021-26 $1,196 / $502) and lifts funded within 3 months 19.7% -> 25.1%
(28.0% -> 33.7%), ratios 1.11 / 1.22, survival 28.6% / 40.0% - free speed, but it was a diagnostic, so adopting it is
Dru's call. Eval vol 1.4% alone: $785 / $454, 27.1% / 37.0%, ratios 1.12 / 1.24. Gotobi-loss coupling: -2.6% net 2015-20,
not adopted.

**b127 (13 Dec; Gemini's 11th-pass mechanics; ref = bot + Gotobi 1.00/0.75 + Step 2 0.85):** payout-timer fix (14 days
since funding / the last payout, not exact multiples) - accuracy, adopted in the simulator: net about the same ($798 ->
$803, half $452 -> $466) but 1-yr funded survival lower (28.6% -> 24.8%; 2021-26 40.0% -> 33.1%) - paying out sooner
leaves less cushion. PASSED and ADOPTED: `got_free` - the Gotobi leg skips the Nasdaq vol brake: 2015-20 $830 / half
$488 (+4.7%), 2021-26 $1,232 / $520, survival unchanged. FAILED: downside vol brake (survival -5 pts both eras), lock-in
80% x0.5 (+1.9 pts speed, under +2), FOMC core flat 13:55-close, max 1 long Nasdaq ticket (-$66), core back no earlier
than 09:45. Diagnostics: uniform vol target 1.25% - faster (30% / 40% within 3 months) but survival 19% / 23%; payout
buffer 0% then 4% - survival 39% / 55% but net $661 / $1,034 within one funded year.

**b128 (13 Dec; Claude's own - the daily FX-fix pattern, Krohn, Mueller & Whelan 2024; half Gotobi size):** ALL FAILED.
USDJPY after the Tokyo fix on non-Gotobi days: 2010-14 -12.5R, 2015-20 -26.7R, 2021-26 +3.3R (1,916 trades 2010-20).
EURUSD buy after the Tokyo fix: Gotobi days -6.5R / -21.7R (t -3.4 in 2021-26); non-Gotobi -49.8R / -39.2R. EURUSD buy
after the London 4pm fix: -68.3R / -96.4R. With 20-60 minute holds the cost (~0.05R a trade) is bigger than any
ordinary-day effect; the Tokyo-fix edge is specific to USDJPY on Gotobi days. Campaign: every addition lowers net
(ref $798 -> $521 with all three).

**b129 (13 Dec; Claude's own - more of the Gotobi edge; ref = bot + Gotobi got_free + Step 2 0.85, $826 / half $486,
2021-26 $1,229):** ALL FAILED. Gotobi size x1.25: half +3.6%, full $871, 2021-26 $1,278, survival flat - but at 1.5x
cost the half edge falls to $469 (below ref), so it fails the pre-set cost check; the gain only survives today's
spread. x1.5: half +4.0% but survival -1.6 pts and $471 at 1.5x cost. GBPJPY on top at half size: 2010-14 -2.2R
(t 1.11 over 2010-20). Month-end days missing from our Gotobi calendar (47 days 2010-20): -1.9R, 2015-20 -3.1R,
2021-26 +6.0R on 25 days - our multiples-of-5 calendar stays. Revisit size once live spreads are measured: if all-in
cost is clearly under the 1 pip assumed, x1.25 becomes worth re-testing.

**b130 (13 Dec; Gemini 12th pass, filtered; ref $826 / half $486, 2021-26 $1,229 / $518):** ALL FAILED. Not run as
repeats: NQ-vs-ES overnight gap (= NQ-ES spread reversion, b8/b40), intraday crash vol cut on the core (~ b39). Entry
cutoff for noise/ATR band 12:00 / 13:00 NY: lower in both eras ($765 / $815; 2021-26 $1,046 / $1,117). Overnight-return
core tilt (63-day EMA z, x0.75 / x1.15): half +0.2%, full lower. Short tickets x0.5: half -0.2%, 2021-26 $1,085. NEAREST
MISS - short tickets x0.25 when NQ is above its 50-day average (core still steps out): full $943 (+14%), half $495
(+1.9%, bar +3%), 2021-26 $1,151 (94%), funded 1-yr survival 24.5 -> 35.4% / 33.3 -> 35.9%, but slower (funded within 3
months 26 -> 23%, 35 -> 30%). Shorts' own R improves (2015-20 -58.6R -> -29.7R) and the trade-off is speed for
survival; do not retry close variants unless the goal changes to survival. Diagnostic, 2-year funded stage: base
2015-20 $1,163 / half $605, 2021-26 $2,080 / $655, but only 4% / 9% of funded accounts alive at 2 years; counting the
live account's profit at the horizon ("salvage") adds only $3-10. Payout buffer 0% then 4% at 2 years: $1,265 / $592,
$2,595 / $719, survival 15% / 34% - more money on the full edge in both eras and on the half edge in 2021-26, slightly
less on the 2015-20 half edge. A payout habit, not a bot setting: Dru's call.

**b131 (13 Dec; Gemini 13th pass, checked; ref $826 / half $486, 2021-26 $1,229 / $518):** ONE PASS - f_tflat (funded:
flatten the minute profit reaches the +10% scale-up when that day's payout follows): $864 / half $514 (+5.8%), 2021-26
$1,283 / $539, survival and speed unchanged. ADOPTED for research; for the bot it only matters once funded, so it goes
into prop/ after the freeze with Dru's OK. FAILED: vxn_fresh (VXN t-1 for core + rules) $816 / $479, 2021-26 $1,202 /
$494 - the 2-day-old print is not a leak worth fixing. mm_var squared core weight (t-1) $809 / $453, 2021-26 $1,202 /
$482 (survival 24.5 -> 27.1 but less money); on t-2 $796 / $452. got_rpre (Gotobi only when USDJPY rose 00:00 -> 00:54
UTC): the mechanism is backwards - rose-into-fix days 2010-20 +18.1R (t 1.75), the OTHER days +20.3R (t 2.41), 2021-26
+14.1R vs +20.9R; campaigns $756-775 / $457-464. Do not retry pre-fix-direction filters. Diagnostics: buffer 0/2/4% =
0/4% within noise (2y $1,260 / $590, $2,569 / $711); f_tflat adds on top (0/2/4% + f_tflat 2y $1,338 / $624, $2,712 /
$746). Note: the hook's lag check read 12-20% because rows store w at 6 decimals (1e-9 tolerance); means match exactly.

**b132 (13 Dec; Dru: U1 sizing on today's bot; ref = today + f_tflat $864 / half $514, 2021-26 $1,283 / $539):** FAILED
the standard bar but it's a clear speed-for-survival trade. U1 (Steps core 0.75x, rules 0.9%, brake 1.5%; funded core
0.5x / rules 0.6): funded within 3 months 26 -> 38% and 35 -> 48% (median 5.1 -> 4.0 and 4.0 -> 3.1 months), replay
2 Nov - 11 Dec +8.1% vs +4.3% (still no step) - but funded 1-yr survival 24 -> 11% and 33 -> 18%, 2015-20 $688 / $475,
2021-26 $1,264 / $548, core ratio 1.34 (fails compliance). + 2% buffer: survival 18% / 33%, $653 / $438 and $1,324 /
$547. Funded core 0.67x: $779 / $506 and $1,177 / $510, survival 11% / 12%. Speed comes from the Steps sizing, the losses
from the funded stage: untested split = U1 in the Steps, today's sizing once funded.

**b133 (13 Dec; Dru: fast Steps, today's sizing once funded; SPEED bar pre-set):** nothing passes - the size ratio is
the wall. Switching back to today's funded sizing removes b132's survival loss completely (funded 1-yr survival 24-26% /
33-36%, net within ~4%), and speed rises a lot: G Steps (rules 0.9%, no brake) 26 -> 47% / 35 -> 58% funded within 3
months (median 3.2 / 2.6 months; the 2 Nov - 11 Dec replay passes BOTH steps), sprint Steps 51% / 60%, U2 Steps 43% /
54%, no-brake 40% / 52%, brake 1.8% 37% / 49%, U1 Steps 38% / 48%, brake 1.4% 33% / 44%, rules 0.9% 31% / 40%, core
1.25x 29% / 38%. But every fast version trades 1.3-2.5x bigger in the Steps than funded (rules ratio 1.42-2.49; core
1.25x: core 1.34 / 1.30). The5ers' prohibited practices (checked 13 Dec, updated 5 Jul 2026) ban "position sizes ...
substantially larger or smaller than your typical trading activity", explicitly including between evaluation and funded;
penalty: profits withheld, permanent ban. "Substantially" is undefined - only The5ers can say what gap is OK. Smallest
gaps with real speed: brake 1.4% (core 1.28, rules 1.42-1.45) and core 1.25x (core 1.30-1.34, rules 1.18).

**b134 (13 Dec; Dru: fast Steps, then shrink size slowly once funded):** FAILED, and worse than switching at once.
Taper = funded size slides from Step 1 sizing to today's over 20 / 40 / 60 funded days. The fast sizing in the first
funded weeks kills funded accounts: G Steps survival 25.9 -> 21.7 / 18.2 / 15.7% (2021-26 35.4 -> 28.3 / 22.8 / 18.9%),
2021-26 net $1,241 -> $1,078 / $991 / $921; and the size ratio barely moves (G rules 2.06 -> 1.58 even at 60 days).
Brake 1.4% Steps taper 20 / 40: ratios 1.25-1.40, survival 23 / 22% and 31 / 29% (ref 24 / 33%), net $852 / $845 and
$1,210 / $1,188. Speed in the Steps and safety once funded can't be blended: the only clean lever left is The5ers' own
answer on what size gap is allowed (switch at once, b133).

**13 Dec, Dru's decision: G until funded.** Live bot (prop/bot.py) now runs batch 133's `G steps`: Steps rule risk 0.9%
(was 0.75%), no vol brake in Steps 1-2, Step 2 x0.85; funded sizing unchanged (core 0.75x, rules 0.5%, brake 1%) for
now. The Steps/funded rule-risk gap is 1.8x (realized 2.06 / 2.22): every funded sizing note flags "SIZE GAP" until the
funded sizing is settled with The5ers (their size-change rule). New research reference = batch133.S('G steps', kx=1.8,
brake_funded_only=1) (+ f_tflat). Faster ideas must now beat 47% / 58% funded within 3 months.

**b135 (13-14 Dec; Gemini 14th pass, checked): G parity + 4 adjustments - ALL FAILED; parity result matters.**
Parity: rebuilding at 0.9% rule risk (exposure-cap fit) changes little ($844 / $494, 2021-26 $1,246 / $511 vs raw $835 /
$490, $1,241 / $505); the 10x-cap build is no better (8x is fine). Resetting the account swing (ewv) at every new
account is what moves it: "G clean" $853 / $513 but 2021-26 $1,153 / $462, survival 26 -> 23% and 36 -> 30%. Carrying
Step 2's swing into the new funded account brakes the first funded weeks and keeps more accounts alive. DECISION for
live parity: the bot must CARRY ewv across accounts (never reset it when switching account) - then b133's G numbers
(with the 0.9% build: 47% / 58% funded in 3 months, survival 26% / 36%) are the live-matching ones.
Candidates vs G clean: near_taper (instead of the lock-in) $849 / $514, $1,158 / $460 - nothing; dd_brake98 slower
(39% / 48% within 3 months) for no money; + near_taper the same; ql_rvol (QuantLab x opening-volume ratio) $867 / $516,
$1,165 / $475, slightly slower - fails; funded_bridge (funded rules 0.6%, brake 1.25%) funded survival 23 -> 13% and 30
-> 14%, ratio still 1.56-1.65 - bigger funded sizing kills accounts; with the 0 -> 4% buffer survival returns but net
falls ($718, $1,071). 2-yr: on G the 0 -> 4% payout buffer is worth it - $1,323 / $627 and $2,542 / $672, 2-yr survival
15% / 31% vs $1,205 / $646, $2,043 / $601, 4% / 9%.

**Gemini ideas not run (17 Dec, Gemini 15th pass, 16 Dec email):** none offered - Gemini says every angle on our data
has been tested; no lab idea of our own strong enough to spend a trial on. Its parity note (bot must carry ewv across
account resets) repeats b135's decision.

**b136 (17 Dec 09:45 UTC, 3-hourly lab; ref = G + f_tflat, 0.9% build, swing carried as live): ALL FAILED.** Ref 2015-20
$844 / half $494, funded within 3 months 47.3%, 1-yr funded survival 26.1%; 2021-26 $1,239 / $518, 57.9%, 36.4%.
got_be15 (Gemini: Gotobi stop to breakeven at 01:15 if in profit): $871 / half $502 (+1.7%, bar +3%), 2021-26 $1,261 /
$525, survival 27.1% / 37.1%, speed unchanged; holds at 1.5x cost ($477 vs ref $467) - a small real gain (Gotobi 2010-20
+38.3R -> +43.6R, t 2.88 -> 3.41; 2021-26 +35.4R -> +36.8R) but under the bar; NEAREST MISS, do not retry close variants.
s2_got_full (Gotobi exempt from Step 2 x0.85): $846 / $497 (+0.5%), 2021-26 $1,242 - nothing. rebuy_cool (wait for VXN
to calm before buying the next account): slower, 47.3 -> 39.9% / 57.9 -> 54.3% funded within 3 months, half $483, no
fee saving (2.4 accounts either way); 0.75 / 1.0 diagnostics the same story. analysis/BATCH136_PREREG.md, batch136.json.

**Gemini ideas not run (17 Dec, Gemini 16th pass, 17 Dec 09:39 email):**
- f_lock (funded x0.3 at +7.5% in days 10-14 before the +10% scale-up): shrinks funded size further, widening the
  Steps/funded size gap The5ers polices; same lock-in / near-taper family that failed in b127 and b135.
- got_led_steps (Steps rules 0.75%, Steps Gotobi 1.25%): Gotobi x1.25 failed the 1.5x cost stress in b129 and it lifts the
  Gotobi Steps/funded gap to 1.67x - trades one size gap for another.

**Lab ideas considered (17 Dec, 09:45 UTC):**
- rebuy_cool - wait for VXN to calm before buying the next Steps account: RUN in b136.
- Core no-trade band (resize the core only when the target moves > X%): spread is 0.6 bp on the traded change, so the
  saving is a few dollars per campaign - no mechanism big enough to clear +3%.
- Sit out the day after a -2% Steps day: a loss-triggered brake, same family as the downside vol brake (b127) and
  dd_brake98 (b135), both failed.

**Gemini ideas not run (17 Dec 12:45 UTC):** no new "ARGON LAB IDEAS" email since 09:39 UTC (already processed).

**Lab ideas considered (17 Dec, 12:45 UTC):**
- got_fpar - funded Gotobi at the Step size (1.00% instead of 0.75%): Gotobi is unrelated to the Nasdaq book and
  strongest recently, and parity removes the Gotobi Steps/funded size gap; 0 parameters: RUN in b137.
- Funded rule risk scaled by distance to the max-loss line: same family as the funded throttle (b108) and dd_brake98
  (b135) - trades money for survival, failed twice.
- Sit out Christmas / New Year weeks (thin liquidity): a calendar skip on the rules (filters cut winners, b24/b40) with
  ~10 days a year - no power to tell it from luck.
- Two Steps accounts in parallel on the same signals: perfectly correlated, so it only doubles fees and risk, and
  identical trading across accounts risks The5ers' copy-trading rule.
- Flatten the core the day before a scheduled funded payout: no mechanism beyond f_tflat (b131) and it gives up the
  core's overnight drift; close variant.

**b137 (17 Dec 12:50 UTC, 3-hourly lab; ref = G as b136): PASSED CLEANLY (net path) - flagged for Dru, not live.**
got_fpar (funded Gotobi 1.00% instead of 0.75%, Steps unchanged, 0 parameters): 2015-20 $889 / half $510 (ref $844 /
$494, +3.3% half), funded within 3 months 47.3% (same), 1-yr funded survival 25.6% / half 16.4% (ref 26.1 / 17.0, inside
the -1 pt floor), accounts 2.4 / 2.9 (same); 2021-26 $1,314 / $537 (ref $1,239 / $518, +6.0% / +3.6%), survival 36.5%
(ref 36.4). At 1.5x cost half $474 vs ref $467 - holds (survival 23.7 vs 24.9). Core / rule ratios unchanged (1.51 /
2.06, 1.61 / 2.21); Gotobi Steps/funded ratio 1.33 -> 1.00. Diagnostic 0.875%: $868 / $502 - the gain is monotonic in
size. Every pre-registered check passed in both eras. Live change only with Dru's OK (prop/ Gotobi funded risk 0.0075 ->
0.010). analysis/BATCH137_PREREG.md, batch137.json.
  **Dru, 17 Dec 23:47 UK: "do that after" - approved, but switch it on only once the account is funded (not before).**

**Gemini ideas not run (17 Dec, Gemini 17th pass, 15:10 UTC email):**
- got_fpar_be15 (got_fpar + Gotobi breakeven stop at 01:15): on top of got_fpar it is got_be15 again (+1.7% alone in
  b136, under the +3% bar); b136 said do not retry close variants of the nearest miss.
- f_ewv_asym (funded vol brake releases at 0.97 instead of 0.94): a slower funded brake = smaller funded size, the
  funded-throttle family that failed in b108 / b127 / b135, and it widens the Steps/funded size gap.
- f_ewv_floor (funded brake floor 1.15% swing while equity < +3%): same funded-brake family, 2 parameters, widens the
  rule-size gap; Gemini itself gives it 20%.
- core_par_steps (Steps core 1.00x -> 0.85x): a compliance fallback, not an upgrade - slower by construction (Gemini 12%);
  noted for Dru if The5ers ever flags the 1.51 / 1.60 core ratio.
- f_tflat_early (funded flatten above +10% from day 12): close variant of f_tflat (b131); fires on a thin slice of cycles,
  no way to clear +3%.

**Lab ideas considered (17 Dec, 15:45 UTC):**
- Funded core 0.75x -> 0.85x (narrows the 1.5x core gap, more drift once funded): funded sizing-up family - funded_bridge
  (b135) and b132 showed bigger funded size costs survival far beyond the 1-pt floor; not run.
- Gotobi exempt from the Steps lock-in (x0.3 at 75% of target): close variant of s2_got_full (b136, +0.5%) - the leg is too
  small near the target to move the campaign; not run.
- Step 1 sprint only (Step 1 rules 1.0%, Step 2 0.9%): close variant of b133 "sprint steps" and the kx tests; not run.
- Funded day guard 3% instead of 4%: the 3% guard failed in b94 and b106; not run.
- Rules sit out on Gotobi days once funded (cap the day's stacked risk): the gcouple idea (b126) failed; and got_fpar
  shows the Gotobi leg should get more room, not less; not run.
- Result: no candidate survived the filters - no batch dispatched this run.

**Gemini ideas not run (17 Dec 18:45 UTC):** no new "ARGON LAB IDEAS" email since 15:10 UTC (already processed).

**Lab ideas considered (17 Dec, 18:45 UTC):**
- Steps cushion ramp (Steps rules 0.75% until Step profit > +2%, then 0.9%): sizing by distance to the max-loss line is the
  throttle family (`throttle` / funded throttle b108) that the Steps lock-in already covers; close variant; not run.
- Funded Gotobi 1.25% (push b137's monotonic gain further): Gotobi 1.25% failed the 1.5x cost stress in b129, and funded
  above the Step size opens a reverse Steps/funded size gap; not run.
- Staggered pipeline (buy the next Steps account at the funded account's first payout): both accounts trade the same signals
  on the same days - correlated fees and risk, and the copy-trading concern of the 15:45 "two Steps accounts" idea; not run.
- Sit out the rules on a new Steps account's first day (no cushion yet): no mechanism - day-1 trades are no riskier than any
  other, and the "no cushion" logic is the throttle family again; not run.
- Result: no candidate survived the filters - no batch dispatched this run. b137 (got_fpar) still waits for Dru's OK.

**Gemini ideas (17 Dec, Gemini 18th pass 18:50 UTC email - arrived after the 18:45 run - and 19th pass 21:24 UTC):**
- pf_fpar_free (19th) - funded pre-FOMC leg at the Step size: 1.00x instead of 0.75x and no funded vol brake (= Step 1's
  leg exactly); 0 parameters, the b127 / b137 playbook on a different leg: RUN in b138 (pf_free and pf_fpar alone, the
  18th-pass ideas 1-2, run as its diagnostics).
- core_back_eod (19th, core out until 15:56 after any short): already rejected in b111 ("core out for the rest of the
  day after a short"); not run.
- ql_early (18th, drop quantlab's 1-minute wait): reverses b93's passed quantlab delay; b118 already modelled the live
  latency; not run.
- steps_vxn_cap125 (18th, Steps VXN cap 1.25): the b117 cap family, 1 parameter, slower Steps by construction
  (Gemini 20%); not run.
- steps_vxn_floor075 (19th, Steps calm-day floor 0.75): VXN-multiplier tweak (b96 / b117 / b119 family), 1 parameter,
  widens the Steps/funded rule-size gap The5ers polices; not run.

**Lab ideas considered (17 Dec, 21:50 UTC):**
- 3rd-Friday up-leg at Step size once funded (same parity playbook): b119 found almost no 3rd-Friday overnight effect in
  our data (2021-26 below an ordinary night) - more size on a leg with no visible edge; not run.
- Step 2 pre-FOMC leg exempt from x0.85: close variant of s2_got_full (b136, +0.5%); ~8 nights a year inside a short
  Step 2 - cannot move the campaign; not run.
- Skip rule entries when the live spread is wide (cost-aware gate): no historical minute spread series for 2015-26
  (prop/spreads.jsonl has 13 rows) - not testable; not run.
- Enter the pre-FOMC leg one session earlier (2-day window): Lucca-Moench drift sits in the last ~24 h; an extra day is
  a plain long-Nasdaq stack (lesson 3) with 1 parameter; not run.
- Result: b138 dispatched (Gemini's pf_fpar_free); no own candidate survived the filters.

**b138 (17 Dec 21:55 UTC, 3-hourly lab; ref = G as b137): RUNNING.** pf_fpar_free. analysis/BATCH138_PREREG.md.

**b138 first run (17 Dec 21:46 UTC): CRASHED before any result** - a shape mismatch in the in-memory patch (the leg's
worst point used the plain core hull HA while ref G runs the flat-in-shorts hull HA_fa). Fixed to the hull the ref uses,
as the pre-registration says ("the core's intraday worst"); method, runs and pass bar unchanged. Re-dispatched 18 Dec
00:55 UTC: RUNNING.

**Gemini ideas (18 Dec, 20th pass, 00:04 UTC email):**
- got_pf_fpar_combo (b137 + b138 together, 0 params): a joint survival / 1.5x-cost check, only meaningful if b138 passes
  alone: QUEUED, run next after b138 finishes (dropped if b138 fails).
- pre_nfp (+1.0x NQ, Thursday close -> 08:25 Friday before jobs day): already rejected in LOG.md (5 Dec "long NQ into CPI /
  jobs-report mornings", 2 Dec Savor-Wilson announcement-day long) - another long-Nasdaq calendar stack, lesson 3; not run.
- pre_cpi (same before CPI): same rejection, and no CPI release calendar in engine/calendar_us.py for 2010-26; not run.

**Lab ideas considered (18 Dec, 00:50 UTC):**
- Core rebalance band (skip a core resize when the new size is within 10% of the held size - cost-aware): b115's turnover
  costing shows the core's resize spread is a thin slice of cost, and a band drifts the core off the vol-brake / lock-in
  sizes that make the campaign; expected gain far under the +3% bar; not run.
- Close the pre-FOMC leg at the 09:30 open when already up (bank the drift early): Lucca-Moench drift runs into the
  afternoon; cutting winners early gives it up - no mechanism, 1 parameter; not run.
- Funded rules off on FOMC announcement afternoons: the Fed-day skip is already in the live rules; not run.
- Result: no new batch this run - the slot went to re-running b138; got_pf_fpar_combo queued.

**b138 (17 Dec, re-run 18 Dec 00:55 UTC, 3-hourly lab; ref = G as b137): FAILED.** pf_fpar_free (funded pre-FOMC leg at
the Step size, 1.00x, no funded vol brake): 2015-20 $828 / half $492 (ref $844 / $494, -0.4% half), funded within 3
months 47.3% (same), 1-yr funded survival 22.3% / half 14.6% (ref 26.1 / 17.0 - breaks the -1 pt floor); 2021-26
$1,228 / $517 (ref $1,239 / $518), survival 34.5% (ref 36.4). Fails the safety floor, the net path and the speed path.
Diagnostics: pf_free alone (brake off, 0.75x) 2015-20 $863 / $514 (+4.0%) but 2021-26 $1,212 / $506 (-2.4%) - era-split,
not a lead; pf_fpar alone (1.00x, brake on) $831 / $487, survival 24.1%. Unlike Gotobi, the pre-FOMC leg is a long-Nasdaq
stack on the core (lesson 3), so funded parity costs survival. got_pf_fpar_combo (queued 00:50) DROPPED as pre-set.
analysis/BATCH138_PREREG.md, batch138.json.

**Gemini ideas not run (18 Dec 03:45 UTC):** no new "ARGON LAB IDEAS" email since 00:04 UTC (already processed).

**Lab ideas considered (18 Dec, 03:45 UTC; ref now G + got_fpar once funded, b137 approved):**
- Stacked-Gotobi size-up (x1.5 on Gotobi days that carry a weekend / holiday settlement shift, both stages): a real flow
  mechanism, 1 parameter, but it is a slice of b129's size-up (x1.25 on all days failed the 1.5x cost check; x1.5 cost
  survival) on about a third of ~70 Gotobi days a year - cannot reach +3% half edge; not run.
- Payout every 28 days instead of 14 once funded (let profit compound toward the +10% scale-up): the payout-buffer family
  (b108 / b130 / b135) - a payout habit, not a bot setting, already Dru's call; not run.
- Skip the Gotobi leg on low-range mornings (USDJPY 00:00-00:55 range under X, cost-aware): a pre-fix filter on the leg -
  b131 said no more pre-fix filters, and filters cut winners (lesson 2); not run.
- Rules off on US early-close / half days (day after Thanksgiving, Christmas Eve, 3 July): ~3 days a year, no power to
  tell it from luck - same reason as the Christmas-week skip (17 Dec 12:45); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (18 Dec 06:50 UTC; 21st pass, 03:44 UTC email "Step 1/2 speed"):**
- steps_profday_lock (core flat + rules x0.5 once a step is at target + 0.5% but short of 3 profitable days, 2 params):
  close variant of b103's LQ lock-in (waits for the 3 profitable days - failed for the sprint) and the lock-in /
  near-taper family (b127 lock-in 80% x0.5, b135 near_taper); b103 also showed that with the core booked daily the
  profitable-day rule barely binds, so the window it acts in is rare; not run.
- slot_priority_er (fill the 2 bulk-trading slots on same-minute ties by a fixed rule ranking, 0 params): clean and
  implementable, but it only acts when 3+ Nasdaq rule entries land in the same minute - a sliver of the ~4% / ~10% bulk
  days (b116), whose whole cap costs $40-200 - so it cannot reach the +3% half-edge or +3 pt speed bar; and ranking by
  rule R misreads b118 (the rules earn their place via profitable days and the core stepping aside, not their own R),
  while the only R table in TRIED.md is 2010-20, which would leak the lockbox into the ranking; not run.

**Lab ideas considered (18 Dec, 06:50 UTC; ref = G + got_fpar once funded):**
- Core flat over the Friday night in the Steps (NAS100 charges a triple swap on Friday, ~4 bp; cost-aware): close variant
  of "weekend core at half" (b89-b90, -8% profit) and the Monday / weekend-effect rejection (LOG 8 Dec); not run.
- Rule cool-off after the day's first rule stop-out (no new rule ticket that day): a filter on the rules (lesson 2,
  filters cut winners) with no named loser, and the rules pay via profitable days, not R (b118); not run.
- Half size for the first 14 funded days until the first payout clears: the after-funding taper family (b134 failed,
  b135 near_taper); widens the Steps/funded size gap The5ers polices; not run.
- Close rule tickets at 15:55 instead of the close to dodge the close-auction CFD spread widening: no historical spread
  series (prop/spreads.jsonl is a few rows), so the saving cannot be measured - not testable; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (18 Dec 09:45 UTC; 22nd pass, 09:10 UTC email "Step 1/2 speed"):**
- midday_ext_fade_short (short NQ 11:30-13:30 NY after a >= +1.0 ATR rally from the open stalls, 0.5 ATR stop, exit
  15:30, 2 params): the fades family rejected four times (calm-day fade b8, VWAP rejection b41, Judas sweep fade b55,
  gap fade b69); a +1 ATR morning is exactly the trend day the live noise-band / ATR-band momentum rules ride (Zarattini
  2024; intraday momentum, Gao et al. 2018), so the short would often sit against an open long rule ticket - an opposing
  Nasdaq position The5ers' hedging rule forbids, or a skip that removes most trades; a brand-new rule would also need its
  own R test in both eras before a campaign run. Gemini gives it 18%; not run.

**Lab ideas considered (18 Dec, 09:45 UTC; ref = G + got_fpar once funded):**
- Short USDJPY after the Gotobi fix (post-fix reversal, Krohn-Mueller-Whelan 2024): already the live leg - leg B IS the
  sell 00:55 -> 01:30 UTC; a later window is the exit grid b123 already ranked (01:30 won 2015-20); not run.
- Gotobi exit 01:15 in the Steps, 01:30 funded (b123: 01:15 best in 2021-26): picking the exit by the confirmation era is
  lockbox leakage, and a stage-dependent exit changes the leg between evaluation and funded; not run.
- Start a new Steps account (after a breach) only on a Gotobi day, for an early cushion: the leg makes ~0.1R on an
  average Gotobi day - waiting days for it costs more speed than the cushion buys; no mechanism; not run.
- Funded: no pre-FOMC leg at all (b138 showed the leg costs funded survival): drops a leg the Steps trade, a trading
  difference between evaluation and funded that The5ers polices; and b138's pf_free / pf_fpar diagnostics put the leg's
  funded effect inside noise; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (18 Dec 12:45 UTC):** no new "ARGON LAB IDEAS" email since 09:10 UTC (already processed).

**Lab ideas considered (18 Dec, 12:45 UTC; ref = G + got_fpar once funded):**
- Hold a rule ticket overnight into the core's close-to-close drift when it is > +1R at the close (let winners run): the
  QuantLab hold leg (b21) failed, and it stacks a second long Nasdaq position on the core (lesson 3); close variant; not run.
- Gotobi entry 00:50 instead of 00:55 (get in before the pre-fix squeeze): the entry minute is a free choice tuned on the
  same leg after b122 / b123 ranked the windows - parameter mining on a passed signal; leg A (00:00-00:55) already failed; not run.
- Rule entries as stop-limit orders instead of market (cost-aware, cap slippage on the 09:30-09:35 breakout): no tick or
  order-book data before 2021 to model fills or misses, so the saving cannot be measured - not testable; not run.
- Step 2 sizing back to x1.0 once Step 2 profit > +3% (keep the 0.85 cushion only early): the throttle / cushion-ramp family
  (b108, 17 Dec 18:45 ramp) and it moves Steps size further from funded, widening the gap The5ers polices; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (18 Dec 15:45 UTC):** two new emails (12:55 and 15:22 UTC), both "none this pass" - no ideas offered.

**Lab ideas considered (18 Dec, 15:45 UTC; ref = G + got_fpar once funded):**
- Steps rule risk sized off current equity instead of the starting balance (compounds after gains, faster to target):
  pressing (lesson 2: pressing doesn't help); inside an 8% / 5% step the size moves < 8%, too small for the +3 pt speed
  bar, and it nudges the Steps/funded size gap wider; not run.
- Skip the rules on CPI / jobs-report mornings (The5ers news rule): the releases are at 08:30 NY, an hour before the first
  rule entry, so the 2-minute news window never touches a rule ticket; and no historical release calendar in the repo
  (LOG 29 Nov) - nothing to fix and not testable; not run.
- Pause the Steps (core and rules flat) while VXN is above its 1-year 90th percentile: a second vol filter on a core that
  already sizes by median VXN / VXN; close variant of rebuy_cool (b136: slower, no fee saving) and the risk-off
  de-risking rejection (LOG 28 Nov); not run.
- Take half of each rule ticket off at +1R, rest to the close (bank profitable days sooner): an exit filter that trims
  the rules' big trend-day winners (lesson 2, b118), adds fills (lesson 1), and b103 showed the profitable-day rule
  barely binds with the core booked daily; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (18 Dec 18:45 UTC):** no new "ARGON LAB IDEAS" email since 15:22 UTC (already processed).

**Lab ideas considered (18 Dec, 18:45 UTC; ref = G + got_fpar once funded):**
- Step 2 without the core (rules + Gotobi only toward the 5% target; the core drives the Steps drawdowns): core ratio
  Steps/funded drops to 0 - a trading difference between evaluation and funded that The5ers polices - and the rules-only
  fallback was already measured slower (4.3 months); not run.
- Gotobi leg only on month-end Gotobi days (25th-30th, the biggest importer settlement flow): a filter on a passed signal
  chosen after b122 / b123 ranked it - parameter mining; ~1 day a month, too few trades to rank; not run.
- Decline the first funded scale-up until two payouts clear (protect survival): risk is set in % of the account, so a
  bigger account does not change % survival - declining only cuts dollars; no mechanism, and a manual habit, not a bot
  setting; not run.
- Faster funded vol-brake memory (EWMA 0.90 instead of 0.94, react within days of a VXN spike): tuning an adopted brake -
  same family as f_ewv_asym (17 Dec) and the brake variants of b91 / b111 / b114 / b127; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (18 Dec 21:45 UTC):** one new email (18:59 UTC), "none this pass" - no ideas offered.

**Lab ideas considered (18 Dec, 21:45 UTC; ref = G + got_fpar once funded):**
- Gotobi leg on every Tokyo-fix day, not only Gotobi days (more trades for the leg): already measured - non-Gotobi days
  lose (2010-14 -12.5R, 2015-20 -26.7R); repeat; not run.
- Same post-fix sell on EURJPY alongside USDJPY (a second yen leg): the EURJPY split was rejected (t 1.95 over 2010-20,
  under 2.0); repeat; not run.
- Step 2 starts with the core flat until its first daily run (no gap risk carried into the new account): skips about
  one core night per account - a couple of nights a campaign, far under the +3% / +3 pt bar; no mechanism; not run.
- Funded payout only when equity sits >= X% above the last payout level (skip thin payouts): the payout-buffer family
  (b108 / b130 / b135 0 -> 4% buffer) and a payout habit, not a bot setting; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Queued by the main session (18 Dec 22:56 UTC, from live day 2): conflict_priority - DONE as b139, FAILED (see b139 below).**
- Live 18 Dec: the 09:31 expiry SHORTS (NQ + ES) were open, so the 09:35 QuantLab LONG was skipped (no opposing positions);
  both shorts were stopped out and QuantLab would have won. b117 only compared "opposing allowed" vs "skip the newcomer";
  it never tested WHICH rule should win a clash. Idea (0-1 params): when a new rule signal is opposite to an open rule
  ticket, close the open ticket and take the new one if the new rule's pre-registered expectancy (R per trade on
  2015-20 only) is higher; otherwise skip as now. Variant to pre-register alongside (0 params): QuantLab always wins a
  clash. Must stay compliance-clean (never both sides open, cap 2 Nasdaq tickets, core out during shorts). Judge on the
  b135 campaign bar vs ref G + got_fpar once funded. Check first that the R-per-rule ranking is fixed on 2015-20 only.

**b139 (main session, 18 Dec, live evidence 18 Dec): conflict_priority - FAILED both arms.** Which rule wins a long/short
clash (b117 only tested skip vs allow). ql_wins (QuantLab closes open opposite tickets) vs ref G: 2015-20 net $831 / half
$481 (ref $844 / $494), funded within 3 months 47.6% (47.3%), survival 26.1% (26.1%); 2021-26 $1,183 / $500 (ref $1,279 /
$519), 58.2% (58.9%), survival 33.0% (36.9%). new_wins (any newcomer wins) almost identical. Floor fails (2021-26
survival -4 pts) and net lower in both eras. Cutting the open ticket pays a second spread + slippage and gives up the
open ticket's own winners; the skip stays. 18 Dec was the unlucky side of a rule that is right on average.

**b140 (main session, 19 Dec, Dru: "what are the top traders doing that we're not"): nr4_tilt WEAK PASS, nb_paper FAILED.**
Research: Crabel, Unger, Davey, Zarattini/Aziz/Barbon, Gao 2018, Baltussen 2021 vs this file - most practices already
tried (b9, b18, b40, b76); breadth on DAX/FTSE blocked by The5ers' correlated-opposing-positions ban; stocks-in-play
needs data we lack (all logged in analysis/BATCH140_PREREG.md).
- nr4_tilt (Crabel: QuantLab / noise band / ATR band x1.5 after an NR4 session, mean risk kept): passes the bar on the
  net path. 2015-20 $916 / half $513 (ref $844 / $494: +8.6% / +3.9%, just over the +3% bar), funded within 3 months
  48.1% (47.3%), survival 29.2% (26.1%), accounts 2.3 (2.4); 2021-26 $1,292 / half $516 (ref $1,279 / $519: +1.0% /
  -0.6%), 59.0% (58.9%), survival 37.5% (36.9%). WEAK: the gain is almost all 2015-20 and sits at the bar's edge.
  Per rule (net R, NR4 vs other days): noise band +0.059 vs -0.034 (2010-20) and +0.129 vs +0.051 (2021-26) -
  consistent; ATR band about equal; QuantLab -0.086 vs -0.207 (2010-20) but +0.005 vs +0.215 (2021-26) - it REVERSES.
  A noise-band-only NR4 tilt looks better but is post-hoc (both eras seen) - only live data can check it now.
  Flagged for Dru; not adopted.
- nb_paper (noise band one notional per day, as the paper sizes it): fails - 2015-20 half edge $466 vs $494 (-5.7%) and
  funded within 3 months 43.9% vs 47.3%; 2021-26 better ($1,337 vs $1,279, survival 39.5% vs 36.9%). Noise-band net R by
  entry time: 2010-20 about 0 at all times (-0.023 / +0.003 / -0.004R); 2021-26 +0.049 before 12:00, +0.116 12-14,
  +0.074 after 14:00 - later entries only better recently.

**Gemini ideas not run (19 Dec 00:50 UTC; 00:15 UTC email "3 simulator checks from live logs"):** no strategy ideas
offered - three live-vs-simulator checks instead:
- live_entry_slippage_vs_sim (+0.05R adverse slippage per rule entry over 6 live fills; stress the ref at +0.05R): a
  stress check, not an edge; Gemini's own condition is 20-30 live fills and only 6 exist - deferred until >= 20 fills.
- atrband_1min_early_phantom_skip (a t-1 min atrband duplicate arrives 10-11 min late, blocked by the 6-min guard) and
  rth_reconnect_churn_and_fill_latency (73% of rules_log lines are reconnects; fills 16-21 s past the minute): live
  mirror / feed plumbing, outside the lab's remit (prop/, mirror/ untouchable) - left for the main session / Dru.

**Lab ideas considered (19 Dec, 00:50 UTC; ref = G + got_fpar once funded; b140 is the main session's):**
- Expiry rule's NQ + ES pair at half size each (the two tickets are ~0.9 correlated, so expiry days carry ~2x the risk
  of any other rule; live 18 Dec both stopped): monthly expiry days only (~12 a year) - a size cut on that slice cannot
  reach +3% half edge or +3 pts speed; not run.
- Rule time stop (close a rule ticket still <= 0R at 13:00 NY, free the slot, save the late give-back): the rules are
  intraday momentum whose payoff comes late on trend days (Gao et al. last-half-hour; lesson 2, filters cut winners),
  and it rewrites frozen rule exits, like the b120 TWAP-stop change; not run.
- Funded vol brake allowed to size UP to 1.25x when the swing is under target (two-way vol targeting, narrows the
  Steps/funded gap in calm markets): the brake family (b91 / b111 / b114 / b127, f_ewv_asym 17 Dec) and b127's
  uniform 1.25% vol-target diagnostic (faster, but survival 19% / 23%); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (19 Dec 03:45 UTC):** no new "ARGON LAB IDEAS" email since 00:15 UTC (already processed).

**Lab ideas considered (19 Dec, 03:45 UTC; ref = G + got_fpar once funded):**
- Rule-level factor momentum (size each rule by the sign of its trailing 12-month net R, mean risk kept; Gupta-Kelly 2019):
  close to reweighting rules (b6) and the rolling-PSR kill switch (b26); b140 shows per-rule R flips between eras
  (QuantLab -0.086 vs +0.005 on NR4 days), so trailing rule R does not persist - and 3 rules is no cross-section; not run.
- NR7 / inside-day contraction tilt (Crabel's other range-compression days): same family as b140's nr4_tilt (its prereg
  already covers NR4/NR7); b140 says the family can only be checked on live data now; close variant; not run.
- Cost-share skip (skip a rule entry when round-trip cost is > X% of its stop risk on tight-stop days): already the 0.1R
  cost cap (b109) and the minimum stop (b35); repeat; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (19 Dec 06:45 UTC; emails 03:55 and 06:18 UTC):** no strategy ideas, one simulator check:
- realize_daily_off_vs_prof_days_assumption (does the campaign simulator book core profit daily for the 3 profitable
  days, when live REALIZE_DAILY = False since b117?): checked in code - no batch needed. b133's ref G is built with
  batch117's NB = nobook=1 (analysis/batch106.py: core profit stays unrealized; a day counts only if
  min(closed, closed + open core) >= 0.5%, as The5ers counts it). So b133-b140 match the live bot; the "core booked
  daily" wording in the 18 Dec notes (citing b103) is stale, but b103 was run before b117 and the steps_profday_lock
  rejection stands on its lock-in / near-taper-family grounds.
- 06:18 email: "none this pass" (no new ideas).

**Lab ideas considered (19 Dec, 06:45 UTC; ref = G + got_fpar once funded):**
- Funded post-payout re-cushion (rules x0.75 for the cycle after each payout until profit > +2%): throttle /
  cushion-ramp family (Steps cushion ramp 18 Dec, Step 2 back to x1.0) and it widens the Steps/funded size gap The5ers
  polices; not run.
- Year-end thin-liquidity sit-out (rules off 24 Dec - 2 Jan; wide spreads, holiday tape): ~5-6 trading days a year,
  close to the pre-holiday flag (b40); a slice that small cannot reach the +3% half-edge or +3 pt speed bar; not run.
- Two staggered Step 1 accounts at half size each (spread the time-to-fund risk): both accounts would take the same
  trades on the same days, so the paths are ~1.0 correlated - no diversification, double the fees; no mechanism; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**b141 (main session, 19 Dec, Dru: "think as hard as you can"): faster order path - PASSED, both arms (clean).**
Same rules, stops, exits and sizing; only the entry lag changes. Live today fills 16-21 s after the minute (book 20-23 s
a minute on the droplet; 73% of rules_log lines are reconnects because of it). vs ref = live now (18 s):
- 24 s (sim default since b118): 2015-20 $844 / half $494, funded <=3 m 47.3%; 2021-26 $1,282 / $523, 58.7%.
- 18 s (live now, ref):           2015-20 $883 / $513, 49.3%, survival 26.6%; 2021-26 $1,308 / $531, 59.5%, 36.5%.
- 12 s (cheap_12s):               2015-20 $918 / $529 (+3.9% / +3.0%), 50.3%; 2021-26 $1,341 / $538, 60.5% - PASS (net path).
- 3 s (fast_3s):                  2015-20 $974 / $556 (+10.2% / +8.2%), 52.3%, median 2.9 months; 2021-26 $1,418 / $557
  (+8.5% / +5.1%), 62.4%, 2.4 months; survival unchanged - PASS (net path), and beats 12 s by +5% half edge.
Monotone in latency in BOTH eras (24 > 18 > 12 > 3 s, every metric) - a mechanism, not a fit. Per rule (risk-weighted
net R, 24 s -> 3 s): quantlab 3 -> 29R (2010-20) and 162 -> 194R (2021-26) - by far the most latency-sensitive; noise
band -25 -> -12R / 19 -> 24R; ATR band about flat; expiry flat.
Pre-registered decision: build_cheap = yes, plan_triggers = yes. Engineering (no rule change; needs Dru's OK for the
live bot): (1) cheap - the worker's history trimmed to 270 days (mirror/speedtest.json: book 11.7 s -> 5.0 s, identical
trades on 17/17 days; set from prop/, mirror/ untouched) so the book fits well under the 20 s reconnect line; verify on
the droplet across many days first. (2) pre-armed triggers - each rule's trigger prices computed a minute ahead, the
order fires on the first tick after the bar closes (~3 s). The 3-hourly lab carries on from 142.

**Gemini ideas not run (19 Dec 09:45 UTC):** no new "ARGON LAB IDEAS" email since 06:18 UTC (already processed).

**Lab ideas considered (19 Dec, 09:45 UTC; ref = G + got_fpar once funded; b141 latency result read first):**
- Chase filter (skip a rule entry when the late fill is already > X R past the trigger; cost-aware, from b141): b141 puts
  the latency cost in the fast QuantLab breakouts, i.e. the trades that ran furthest in 18 s are the trend-day winners -
  skipping them drops the whole winner to save the missed slice (lesson 2, filters cut winners); and b141's pre-armed
  triggers remove the cause outright; not run.
- QuantLab orders sent first inside the entry minute (0 params, it is the most latency-sensitive rule): saves ~1-2 s on
  one rule - an order-path detail already covered by b141's build plan (engineering in prop/, not a lab trial); not run.
- Rule stop measured from the trigger price instead of the fill (keep stop distance tied to structure under latency):
  rewrites frozen rule exits like the b120 TWAP-stop change, and changes risk-per-ticket vs "risk off the real stop"
  (b117 compliance build); not run.
- Rules off on big-gap opens (|gap| > X ATR): gap-direction skip / reallocation already tested (b11, b12) and filters cut
  winners (lesson 2); repeat; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (19 Dec 12:45 UTC; 12:19 UTC email "none this pass"):** no ideas offered - it restates b141's pass
and the REALIZE_DAILY check, and re-lists post-b141 latency variants the lab already weighed at 09:45 UTC.

**Lab ideas considered (19 Dec, 12:45 UTC; ref = G + got_fpar once funded):**
- NR4 tilt re-run on top of b141's 3 s order path (does the weak pass hold once QuantLab's latency loss is gone?): a
  combination of two flagged results, not a new mechanism; b140 says the NR4 family can only be checked on live data now,
  and re-testing it on the seen eras is lockbox reuse; not run.
- Core flattened just before The5ers' server-midnight daily-loss reset when in floating profit (anchor the next day's
  loss line on banked balance): the exact anchor rule (balance vs equity, which is higher) is not in our data or the
  simulator, the gain would only exist on the few days the daily guard binds, and it gives up the core's overnight drift
  (close variant of "flatten the core before payout", 17 Dec); not testable as specified; not run.
- Weekly Steps pause (no new tickets for the rest of the week after the Steps account is -3% on the week): a
  loss-triggered brake - same family as the downside vol brake (b127), dd_brake98 (b135) and the after-a-bad-day sit-out
  (17 Dec 09:45), all failed or rejected; slower Steps by construction; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**b142 (main session, 19 Dec, Dru's final stretch): exits + NR4 holdout - fast path confirmed (entries only), rest fails.**
All on entries at the live 18 s (b141 ref). Exit types (2021-26): 779 initial stops (server), 512 QuantLab trailing
touches, 139 QuantLab EMA exits, 590 close-based (noise band checks, expiry 12:00), 1,127 at 15:55.
- live_true (exits as the bot does them: only initial stops on the server, everything else after the minute + 18 s) vs
  ref (simulator's instant exits): 2015-20 $885 / half $512 vs $883 / $513; 2021-26 $1,307 / $525 vs $1,308 / $531 -
  exit latency costs ~0-1%: the simulator does NOT flatter the live bot on exits. (Late QuantLab trailing exits are
  slightly better than exiting at the touch; the late expiry 12:00 exit slightly worse.)
- server_trails (QuantLab's trailing stop on the server): FAILS vs live_true ($874 / $507, 2021-26 $1,298 / $529) -
  exiting exactly at the touch is a little worse than the bot's late exit. Do not build.
- fast_full (entries AND exits 3 s): PASSES vs live_true - 2015-20 $972 / $553 (+9.9% / +7.9%), funded <=3 m 52.3% vs
  49.2%; 2021-26 $1,417 / $557 (+8.4% / +6.1%), 62.1% vs 59.5% - the same as b141's entries-only fast arm ($974 / $556,
  $1,418 / $557): ALL the value of the fast path is in the entries. The pre-armed trigger build can be entries-only.
- nb_nr4 (noise band only x1.5 after NR4, mean kept): campaign FAILS (2015-20 $884 / half $504 vs $883 / $513;
  2021-26 $1,354 / $541 vs $1,308 / $531). ES holdout AGREES strongly: ES noise band net R after an ES NR4 day +0.122 vs
  -0.077 (2011-20) and +0.121 vs +0.002 (2021-26), with NQ +0.059 vs -0.034 and +0.129 vs +0.052 - Crabel's NR4 effect
  on the noise band is real in 2 markets x 2 eras, but the noise band carries too little of the campaign for the tilt to
  move it at x1.5. Not adoptable by the pre-set rule; logged as a real, small effect (no stronger tilt without a fresh
  pre-registration and live data).

**Gemini ideas not run (19 Dec 15:45 UTC; 15:15 UTC email "none this pass"):** no ideas offered - no new commits since
b142 and live logs unchanged over the weekend.

**Lab ideas considered (19 Dec, 15:45 UTC; ref = G + got_fpar once funded; b142 read first):**
- Noise band x2 after NR4 / x0.5 otherwise (push b142's ES-confirmed NR4 effect harder so it moves the campaign): b142's
  pre-set rule says no stronger tilt without a fresh pre-registration AND live data - both seen eras are now spent on
  the NR4 family (b140, b142), so a stronger version is a close variant on reused data; not run.
- QuantLab entries as resting server-side stop orders at the trigger price (0 s, beyond b141's 3 s pre-armed path): fills
  on the intrabar touch instead of the close-confirmed breakout, i.e. a different rule, not a faster one; b142's
  server_trails showed touch-execution is slightly worse than the bot's close-based handling, and b141's pre-armed build
  already captures most of the latency gain; not run.
- Buy a new Steps account only at the turn of the month (start each campaign on the core's turn-of-month drift for an
  early cushion): turn of month is a b40 near miss, and "start a new Steps account only on a Gotobi day" was rejected
  (19 Dec) - waiting days to start costs more time-to-fund than a small drift edge buys; close variant; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (19 Dec 18:45 UTC; 18:15 UTC email "none this pass"):** no ideas offered - no new commits since
the 15:45 run and live logs unchanged over the weekend.

**Lab ideas considered (19 Dec, 18:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Steps rule risk capped at the distance left to the Step target (tflat already truncates a day's upside at the target, so a
  0.9% ticket chasing the last 0.3% risks more than it can win): close variant of the lock-in cliff (x0.3 above 75% of the
  target, in the ref) and b135's near_taper (linear shrink inside the last 2.5%, failed); not run.
- Abandon a slow Steps account after N weeks without passing and buy a fresh one: The5ers Steps have no time limit and the
  campaign is memoryless in time - a fresh account starts at the same balance with one more fee; the drawdown-based
  version (abandon, b111) already failed; no mechanism; not run.
- Stage-split rule mix (Steps trade only the fastest-paying rules, funded trades all): b89-b90 found every rule earns its
  place, dropping rules cuts winners (lesson 2), and a different rule set in evaluation vs funded is the kind of
  evaluation/funded strategy gap The5ers' rule warns about; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (19 Dec 21:45 UTC; 21:20 UTC email "none this pass"):** no ideas offered - no new commits since
the 18:45 run and live logs unchanged over the weekend.

**Lab ideas considered (19 Dec, 21:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Steps daily profit stop (no new rule tickets once the day's realised P&L is >= +X%): skips positive-EV tickets on the
  strongest days, so slower Steps by construction; the daily guard never binds on a winning day, and tflat / the lock-in
  already bank the target; close variant of day-after-win reallocation (b12) and the lock-in / throttle family; not run.
- Same-direction heat cap (a second correlated ticket - NQ/ES or two rules the same way - at x0.5 while one is open):
  generalises the expiry-pair half-size rejected 19 Dec; a size cut on positive-EV tickets slows the Steps and only helps
  on the rare days the -4% guard binds; throttle family (b108 / b127 / b135) and b89-b90 (every rule earns its place); not run.
- Cost-aware late cut-off (no noise-band entries after 15:00, when the short hold to 15:55 makes spread a bigger share of
  R): the bot already skips tickets costing > 0.1R (cost cap), and b142 found exit handling costs ~0-1%; close variant of
  the cost cap and of time-of-day filters that cut winners (lesson 2); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 00:45 UTC):** no new "ARGON LAB IDEAS" email since the 21:20 UTC "none this pass" note.

**Lab ideas considered (20 Dec, 00:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Sit out the quarterly index-futures roll week (Mar/Jun/Sep/Dec, the week before the 3rd Friday; broker CFD basis jumps
  and thinner front-month books): a day filter on the rules (lesson 2, filters cut winners), the roll moves the CFD quote,
  not the signal, and our back-adjusted futures carry no broker roll dates or CFD basis; not testable exactly; not run.
- US/EU clock-change mismatch weeks (~3 weeks a year when New York and London are 4 h apart): every rule and the core are
  keyed to New York time, the European session is not traded (b9), so there is no mechanism for the bot; not run.
- Front-loaded Step 2 (rule risk x1.15 for Step 2's first 5 trading days, then G): Steps size-up family (b106 / b133 /
  b135), widens the Steps/funded rule-size gap The5ers polices, and b135 showed the carried swing already shapes the
  account's first weeks; 2 parameters for a small slice of the campaign; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Nightly lab (20 Dec, 01:15 UTC; queue empty, #1 is a "none tonight" note):** five own candidates weighed against the
Gemini filters, none survived - long ZN into US holidays (no loser, close to b40 pre-holiday); Friday weekend-carry in
ZN / GC (carry is already in the futures basis); ZN drift into monthly Treasury options expiry (no options data before
2021); gold / ZN around TIPS auctions (no calendar, close to b49); fading / front-running CTA flips in GC / ZN (close to
b42). No batch dispatched; count stays about 364.

**Gemini ideas not run (20 Dec 03:45 UTC; 00:58 and 03:38 UTC emails both "none this pass"):** no ideas offered - no new
commits since 14486ce and live logs unchanged over the weekend.

**Lab ideas considered (20 Dec, 03:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Sit out Mondays during the Steps (weekend-gap news lands at Monday's open): a day filter on positive-EV rules (lesson 2,
  filters cut winners), and a Steps-only filter is the evaluation/funded strategy gap The5ers polices; not run.
- Max-loss proximity brake (rules x0.5 while equity sits within 2% of the overall loss floor, back to G once clear): the
  drawdown-brake family (b94 peak brake failed, b111 abandon failed) - shrinking near the floor slows the recovery that
  saves the account; close variant; not run.
- No noise-band entries in the first 15 min after the 09:30 open (widest spreads of the day): close variant of the
  cost-aware late cut-off (19 Dec 21:45) and of the live 0.1R cost cap, which already skips the expensive tickets;
  time-of-day filters cut winners (lesson 2); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 06:45 UTC):** no new "ARGON LAB IDEAS" email since the 03:38 UTC "none this pass" note.

**Lab ideas considered (20 Dec, 06:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Quarter-end Gotobi size-up (leg x1.5 on Gotobi days in Mar / Jun / Sep / Dec, Japanese fiscal-quarter settlement peak):
  close variant of the stacked-Gotobi size-up and the month-end-only Gotobi filter (both rejected 17-18 Dec); ~8 days a
  year, no power; not run.
- Funded core on US500 instead of NAS100 (lower vol, shallower funded drawdowns, better survival): a different core
  instrument in funded than in the Steps is the evaluation/funded strategy gap The5ers polices, and core choice is the
  b9 / b38 family; not run.
- Rule tickets routed to ES instead of NQ on high-VXN days (smaller notional swings in the Steps): tickets are sized by
  stop distance, so risk per R is unchanged - no mechanism; ES/NQ split already lives in the expiry pair; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 09:45 UTC):** no new "ARGON LAB IDEAS" email since the 03:38 UTC "none this pass" note.

**Lab ideas considered (20 Dec, 09:45 UTC; ref = G + got_fpar once funded; no batch running):**
- No idle days at the Step handover (start Step 2 / funded trading the same session the previous stage passes): the gap
  is The5ers' review / account-issue time, not a bot setting, and the simulator has no data on real issue delays; not
  implementable by the bot; not run.
- Core entry moved from the 15:55 close to the 16:15 post-close CFD session (dodge the closing-minute spread): timing
  family of the day/night split (b29) and overnight-only core (b40), and b115's costing shows the core's resize spread is a
  thin slice of cost (core rebalance band, 18 Dec); no mechanism beyond that; not run.
- Rule risk anchored to the start-of-day balance instead of live equity (The5ers' daily loss counts from the day's start):
  0.5% of an equity that moved <= 2% intraday differs by <= 0.01% of the account - no measurable mechanism, and sizing
  tweaks sit in the throttle family (b108 / b127 / b135); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 12:45 UTC; 12:26 UTC email "none this pass"):** no ideas offered - status and live logs
unchanged over the weekend.

**Lab ideas considered (20 Dec, 12:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Sit out rule tickets on US early-close half-days (3 Jul, day after Thanksgiving, 24 Dec; the afternoon momentum window
  is cut off): ~3 days a year, no power; a day filter on positive-EV rules (lesson 2) in the holiday family (b40); not run.
- Loss-streak pause (skip the next session's rule tickets after 3 losing rule tickets in a row): drawdown-brake family
  (b94 peak brake, b111 abandon, 20 Dec 03:45 floor brake) and rule R does not persist (factor-momentum note); not run.
- Skip rule tickets on monthly options-expiry Fridays (dealer gamma pinning damps intraday momentum): a day filter (lesson
  2), close to the quarterly roll-week rejection (20 Dec 00:45), and no options / gamma data before 2021, so the mechanism
  cannot be measured on lockbox2010; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 15:45 UTC; 15:08 UTC email "none this pass"):** no ideas offered - it restated the 12:45 UTC
rejections; status and live logs unchanged over the weekend.

**Lab ideas considered (20 Dec, 15:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Gotobi leg risk scaled to USDJPY's overnight realised vol (smaller on jumpy Asian mornings, cost-aware): the leg is already
  sized off its stop distance, and b127's `got_free` deliberately took the leg OUT of vol braking (it passed); a vol tilt
  on a passed leg is the Moreira-Muir sizing family (LOG 6 Dec) and the Gotobi size grid (b129); not run.
- Delay the first rule entry to 09:35 NY on days NQ gaps > 1% at the open (let the opening auction settle): a time-of-day
  filter on positive-EV breakout rules (lesson 2), gap family (b69 gap fade, b40 open filters), and the opening-spread
  cut-off was already rejected (20 Dec 03:45); a threshold + delay is 2 tuned parameters on a seen slice; not run.
- After a Steps breach, start the next account straight at Step-2 sizing (x0.85) until it is +2% (cushion the restart): the
  campaign is memoryless across accounts (19 Dec 18:45 "abandon a slow account"), it is the cushion-ramp / throttle family
  (b108, 17 Dec ramp, 18 Dec 12:45 Step 2 back to x1.0), and it slows Step 1 by construction; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 18:45 UTC):** no new "ARGON LAB IDEAS" email since the 15:08 UTC "none this pass" note.

**Lab ideas considered (20 Dec, 18:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Daily loss guard (no new rule tickets once the day is -1.5% from the start-of-day balance, far inside The5ers' daily
  limit): with 0.5% rule tickets and ~1-3 a day it binds almost only on core gap-down days, so it is a core-vol filter in
  the drawdown-brake family (b91 vol brake, b94 peak brake, b111, 20 Dec 03:45 floor brake, 12:45 loss-streak pause); not run.
- Coast near the Step target (rule size x0.5 once within 1% of the Step 1 / Step 2 target, so one loser cannot push the
  finish back): throttle / cushion family (b108, b135, 18 Dec ramp and Step 2 size) and slows the finish by construction;
  the step already ends the minute the target is hit; 2 tuned thresholds on a seen slice; not run.
- Net short NQ rule tickets against the core (trim the core instead of opening a separate short, saving one spread):
  the compliance-clean bot already takes the core out during index shorts and skips opposing tickets (b117 / b139), and
  b115 shows spread is a thin slice of cost; no mechanism left; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (20 Dec 21:45 UTC):** no new "ARGON LAB IDEAS" email since the 15:08 UTC "none this pass" note.

**Lab ideas considered (20 Dec, 21:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Funded: no new rule tickets on the day a payout is requested (a late loser cannot shrink the payout): close variant of
  "flatten the core the day before a scheduled payout" (17 Dec) and the payout-buffer family (b108 / b130 / b135), a
  payout habit more than a bot rule, and it gives up positive-EV rule days (lesson 2); not run.
- Skip the Gotobi leg when USDJPY has already risen > 0.3% in the Asian session by the 00:55 entry (the fix flow priced
  in early): a filter on a passed, positive-EV leg (lesson 2), Gotobi entry-timing family (b123 / b125 grid, 00:50 entry
  rejection), and the threshold is tuned on a seen slice; not run.
- Steps: one rule ticket open at a time once equity is within 1% of the max-loss line (stop two losers stacking into a
  breach): drawdown-brake family (b94 peak brake, b111, 20 Dec 03:45 floor brake, 18:45 daily loss guard) and the
  same-direction heat cap rejection (19-20 Dec); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (21 Dec 00:45 UTC; 20 Dec 21:59 UTC email "none this pass"):** no ideas offered - status and live
logs unchanged over the weekend.

**Lab ideas considered (21 Dec, 00:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Steps: close every open ticket the moment equity touches the Step target (bank the pass before a reversal): already in the
  bot as `tflat` (b119b) and `f_tflat` once funded (b131); not run.
- Core flat over Wednesday night in the Steps (FX / CFD triple-swap day, cost-aware): close variant of the Friday
  triple-swap rejection and "weekend core at half" (b89-b90, -8% profit); a day filter on the positive-EV core; not run.
- Rule entries as a limit at the signal price instead of market (save the spread on fills): b141 already fixed the order
  path, b115 / b109 show spread is a thin slice of cost, and missed fills on the best breakouts bias against it; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Nightly lab (21 Dec, 01:15 UTC; queue empty, #1 is a "none tonight" note):** five own candidates weighed against the
Gemini filters, none survived - same-calendar-month return seasonality across the b66 futures (needs 10+ years of
history before 2011, futures start 2010); long ZN on Treasury buyback days (restarted 2024, no discovery era); Asian-close
lead-lag into the NQ open (news already in NQ overnight, lesson 1); gold vs euro divergence (no paper, no loser, 2 tuned
thresholds); VXN implied-minus-realised sizing of the rules (b5 / b9 / b58 family). No batch dispatched; count stays about 364.

**Gemini ideas not run (21 Dec 03:45 UTC; 03:31 UTC email "none this pass"):** no ideas offered - it restated the
nightly lab's 01:15 UTC rejections; live logs unchanged (no Monday session entries yet).

**Lab ideas considered (21 Dec, 03:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Funded: drop rule size back to Step 2 sizing (x0.85) for the first week after each payout (the cushion is gone): payout
  buffer / cushion-ramp family (b108, b130, b135, 18 Dec ramp) and it adds a Steps-vs-funded size switch that b133 was built
  to remove; not run.
- Rule entries wait up to 60 s for the spread to fall back under 2x its median when the signal fires on a wide spread
  (cost-aware): b109's cost cap never binds, b115 shows spread is a thin slice of cost, b141 already sped the order path,
  and waiting misses the best breakouts; 2 tuned thresholds; not run.
- Use b140's NR4 tilt in Step 1 only (where speed matters most), plain sizing in Step 2 and funded: a stage-split variant
  of a weak pass whose holdout already failed (b142); a second look at the same slice; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (21 Dec 06:45 UTC; 06:09 UTC email "none this pass"):** no ideas offered - status and live logs
unchanged since 03:50 UTC.

**Lab ideas considered (21 Dec, 06:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Account-reset gate: after a breached Steps account, start the replacement only once the core's own equity curve is back
  above its 20-day mean (don't restart into the same drawdown): an equity-curve filter in the drawdown-brake family (b91,
  b94, b111, 20 Dec 03:45 floor brake), account purchase is manual (bot cannot implement it exactly); not run.
- Sit out rule tickets on the CFD index roll days (quarterly futures roll, CFD price adjustment + wider spreads): no
  historical CFD spread / roll-adjustment data in the repo (same gap as the 15:55 close-auction rejection), ~4 days a year
  cannot reach the bar, and a day filter on positive-EV rules (lesson 2); not run.
- Step 2 pace throttle (rule size x0.7 while Step 2 equity is ahead of a straight-line path to the target in the minimum
  days, back to full when behind): throttle / cushion family (b108, b135, 18 Dec ramp, 20 Dec 18:45 coast-near-target),
  slows the finish by construction and adds a Steps-vs-funded size gap; 2 tuned knobs; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**b143 FAILED (main session, 21 Dec; Dru reopened the lab "look deeper into more strategies"): the FX business-hours
pattern as a EURUSD leg beside Gotobi** (Breedon & Ranaldo 2013, QuantRocket's out-of-sample windows: sell EURUSD
03:00-11:00 NY, buy 11:00-16:00 NY, stop 1 ATR14, 0.7 pip all-in, x1.5 stress; analysis/BATCH143_PREREG.md,
analysis/flows_eu.py, analysis/batch143.json, run 50773654554). The 3-hourly lab uses 144 and up.
- EURUSD legs, net R: 2010-14 +37.4 (t 1.8), 2015-20 +30.6 (t 1.35), 2021-26 -16.8 (t -0.74). Faded after 2020 (2025
  -24.6R); the afternoon long is the part that died (2021-26 -22.3R).
- Campaign (live-latency build; the ref reproduced b141/b142 exactly): eu07 (0.7 / 0.7 / 0.525% per R) 2015-20 half edge
  $481 vs $513, 2021-26 net $1,146 vs $1,308, 1-year funded survival 21.5% vs 26.6% and 30.1% vs 36.5%; eu14 worse
  ($443 / $883, survival 13.3% / 15.6%); the 1.5x-cost arms worse again. Fails every part of the bar.
- Diagnostics: GBPUSD the same shape but weaker (+10.8 / +10.4 / -22.9R). USDCHF with the franc as the home currency loses
  in every era (the franc rises in European hours: the opposite of the theory). Breedon-Ranaldo's own morning short
  (02:00-08:00 NY) is positive in all three eras (t 1.89 / 2.26 / 1.19; all years t 3.08, 2.33 at 1.5x cost), but it is
  the best of 12 diagnostic series, worth ~0.018R a day, and eu07 shows a leg that weak costs funded survival (it adds
  variance against the 10% max loss): not worth a follow-up batch.
- Lesson: an added non-Nasdaq leg needs a high Sharpe in 2021-26 itself or it lowers funded survival.

**Gemini ideas not run (21 Dec 09:45 UTC):** no new "ARGON LAB IDEAS" email since 06:09 UTC (already processed).

**Lab ideas considered (21 Dec, 09:45 UTC; ref = G + got_fpar once funded; no lab batch running, b143 is the main
session's):**
- London-open NQ breakout (trade the 03:00-03:15 NY range break to 09:25, a new overnight rule): no paper behind it, thin
  overnight NAS100 CFD liquidity makes cost a big share of a small move (lesson 1), and it sits in the overnight-session
  family of b57's Asia reversal (weak pass) and b40's overnight-only core; not run.
- Gotobi leg sized by days since the previous fix day (more settlement flow piled up after long gaps, e.g. the 30th -> 5th
  over a month turn): close variant of the stacked-Gotobi weekend / holiday size-up and the quarter-end Gotobi size-up
  rejections; a sizing tilt on a passed leg with ~1 tuned knob and few long-gap days; not run.
- QuantLab stop at the far side of the 09:30-09:35 opening range instead of its current stop (structure-based stop):
  every stop rule was tried in b28 and b142's exit changes failed; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (21 Dec 12:45 UTC):** no new "ARGON LAB IDEAS" email since 06:09 UTC (already processed).

**Lab ideas considered (21 Dec, 12:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Halt new rule tickets for the day once the first rule ticket of the day is stopped out at -1R (chop-day clustering): the
  daily loss guard / drawdown-brake family (20 Dec 18:45, b94, b111) and a day filter on positive-EV rules (lesson 2); not run.
- Skip rule tickets whose stop is under 3x the live spread (spread eats too much of 1R on tight-range signals): close
  variant of b109's cost cap (never binds), b115 shows spread is a thin slice of cost, and the 3x is a tuned knob; not run.
- Start each new Step 2 account only on the next Monday (a full week for the core before the first weekend): Step 2
  activation is a manual / The5ers-side step the bot cannot implement exactly, no mechanism for an edge, and the re-buy
  wait in b136 already failed; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (21 Dec 15:45 UTC):** two new "ARGON LAB IDEAS" emails (12:59 and 15:23 UTC), both "none this pass" -
no ideas offered.

**Lab ideas considered (21 Dec, 15:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Step 1 rules + Gotobi only until the account is +1%, core joins after (no early core drawdown in a fresh account): close
  variant of "Step 2 without the core" and "Step 2 starts with the core flat until its first daily run" (both rejected),
  and a 0-vs-full core is a big Steps-vs-funded size gap (The5ers rule risk); not run.
- Rule tickets off on FOMC-minutes afternoons (14:00 NY, 3 weeks after each meeting; headline whipsaw): news-day filter
  family (Fed-day skip, CPI / jobs skip, FOMC-afternoon rules off all rejected), ~8 days a year cannot reach the bar, and a
  day filter on positive-EV rules (lesson 2); not run.
- Core resized only on Fridays instead of daily (fewer resize tickets, less spread and commission; cost-aware): close
  variant of the core rebalance band (skip a resize within 10%, rejected) and b115 shows spread is a thin slice of cost;
  not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (21 Dec 18:45 UTC; 18:31 UTC email "SIMULATOR CHECK: quantlab_late_entry_and_tight_stop_sizing"):**
- Skip a rule entry when the late fill is already > X of the original risk toward the stop (today's live QuantLab fill was
  0.60R adverse, 0.40R from the stop): repeat of b91's confirmation filter (skip if 0.25R against after 1 min, not
  adopted); not run.
- "Adverse late fills get ~2.5x notional" (sim may miss it): does not hold - prop/rules.py sizes off max(risk_pts, dist), so
  a fill closer to the stop keeps the planned units (smaller $ risk), the same as the simulator's qcap (b117); no batch.
- Why QuantLab was first seen at 09:36 (late_min 1, 75 s): live feed / order-path plumbing - the main session's area
  (b141's pre-armed triggers target exactly this gap); not a lab trial.

**Lab ideas considered (21 Dec, 18:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Second same-direction NQ rule ticket at half size while one is already open (cut correlated losses): close variant of
  b116's open-ticket caps (cap 2 / cap 1 cost $40-430 net) and the live maxopen=2; not run.
- Rule-ticket stop to break-even after +1R open profit (protect Step progress): exit-rule family (b28 stops, b136 Gotobi
  BE, b142 exits all failed) and it rewrites frozen rule exits; not run.
- Skip rule entries 09:30-09:34 while the opening spread is wide (cost-aware): b109's openspr / minstop already model the
  wide open, b115 shows spread is a thin slice of cost, and the early QuantLab breakouts are its best trades (b105, b141);
  not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (21 Dec 21:45 UTC; 21:19 UTC email "none this pass"):** no ideas offered - it only repeats the 18:45
run's sizing correction / b91 rejection and gives Monday's live EOD snapshot (core 17 -> 19, stop 3.97% away; one restart).

**Lab ideas considered (21 Dec, 21:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Core daily resize at 15:30 instead of near the close (full new size rides the last half hour's drift): the last-half-hour
  momentum family (b40) and the timing is a tuned knob with no paper behind it; not run.
- Tighter core protective stop in Steps only (~2% instead of today's ~4%, cap a gap through max loss): b39's intraday core
  stop failed, and a Steps-only stop is a Steps-vs-funded behaviour gap (The5ers rule risk); not run.
- No new rule tickets for the rest of the day after a live restart / reconnect (today's 47 s book rebuild): plumbing, not
  testable (the 1-minute data has no outage record) and b141's order-path work covers it; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (22 Dec 00:45 UTC; 00:04 UTC email "none this pass"):** no ideas offered - live logs unchanged since
the 21:19 UTC email.

**Lab ideas considered (22 Dec, 00:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Inside-day tilt (rule size x1.25 the day after a session whose range sits inside the prior day's; compression before
  expansion): close variant of b140's NR4 tilt (weak pass, flagged) - b140 says the NR4 / NR7 family can only be checked
  on live data now; not run.
- Funded core scaled by headroom to the max-loss line (core x min(1, headroom / 6%), full size again once the cushion is
  back): throttle / drawdown-brake family (b94, b111, b134 taper, 20 Dec cushion rules all failed or rejected); not run.
- Rule shorts on the Nasdaq only when the core's own trend signal is also off (stop fighting the long core in uptrends):
  a direction filter on positive-EV rules (lesson 2) and b110 / b111 / b139 already settle how core and shorts interact
  (core flat during every rule short); not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Nightly lab (22 Dec, 01:15 UTC; queue empty, #1 is a "none tonight" note):** five own candidates weighed against the
Gemini filters, none survived - year-end G-SIB window long ZN (flow shows in repo / basis, not the outright; 1 window a year);
short-gamma-conditioned last-half-hour NQ momentum (no options data before 2021; b40 / b18 family); month-start CTA rebalancing
in ZN / GC (b42 / b66 / b48 family, no paper); NQ overnight after 3 down days (long-Nasdaq, b9 / b59); gold miners leading gold
(no loser, no paper, no data). No batch dispatched; count stays about 364.

**Gemini ideas not run (22 Dec 03:45 UTC):** no new "ARGON LAB IDEAS" email since the 00:04 UTC "none this pass" note.

**Lab ideas considered (22 Dec, 03:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Buy The5ers' one-step program instead of the two-step High Stakes (one handover fewer, faster to funded): b85 only
  compared the two High Stakes variants, but a one-step account has a different loss frame, so every sizing knob (Steps rule
  risk, brake, Step 2 x0.85, funded sizing) would need re-tuning - far more than 2 free parameters - and it is a purchase
  decision, not a bot rule; not run.
- Close rule tickets at 15:50 instead of the 15:55 flat (dodge the CFD closing-minute spread; cost-aware): rewrites frozen
  rule exits (b28 / b142 exit family all failed), the 5-minute shift is a tuned knob with no paper, and b115 shows spread is
  a thin slice of cost; not run.
- Skip the Gotobi leg the morning after a Nasdaq close below -2% (risk-off yen strength swamps the importer fix flow): a
  filter on a passed signal (lesson 2), ~10 days a year - no power - and close to the "skip if USDJPY already up > 0.3%"
  Gotobi filter rejected on 20 Dec; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (22 Dec 06:45 UTC; 06:11 UTC email "none this pass"):** no ideas offered - no new batch, idea or
live log lines since the 03:46 UTC email.

**Lab ideas considered (22 Dec, 06:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Staggered twin Step 1 accounts (buy a second account ~2 weeks after the first, same bot, to spread the start-date luck
  and reach funded sooner on average): a purchase decision, not a bot rule (like the 03:45 one-step idea); both accounts
  run the same signals, so the gain is only start-date diversification at double the fee, and copying one strategy
  across accounts needs The5ers' own OK; not run.
- Carry a rule ticket overnight when it is > +1R at the 15:55 flat (let winners ride the core's overnight drift):
  QuantLab hold leg (b21) and the overnight-drift family (b59) already failed, and it rewrites frozen rule exits (b28 /
  b142); not run.
- Funded: request the payout as soon as profit reaches a fixed +X% instead of on the 14-day timer: payout-timing family
  (b127 timer fix, b135 0 -> 4% buffer, 20 Dec payout-day ideas); the earlier, smaller payouts cut the cushion b127 showed
  survival depends on; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (22 Dec 09:45 UTC):** no new "ARGON LAB IDEAS" email since the 06:11 UTC "none this pass" note.

**Lab ideas considered (22 Dec, 09:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Build the core in three daily thirds on a brand-new Steps account (no cushion in week 1, so average in rather than take
  the start-date gap at full size): slows the Steps by construction and is the ramp / throttle family (18 Dec ramp,
  b108, b135 near_taper); a Steps-only start rule also adds a Steps-vs-funded behaviour gap; not run.
- Skip a rule entry when the live CFD spread is > 2x its usual level at the trigger minute (cost-aware): no spread or
  tick history before 2021, so it cannot be ranked on lockbox2010, and b115 shows spread is a thin slice of cost; not run.
- Gotobi leg only when the Tokyo pre-fix USDJPY range is narrow (flow shows more cleanly in a quiet book): a filter on a
  passed signal (lesson 2), b136 says no close variants of the Gotobi tweaks, and the range cut is a tuned knob with no
  paper; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (22 Dec 12:45 UTC; 12:01 UTC email "none this pass"):** no ideas offered - no new batch, idea or
live log lines since the 09:55 UTC email.

**Lab ideas considered (22 Dec, 12:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Laddered rule entries (half the ticket at the trigger minute, half 5 minutes later, to soften the trigger-minute fill):
  b141 just showed that a FASTER order path is what helps the rules - a deliberate delay works against that mechanism, and
  the 5-minute lag is a tuned knob with no paper; not run.
- Precision finish in the Steps (once within 1R of the target, size the next rule ticket so +1R lands exactly on the
  target): close variant of the Steps lock-in (x0.3 at 75% of target) and of the 17 Dec "small near the target" note -
  the legs near the target are too small to move the campaign; not run.
- Rules off until 10:00 on US CPI mornings (8:30 print whipsaws the open range): already covered by the 8:30 news-shock
  tests (b10) and The5ers' news-rule handling adopted with the FOMC-day skip; a day filter on positive-EV rules (lesson 2),
  ~12 days a year; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**Gemini ideas not run (22 Dec 15:45 UTC):** no new "ARGON LAB IDEAS" email since the 12:01 UTC "none this pass" note.

**Lab ideas considered (22 Dec, 15:45 UTC; ref = G + got_fpar once funded; no batch running):**
- Partial scale-out on rule tickets (bank half at +1R and move the rest to break-even, rest rides to the 15:55 flat):
  rewrites frozen rule exits (b28 / b142 exit family failed; b136 Gotobi break-even failed) and adds 2 tuned knobs with
  no paper; not run.
- Funded: skip the first 14-day payout and take the first withdrawal at the second window (build the cushion first):
  payout-timing family (b127 timer fix, b135 0 -> 4% buffer, 22 Dec 06:45 fixed-+X% payout); a close variant of the
  payout buffer, and it delays net by construction; not run.
- Rules off on monthly options-expiry Fridays (dealer pinning damps the intraday breakout): the live rules already carry
  an options-expiry rule, and option-expiry-week effects failed both eras (edges3.py); a day filter on positive-EV rules
  (lesson 2), ~12 days a year - no power; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty.

**b144 PASSED (main session, 22 Dec; Dru reopened the lab: "heavy research into what can improve this strategy"): the published
"Noise Band Trend" rule replacing the noise band** (analysis/BATCH144_PREREG.md, analysis/noisetrend.py, batch144.json). The
3-hourly lab must use 150 and up (145-149 are kept for this session). Not live: waits for b146's checks and Dru's OK.
- Rule: NQ 5-minute close 09:40-14:55, EMA16 rising, 8-candle breakout, 20-candle efficiency > 0.40, outside the 14-day noise band;
  first signal of the day, stop 2 ATR14, out 15:55. Own net R: 2015-20 +178 (586 trades, +0.30R), 2021-26 +199 (750, +0.27R);
  2010-14 -14. Longs and shorts both pay in both eras. 100% of 1,000 coin-flip runs beaten (median +81R vs +377R). ES holdout
  +0.18 / +0.16R gross.
- Campaign at 6 s latency, ref -> nt_for_nb: 2015-20 net $956 -> $1,399, half $547 -> $688, funded <=3 m 51.7% -> 64.1%, 1-yr survival
  27.1% -> 35.1%; 2021-26 $1,364 -> $1,839, $544 -> $695, 61.1% -> 72.5%, 36.2% -> 39.3%. PASSES everything.
- nt_add (all five rules): $1,201 / $1,757 but survival -1.6 / -2.2 pts: fails the floor. nt_for_both (also replacing the ATR band):
  $1,574 / $1,515, survival 46.3% / 29.3%: fails the floor in 2021-26. drop_both (no replacement): worse in both, as b119.

**b145 FAILED (main session, 22 Dec): DAX overnight-range breakout as a European-morning leg** (break of the 03:00-09:00 Frankfurt
range, stop 1 range, target 2, out 13:00; Dukascopy, 2 points a round trip; analysis/BATCH145_PREREG.md, flows_dax.py, batch145.json).
- Published +0.094R a trade (a VPS seller) -> ours +0.015R 2015-20 (t 0.49), +0.028R 2021-26 (t 1.15); at 1.5x cost about 0. FTSE same
  rule -90R 2015-26. Beats 99% of coin flips, so there is a small real effect, but costs eat it.
- Campaign (ref $956 / $547, 2021-26 $1,364 / $544): both sides at 0.5% $914 / $507, $1,500 / $578, survival 20.4% vs 27.1% in 2015-20;
  longs only $967 / $538, $1,491 / $581, survival 24.8%. Fails the floor, the paths, the cost check and its own t >= 2. Closed: no
  other range hours, targets or index list.

**b146 CONFIRMED b144 (main session, 22 Dec): six checks trying to break the noise-trend pass, all held** (analysis/BATCH146_PREREG.md,
noisetrend_check.py, batch146.json). (1) second, separately written version: 669 / 669 and 750 / 750 trades identical; (2) no look-ahead,
0 of 120 days change; (3) at 18 s fills $883 -> $1,309 (half $513 -> $660) and $1,290 -> $1,753 ($519 -> $672); (4) at double spread $756 ->
$1,144 and $1,018 -> $1,403; (5) 14 of 14 neighbouring settings positive in both eras (0.22-0.35R); (6) without the best 10 trades still
+99R / +127R. Known weaknesses: lost a little in 2010-14 (-14R); trades the same days and side as the other rules (96%, daily correlation
0.51 / 0.56), so it adds edge, not diversification; worst drawdown -12R / -18R, longest losing streak 12; the rule was picked by its author
on 2020+ data, so 2021-26 is flattered. Live view proven on 115 real days (prop/noisetrend_parity.json). WAITS FOR DRU'S OK
(prop/rules.py NOISE_TREND, off).

**b147 / b148 ALL FAILED (main session, 22 Dec): nothing beats the new setup N** (Dru approved b144's swap for the live bot from 23 Dec:
"swap it nd keep looking max it out"; analysis/BATCH147_PREREG.md, batch147.json). The 3-hourly lab: use N (QuantLab + noise trend + ATR band +
expiry, lagfrac 0.10) as the reference from now on, and batch numbers 150 and up. N: 2015-20 $1,399 / half $688, 2021-26 $1,839 / $695.
- nt_twice (second noise-trend trade a day): 43 / 75 extra trades worth +1R / -0.5R; $1,393 / $1,770. No edge in the second trade.
- nt_es (same rule on ES as well): own +34R / +80R but the same days as NQ: survival 35.1% -> 27.2%, 39.3% -> 23.2%, net lower in both.
- atr_half (ATR band at half size): $1,431 / $678, $1,808 / $684, survival 38.9% / 39.2%: a wash.
- Sizing: f_core50 (funded core 0.50x) $1,283 / $663, $1,873 / $739, survival 40.3% / 48.6%; all_c75 $1,285 / $661, $1,877 / $759, 40.2% /
  48.6%; f_c50_r60 $1,328 / $695, $1,971 / $755; f_r60 $1,433 / $707, $1,897 / $715 but survival 28.9% / 30.5%. Smaller core buys funded
  survival (+5 / +9 pts) for ~8% less net in 2015-20 and widens the steps/funded core ratio (1.6 -> 2.3): fails; a question for the funded
  stage, not now. N sits on a plateau: no more size or ticket variants of the noise-trend rule on these eras - the next evidence is live.

**Gemini ideas not run (22 Dec 18:45 UTC; 18:00 UTC email "b144/b146 confirmed + SIMULATOR CHECK: quantlab_stop_sizing_gap"):**
- "Narrow-stop rules sized ~6% smaller live than simulated" (today's QuantLab ticket sized off 58.7 points, not 55.2): this is
  prop/rules.py's max(risk_pts, dist) cap working as designed (a stop-out never costs > 1R), already modelled by the simulator's
  qcap (b117) and answered in the 21 Dec 18:45 note; one ticket, no batch.

**Lab ideas considered (22 Dec, 18:45 UTC; ref = N = QuantLab + noise trend + ATR band + expiry; b147 / b148 running = both slots full):**
- Hold the noise-trend ticket overnight to the next 09:35 when the day closes in the top/bottom 10% of its range in the trade's
  direction (trend-day continuation): late-day momentum failed (b40), longs stack on the overnight long-Nasdaq core (lesson 3),
  2 tuned knobs; not run.
- Noise-trend exit on the published band / VWAP trailing stop instead of the fixed 2 ATR: rule-exit family failed (b28, b136 BE,
  b142, 22 Dec scale-out) and it re-tunes a rule confirmed hours ago by b146; not run.
- Drop the ATR band now that the noise trend is in (the two overlap): already inside b147 (ATR band at half) and b144 drop_both;
  wait for b147; not run.
- Funded: noise trend only (other rules off) until the first payout, to build the cushion with the lowest-drawdown rule: rule-set
  gap between Steps and funded (b137 / b138 parity family) and a day/rule filter on positive-EV rules (lesson 2); not run.
- Result: no candidate survived the filters - no batch dispatched this run (no free slot either); queue empty.

**Gemini ideas (22 Dec 21:45 UTC):** no new "ARGON LAB IDEAS" email since 18:00 UTC (already handled).

**Lab ideas considered (22 Dec, 21:45 UTC; ref = N, now live; no batch running, both slots free):**
- Skip a rule ticket when its stop is so narrow that the CFD spread is a big share of 1R (cost-aware minimum stop): the bot's
  0.1R cost cap and 3-spread minimum stop already do this and never bind (b109, b35); repeat; not run.
- Noise-trend ticket only on days QuantLab did not already trade the same side (de-stack the 96% overlap): conflict / priority
  family (b139 failed) and b148 closed size and ticket variants of the noise-trend rule on these eras; not run.
- Sit out the first trading day of each new account (Step 2 start, funded start) to let the new account settle: no mechanism
  (the market does not know the account is new) and a day filter on positive-EV rules (lesson 2); not run.
- Request payouts at every 14-day window vs monthly to bank profit before drawdowns: a payout habit, not a bot setting, and the
  payout-buffer work (U1 + buffer) already covers withdraw-timing; not run.
- Result: no candidate survived the filters - no batch dispatched this run; queue empty. N is live from 23 Dec: the next real
  evidence is its live log.

**b149 FAILED, 0 of 18 (main session, 23 Dec; Dru reopened the lab "keep looking for more ideas hypercharge it"): QuantLab and the noise trend, unchanged, on
eight other sessions** (gold 08:20 New York, EURUSD / GBPUSD / USDJPY 08:00 London, DAX, FTSE, Nikkei, Nasdaq from 03:00 New York; Dukascopy 2010-26;
analysis/BATCH149_PREREG.md, xfer.py, batch149.json). Net R 2015-20 / 2021-26:
- Noise trend: gold -21 / -40, EURUSD -48 / -32, GBPUSD -41 / -52, USDJPY -26 / +63, DAX +45 / -26, FTSE +25 / -88, Nikkei -30 / -51, Nasdaq in the
  European morning -27 / -33; seven-market basket -97 / -225. QuantLab: every market but EURUSD and DAX negative in 2015-20, all negative in 2021-26; basket -117 / -301.
- Before costs the basket is about +0.02R a trade: nothing there. The edge belongs to the US index in the US cash session (S&P holdout works, nothing else does).
  Family closed: no other sessions, markets, open times or settings for these rules (nor the noise band / ATR band: baskets -121 / -192 and +4 / -180).

**b150-b155 RESERVED (main session, 23 Dec 00:40 UTC):** b150 below; b151 = how much always-long core next to today's rules (BATCH151_PREREG.md), b152 / b153 = Tokyo-fix leg at
the real cost (BATCH152_PREREG.md). The 3-hourly lab must use 156 and up.

**Gemini ideas (23 Dec 00:45 UTC):** two new "ARGON LAB IDEAS" emails since 18:00 UTC (21:50 and 00:16 GMT), both "none this pass" - nothing to run.

**Lab ideas considered (23 Dec, 00:45 UTC; ref = N, live; b150 running and b151 queued by the main session, which holds b150-b155):**
- Rules-only Step 1 (no core until Step 2, the rules now out-earn the core per unit of risk): inside b151 (core 0 arms); not run.
- Close the overnight core before the 17:00 New York swap and reopen at 18:15 (swap-aware core): this is b150 itself; not run.
- Restart a breached Step account the next trading day vs at the start of the next week (reset timing): no mechanism (the market does
  not know the account is new), same as the 22 Dec "sit out the first day" rejection; not run.
- Funded: stop new rule tickets for the day once open loss uses half the daily-loss headroom: vol-brake family (funded brake 1% already
  live, b112 / b135 throttles); not run.
- Result: no candidate survived the filters - no lab batch dispatched (the main session's b150 / b151 hold the slots); queue empty.

**b154 CLOSED at the design step (main session, 23 Dec): fading stretched FX moves at quiet hours** (8 pairs, bid and ask minutes, 2010-14 only; analysis/BATCH154_PREREG.md,
fxmr.py, batch154_design.json). At The5ers' real FX cost (0.55 bp all-in) the best of 36 cells is 17-20 UTC, 60-minute average, 2 deviations: +0.34 bp a trade, pooled
t 2.1 (needed 3); Asian hours -0.2 to -0.8 bp, European hours negative at every setting. The gross reversal (0.3-0.9 bp) is about the size of the commission. The later
eras were never looked at. No other windows, lookbacks or pairs.
**Gotobi entry second (23 Dec, measurement, 0 trials; analysis/fixsec.py, 1,219 Gotobi days of ticks):** USDJPY falls 0.4-0.6 bp in the first 3 seconds after 09:55:00
Tokyo. Short gain to 01:30 UTC by entry second, 2010-14 / 2015-20 / 2021-26: -5 s 2.01 / 1.90 / 2.48, 0 s 1.89 / 2.20 / 2.38, +3 s 1.80 / 1.59 / 1.99, +5 s 1.65 / 1.47 / 2.00 bp. The
backtest sells at 00:55:00; the bot sends its order at 00:55:03. A change that sends at 00:54:59.8 is written and tested but NOT live: waits for Dru's OK.

**b150 FAILED the raised bar by one line (main session, 23 Dec): the core steps out while the market is shut** (out 16:50, back 18:15 New York; no swap, no weekend gap;
analysis/BATCH150_PREREG.md, breakdays.py, batch150.json). The future's own move over the breaks is not paid for: weekends / holidays -4.6 bp (2015-20) and -0.6 bp
(2021-26), worst -4.0% / -4.5%; weeknights -1.0 / +0.6 bp. NQ and ES agree.
- The core alone gets much better: 1x a year 17.7% -> 25.5% (Sharpe 0.81 -> 1.19) in 2015-20 and 6.5% -> 8.9% (0.28 -> 0.40) in 2021-26 (out every day).
- Campaign vs N: every day $1,612 / half $707 and $1,978 / $734 (N $1,399 / $688, $1,839 / $695), survival 38.9% / 44.2% (35.1 / 39.3), accounts 2.0 / 1.9. Weekends only
  $1,500 / $676 and $1,962 / $716, survival 38.4 / 44.2. Better on every line except the one the plan asked for: 2015-20 half edge +2.8% / -1.7% (needed +5%). (The half-edge
  arm also halves the swap saved, which is conservative; the rule was set before the run and stands.)
- Not adopted. Closing and reopening the same position daily also looks like The5ers' item 17 (one trade idea split over days). What it shows: the core is not what drives the
  campaign any more. No other out / in times or break types.

**What holding the core really costs (23 Dec, measurement, 0 trials; analysis/carry_check.py, 8,256 hours of the live CFD against the future since Jul 2025):** the swap is 1.30 bp a
night (4.7% a year), but the CFD also gains 1.10 bp a night on the future, credited inside the 17:00-18:00 break. Net cost 0.73% a year, NOT the 6% every campaign since b85 has
charged. At the real cost N is $1,591 / half $804 (2015-20) and $2,065 / $823 (2021-26), survival 38.7 / 42.6% (at 6%: $1,399 / $688, $1,839 / $695, 35.1 / 39.3). Use markup 0.0073
(batch86.MARKUP) next to 6% from now on. SP500's swap is dearer: 7.2% a year against a 3.5% gain.
- b150 re-run at the real cost: stepping out over the breaks saves no financing (the gain is credited in the same hour the swap is charged): $1,617 / $772 and $1,983 / $803. Closed.

**b151 FAILED (main session, 23 Dec): less always-long core, more funded rule risk** (core 0 / 0.25x / 0.50x in both stages x funded rules 0.5-0.9%; analysis/BATCH151_PREREG.md,
batch151.json; at 6% and at 0.73% financing). No arm passes and none is "same money, safer". At the real cost, vs N $1,591 / $804 and $2,065 / $823, funded within 3 months 66 / 74%:
- no core, funded rules 0.5%: $977 / $594 and $1,710 / $824, 48 / 63% within 3 months, survival 44.7 / 57.9%. Core 0.25x: $1,188 / $663 and $1,938 / $848, survival 44.7 / 57.9%.
- core 0.50x with funded rules 0.6%: $1,440 / $757 and $2,140 / $863, survival 33.8 / 42.6% (nearest). Funded rules at 0.75-0.9% only shorten the account's life (survival 11-31%).
- The core still earns its place in 2015-20 (speed and money); the gain from cutting it exists only in 2021-26. Core / rules balance closed.

**b152 FAILED, near miss (main session, 23 Dec): the Tokyo-fix leg bigger, at its real cost** (spread at the fix measured live: 0.0 pip at 00:50 / 00:55 / 01:15 / 01:30 UTC; commission 0.40 bp;
+0.2 pip slippage; analysis/BATCH152_PREREG.md, flows6.py, batch152.json). The leg itself: +21.5R / +34.4R / +39.9R (t 2.6 / 3.3 / 4.1), positive in 14 of 17 years.
- vs NT (1.00% in every stage) $1,557 / $745 and $1,976 / $730: x1.5 $1,731 / $791 and $2,194 / $769 (+11% / +6%, +11% / +5%), still ahead at 1.5x cost, but 2015-20 survival 36.0 -> 33.2%
  (floor -1 pt); 2021-26 survival unchanged (40.0). x1.25 +3% half edge; x2 survival -6 / -4 pts. Not adopted; do not retry sizes on these eras.
**b153 FAILED (same run): buying USDJPY from 08:00 Tokyo into the fix on the same days.** Own test passes (+27R / +32R / +10R, t 4.9 over 2010-22) but since 2022 only +3R in five years
  (2021-26 t 1.1); campaign at 0.5% +4% half edge and -1.9 pts survival in 2021-26, at 1.0% worse in 2021-26. The 03:00 version: +68R / +34R / -3R, negative every year since 2023:
  the pre-fix rise has been arbitraged, the post-fix fall has not. No other entry times.

**Gemini ideas (23 Dec 03:45 UTC):** no new "ARGON LAB IDEAS" email since the 00:16 UTC "none this pass" note - nothing to run.

**Lab ideas considered (23 Dec, 03:45 UTC; ref = N, live; no batch running, both slots free; b150-b154 all logged above):**
- Daily profit lock in the Steps (close every open rule ticket once the day is up +1.5%): rewrites frozen rule exits and cuts
  the right tail the trend rules live on (b146: without the best 10 trades +99R vs +178R); exit family failed (b28, b142, 22 Dec
  scale-out), 2 tuned knobs; not run.
- Rules off over the year-end holiday window (24 Dec - 2 Jan, thin books fail breakouts): ~6 days a year, no power; close variant
  of the half-day / early-close rejections and a day filter on positive-EV rules (lesson 2); not run.
- Second same-side rule ticket of the day at half size (QuantLab and the noise trend agree 96% of days, so 2R sits on one bet):
  de-stack / priority family (22 Dec 21:45 note, b139) and b148 closed ticket variants of the noise-trend rule; not run.
- Add a EURJPY / AUDJPY short next to the Gotobi USDJPY leg: the fix flow is importers buying dollars, so the crosses move only
  through USDJPY - same bet at a wider spread, no mechanism of its own; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty.

**Gemini ideas (23 Dec 06:45 UTC):** one new email (03:58 UTC, "none this pass") - a recap of b150-b154 and the carry / entry-second measurements, no new idea; nothing to run.

**Lab ideas considered (23 Dec, 06:45 UTC; ref = N at the real 0.73% financing; no batch running, both slots free; b155 held by the main session):**
- Bigger Step 1 core now that holding it costs 0.73% a year, not 6% (speed to funding): core-size family, which b151 closed at the
  real cost ("core / rules balance closed") and b148 / b9 before it; not run.
- Re-run b152's Gotobi x1.5 with the core at the real financing (the survival floor was missed by under 3 pts): a retry of a failed
  batch on the same eras, which b152 itself rules out ("do not retry sizes on these eras"); not run.
- After a Step breach, restart the new account at half core for its first week (no early drawdown on a fresh cushion): close variant
  of "Step 1 rules + Gotobi until +1%" and "new account only on a Gotobi day" (both rejected), and the market does not know the
  account is new (reset-timing rejection, 23 Dec 00:45); not run.
- Rule tickets as resting limit orders at the breakout level to cut slippage: entry-order family (stop-limit and resting-stop ideas
  rejected); minute bars cannot say whether a limit fills, so not testable exactly; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty.

**Gemini ideas (23 Dec 09:45 UTC):** one new email (09:06 UTC, "none this pass") - a recap of the 06:45 run's four rejections and the pending Gotobi entry-second change; no new idea; nothing to run.

**Lab ideas considered (23 Dec, 09:45 UTC; ref = N at the real 0.73% financing; no batch running, both slots free; b155 held by the main session):**
- Gotobi short covered at the 02:30 UTC Tokyo lunch break instead of 01:30 (b153: the post-fix fall has not been arbitraged, so let it run):
  an exit-time knob on a passed leg with no paper; b136 closed Gotobi exit / timing tweaks and b152-b153 closed the leg on these eras; not run.
- Pre-FOMC long split half NAS100 / half SP500 (the Lucca-Moench drift is an S&P effect; spread the single-index risk): ~8 days a year, no power;
  SP500's swap is dearer (7.2% a year) and b147's nt_es shows the two indices move on the same days, so no diversification; not run.
- Carry the core from a passed Step 1 into Step 2 without closing (save the handover round trip): each Step is a new account at The5ers -
  positions cannot be moved across, so the live bot cannot do it; not run.
- Core at half size the night before a US market holiday (three-day break gap risk): close variant of b150 (stepping out over weekends / holidays
  failed, "no other out / in times or break types"); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty.

**b155-b169 RESERVED (main session, 23 Dec 10:55 UTC; Dru: "look hard into better ideas ... squeeze it all"):** b155 = squeezing the live Nasdaq rules (NR4 on the noise trend, later exit,
rolling clock; analysis/BATCH155_PREREG.md), campaign tests after it. The 3-hourly lab must use 170 and up.

**Entry seconds (main session, 23 Dec, 0 trials; analysis/sigsec.json, minopen_*.json): b141's speed gain was an artefact.** 4,874 official signals since Sep 2015 on Dukascopy Nasdaq
ticks: in the FIRST SECOND after the signal candle closes the price jumps 0.56 bp the trade's way (t 17.5; 0.022R; QuantLab 0.037R), stays there ~6 s, and a third is given back by 15-20 s
(2021-26: 0.65 bp at 1 s, 0.23 bp at 18 s; 2025-26: 0.32 bp at 1 s, ~0 at 5 s). The futures minute bars agree (open -> next open +0.047R / +0.015R for QuantLab = the ticks at 60 s). b141 / b142
drew a straight line between minute opens, so "3 s instead of 18 s = +8-10% net" is not real: 3 s and 18 s cost about the same. Only being in BEFORE the close avoids the jump -> b156.

**b155 (main session, 23 Dec; analysis/BATCH155_PREREG.md, batch155.json): squeezing the live Nasdaq rules, own R.** A. NR4 on the noise trend FAILS: 3 of 4 cells, NQ 2021-26 is the wrong
way round (+0.19 after NR4 vs +0.29), pooled p 0.45 - closed for this rule. B. later exit: 15:57 / 15:59 / 16:10 nothing, 16:45 passes by the letter (NQ pooled +0.043R / +0.018R, t 2.42; ES both
eras > 0) -> campaign in b157. C. rolling clock (all five 5-minute phases, first signal wins) FAILS: 11 minutes earlier earns +75R / +136R on the same days, but the signals that never confirm on
the :00 / :05 grid lose 0.9R each (-101R / -89R); net NQ 178 -> 140R and 198 -> 242R. D. information: noise-trend trades on the OPENING CANDLE'S side (QuantLab's direction) +0.38 / +0.35R on NQ
and +0.25 / +0.17R on ES, against it +0.13 / +0.03R and -0.20 / -0.01R (2010-15 same sign) -> the one follow-up, b157. Also seen, not followed (the plan allows one): against the previous
day's candle better in all four cells; gap with the trade best in all four; efficiency ratio, relative volatility, distance beyond the band and time of day not monotone.

**b157 ALL FAILED (main session, 23 Dec; analysis/BATCH157_PREREG.md, batch157.json): the opening-candle side and the 16:45 exit.**
- Opening candle: strong where it was found (NQ + ES noise trend, same side minus against +0.28R, permutation p 0.0016) but it does NOT repeat: ATR band 2015-20 yes, 2021-26 no on NQ and ES;
  noise trend on YM and RTY the WRONG way round (-0.07 vs +0.09R, -0.11 vs +0.19R). 2 of 6 cells. Campaign: skip $1,334 / $638 and $1,849 / $711 (N $1,399 / $688, $1,851 / $715); tilt 1.25 / 0.35
  $1,465 / $701 and $1,958 / $730 (+2% half edge, bar +5%). Closed: no opening-candle, QuantLab-agreement or gap-side split of the noise trend on these eras.
- Exit at 16:45 instead of 15:55 (stop active): 2015-20 +12% net / +6% half, 2021-26 -4% / -2% and survival -3.8 points. One-era. Closed with every other exit time.

**b159 FAILED (main session, 23 Dec; analysis/BATCH159_PREREG.md, batch159.json): leaving on a close beyond the stop instead of at the touch.** All NQ rules together 248 -> 249R (2015-20) and
460 -> 497R (2021-26), day-by-day t 0.5; 5-minute close or a 2R hard stop no better; ES flat. Noise trend alone +9R / +17R (and + on ES) but far from t 2.5. A stop is a stop: closed for all
rules, with every "wait for the close" variant.

**b156 PASSED on history, NOT WORTH BUILDING NOW (main session, 23 Dec; analysis/BATCH156_PREREG.md, preclose.py, batch156.json): in before the candle closes.** 4,873 official signals plus 1,031
near misses on Dukascopy ticks. Decision 2 s before the close, filled 0.5 s before it: +0.0241R a signal in 2015-20 (t 9.5) and +0.0215R in 2021-26 (t 8.6), false alarms (2%) included.
Campaign vs the fast path at measured tick prices (l3): 2015-20 $1,482 -> $1,679, half $710 -> $773; 2021-26 $1,838 -> $2,066, half $716 -> $770, survival up in both - passes everything at both
financing levels. BUT the gain by year is 0.034 / 0.037 / 0.042 / 0.044 / 0.029 / 0.013 / 0.005 / -0.002R (2019 ... 2026): the jump right after the close is still there at 1 s (0.3 bp) but is
gone again by 3-5 s, which is when our bot fills. Today it would earn nothing, so it is not proposed; re-measure every few months with preclose.py (Actions, free).
Also from this run: the old 18 s path at real tick prices (l18) is as good as the 3 s path in 2015-20 ($1,472 / $711) and better in 2021-26 ($2,040 / $775 vs $1,838 / $716) - the fast path that
went live today is neutral at best, not the +8-10% b141 claimed. No change made: the difference is within noise and nothing about speed matters after the first second.
Measured tick prices of every official entry are saved in analysis/tickfills_<era>.json (options tickfill=L3 / L18 / P2 in challenge.py).

**b158 (main session, 23 Dec; analysis/BATCH158_PREREG.md, batch158.json): leave profit in the funded account.** Live setup N, 0.73% financing, one funded account, no replacement. All six
habits beat taking everything on full and half edge, 2 and 3 years, both eras. 2 years: take all $2,893 / $1,169 and $4,374 / $1,137; 0 then 4 then 8% $3,628 / $1,248 and $6,010 / $1,499; alive
after 2 years 11% -> 49% and 15% -> 66%. A payout habit, not a bot setting. Depends on what The5ers does with profit left inside at a scale-up -> b161.

**b160 (main session, 23 Dec; analysis/BATCH160_PREREG.md, batch160.json): funded sizes when a lost account is always replaced ($45), 3 years.** New option renew in batch106. Taking everything
out (p0): no funded size beats today's 0.5% / 1% brake on all lines (0.7% / 1.5% brake +6% full, +13% half in 2015-20, -1% / +14% in 2021-26). First payout in full, then 4% left in (s4): rules 0.7%
with a 1.5% brake PASSES: $2,670 -> $3,063 a year (half $1,003 -> $1,257) and $4,278 -> $4,851 ($1,186 -> $1,414), bad-luck outcome better too, neighbour 0.9% / 1.5% passes as well. Smaller core
or steps sizes in the funded stage: no. Same open assumption as b158 -> b161. Nothing to switch before the account is funded.

**b161 PASSED (main session, 23 Dec; analysis/BATCH161_PREREG.md, batch161.json): b158 and b160 survive the harsher scale-up reading** (scaled the day total profit is 10%, everything inside paid
out, bigger account starts with no cushion; 3 years, lost accounts replaced for $45, 0.73% financing; new option scale_true in batch106). Net a year, 2015-20 full / half and 2021-26 full / half:
- today's plan (funded rules 0.5%, brake 1%, take everything): $2,818 / $1,181 and $3,890 / $1,236.
- same sizes, leave 4%: $3,240 / $1,247 and $4,741 / $1,386; take nothing out until the scale-up: $3,388 / $1,273 and $4,987 / $1,426. Every cushion beats taking everything on all four lines.
- funded rules 0.7% with a 1.5% vol brake instead of 0.5% / 1%: beats base with EVERY payout habit on every line and at 6% financing: take all $2,983 / $1,344 and $3,942 / $1,440; first payout in
  full then 4% left in $3,418 / $1,479 and $4,762 / $1,553; hold $3,576 / $1,519 and $5,051 / $1,631 (about +30% on today's plan). 0.9% / 1.5% fails 2021-26. Also closes the steps/funded size gap
  (0.9% vs 0.7% = 1.29, was 1.8). For the day the account is funded: Dru's OK needed, nothing to switch in the steps.

**b162 ALL FAILED = the steps are already sized right (main session, 23 Dec; analysis/BATCH162_PREREG.md, batch162.json).** Same model as b161. Twelve other ways to run the steps (rules 0.7 / 1.1 /
1.3%, core 0.75 / 1.25 / 1.5x, combinations, Step 2 at full size, no lock-in, giving up a Step 1 that is down 5 or 6%) all land within about 3% of today's setting (base $3,418 / $1,479 and
$4,762 / $1,553 a year). Bigger is 2-7 points faster to funded and buys 1 more account in 3 years for the same money; smaller is slower and worse. A plateau: no more steps sizing on these eras.

**b163 HELD (main session, 23 Dec; analysis/BATCH163_PREREG.md, batch163.json): twelve attempts to break b161, two eras each.** Double spread, rules or core earning half, other random draws, without the
violent year, without the rules' best year, short and long bootstrap blocks, 2 years. Funded rules 0.7% / brake 1.5% better in 23 of 24 (worst -2.6%, size of the gain +0.2 to +20%); leaving profit
inside better in 24 of 24 (+6 to +23%); both together +13 to +33%. Ready to be put to Dru for the day the account is funded.

**b164 FAILED, nearest miss yet (main session, 23 Dec; analysis/BATCH164_PREREG.md, batch164.json): the Tokyo leg bigger, lost accounts replaced.** Against 1.00% everywhere (b137's approved funded
size, itself +4.5% / +2.8% and +6.1% / +2.5% on today's 0.75%): 2.0% earns +17% / +7% in 2015-20 and +9.5% / -0.6% in 2021-26 - the last half-edge line fails; 1.25% and 1.5% are too small a gain
or do not cover a 1.5x cost. Closed on these eras; the only new evidence that counts is the real fills (first order 25 or 30 Dec).

**THE FUNDED PLAN IS LOADED (Dru's OK 23 Dec 12:19; commit e6dbdba5):** once funded the bot runs rules 0.7% with a 1.5% vol brake (b161, b163) and the Tokyo leg at 1.00% (b137); after a scale-up `reset-cycle`
takes The5ers' official start balance (ladder 5 / 7.5 / 10 / 12.5 / 15 / 20 ...), so profit left inside counts as a cushion. The steps are unchanged. How much to take out is the account owners' choice (first payout
in full, then 4% left in, is what the numbers above assume). Open question for The5ers' support: what happens to profit left inside at a scale-up (the result holds either way, b161).
b155-b169 and b180-b189 belong to the main session; the 3-hourly lab uses 170-179.

**Gemini ideas not run (23 Dec, 12:45 UTC):** no new "ARGON LAB IDEAS" email since 09:06 UTC (that one and the two before it were "none this pass" notes).

**Lab ideas considered (23 Dec, 12:45 UTC; ref = live since 12:19: funded rules 0.7% / brake 1.5%, Tokyo leg 1%, first payout in full then 4% left in; b165 (main session) running and may correct N's numbers; b165-b169 held by the main session):**
- Funded sizes off the lower of equity and the account level (profit left inside stays a pure cushion, sizes never grow with it; the bot sizes off equity today, like the simulator):
  at most ~4-10% smaller funded tickets while a cushion is in, i.e. a small step back toward the 0.5% funded size that b160 / b161 / b163 just beat in 23 of 24 tests; effect below the +5% bar
  and pointed the wrong way; not run.
- The reverse, sizes off the account level even when equity is below it (keep dollar risk after a loss): presses near the loss floor - martingale / pressing family (lesson 2, b162's plateau),
  worse survival by construction; not run.
- Step-specific Tokyo leg (bigger in Step 1 only, where a fast pass is worth most): close variant of b152 / b164 (bigger Tokyo leg, closed on these eras) and of b162's step sizing plateau; not run.
- Any new campaign batch right now would be ranked against an N that b165 may be about to correct (the exposure cap as the bot counts it); the next lab run should start from b165's live8 base.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty.

**b165 = A CORRECTION OF THE SIMULATOR, and a pass (main session, 23 Dec; analysis/BATCH165_PREREG.md, batch165.json): the 8x exposure cap as the bot really counts it.** The simulator capped every ticket alone; the
live bot counts everything that is open (core + all tickets), shrinks the newcomer and skips it under a tenth. QuantLab comes first and takes 4-6x, so the noise trend is what gets squeezed (2021-26, steps: 101 of 707 tickets
shrunk, 64 skipped). Net a year, full / half, 3-year model of b161: old simulator $3,418 / $1,479 and $4,762 / $1,553; the bot as it is ("live8") $3,187 / $1,434 and $4,257 / $1,468 - 3 to 7% and 5 to 11% less.
**REFERENCE FROM NOW ON: variants with expoall=8 (and corex = the stage's core size) instead of expo=8; batches 106-164 are a little too good for every arm alike.** Raising the cap to 10x passes (+4% / +7%), 12x and more fail
the one-account model. Best: keep 8x in total but let one QuantLab ticket use at most 4x: $3,684 / $1,489 and $4,835 / $1,550, one account fewer lost in 3 years.

**b166, information only (main session, 23 Dec; analysis/BATCH166_PREREG.md, batch166.json): The5ers' $50K "Winter Plan" against the $5K High Stakes for this bot.** 36 ways to run it (3% daily limit, capped payouts, no
growth). Best: steps core .6 / rules .75%, funded .4 / .35%, payouts after 13 profitable days: $4,644 / $2,959 and $5,784 / $3,487 a year against $3,679 / $1,545 and $5,173 / $1,611. Better by 12-26% if the edge is whole, about
double if only half of it is real, but the pre-set bar was 1.5x on all four lines: NOT clearly better. Different accounts are the owners' business; nothing for the bot.

**b167 HELD, but not the last word (main session, 23 Dec; analysis/BATCH167_PREREG.md, batch167.json): trying to break b165's pick.** QuantLab at most 4x beats the bot as it is in 20 of 20 stress cells (+8 to +18%) and every
neighbour helps: 6x +3 / +4%, 5x +5 / +8%, 4x +12 / +12%, 3x +17 / +15% on the score. 3x is clearly better than 4x in both eras, so by the pre-set rule nothing goes to Dru before b169 finds where it stops.

**b168 FAILED = nothing to gain (main session, 23 Dec; analysis/BATCH168_PREREG.md, batch168.json): the news windows as the bot has them.** The bot waits out 09:43-09:47, 09:58-10:02 and 13:58-14:02 every day; the simulator had only the
last two. Three windows, two, only on days with a scheduled release, or none at all: all within 1.4% on the score. Waiting 3 minutes costs these rules nothing (noise trend at 09:45: +0.39 -> +0.48R and +1.19 -> +1.01R). No calendar needed.
Variants from now on: nwin=3 (as the bot).

**b169 PASSED (main session, 23 Dec; analysis/BATCH169_PREREG.md, batch169.json): a QuantLab ticket of at most 2.5x equity.** Net a year, full / half: the bot today $3,252 / $1,434 and $4,283 / $1,475; at most 4x $3,736 / $1,483 and
$4,826 / $1,525; 3x $3,999 / $1,538 and $5,078 / $1,537; **2.5x $4,087 / $1,561 and $5,295 / $1,545** (+21% / +19% on the score, a third fewer accounts lost, 22 of 22 stress cells better, +12 to +29%); 2x and 1.5x a little more money but
5 to 10 points slower to funded. The same limit on every rule's ticket is worse. Why: QuantLab takes the first and biggest position of the day (4-6x), earns the least per unit of risk (2010-20 +24R in 714 tickets) and squeezes the noise trend out of
the 8x cap. DIAGNOSTIC, not a candidate there: no QuantLab at all $5,278 / $1,731 and $5,881 / $1,503, but 7-13 points slower -> b182.

**b181, a software check (main session, 23 Dec; analysis/BATCH181_PREREG.md, replay.py, replay_*.json): the live bot's own order code replayed over 2,417 days.** prop/rules.py's reconcile / core_out / core_sync / close_rules against a fake broker,
minute by minute, beside the simulator: same decision on 99.3 to 100% of 4,994 official trades for every rule, daily results correlate 0.993 in both eras, no ticket ever left open overnight, the core there once at every close. The bot does
slightly better than the simulator says (182.5 against 161.8R, 326.7 against 313.3R), nearly all of it QuantLab's own exits, which are better one minute later (+0.03 to +0.05R, that cell misses the 0.02R bar). Run it again after every change to
prop/rules.py: variant 'rp' with dumptr=1, workflow batch181.

**b182 = THE BIGGEST FIND SO FAR, and it is no trading idea (main session, 23 Dec; analysis/BATCH182_PREREG.md, batch182.json): the bot's own account guards, as they really are.** Two more differences between prop/bot.py guard() and
batch106.campaign(), now options there: tguard (the bot closes everything and stops for good under 91.5% of the start; the firm's floor is 90%, and the simulator always traded on to it) and cl (the day's limit runs from the higher of balance and
equity, so a core loss carried from earlier days already uses up part of it: over 1% on 4-10% of the days). Net a year, full / half, 3-year model:
- as simulated so far $3,252 / $1,434 and $4,283 / $1,475; **the bot as it really is $2,345 / $1,042 and $2,760 / $983**; own stop at 90.4% $2,828 / $1,261 and $3,725 / $1,296; **no own stop $3,051 / $1,333 and $3,983 / $1,381** (+29% / +43% on the
  bot today, a third fewer accounts lost). The pre-set rule picks "no own stop": giving up at -8.5% loses the account just as surely as the firm's -10%. Confirmation: b184. Then for Dru.
- QuantLab again on that ground (no own stop), against the bot with full QuantLab: at most 2.5x +15 / +18%, none at all +42 / +33%, only in the steps +36 / +20%. NOT PASSED by the letter: each misses the speed line (funded within 3 months 5.1 points
  lower at half edge, 5 allowed) or does not beat the smaller change by 5% in both eras -> b183 with bigger tickets.
**REFERENCE FROM NOW ON: campaign option cl=1 always, tguard=.085 for the bot as it is until the guard is changed.**

**b184 HELD (main session, 23 Dec; analysis/BATCH184_PREREG.md, batch184.json): trying to break b182's guard result.** No own total stop beats the stop at 91.5% in 22 of 22 stress cells (+24 to +45%); the curve climbs at every step from 91.5% to 90%
(+5 / +13%, +10 / +19%, +16 / +28%, +24 / +37%, +30 / +43%) at full and half edge in both eras; the same with the smaller QuantLab tickets. Speed to funded does not change, only how often the account is thrown away (12.8 -> 9.2 and 13.7 -> 9.3 accounts in
3 years). Diagnostics: a day stop at 3.5% is no better, 4.5% a little better (+3 / +6%) but too close to the firm's 5% for a check once a minute: not a candidate. WAITS FOR DRU: prop/bot.py GUARD_TOTAL 0.915 -> 0.90.

**b183 PASSED, pick "no QuantLab, 1.3% per ticket in the steps, 0.9% once funded" (main session, 23 Dec; analysis/BATCH183_PREREG.md, batch183.json): which rules deserve a place, and at what size.** With the guard fixed and the carried core loss counted,
net a year full / half: full QuantLab at 0.9 / 0.7 $3,051 / $1,333 and $3,983 / $1,381; QuantLab at most 2.5x +15 / +18% (with 1.1% tickets +18 / +21%); QuantLab only in the steps +36 / +20%; **none, 1.3 / 0.9% $4,911 / $1,704 and $6,087 / $1,609
(+51 / +44%)**, funded within 3 months 65 / 53% and 68 / 52% against 60 / 50% and 68 / 55%, a third fewer accounts lost. No-QuantLab at every size tried is +42 to +51% and +33 to +44% (a plateau); the bigger ticket only buys the speed back.
22 of 22 stress cells (+19 to +77%); with the noise trend at half its edge still +35 / +14%; with QuantLab 0.05R a ticket better than history +36 / +18%; diagnostic, the noise trend worth nothing at all: +12 / -11%. Also without the ATR band (noise trend +
expiry only): great in 2015-20, no better in 2021-26, 10-20 points slower: the ATR band stays.
Why QuantLab hurts although it has the biggest R total in 2021-26: a ticket almost every day with the narrowest stop, on the same side as the noise trend 96% of the time - it doubles the bet, not the edge - and it takes the room under the 8x cap first.
**CLOSED on these eras: rule set and ticket sizes. The next evidence is live.**

**b185 NOT CONFIRMED BY ONE LINE (main session, 23 Dec; analysis/BATCH185_PREREG.md, batch185.json): the whole recipe (no QuantLab, 1.3 / 0.9%, no own total stop) with every real-life detail on** (new campaign options halt = the core is out for a day after
a day stop, idle = 2 trading days lost after every passed step and lost account). Net a year full / half: the bot today $2,355 / $1,016 and $2,850 / $1,044, the recipe $4,818 / $1,654 and $5,717 / $1,487 (+92% / +85% on the score), accounts lost in 3 years
11 -> 6 and 12 -> 6 (half edge 15 -> 10, 18 -> 12). But funded within 3 months at half edge in 2021-26 falls from 54.5 to 46.9%: 7.6 points, 5 allowed (the other three cells +5.5, +3.9, -3.8). The two details themselves cost at most 7% and hardly touch today's
setup. The funded habits stand with the new setup too: vol brake 1.5%, first payout in full then 4% left in; leaving 8% in is +3 / +5%, taking everything out -14 / -13%. -> b186 re-reads the five arms that qualified in b183.

**b180 FAILED (main session, 23 Dec; analysis/BATCH180_PREREG.md, batch180.json): funded size by account level and by the room above the loss floor.** 17 ways to shrink the funded size as the account is scaled up (^-0.25, ^-0.5) or as it nears the floor,
at 1 / 1.15 / 1.3x today's size. None earns 5% more over 3 years in 2015-20 (best 1.15x with ^-0.25: -1.3% / +3.8%). A hard shrink costs 15-35%; shrinking near the floor costs the poor-luck tenth. Over 5 years the mild shrink is worth +3 to +7% and +13 to +19%
(the account grows further), so it is worth one new look on the day the account reaches $10K, not before. No other shapes on these eras.

**b187 (main session, 23 Dec; analysis/BATCH187_PREREG.md, batch187.json): the two leaks that are left.** On both new setups, both eras. (a) Core losses carried overnight eat the next day's room (the firm counts from the higher of balance and equity).
Closing the core at 15:56 and buying it straight back whenever its open loss is over 1% of the start (about 22 days a year) earns +6 / +8% and +9 / +13% on the score and 1-3 points more funded within 3 months; over 0.5% +10 / +8% and +13 / +15%, nearly all
there is to win. WORTH A QUESTION TO THE5ERS' SUPPORT, nothing else before their answer: they ban closing and reopening the same idea across days to inflate profitable days; this books a loss, which does the opposite. (b) Buying the core back the morning
after a day stop instead of at 15:56: +1.6 to +2.9%, under the 3% bar, not built.

**b186 PASSED, the arm for Dru (main session, 23 Dec; analysis/BATCH186_PREREG.md, batch186.json): QuantLab at most 2.5x equity in the steps and off once funded, every ticket 1.1% in the steps and 0.9% once funded ("q25>q0 11/9").** b183's five qualified arms
re-read with every real-life detail on. Net a year full / half, 3 years, lost accounts replaced: the bot today $2,355 / $1,016 and $2,850 / $1,044; only the guard moved to 90% $2,980 / $1,303 and $4,024 / $1,401 (+27 / +39% on the score); **guard and this arm
$4,556 / $1,635 and $5,160 / $1,513 (+84 / +71%)**. Accounts lost 11.1 -> 6.8 and 11.9 -> 6.4 (half edge 15.0 -> 10.2, 17.7 -> 10.8); funded within 3 months 59 / 48 -> 63 / 50% and 68 / 55 -> 67 / 52%. 22 of 22 stress cells better than the guard fix alone (+15 to
+67%); noise trend at half its edge +31 / 0%; QuantLab 0.05R better +31 / +3%. Weak spot, diagnostic: if the noise trend earned nothing at all, +11 / -22%. No QuantLab at all earns a little more but misses the speed line again.
Replay of the changed bot code (branch ql-max, not live) over 2,417 days: same decision on 99.2-100% of the tickets, daily correlation 0.992-0.993, both stages.
WAITS FOR DRU (two changes, he can take one): (1) prop/bot.py GUARD_TOTAL 0.915 -> 0.90; (2) prop/rules.py QL_EXPO_MAX 2.5 / 2.5 / 0 with SIZES K 0.011 / 0.011 / 0.009. Ready with tests on the branch ql-max. Push only after ~21:10 UK (the rules job picks its code up at 13:00 UK).

**Gemini ideas (23 Dec, 15:45 UTC):** one new email (15:41 UTC, "b186 PASSED on branch ql-max") - a recap of b155-b187, no new idea; nothing to run.

**Lab ideas considered (23 Dec, 15:45 UTC; ref = the bot as it is, expoall=8 / cl=1 / tguard=.085; no batch running, both slots free; b186's two changes wait for Dru):**
- The core gives way under the 8x cap (trim the core for the hours a noise-trend ticket would otherwise be shrunk, instead of shrinking the ticket): in effect a higher cap for the tickets, which b165 already
  measured (10x +4 / +7%), and b186's arm goes at the same squeeze by limiting QuantLab; it also adds a core round trip per ticket. Close variant; not run.
- Smaller rule tickets on days when a carried core loss has already used part of the day's room: the same leak as b187 (a), tackled by sizing down after losses - the drawdown-brake family (b94, b108, b135, b180) has failed
  every time; not run.
- At the -4% day stop close only the rule tickets and keep the core (no day out of the market): the core could then carry the account through the firm's 5% limit after the bot has given up the day, and b187 (b) shows how little
  the missed core time is worth (+1.6 to +2.9% for getting it back the next morning, under its 3% bar); not run.
- Keep a spare Step 1 account bought in advance, so no days are lost after a breach: a purchase decision, not a bot rule, and b185 found the lost days and the core's day out after a day stop together cost at most 7%; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. Rule set and ticket sizes are closed on these eras (b183), and Dru's yes or no on b186 decides the reference the next batch must beat.

**A look, not a test (23 Dec, Dru asked for the results since 1 November; analysis/nov_look.py, nov_look.json).** One path from 2 Nov to 22 Dec, all real-life details on: the bot today and the stop fix are the same here (Step 1 passed 10 Nov, Step 2 on 23 Nov, one payout, +$402 after fees); b186's recipe passed Step 1 on 10 Nov, lost the account on 30 Nov and is at $5,406 in Step 1 of a second one (-$90). Over 15 start days (2-20 Nov) b186's recipe lost an account every time, today's bot 9 times (funded the other 6). QuantLab made 15.9R of the rules' 23.7R in these weeks, and three days (5 Nov, 9 Nov, 17 Dec) made nearly all of the profit. 35 days decide nothing against eleven years and nothing is picked from this, but it goes to Dru together with the question.

**Leak finder (main session, 23 Dec 16:42 UTC, a look, 0 trials; analysis/leaks.py, leaks_<era>.json; Dru: "keep looking deep find what its missing").** What it says, both eras:
- AN UNRELATED EXTRA LEG IS NOT WHAT IS MISSING. A made-up leg with no correlation at all, 0.3% a day of swing: Sharpe 0.5 costs money (0 to -11%), Sharpe 1.0 is about 0 (-6 to +11%), only Sharpe 1.5 pays (+5 to +22% full, -2 to +8% half). At 0.6% a day the same.
  The main engine is so hot that a leg must be as strong as the noise trend to matter. So gold hours, crypto hours, FX patterns, baskets of weak edges: closed without a test, whatever the market.
- THE NOISE TREND IS LOCKED OUT ON ITS BEST DAYS: refused because two tickets are open 21 / 38 times at +0.80 / +0.65R each, for lack of room under the cap (QuantLab fills it) 24 / 63 times at +0.77 / +0.60R; its average signal is +0.30 / +0.26R. -> b189.
- Any number of tickets instead of two: +2 to +5% (the firm's bulk-trading rule: not worth it). Trading Fed days: -1 to -2%. Waiting for profitable days: 2-3% of step days, no leak.
- Lost accounts lose on QuantLab most (-3.9 to -4.9 of the -9.5 points on today's bot), then the core (-1.5 to -2.3); on b186's recipe on the core and the noise trend. The rules lose on the three least directional fifths of the days (-0.4 to -0.8R a day) and earn it all on the top
  two (+0.4 to +0.5R and +2.1 to +2.4R).

**b188 FAILED, and it corrects the simulator (main session, 23 Dec; analysis/BATCH188_PREREG.md, batch188.json): the day stop as it really works.** The live bot looks at its equity once a minute; every simulation since b86 closed the day at the first touch of -4%, at -4.3%, with the
Tokyo leg's worst point added on top of the New York session. Walked minute by minute (new per-minute records, option dg in batch106):
- The bot's real stop is much kinder than the simulated one: today's sizes +6 / +10% on the score, b186's recipe +14 / +18%. Almost no account is lost between two looks (0 to 2 per 100 stops), against ticks the price never ran past -4.9% (139 stops, average fill -4.61% at a 4.6% stop).
- A stop on the broker's server (4.0 to 4.7%) is no better than the look once a minute: -2 to +2%. The earlier "+3 / +6% at 4.5%" (b182) and the leak finder's +7 to +15% were the harsh touch, not a leak. Day stop closed: it stays at 4%, once a minute.
- FROM NOW ON the reference is dg=('poll', .04, .0005). Net a year full / half: the bot today (own total stop 8.5%) $2,493 / $1,090 and $3,184 / $1,206; stop fix only $3,159 / $1,408 and $4,542 / $1,589; b186's recipe $5,134 / $1,841 and $6,585 / $1,748. b186's gain over the stop fix
  is as large as before (+53 / +36% on the score).
- The 2 Nov - 22 Dec look is WRONG in nov_look.json (harsh stop). Walked minute by minute: from 2 November today's bot +$409 and funded, b186's recipe +$165 and funded (it did not lose the account on 30 November); over 15 start days today's bot 8 funded, no account lost, the recipe 6 funded, 9 lost.

**b190 NOTHING (main session, 23 Dec; analysis/BATCH190_PREREG.md, batch190.json): can the big days be told beforehand?** Thirteen numbers known at 09:35 (VXN against its median, VIX / VIX3M, 5-day VIX change, yesterday's range / body / move, overnight range, gap, first five minutes, 20-day efficiency,
5 / 60-day volatility, the rules' own R over 5 and 20 days) against the day's R of noise trend + ATR band + expiry, in 2011-15, 2015-20 and 2021-26. None is real (needed p 0.01 and 0.05 and one sign in all three). Nearest: yesterday's body / range (less after a strongly directional day: -0.25 p 0.05, -0.20 p 0.08,
-0.09) and the rules' R over 5 days (less after a good week: -0.25 p 0.05, -0.15, -0.12). QuantLab: nothing either. Closed: no size tilts on the rules by the state of the day before, volatility, gap or recent results. Also: these rules made nothing in 2011-15 (-0.02R a day); the edge is from 2015 on.

**b189 FAILED (main session, 23 Dec; analysis/BATCH189_PREREG.md, batch189.json): the noise trend always gets its place.** A weaker same-side ticket (QuantLab first) is closed when a noise-trend signal finds no slot (h1), no room under the cap (h2), or always (h3). On b186's recipe +0.9 to +1.4 / +0.4 to +1.1%
(bar +3%); on today's sizes h2 +1 to +3 / -7%, h3 0 to +3 / -21%. Why: the QuantLab tickets still open at that moment are winners (+2.2R ahead on average) with +0.5 to +0.7R still to come, about what the noise-trend ticket would earn in their place. First come, first served stays; no other hand-over, priority or slot rules.
**b192 FAILED, b193 FAILED THE OTHER WAY (main session, 23 Dec; batch192.json, batch193.json): is a noise-trend signal worth more while QuantLab's ticket is still open on the same side?** b192: yes on NQ (+0.66 / +0.21R, +0.63 / +0.06R) and ES (+0.38 / +0.06R, +0.32 / +0.04R), no on YM and RTY: pooled p 0.25, failed.
b193, reopened once on 1,018 signals never split before (days when QuantLab's ticket was too dear to trade): open -0.11R (275), not open +0.13R (743), p 0.99 - the opposite. On all NQ days of 2015-20 together there is no difference. It was selection. Closed for good, with b157: no split or size of the noise trend by QuantLab's
direction, ticket or result.

**CORRECTION (main session, 23 Dec 18:25 UTC; a look, 0 trials; analysis/leaks2.py, leaks2.json): AN UNRELATED LEG IS WORTH A LOT AFTER ALL.** The leak finder's first conclusion was the simulator's error, not the market's. Every campaign since b122 added the extra leg's worst moment to the worst moment of the New York session
(for a Tokyo leg that is over ten hours earlier) and stopped at the first touch. On the corrected day (b188, dgt) a made-up leg on b186's recipe is worth, net $ a year full / half edge, 2015-20 and 2021-26:
- no correlation, 0.3% a day of swing: Sharpe 0.5 +7 / +5%, +5 / +7%; Sharpe 1.0 +17 / +10%, +17 / +14%. At 0.6% a day: Sharpe 0.5 +6 / +4%, +9 / +15%; Sharpe 1.0 +28 / +15%, +31 / +27%. (The half-edge column halves the leg's Sharpe too.)
- correlation -0.2 / -0.4 to the rules' day: another +5 / +10 points. A leg with no edge at all but correlation -0.4 is about free.
So these verdicts were reached on a tilted table and are OPEN again, main session only: the Tokyo leg's size (b129, b152, b164), a EURUSD leg (b143), pre-fix USDJPY (b153), DAX (b145), and any leg refused for "survival" since b122. The 3-hourly lab: do not touch them, the main session has b190-b199.

**b194 FAILED, nothing to change (main session, 23 Dec; analysis/BATCH194_PREREG.md, batch194.json): how much always-on Nasdaq b186's recipe needs, on the corrected day.** Today's core (1.00x in the steps, 0.75x once funded) stays the best in 2015-20; less core costs 6 to 35% there. In 2021-26 0.75 / 0.50 (+13%) and 0.50 / 0.50 (+11%) do better,
with 1 to 2 fewer accounts lost, but the ranking era decides and the bar was "within 3% of the best" (0.75 / 0.50 is 6% behind in 2015-20, bad-luck tenth 8% lower). No core at all: -35 / -10%. Bigger tickets in place of the core (1.3 / 1.1%): -22 to -34 / -8 to +1%. So the core earns its place in both halves of the plan. Closed: no other core sizes.

**b191 = b186'S RECIPE STANDS ON THE CORRECTED DAY, and one thing the live bot lacks (main session, 23 Dec; analysis/BATCH191_PREREG.md, batch191.json).** Net a year full / half, 2015-20 and 2021-26: the bot today $2,493 / $1,090 and $3,184 / $1,206; stop fix only $3,191 / $1,425 and $4,634 / $1,623;
b186's recipe $5,171 / $1,864 and $6,654 / $1,775: +52 / +35% on the score, better in 22 of 22 stress cells (+24 to +74%), also with the noise trend at half its edge (+35 / +9%); with no noise trend at all +16 / -15%. 1 to 2.6 fewer accounts bought in 3 years.
- No other size or set replaces it: thirteen neighbours (0.9 to 1.5% in the steps, 0.7 to 1.1% funded, no QuantLab at all, full QuantLab in the steps) all within -5 / +2% of it. A plateau. Sizes closed.
- THE FUNDED LOCK IS WORTH +17 / +13% (score +17 / +12%): the simulator closes everything the minute a funded account's total profit reaches the +10% scale-up; prop/rules.py does that only in the steps. Every funded result since b131 assumed it. Built and tested on branch funded-lock (175 tests), waits for Dru's OK; needed before
  the account is funded, does nothing before.
- Booking a core loss over 1% at 15:56 (b187's idea, needs The5ers' yes): only +5 / +1% left on the corrected day. Dropped, no question to their support.

**Gemini ideas not run (23 Dec, 18:45 UTC; 18:06 UTC email "live quantlab +2.35R win & nov_look"):** no ideas offered - a recap of today's live QuantLab win, the 15:45 UTC lab run and nov_look. (It repeats nov_look's November figures for b186's recipe, which b188 has since corrected.)

**Lab ideas considered (23 Dec, 18:45 UTC; ref = b186's recipe on the corrected day, b191; b195 / b196, b197 and b198 (main session) running = no free slot; b190-b199 are the main session's, lab numbers are 170-179):**
- The Step target as an order on the broker's server (bank a touch of +10% / +5% that comes back inside the minute; the bot looks once a minute): the same question b188 answered for the day stop, where the server and the look once a minute
  came out within -2 to +2%; it would also have to be re-priced at every ticket change and held back until 3 profitable days are booked; not run.
- QuantLab in Step 1 only, off from Step 2 on (Step 2 has half the distance to go, and speed is what QuantLab buys): sits between b186's recipe and "no QuantLab at all", and b191 has every such neighbour within -5 / +2% of the recipe, so the +5% bar is
  out of reach; rule set and sizes are closed (b183, b191); not run.
- Target reached but fewer than 3 profitable days booked: only the smallest tickets until the days are there, so the target is not given back: the leak finder puts the whole wait at 2-3% of step days ("no leak"), and it is the coast-near-target family
  (b108, b135, 20 Dec 18:45); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. The results of b195-b198 are the main session's to judge and log.

**b197 FAILED, a plateau as written down beforehand (main session, 23 Dec; analysis/BATCH197_PREREG.md, batch197.json): the settings around b186's recipe on the corrected day** (score against the recipe, 2015-20 / 2021-26). Step 2 at 1.0x / 1.2x: -1 / -1%, -1 / -2%. No lock-in, x0.5: +1 / 0%, +1 / +1%. Cap on open
notional 10x / 12x: +4 / 0%, +5 / 0% (on today's sizes +6 / +7%, +8 / +7%: QuantLab fills the cap there; the recipe does not need it). Funded brake off / 2.0 / 1.2%: -11 / -7%, +1 / +2%, -5 / +1%. Ticket size by VXN 0.5-2 / 0.7-1.3 / off: -4 / +1%, +1 / -2%, -12 / -9%. Shrinking towards the floor: -8 / 0%. Closed for good, all of them.
- The owner's habit, read only: nothing out until the scale-up +6 / +8%; every payout in full -15 / -16%, both against "first payout in full, then leave 4%". Same order as b158 / b161.

**b195 FAILED TWO OF ITS PRE-SET LINES, and is the most money on the table (main session, 23 Dec; analysis/BATCH195_PREREG.md, batch195.json): the Tokyo leg bigger, on the corrected day.** Score against 1.0% a trade, 2015-20 / 2021-26: on today's sizes with the stop fix 1.5% +10 / +6%, 2.0% +19 / +14%, 2.5% +23 / +15%, 3.0% +29 / +25%;
on b186's recipe +4 / +14%, +12 / +25%, +16 / +32%, +16 / +34%. Funded within 3 months 2 to 6 points more, bad-luck tenth 11 to 35% better, half edge better everywhere. So b129 / b152 / b164 refused it because of the simulator. Fails: accounts bought +0.3 to +1.1 in 3 years (0.2 allowed; $45 each, already in the money) and, on the recipe,
at 1.5x cost (1.5 pips) 2.0% is 3% behind 1.0% at normal cost in 2015-20. Not to be recommended before real fills: the cost decides it (0.4 pip commission + 0.0 spread measured, slippage not yet; first order 25 or 30 Dec). Gate, set now: after the first 6 real Tokyo trades, average all-in cost at most 0.8 pip and none missed
-> 2.0% goes to Dru as a question, with both failed lines named.

**b196 = ONE PASS: THE EURO'S MORNING (main session, 23 Dec; analysis/BATCH196_PREREG.md, flows7_summary.json, batch195.json).** Short EURUSD 02:00 -> 08:00 New York every weekday (Breedon & Ranaldo 2013), 0.7 pip, 0.67% of the account per ATR14 (1.2x equity, 0.25% of swing a day). Own record +23.9 / +33.1 / +15.0R in 2010-14 / 2015-20 / 2021-26
(Sharpe 0.82 / 0.93 / 0.43; every year from 2012 to 2024 but 2020 positive, 2025 -3.1, 2026 +1.7). Campaign score +10 / +7% on today's sizes with the stop fix, +8 / +2% on b186's recipe; twice the size +20 / +9% and +11 / +7%; 22 of 22 and 20 of 22 stress cells; no more accounts, faster, better bad luck. Small, and the best of 12 series b143 looked at. -> b199 tries to break it.
- Gold 19:00 -> 08:20 New York at The5ers' real 1.7 bp: -25.8 / +0.6 / +26.6R: a bull market, not a pattern. Closed. - Nasdaq 01:00 -> 04:00 after a down day at 0.75 bp: +5.0 / -4.5 / +4.8R. Closed.

**b198 FAILED (main session, 23 Dec; analysis/BATCH198_PREREG.md, batch198.json): a ticket's size by its own rule's edge.** More on the noise trend (1.3 / 1.1, 1.5 / 1.3%): +1 / 0, +2 / +1%. ATR band at half next to it: +6 / 0%, +6 / -3%; ATR band at half alone +5 / -4%; no ATR band +15 / -14%. The ATR band costs in 2015-20 what it earns in 2021-26. Equal tickets stay. Closed.

**b199 = THE EURO'S MORNING IS BROKEN, b196's pass is withdrawn (main session, 23 Dec; analysis/BATCH199_PREREG.md, flows8.py, flows8_summary.json, batch199.json).** The arithmetic was right (a second program: 4,173 of 4,173 days the same), the pattern is not solid: two of five price tests fail.
- At times the bot may really use (02:03 -> 07:57, clear of the news minutes) 33.1R becomes 19.2R in 2015-20 (58%, 80% needed) and 15.0R becomes 12.6R in 2021-26, Sharpe 0.37.
- Only 8 of 12 neighbours hold: since 2021 everything it earns comes between 07:30 and 08:00 (out at 07:00 -5.7R, 07:30 -7.4R, 08:00 +15.0R, 08:10 +4.8R, 08:20 +1.4R). Mondays and Thursdays earn nothing.
- The paper's wider version does not carry it: GBPUSD +2.6 / +25.5 / -2.8R, USDJPY -19.6 / -3.8 / +4.2R; the three together -1.4 / +13.6 / +4.7R.
- Campaigns at the live times: +3 / +4% on today's sizes with the stop fix, +2 / +2% on b186's recipe; double and triple size no better or worse. Next to a 2.0% Tokyo leg 0 to +2%.
Closed: no other hours, pairs or stops for the dollar's day. So of all the second earners tried on the corrected day only the Tokyo leg itself is worth more money (b195), and that waits for real fills.
Numbers 200-209 are the main session's too; the 3-hourly lab keeps 170-179.

**A look, not a test (main session, 23 Dec 19:52 UTC; analysis/now_look.py, now_look.json): the real account carried on from today's state** (equity $5,171.55, 2 of 3 profitable days, no replacement if it is lost). This very account gets funded, full / half edge, 2015-20 and 2021-26: the bot today 59 / 48% and 59 / 45%; stop fix 65 / 54% and 64 / 50%;
b186's recipe 70 / 58% and 72 / 54%; with the Tokyo leg at 2.0% on top 71 / 57% and 72 / 56%. A fresh account: 47 / 36% and 46 / 34% today, 59 / 46% and 62 / 43% with the recipe. Of the funded accounts about one in ten is still alive at the end of the two years: the yearly money figures rest on replacements.

**WHERE IT STANDS (23 Dec 19:55 UTC).** Waiting for Dru's yes or no, all on branch next-bot (187 tests): own total stop at the firm's floor (b182 / b184 / b191), QuantLab at most 2.5x and off once funded with 1.1 / 0.9% tickets (b186 / b191), everything closed at +10% once funded (b131 / b191). Waiting for real fills: the Tokyo leg at 2.0% (b195, gate above).

**Gemini ideas (23 Dec, 21:45 UTC):** no new "ARGON LAB IDEAS" email since 18:06 UTC (already handled) - nothing to run.

**Lab ideas considered (23 Dec, 21:45 UTC; ref = b186's recipe on the corrected day, b191; no batch running, both slots free; the lab keeps 170-179):**
- Noise-trend ticket on the S&P only on days the Nasdaq gives no signal by 14:55 (extra days instead of the same bet twice, which is what sank nt_es): a slice of b147's nt_es, whose S&P signals fell on
  the Nasdaq's days, so few trades are left to add; b148 also closed every further ticket variant of this rule on these eras; not run.
- Bigger tickets in the steps when the account is within 1.5% of the loss floor (a lost account costs only $45, so a nearly dead one is a cheap option): the opposite of b197's shrinking, but it is the pressing
  family rejected at 12:45 today, and sizing up to gamble a dying account is the size change The5ers' rules ban; rule breach, not run.
- Core out while a LONG rule ticket is open, as it already is during shorts (no doubled long, more room under the 8x cap): close variant of "the core gives way under the 8x cap" (15:45 today, b165 / b186
  already ease that squeeze), and it adds a core round trip per ticket; not run.
- No Tokyo leg on 25 December and around New Year (importers' fix flow runs, but the rest of the market is shut): one or two days a year, no power to test, same reason as the Christmas-week skip of 17 Dec; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged (b195-b199 are already logged by the main session).

**Gemini ideas not run (24 Dec, 00:45 UTC; 00:42 UTC email "b199 closed EURUSD, next-bot ready"):** no ideas offered - a recap of b195-b199, now_look and the 21:45 UTC lab run.

**Lab ideas considered (24 Dec, 00:45 UTC; ref = b186's recipe on the corrected day, b191; no batch running, both slots free; the lab keeps 170-179):**
- The whole core out from 13:55 to 15:56 on Fed announcement days (today only the extra pre-FOMC leg is sold; the drift is earned before the statement, the swing comes after it): ~8 afternoons a year, no power to
  reach the +5% bar, and b57 already looked at that afternoon; not run.
- Core sized by the Nasdaq's own recent swing instead of VXN (the bot pays for real moves, not the option premium): the vol-managed core family (b9, b110's other VXN anchors, LOG 6 Dec), and b194 closed the core's size; not run.
- ATR band only on days the noise trend has no ticket (b198: the band costs in 2015-20 what it earns in 2021-26, so keep it only where it adds a day): a slice picked from results already seen on both eras, and slot,
  priority and rule-set changes are closed (b183, b189, b198); not run.
- Replacement accounts bought at $10K instead of $5K once the first payout is banked: a purchase decision, not a bot rule; all risk is a % of the account, so it scales the dollars and not the odds of being funded; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged.

**Nightly lab (24 Dec, 01:15 UTC; queue empty, #1 is a "none tonight" note):** five own candidates weighed against the
Gemini filters, none survived - quarterly hedged-equity collar reset (needs options data before 2021, SPX not NQ, close to b18);
pre-FOMC drift on the b76 world indices (long-equity stack on the live pre-FOMC days, lesson 3; b76 lost); long ZN / short NQ
into Jackson Hole (one event a year, no loser); NQ-ES duration pair after ZN sell-offs (pairs family b8 / b40, ZN-to-NQ
lead-lag killed 19 Dec); aggregate earnings-surprise core timing (Kothari-Lewellen-Warner 2006 against it, core tilt).
No batch dispatched; count stays about 364.

**Gemini ideas not run (24 Dec, 03:45 UTC; 03:35 UTC email "none this pass"):** no ideas offered - a recap of the 00:45 UTC lab run and the 01:15 UTC nightly lab.

**Lab ideas considered (24 Dec, 03:45 UTC; ref = b186's recipe on the corrected day, b191; no batch running, both slots free; the lab keeps 170-179):**
- Core at half size over the nights the biggest Nasdaq companies report (Apple, Microsoft, Nvidia...; the index gap is known to be coming): the mega-cap earnings freeze (b25) and the mega-cap reaction trade are already
  rejected, stocks tend to be paid for holding over earnings, and b194 closed the core's size; not run.
- Core stays out overnight after a Nasdaq short ticket closes in profit (a falling day may carry on into the night): a slice of "core out for the rest of the day after a short" (b111, refused again 17 Dec), and the
  after-a-down-day tilts lost (b9, b59); not run.
- No new rule tickets around the 13:00 New York 10- and 30-year Treasury auction results (a jump in yields moves the Nasdaq): ~24 days a year, only a few tickets start in those minutes, and b168 found nothing to gain in
  moving the news windows; not run.
- One noise-trend signal filled half on the Nasdaq and half on the S&P (same risk, spread over two indices): uses both of the two allowed tickets for one bet, so it locks out other rules (the leak finder's costliest
  refusals), and the two move ~0.9 together, so there is little to spread; close to b147's nt_es; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged.

**Gemini ideas not run (24 Dec, 06:45 UTC; 06:30 UTC email "none this pass"):** no ideas offered - a recap of the 03:45 UTC lab run.

**Lab ideas considered (24 Dec, 06:45 UTC; ref = b186's recipe on the corrected day, b191; no batch running, both slots free; the lab keeps 170-179):**
- Gold around the London afternoon fix (15:00 London; Caminschi & Heaney 2014): what they found is a move once the old telephone fix was under way, not a direction known beforehand, and that fix was replaced
  by an electronic auction in March 2015, before the ranking era starts; a few bp at best against 1.7 bp of cost; not run.
- Nikkei long after a weak Tokyo morning (the Bank of Japan used to buy index funds in the afternoon on such days): the forced buyer ended the programme in March 2024, so there is nothing left to trade live; not run.
- USDCAD in oil's direction after the weekly US oil stocks report: a second-hand copy of b124, where oil itself had no edge after the same report (+0.3R / -3.6R); not run.
- Nasdaq morning trade on VIX settlement Wednesdays (options trading at the open moves the VIX settlement, Griffin & Shams 2018): the paper is about the VIX, not the index's direction, so there is no side to take;
  12 mornings a year; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged.

**Gemini ideas not run (24 Dec, 09:45 UTC; 09:20 UTC email "none this pass"):** no ideas offered - a recap of the 06:45 UTC lab run.

**Lab ideas considered (24 Dec, 09:45 UTC; ref = b186's recipe on the corrected day, b191; no batch running, both slots free; the lab keeps 170-179):**
- Core held half in the S&P instead of all in the Nasdaq (a calmer index, so fewer accounts lost to a tech-only fall): a repeat - the 30% and 50% S&P blends were already tested and made less money everywhere, and the
  funded-only version was refused too; not run.
- Dollar/yuan around China's 09:15 Beijing daily rate fixing: the central bank sets it by a formula and its own judgement, so there is no direction known beforehand, and the formula was changed in August 2015 and 2017, right at
  the start of the ranking era; not run.
- Nikkei long into the end-March and end-September ex-dividend days (index funds buy futures to stand in for dividends not yet paid out): a real forced buyer, but two trades a year, ~11 in the whole ranking era: no power
  to reach the +5% bar; not run.
- Sterling after Bank of England decisions, in the direction of the first move: ~8 to 12 days a year, the same follow-the-announcement idea that lost on Fed days (b57, b64), and we hold no release calendar for it; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged.

**Gemini ideas (24 Dec, 12:45 UTC):** no new "ARGON LAB IDEAS" email since 09:20 UTC (already handled) - nothing to run.

**Lab ideas considered (24 Dec, 12:45 UTC; ref = b186's recipe on the corrected day, b191; the main session's b205 is running, one slot free; the lab keeps 170-179):**
- An S&P QuantLab ticket on mornings when only the S&P opens outside its own night range (b204 found the pattern on the S&P too): a direct extension of the test running now in b205, and b204 has already shown the S&P result
  for all years, so no unseen years are left to confirm it on; b147's nt_es also showed how little a second index adds; not run. b205 comes first.
- Core bigger from 09:35 to the close on mornings that open above the night's high: sizes the core by a signal whose results on both eras are already known, and the core's size is closed (b194); not run.
- Stops moved just past round index levels, where other traders' stops pile up (Osler 2003, on currencies): our history is Nasdaq futures, which trade away from the index price the bot sees at the broker, so the round numbers
  in the test would not be the live ones; not testable with our data, not run.
- Tokyo leg skipped when the broker's spread is wide at entry: we have no history of the broker's spreads at that hour, so any limit would be a guess; the real fills b195 waits for are what can answer it; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. b200-b204 have finished and are the main session's to judge and log, as is b205.

**QuantLab taken apart (main session, 24 Dec; Dru: "look heavy in what to adjust cus ik its a good strategy we js needa find what to change"; analysis/ql_look.py, results ql_look*_*.json): six looks at every QuantLab trade, the first five on the Nasdaq 2010-2020 only.**
The rebuild gives the original 15,510 trades but for 7, all on US half-day holidays. What the looks showed (bp = net at a constant size, 1.3 bp a round trip):
- Where it leaks (2015-20): 23% of the trades are stopped inside 2 minutes and 46% inside 15 (-780R); the 13% still open after 11:00 make +701R; 47% of trades that reach +1R end losing.
- The quick stop-outs are real losses, not wicks: out only on a one-minute close is no better, no stop before 09:40 is worse. In on a break of the opening candle's own end (the classic opening-range entry) instead of at 09:35: worse in both halves (-0.4 / -0.8 against +0.4 / +0.9 bp) - the losers it avoids are paid back by the later price.
- The other side of the noise area at 10:00, 10:30 or 11:00, the size of the overnight range: nothing stable. The noise trend and the ATR band do NOT care whether the open or their own signal is past the night's or yesterday's range (the sign flips between halves): that is QuantLab's alone.
- (b28, often quoted here as "every stop rule tried", tested stops on the ACCOUNT's drawdown. Trade stops were tested in October's Q06-Q23 and now here.)
**b200 (BATCH200_PREREG.md, batch200.json): five changed QuantLabs on unseen years (2021-26) and the S&P 500; one went on.** Wide stop with a proper trail (A, B) and hold to the close (D, E) looked best on 2010-20 and fail on 2021-26 (Sharpe .69 to .83 against .93 for today's rule). C, only when the opening candle points the trade's way and closes at least 0.05 of a day's range from its average:
1.01 against .93, S&P 500 .16 against -.27, a third fewer trades for the same total.
**b201 NOTHING QUALIFIES (BATCH201_PREREG.md, batch201.json): C in the account.** On b186's recipe it adds nothing (-3 / +2% on the score with the ticket at 2.5x; -14 / 0% if QuantLab stays on once funded); no QuantLab at all is +2 / +1%. On today's sizes with the stop fix it is +24 / +16% but 4 points slower to funded at half edge (bar 3). The size limit already does this job.
**b202 FAILED (BATCH202_PREREG.md, batch202.json): on strong mornings, let the monthly re-pick also choose looser exits.** .64 against .93 on 2021-26. Looser exits are closed.
**b203 FAILED, narrowly (BATCH203_PREREG.md, batch203.json): only when the opening candle is at least as big as normal.** 0.93 against 0.58 over all years on the Nasdaq and 1.04 against .93 in 2021-26, but the S&P 500 is behind C (.13 / .16) and only 3 of 5 neighbours held. The S&P's opening candle on the other side: -0.6 bp there, -2.1 on the S&P's own trades (t -2.9); a filter on it alone was b10.
**b204 PASSED STEP 1 (BATCH204_PREREG.md, batch204.json): QuantLab only when its opening candle (09:30-09:35) closes beyond the OVERNIGHT high (long) or low (short), 18:00 to 09:29.** One trade in five (266 of 1,359 in 2021-26, about 45 a year; 671 of 3,823 in all) makes 72% of the money since 2021 and 85% since 2010: +4.7 / +4.4 / +6.2 / +11.9 bp a trade in
2010-15 / 2015-20 / 2021-23 / 2024-26 against -0.5 / +0.3 / +1.8 / +0.5 for the trades that open inside the night. 2021-26 Sharpe 1.21 against .93; S&P 500 +3.9 / +1.2 / +7.7 / +5.5 bp, .61 against -.27; five of five neighbours. Yesterday's range instead of the night's fails on 2021-26.
Tried to break it (look 6): better than the rest in 8 of 8 market-periods; days shuffled within each year give such a gap in 0.5% (Nasdaq) and 0.3% (S&P 500) of draws on 2021-26; the further past the night the better (over 0.10 of a day's range +20.5 bp, t 3.0); without its best five trades still +4.5 bp; at double cost +7.8. In R, on tickets the bot would take: +0.42 against +0.16 in 2021-26,
+0.25 against +0.10 in 2015-20, so the rest is weak, not worthless. (b204's "today" holds 48 trades on US holidays the bot does not trade; without them today's rule is near 1.0, still behind.)
Live side, on branch ql-night, NOT live: the same check on the broker's own one-minute bars gives the simulator's answer on 3,913 of 3,914 days since 2010 (night_parity.txt), and the broker's bars agree with the futures on 42 of the last 43 sessions (night_check.json).
Look 7 (2010-2020): on those breakout days QuantLab's own stop (0.10 of a day's range) and average exit already sit at the top of a plateau of 70 stop-and-exit pairs (and 12 earlier closing times); wider, looser or longer is no better. Its stop and exits are right. What is wrong is the four days in five it should not trade.
**b205 NOTHING QUALIFIES (BATCH205_PREREG.md, batch205.json): breakout days only, in the account.** Net a year, full / half edge, 2015-20 and 2021-26: the bot today $2,493 / $1,090 and $3,253 / $1,219; the bot today with only this filter $3,987 / $1,340 and $5,203 / $1,353 (+49 / +47% on the score, but funded within 3 months 44% against 56% at half edge in 2021-26);
b186's recipe $5,171 / $1,864 and $6,670 / $1,789; the recipe with breakout days only $5,361 / $1,837 and $6,735 / $1,742 (+2 / 0%, 4 to 7 points slower to funded in 2021-26); kept on once funded -3 to -13% and +3 to +7%. No QuantLab at all +2 / +1%. So the filter and the recipe's size limit are two cures for the same thing - QuantLab's many weak
trades taking the room of better ones - and do not add up: on breakout days the noise trend catches the same move. Look 8: in 2021-26 it also trades QuantLab's way on 166 of the 266 breakout days, and QuantLab's whole profit there comes from those (+4,147 bp; the 85 days without a noise-trend trade -1,472);
the noise trend itself makes +0.54R on them against +0.20R when the open stayed inside the night (2015-20: +0.43 against +0.32). The recipe stays the pick: same money, faster to funded, tested on 22 of 22 stress cells. Hint, not a result: the range since 04:00 instead of 18:00, with QuantLab kept on once funded (at most 4x), is
+19% on 2021-26 and -3% on 2015-20; to be watched on live trades, not re-tested on these years. QuantLab filters, stops and exits are closed.

**b206 PASSED, the new pick for Dru instead of b186's recipe (main session, 24 Dec; analysis/BATCH206_PREREG.md, batch206.json): the two cures for QuantLab, judged for ONE account.** b205 left them level over three years with lost accounts replaced. Asked now: from where the real account stands ($5,183, 2 of 3 profitable days), not replaced, over the next two years. Thirteen arms.
Pick C 0.9/0.7: QuantLab only when the open breaks out of the overnight range, at most 2.5x equity in the steps and off once funded, tickets as live today (0.9 / 0.7%), no own total stop, funded lock. Expected money from this one account, full / half edge, 2015-20 and 2021-26: **$4,855 / $1,319 and $6,227 / $1,120**, the recipe $4,064 / $1,134 and $5,129 / $894, the bot today $1,156 / $420 and
$1,364 / $407. Gets funded: 79 / 64 and 81 / 61%, the recipe 71 / 59 and 72 / 56%, today 60 / 48 and 59 / 47%. +19 / +22% on the recipe, 22 of 22 stress cells better (worst +15%), noise trend at half its edge +29 / +33%, the three neighbours of the filter +15 to +26%. Funded within three months 1 to 2 points lower at half edge (line -2), 0 to +2 at full. Over three years with
replacement -1% in both eras: level. The same filter at 0.9/0.9, 1.1/0.7 and 1.1/0.9 passes too (+11 / +15, +12 / +18, +5 / +11%). QuantLab kept on once funded (E, D) fails on 2015-20. The recipe's own QuantLab at 0.9/0.7 is +10 / +9% but misses the speed line and the long run.
Read: for an account that will not be replaced, smaller tickets earn more, because it stays alive (still funded after a year 17 / 5 and 24 / 4% against 10 / 2 and 12 / 1%). The pick sits at the small end of the grid; smaller tickets in the steps are ruled out by speed, a funded ticket under 0.7% is worth a test before the account is funded.
Live side of b206: branch ql-night (NOT live, waits for Dru). Its real order code replayed minute by minute over both eras (replay_*_night_*.json): the same decision as the simulator on 99.5 to 100% of the trades of every rule, in the steps and once funded, QuantLab 100%; total 288.3R against 288.4R and 192.3R against 187.2R; nothing left open overnight.
One path since 2 November (nov_look3.json, a look): both steps passed on 13 and 24 November; no start day since then loses the account, against 10 of 35 for the bot as it is.


**Look 9 (main session, 24 Dec; Dru 14:37: "keep looking harder i want it to be better"; ql_look9_*.json).** Nasdaq 2010-2020: a LATER break of the night (first five-minute close past its end after 09:35, on days the opening candle stayed inside) earns nothing (-0.8 / -1.0 bp, 10:00-10:30 even -3.4 / -3.2); a second try on breakout days after QuantLab was stopped earns nothing solid. Only the
opening candle counts. Closed both. S&P 500, unseen before: the noise trend makes its money on days when the S&P's own open broke the night its way (+0.08 / +0.57 / +0.37 / +0.64R a trade in 2010-15 / 2015-20 / 2021-23 / 2024-26, against -0.16 / -0.16 / +0.03 / -0.07 on all others) -> b208.
**b209 FAILED (main session, 24 Dec; analysis/BATCH209_PREREG.md, xfer2.py, batch209.json): QuantLab on opens that break out of the night, on eleven other markets** (DAX, FTSE, Nikkei, ASX, Hang Seng, gold, silver, oil, EURUSD, GBPUSD, USDJPY; Dukascopy 2010-26). Together -0.007 of a day's range a trade after costs (t -1.6 by day); no market passes. Nearest: gold +4.3 / +4.1 bp a trade in
2015-20 / 2021-26 (222 trades, t 1.9, 2.6 needed; 2010-15 -2.9). DAX +5.1 / -2.1, FTSE +1.4 / -1.7, the rest negative. Read only: the Dow's breakout days beat its other days in all three periods (+4.6 / +2.5 / +0.1 against -1.6 / -0.9 / -0.8), the Russell's in one of two. Like b149: the edge belongs to the big US indices in the US session. No other markets, opens or nights.
**b207 FAILED, nothing kept (main session, 24 Dec; analysis/BATCH207_PREREG.md, batch207.json): every setting around b206's pick, one at a time, for ONE account.** Twenty-nine changes: tickets, core, Step 2, lock-in, swing brake, cap, tickets by VXN, shrinking towards the floor. The pick stands on a plateau: tickets 0.8% in the steps +1.5 / +1.0% (2015-20 / 2021-26), 1.0% -3.4 / -1.5; funded tickets
0.4 / 0.5 / 0.6% -17 / -13, -8 / -2, -2 / 0; core 0.5 to 1.25 in the steps between -2 and +9 but slower; brakes, cap and VXN within 2%. So a funded ticket under 0.7% does not pay (open point of b206, closed). Closest: shrinking every size as the account nears its floor, +4.6 / +17.7% (still alive a year after funding 42 / 68% against 17 / 24%), but 4 to 6 points slower to funded and
-17 / -12% over three years with replacement; only once funded +3.3 / +12.9%, -9.5 / -5.5% over three years, a little less at half edge in 2015-20. To be asked again on the day the account is funded. Read only, a habit of the owner and not a bot setting: taking nothing out until the +10% scale-up is worth +8.5 / +12.3% for one account and +4.4 / +7.1% over three years; leaving 4% in from the first payout +3.1 / +4.9%.
**b208 FAILED (main session, 24 Dec; analysis/BATCH208_PREREG.md, batch208.json): should the other rules know that the open broke the night?** Noise trend x1.5 on breakout days +0.1 / +7.6% for one account and +4.6 / +12.5% over three years; x2 -0.4 / +12.6%; also smaller on the other days -1.0 / +17.3%. ATR band only on breakout days +20 / -28%: it earned on the other days in 2021-26 and lost there in
2015-20. An extra S&P 500 noise-trend ticket on the S&P's own breakout days +0.5 / -2.5%. Nearest: noise trend x1.5 on breakout days with the ATR band at half size on the others, +10.6 / +8.6% for one account and +6.9 / +10.7% over three years, all four money lines up, but 2.2 points less often funded and 2.4 points slower at half edge in 2021-26 (lines -0.5 and -2). No second stage was run.
**Look 10 (main session, 24 Dec; ql_look10_lockbox2010_NQ.json, Nasdaq 2010-2020 only)**: fifteen splits of the noise trend's and the ATR band's trades by what is known at 09:35. The size of the opening candle and the gap tell nothing stable. Which half of the overnight range the open stood in does: towards it +0.05 / +0.33R (noise trend, 2010-15 / 2015-20) and -0.02 / +0.08R (ATR band), against it
-0.16 / +0.08R and -0.11 / -0.07R -> b210.

**Gemini ideas not run (24 Dec, 15:45 UTC; 12:49 and 15:33 UTC emails, both "none this pass"):** no ideas offered - recaps of the 09:45 and 12:45 UTC lab runs and of b206.
**Lab ideas considered (24 Dec, 15:45 UTC; ref = b206's pick; the main session's b210 and b211 are running = no free slot; the lab keeps 170-179):**
- Two accounts, each with half of the bot (one the core and the Tokyo leg, the other the rule tickets), so that one bad day does not hit both: unlike the twin accounts refused before, the two would differ, but each half alone has less edge
  to reach +10% and +5% with, the fee is paid twice, and how many accounts to buy is Dru's decision, not a bot rule; not run.
- The night's high and low for QuantLab taken from five-minute closes instead of the extreme ticks, so that one thin-hours spike does not move the line: a variant of b204's filter, whose neighbours are already known on both eras, and QuantLab filters are closed (b205); not run.
- The night counted from London's open in the few weeks when Europe and the US change their clocks on different dates: about four weeks a year, and the breakout comes one day in five, so some four trades a year - no power to test; also a QuantLab filter; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged (b207-b209 are already logged); b210 and b211 are the main session's to judge and log.
**b210 PASSED STEP 1, FAILED BY ONE NEIGHBOUR IN THE ACCOUNT (main session, 24 Dec; analysis/BATCH210_PREREG.md, batch210.json, batch210_step1_*.json): tickets against the side of the night the market opened on.** On data never split this way the noise trend against the half of the overnight range the opening candle closed in made -0.12R a trade on the Nasdaq in 2021-26 (204 trades), towards it +0.37R (547): 0.50R apart, t 4.0;
2010-15 -0.16 / +0.04, 2015-20 +0.08 / +0.35; the S&P 500 in three of four periods. The ATR band's split is weak in 2021-26 (+0.04 / +0.08). In the account, against b206's pick: both rules at half size against the side +12.0 / +13.0%, every line met, 22 of 22 stress cells (+9 to +21%), but with the range since 04:00 instead of 18:00 -1.1% in 2015-20: not passed.
ATR band never against the side +23 / -27%; neither rule +25 / +1%. No arm asked about the noise trend alone -> b214.
**Look 11 (main session, 24 Dec; ql_look11_lockbox2010_NQ.json, Nasdaq 2010-2020 only)**: twenty splits by what is true at the moment the noise trend or the ATR band gets in. Past the night's end, past yesterday's range, time of day, the S&P 500 moving along, which of the two leads: nothing stable. Entries already past the last 20 sessions' high or low were worse for both rules in both periods -> b212.
**b212 FAILED at step 1 (main session, 24 Dec; analysis/BATCH212_PREREG.md, batch212.json): tickets at a new 20-day extreme.** The unseen Nasdaq years say the opposite: 2021-26 noise trend +0.45R past it against +0.20R inside, ATR band +0.14 against +0.05R, all of it from longs at new highs in 2024-26 (+0.78R). On the S&P 500 the noise trend was worse past it in 3 of 4 periods. A change of regime, not a rule.
Closed for 5 to 40 sessions, both rules; nothing was run in the account.
**b211 FAILED BY A HAIR in its best arm (main session, 24 Dec; analysis/BATCH211_PREREG.md, batch211.json): size with the cushion** (everything x 1 + s x (equity / start - 1) / 10%, between x0.25 and x1.5; Grossman and Zhou 1993). In the STEPS it does not help: slope 0.5 / 0.75 -2 to +3% for one account, 2 to 8 points slower, -5 to -11% over three years. Only bigger above the start, never smaller below: -1 to +2%.
Slope 1.0 everywhere keeps 70 / 90% of the funded accounts alive for a year (17 / 24% now) but costs a quarter over three years. ONCE FUNDED ONLY, slope 0.5: +5.3 / +15.3% for one account (2015-20 / 2021-26), alive after a year 26 / 44%, -0.8 / +3.9% over three years: every line met but "no edge lower", missed by $0.2 on $1,319 -> asked again on fresh random draws in b213. Slope 0.75 once funded +9.7 / +17.7%,
but -4.7 / -1.7% over three years. Read only: the Tokyo leg at 2.0% on b206's pick +7.9 / +22.7% for one account and +15.5 / +20.2% over three years, funded sooner; its gate (six real fills, b195) stays.
**b213 PASSED (main session, 24 Dec; analysis/BATCH213_PREREG.md, batch213.json): once funded, size with the cushion, slope 0.5** (core, tickets and Tokyo leg x 1 + 0.5 x (equity / level start - 1) / 10%, between x0.25 and x1.5). Asked again on two random draws not used before, under four payout habits: one-account money +5.5 to +7.6% (2015-20) and +14.0 to +15.2% (2021-26), half edge -0.9 to +3.9%,
three years with replacement -1.5 to +1.7% and +4.2 to +6.1%; still funded a year later 26 / 45% of the paths against 17 / 24%. 22 of 22 stress cells ahead with the habit assumed so far and with the best one. Slope 0.75 fails (half edge -3%, three years -5% in 2015-20). For the day the account is funded; WAITS FOR DRU.
The owner's habit, his parents' choice: 8% left in, or nothing out until the +10% scale-up, beats "first payout in full, then 4%" by +8 / +11% for one account at both edges and by +4 / +7% over three years; 4% from the first payout +3 / +4%. With slope 0.5 and nothing out until the scale-up one account is worth $5,659 / $1,402 and $8,198 / $1,291 against $4,799 / $1,293 and $6,326 / $1,109.
**b214 NOT PASSED BY ONE CHECK, the strongest near miss (main session, 24 Dec; analysis/BATCH214_PREREG.md, batch214_trades.json, batch214.json): the noise trend only with the night's side** (no ticket pointing away from the half of the overnight range, 18:00 to 09:29, in which the opening candle closed). The trades, Nasdaq 2021-26: +0.37R with it, -0.12R against it, chance 0.0002 by shuffling; without the best ten trades +0.24 / -0.13;
double cost +0.33 / -0.16; longs and shorts alike; the right way round in every year from 2018 to 2026. Dow and Russell together +0.08R apart (chance 13%). In the account, against b206's pick for one account: +6.5 / +41.6% (2015-20 / 2021-26), over three years +3.6 / +23.9%, funded 81 / 68 and 86 / 66% (79 / 64, 81 / 61), every line met, 21 of 22 stress cells (worst -0.7%),
noise trend at half its edge +27 / +84%; the line at 40% / 60% of the range +4 / +24 and +1 / +33%. BUT with the range since 04:00 -16.3% in 2015-20 (+27.8% in 2021-26). A quarter / half size against the side +7 / +33 and +7 / +22%, the same check -10 and -6%. With the noise trend x1.25 on breakout days +9 / +49%. So: NOT PASSED.
**Look 12 (side_look.json)**: 2021-26 the split holds for all 15 ways to measure the night (+0.34 to +0.49R, t 2.7 to 3.9). 2015-20 it holds for the full night (+0.28R; since 20:00 +0.20) and is gone for ranges from 00:00 to 05:00 on (-0.02 to +0.10). Where the two definitions disagree the full night was right (+0.43R against -0.16R, S&P 500 +0.13 / -0.39).
**b216 HOLDS BY THE LETTER, WEAKLY (analysis/BATCH216_PREREG.md, batch216.json): does the day itself follow the night's side?** On all 3,904 days the Nasdaq moves 0.021 of a day's range that way after 09:35 (t 2.2, three of four periods; S&P 500 +0.015, t 1.6; Dow +0.013, Russell -0.012), mostly after opens outside the night (+0.064, t 2.9; S&P +0.086, t 3.2). But the pre-market's side does as well (+0.0215), and where they disagree neither wins:
the explanation from look 12 is not backed by it. By the plan the rule goes to Dru as an OPTION with its failed check named, not as a pass. Its live code is on branch nt-night, switched off (prop/rules.py NT_NIGHT None); replayed over both eras the same decision as the simulator on 99.5 to 100% of the trades (replay_*_side_*.json), the night's side itself the same on 3,911 of 3,914 days, broker against futures 42 of 43 sessions.
**b215, today's finds together for the account as it stands (main session, 24 Dec; analysis/BATCH215_PREREG.md, batch215.json; from $5,192.20 with 2 of 3 profitable days, two years, not replaced; full / half edge, 2015-20 and 2021-26).** The bot now $1,170 / $426 and $1,377 / $410, gets funded 60 / 49 and 60 / 47%. b206's pick $4,872 / $1,328 and $6,307 / $1,120, 79 / 64 and 81 / 62%.
**With the funded cushion of b213 (both parts passed) $5,228 / $1,329 and $7,368 / $1,160, still funded a year later 26 / 9 and 44 / 8% against 17 / 5 and 24 / 4%: THIS IS WHAT WAITS FOR DRU** (branch nt-night). With the noise trend's night-side option on top $5,788 / $1,566 and $10,028 / $1,441, funded 81 / 68 and 86 / 66%, every line met and 22 of 22 stress cells (+4 to +62%); it cannot pass because
the option missed a check in b214, so it is offered, not recommended. Read only, on top of all: nothing taken out until the +10% scale-up $6,301 / $1,692 and $10,994 / $1,633; also the Tokyo leg at 2.0% $7,490 / $1,915 and $13,428 / $1,804 (its gate of six real fills stays).
One path since 2 November (nov_look4.json, a look): the version that waits passes both steps on 13 and 24 November and loses the account from 0 of 35 start days, with the option 2 of 35, the bot as it is 10 of 35.

**Gemini ideas not run (24 Dec, 18:45 UTC; 18:21 UTC email "none this pass"):** no ideas offered - a recap of b206, b210-b216 and the 15:45 UTC lab run.

**Lab ideas considered (24 Dec, 18:45 UTC; ref = b206's pick, plus b213's funded cushion; no batch running, both slots free; the lab keeps 170-179):**
- The noise trend's 14-day average of normal moves counted without Fed days and US half days (one wild afternoon widens the band for the next 14 sessions, a half day leaves the afternoon short of data): a sound clean-up, but it moves one or two of 14
  days, b146 found all 14 neighbouring settings positive (a plateau), and b147 / b148 closed variants of this rule on these eras; not run.
- Core out over the last hour and the close on the days the Nasdaq-100 itself is reweighted (third Friday of March, June, September and December; index funds must trade at that close): the flow is in single stocks, buys against sells, so there is no
  known direction for the index, and it is four days a year - no power to reach the +5% bar; not run.
- Short EURUSD around the European Central Bank's daily 14:15 Frankfurt reference rate (firms settle invoices at it): the same fix-flow family as b125 / b128, where every fix but Tokyo on Gotobi days lost to its cost, and
  we have no source for which side the firms are on; not run.
- The funded cushion of b213 counted from closed balance instead of equity, so that a swing in the open core does not change the next ticket's size: a close variant of a rule that passed hours ago on the same years and waits for Dru; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged (b210-b216 are already logged by the main session).

**Gemini ideas not run (24 Dec, 21:45 UTC; 21:15 UTC email "none this pass"):** no ideas offered - a recap of the live core trade of 24 Dec and the 18:45 UTC lab run.

**Lab ideas considered (24 Dec, 21:45 UTC; ref = b206's pick, plus b213's funded cushion; no batch running, both slots free; the lab keeps 170-179):**
- Long USDJPY into the Tokyo fix on the first trading days of a month (Japanese savers' monthly fund plans buy foreign funds then): the larger tax-free savings scheme behind this flow only began in January 2024, so the ranking years cannot show it,
  and on ordinary fix days the other side of the leg has already been measured as a loser (-26.7R in 2015-20); not run.
- Core smaller on Sunday night when Bitcoin fell hard over the weekend (it trades while the Nasdaq is shut, so it may show bad news first): Bitcoin as a gauge for the core is closed (b67, worked in one era only, "no BTC as sizing"), and by the time
  the bot can trade, the Nasdaq has reopened with the news in its price; not run.
- Noise-trend ticket only when 10-year Treasury futures moved overnight in a way that backs it (yields drive the Nasdaq on some mornings): our Treasury prices for both eras are daily bars, so the state at 09:35 cannot be rebuilt; not testable
  with our data, not run.
- The three profitable days collected first with small tickets, before the full step sizes start: slows every account down, and b206's near neighbours already show that smaller tickets in the steps fail on speed; the leak finder found no leak in
  the wait for those days; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No finished batch was waiting to be judged (b210-b216 are already logged by the main session).
**b218 FAILED (main session, 24 Dec; analysis/BATCH218_PREREG.md, batch218.json): dealer gamma and our trend trades.** SqueezeMetrics' free S&P 500 gamma series covers 2011-26, so the question b18 could only ask since 2021 was asked in every era: gamma of the evening before in the lower or upper half of its year. Noise trend +0.07 / +0.13R, +0.29 / +0.27R, +0.27 / +0.21R (2012-15, 2015-20, 2021-26; pooled t 0.15);
days with gamma below zero +0.11R (170) against +0.25R; ATR band +0.04 / +0.01R, QuantLab's breakouts +0.42 / +0.71R; S&P 500 +0.08 / -0.05R (t 1.5). Read only, the same split by dark-pool buying (DIX), VVIX, SKEW, VIX9D / VIX and Cboe's implied correlation: nothing either. Closed: option-market data as a filter or a size for our rules.

**Gemini ideas not run (25 Dec, 00:45 UTC; 00:14 UTC email "none this pass"):** no ideas offered - a recap of the 21:45 UTC lab run and of the live account.

**Lab ideas considered (25 Dec, 00:45 UTC; ref = b206's pick, plus b213's funded cushion; no batch running, both slots free; the lab keeps 170-179; read first: the plans of the main session's b217 and b219-b225):**
- Fade the weekend gap on Sunday evening (thin first minutes may overreact to weekend news; b217's search starts at 18:30 New York, so the gap itself was never asked): the edge, if any, sits in the first minutes after the reopening, exactly when
  spreads are widest, and we have no spread history for them, so the cost would be a guess; after a gap up it would also be a short against the bot's own long core; not run.
- Buy dollars late in the New York day since US shares settle one day faster (foreign buyers have had less time to find their dollars since May 2024): the change came in May 2024, so the ranking years cannot show it at all; not testable by our
  method, not run.
- Core a quarter bigger the day after the Nasdaq fell more than 2% (whoever buys into a forced sell-off is paid for it; Nagel 2012): it presses right after losses, close to the account's floor, and core size by market state is what b222 and b224 have
  just asked from other sides; the paper is about single shares, not the index; not run.
- Noise-trend ticket on whichever of the Nasdaq and the S&P 500 has broken its band by more: a slice of b147's S&P ticket and of the half-and-half split refused before; the two trade the same side on most days, so it mostly swaps one bet for its
  twin; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. The main session's b220-b225 have finished and are its own to judge and log, as are b217 and b219.

**b217 FAILED (main session, 24 Dec; analysis/BATCH217_PREREG.md, map24.py, map24.json): the whole 24-hour day on 27 markets at the account's real costs** (22 currency pairs and metals, oils, 10 indices; Dukascopy 2010-26; New York and Tokyo clocks, 15-minute grid; time of day by kind of day, follow or fade the last move). 866,948 cells looked at on 2010-20, 34 distinct ones pass (t 3.0 and both halves), 20 went on to 2021-26: ONE holds (Nasdaq,
fade a big overnight move 06:15-07:15 New York, t 3.6 -> 2.0), about what luck gives. The best of all, short EURUSD 04:00-08:00 New York, t 4.5 -> 1.5 (b196 / b199 again). All twenty together Sharpe 0.49 since 2021, 0.26 since 2024 (0.7 needed). Closed: no hour of the day pays on any market we can trade, also not at 0.4 bp.
**b218 is above. b219 FAILED (24 Dec; BATCH219_PREREG.md, map24x.py, map24x.json): does one market tell where another goes next?** 391,568 leader-follower cells, one passes 2010-20 (AUDJPY's last hour -> S&P 500 to the close, t 4.3) and is nothing since (t 0.6). Closed.
**b220 HELD (24 Dec; BATCH220_PREREG.md, batch220.json): the account on the real calendar.** Every number told to Dru comes from history cut in 21-day blocks and reshuffled. Walked in the true order from each of 1,814 start days instead, the version that waits (b206 + b213) takes $5,825 / $1,289 (2015-20, full / half edge) and $8,272 / $884 (2021-26) out of one account in two years, reshuffled $5,228 / $1,329 and $7,369 / $1,160; gets funded
81 / 63% and 87 / 68% (79 / 64, 81 / 62); ahead of the bot now in all four cells. Inside the middle 90% of 100 made-up eras everywhere. But it is uneven: of 83 accounts started in the autumn of 2015 one was funded; 2018 starts were funded 82% of the time and then earned $567.
**b221 = THE BEST SIZES, SOLVED (24-25 Dec; BATCH221_PREREG.md, dpbest.c, batch221.json).** (1) A second program for the account, written apart (days one by one, minute by minute, C), agrees with the simulator: money 94 to 95% of it in all four cells, share funded 71.5 against 73.6, 55.7 / 57.5, 74.6 / 74.7, 57.1 / 57.1. (2) Solved backwards (dynamic programming) the best core and ticket size in every state of ONE account over THREE years is about HALF of the
waiting version's: core 0.5x, tickets 0.45% in the steps and 0.35 to 0.5% funded, smaller near the floor, bigger with a cushion. Worth 2.1 / 2.5 times as much at three quarters of the edge, funded 86 to 90% against 64 to 66%. (3) In the full simulator over TWO years the same tables FAIL (money -29 / -46% on unseen years, 3 months to funded -18 to -25 points), but get funded 95 / 78 and 99 / 81% of the time and 94 / 77 and 99 / 85% of the funded accounts are still
alive when the two years are over (26 / 9 and 44 / 8% with today's waiting sizes). So the two-year yardstick rewards burning the account -> b225. ("funded_survive_12m_pct" in one-account runs means alive at the end of the run.)
**b222 NOT PASSED (24-25 Dec; BATCH222_PREREG.md, batch222.json): the core steps out of the day when the morning opens low.** After an opening candle in the lower half of the night's range the Nasdaq and the S&P 500 made about nothing from 09:35 to 15:55 in 2010-20 (+0.4 / -3.5 and +0.5 / +0.4 bp) against +2.8 / +8.4 and +4.3 / +4.3 after one in the upper half (look 13). Core out 09:45 to 15:55 on those days: one account +3.6 / +5.3%, more funded accounts alive
at the end (34 against 26%, 55 against 44%), the same number of mornings drawn by lot -2.6 / -3.1%; but slower and less often funded in 2015-20 (-2.3 and -0.7 points; -2 / -0.5 allowed), line at 40% of the range -1.6% there. Out only below the whole night +4.9 / +0.1%. Out at 09:35 -2 / -2% (dearer). The gain is in the funded stage only.
**b223 FAILED (24 Dec; BATCH223_PREREG.md, btc_clock.py, batch223.json): Bitcoin and ether by the clock.** The published 22:00-24:00 UTC drift is +1.5 bp before costs in 2017-21 and +0.3 bp since (cost 7 bp); of 5,880 other cells none reaches t 3 in 2017-20. Closed.
**b224 FAILED, closed for good (25 Dec; BATCH224_PREREG.md, batch224.json): the core in a falling market.** Core at half below the Nasdaq's 200-day average +0.9 / +6.8% for one account, long run -2 / +1%; 150 days +1.4 / +8.2, 100 -0.8 / +6.3, 50 +2.6 / +5.6, 250 -2.2 / +5.1; no core below it -3 / +3%. It helps since 2021 and gives nothing in 2015-20.
**Looks 13 and 14 (24 Dec, 2010-20 only; look13.py, look14.py).** Waiting for the noise trend to go another 0.5 R its way before the ticket, or splitting it in two, is only level in the good years (Sharpe 1.43 -> 1.41 / 1.49) and better where the rule earns nothing (Nasdaq 2010-15, S&P 500): it saves costs on false starts. Not worth a batch. After +2 R nothing is left to add to.
**b225 = TWO DIFFERENT GAMES (25 Dec; BATCH225_PREREG.md, batch225.json): how big, when the account should last.** The averages told so far are carried by a few survivors: with the waiting sizes one account takes $5,132 / $1,342 (2015-20) and $7,448 / $1,113 (2021-26) in two years on average, but the MIDDLE account $1,306 / $141 and $4,013 / $136. Everything at 70%: average -18 / -20%, middle $2,911 / $367 and $4,654 / $379, funded 84 / 69 and 92 / 73% (78 / 64, 82 / 62) but in 3.0 / 4.4 and 2.7 / 4.0 months (2.0 / 2.9, 1.9 / 2.9),
alive after two years 53 / 24 and 81 / 33% (20 / 6, 37 / 5). Over three years the average is level (+5 / +3%), over five +63 / +57%. If lost accounts are always replaced for $45 the full sizes stay ahead even over five years (70%: -20 / -17%; over three -34 / -33%). Pre-set answers: A (funded sizes only at 0.7, 3-year money no lower) false by 4.5% in 2021-26; B (then smaller in the steps too) true. The choice is Dru's and his parents'.
**b226 (25 Dec; BATCH226_PREREG.md, dpstat.c, batch226.json): the best size in every state without a last day.** Accounts replaced: the best table is the upper limit (1.5x) nearly everywhere, +9% and +5 to +7% on unseen years in a world without the 8x cap -> b227. One account that must last: a table by state LOSES to one single factor on unseen years (-13 to -22%); the best factor is 0.85 for two years, 0.7 for three, 0.6 for five.
**Look 15 (25 Dec; look15.json), one account over two years, average / middle, full and half edge, 2015-20 and 2021-26:** the bot now $1,244 / 460 and $1,320 / 382, middle -$45 in all four cells (never paid out); waiting version $5,270 / 1,327 and $7,317 / 1,147, middle $1,741 / 143 and $3,298 / 125; at 85% $4,977 / 1,279 and $7,064 / 1,238, middle $2,110 / 182 and $4,966 / 179, funded 81 / 67 and 86 / 66%; at 70% $4,360 / 1,159 and $5,889 / 1,255, middle $3,009 / 367 and $4,592 / 368, funded 85 / 70 and 91 / 73%.
Branch nt-night has one number for it now (prop/bot.py SIZE_ALL, 1.0 = off; the exposure caps shrink with it).
**b227 FAILED, closed for good (25 Dec; BATCH227_PREREG.md, batch227.json): bigger still, if lost accounts are always bought again?** In the full simulator with the cap at the bigger tickets: everything x1.25 +9 / +3% a year over three years and +1 / -9% over five (2015-20 / 2021-26), x1.5 +17 / +5% and +6 / -12%, b226's table +14 / +2% and +2 / -17%, using 1.5 to 2.5 times as many accounts. The waiting sizes are the right ones for that game: over three years an average of $5,359 / $1,609 and $7,249 / $1,503 a year,
the middle outcome $11,792 / $3,521 and $17,001 / $3,273 in all, the unlucky tenth still +$4,240 / +$932 and +$5,662 / +$762, with 3.8 / 6.2 and 2.8 / 6.2 accounts of $45. Against one account that is not replaced (middle $1,756 / $143 and $3,973 / $130): buying the next account is worth more than any size rule. That is his parents' decision.
Numbers 228-239 are the main session's; the 3-hourly lab keeps 170-179.

**Gemini ideas (25 Dec, 03:45 UTC):** no new "ARGON LAB IDEAS" email since 00:14 UTC (already handled) - nothing to run.

**Lab ideas considered (25 Dec, 03:45 UTC; ref = b206's pick, plus b213's funded cushion; no batch running, both slots free; the lab keeps 170-179; read first: the plans of the main session's b228-b230):**
- A small dollar/yen short held next to the core overnight, as a cushion for days when shares fall (the yen often rises then): the leak finder does say an edgeless leg that moves against the rules costs about nothing, but this one starts below zero
  (US interest rates have been above Japan's, so a short pays the difference every night), and the yen as a safe haven was already turned down in the nightly lab (LOG, 6 Dec); not run.
- Core in whichever of the Nasdaq and the S&P 500 did better over the past 12 months: it can only differ from today's core while the S&P leads, and holding the S&P there is the S&P blend that made less money everywhere (b110, refused again 24 Dec);
  a trend signal on the core is closed as well (b38); not run.
- When a noise-trend ticket is stopped out within minutes, one ticket the other way (a failed breakout traps the late buyers): it is a fade, and every fade of a failed move here made about nothing or lost (b8, b41, b55); a second noise-trend trade
  a day also added nothing (b147); not run.
- With several funded accounts, payout days set a week apart, so that one bad week does not hit every account just after its cushion was taken out: a payout habit, not a bot rule; the accounts hold the same trades, so it only moves withdrawals by days,
  and buying and payout plans for several accounts are what the main session is working on now (b229, b230); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b228-b230 have finished and are the main session's to judge and log.

**b228 (main session, 25 Dec; BATCH228_PREREG.md, plan.c, planlib.py, batch228.json): can the waiting version cope with a 50K?** Dru wants to scale his funded accounts and buy a 50K one day. New simulator (C, several accounts on the same days, each under its own size's rules, minute by minute); it repeats batch106 exactly (160 single histories day by day, averages to the dollar). The5ers' High Stakes: 5% a day / 10% in all up to 40K and from 250K, 4% / 8% from 50K to 200K, payouts there capped at $3,000 / $4,000. **With nothing changed only 26 / 18 / 23 / 13% of 50K and 100K accounts get funded** (2015-20 full / half edge, 2021-26 full / half; a 5K 65 / 47 / 70 / 47): the bot's own 4% day stop IS the firm's limit. A 25K ($176) needs no change (same limits as the 5K). Everything x0.8 and the stops moved in: 62 / 43 / 66 / 43%. The setting with the most money (+29% / +8 / +15%) misses the 40% bar set beforehand (57 / 39 / 52 / 32) -> b230. Winter and Summer offers (3% a day): 8 to 17% as it is, 56 to 85% at x0.6.
On a 25K bought again when lost, everything x1.15 with no cushion makes +13% and +6 / +16%; on a 5K +8 / +22 and -5 / +18: not taken (b227 closed that door).
**b229 FOUND (BATCH229_PREREG.md, batch229.json): the way there is to let payouts buy the next account.** From today's 5K, over three years, all accounts trading the same days: average 7 to 8 times the 5K alone for 5K > 10K > 25K > 100K, ahead in all nine stress cells. (Its sizes for 50K and up are the money-first ones; b230's numbers are the ones to quote.)
**b230 FOUND (BATCH230_PREREG.md, batch230.json): settings for 50K to 200K that keep the bar, and the order.** Steps at 0.8, funded at the usual size, no cushion, nothing left in after a payout, own stop 3.2%, server stop 3.6%: funded 61 / 42 / 65 / 42%, money +28% (2015-20) and +18.5% (2021-26) against x0.8 everywhere; a 50K bought again when lost $19,078 / 8,228 and 20,888 / 7,092 a year, a 100K $31,356 / 14,870 and 34,577 / 13,094. Orders (next account only when payouts cover its price twice): most money for 5K > 5K > 10K > 25K > 100K, 8 times the 5K alone, all eleven stress cells passed.
**Look 16 (look16.json), the ladder that ends at the 50K he asked for: 5K > 10K > 25K > 50K.** Middle after one / two / three years: $3,984 / 40,752 / 88,666 and 299 / 7,316 / 24,197 (2015-20, full and half edge), 5,690 / 49,714 / 107,286 and 273 / 5,765 / 20,714 (2021-26); the 5K alone after three $12,258 / 3,691 and 17,110 / 3,413. The 50K is funded in the 11th to 18th month (middle), within a year in 51 / 21 / 58 / 19%. The bot as it runs today on the same ladder: $47,643 / 13,259 and 72,401 / 20,463, twice as many funded accounts lost. One payout in ten refused with the account: a bit over half. No edge at all: middle -$47 to +$120, unlucky tenth -$270 to -$384, all of it 5Ks bought again.
Branch **big-accounts** (nt-night plus: limits by account size, the firm's real ladder, 16 more tests; 235 of the bot's tests pass). NOT live. Still to build before a second account: one session for several accounts.
Numbers 231-239 are free for the main session; the 3-hourly lab keeps 170-179.

**Gemini ideas not run (25 Dec, 06:46 UTC; 03:55 and 06:29 UTC emails, both "none this pass"):** no ideas offered - recaps of b226-b230, look 16 and the 03:45 UTC lab run.

**Lab ideas considered (25 Dec, 06:46 UTC; ref = b206's pick, plus b213's funded cushion; the main session's b238 (opening overshoot) holds one slot, one free; the lab keeps 170-179; read first: the plans of the main session's b231-b238):**
- QuantLab's ticket five minutes later (09:40) on mornings when the half hour before the open pushed on in the night's direction (that push tends to give back until about 09:40, look 36): a slice of b238's own finding,
  already seen in both eras, so there are no unseen years left to judge it on, and b238's plan already asks how its ticket and QuantLab's fit together from 09:35; not run.
- The long core out from 09:28 to 09:40 on the mornings where that push was up: the same trade as b238's short ticket with the core's size on it, and b238's plan already takes the core out for shorts; not run.
- The closing ticket (b235) only, or bigger, on the days index funds must trade at the close (MSCI and Russell changes, quarterly S&P reweighting): a real forced buyer, but about ten days a year and mostly in single shares,
  so no power, and a slice of a ticket the main session is still building; not run.
- The core's daily resize kept out of the 15:50 to 16:00 minutes when the closing push goes against the order (wait until the push is over): the resize is a small part of the core, and trading costs on it are a thin slice
  (b115, the resize band refused 18 Dec); too small to measure in the account; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b231-b238 are the main session's to judge and log.

**Night session of 25 Dec (main session, 04:06 to 07:20 UTC; Dru 04:04: "work on the strategy more nd find a way to make it better ... in november to now asw as all time"). b231-b238 and looks 17-44; numbers 239-249 stay with the main session.**

**b231 = TWO OF EIGHT HOLD ON UNSEEN YEARS (BATCH231_PREREG.md, batch231_*.json): eight effects tied to the clock, picked on 2010-20, asked once of 2021-26.** HOLD: C1 the closing auction (the minute 15:50-15:51 New York, when the first closing imbalances come out, at least 1.5 x its usual size: with it to 16:00) +4.9 bp a trade before costs, t 4.1, 335 trades (S&P +4.0, Dow +2.1, Russell +3.4); D2 the big afternoon (the day at 13:45 at least 2.5 x its usual size: with it to 15:15) +11.5 bp, t 2.4, 107 (S&P +12.6, t 3.8). FAIL: M1, M2, N1, N2, P1, D1 (+3.4 bp, t 1.6).
**b232 ALL FIVE FAIL on unseen years** (L1 -1.9, D3 -6.3, E1 the 10:00 push faded +1.8 t 1.3, E2 -5.7, E3 the night after a closing push +9.7 t 1.6). **b234: E3 on six other stock markets, pooled t 0.9: CLOSED.** **b236 FAILED, closed: turning round after a midday false start,** four markets -0.04R, t -0.6.
**b233 NOT PASSED: C1 and D2 as tickets of the account at every stage** (funded share -1.9 points in 2015-20 at half edge). D2 is real and too small for the account; not again.
**b235 PASSED, for Dru to decide: THE CLOSING TICKET, ONCE FUNDED (BATCH235_PREREG.md, batch235.json).** The minute 15:50-15:51 at least its 20-day average size and at least 6.5 bp: with it from 15:51 to 16:00, stop 0.2 of a daily range, 0.7% at risk, at most 2.5x. Raw 2021-26 +3.8 bp, t 3.7, 456 trades, every year above 0. One account over two years +17.9 / +4.2% (2015-20, full / half edge) and +15.3 / +7.6% (2021-26), replaced accounts +12.5 / +2.5 and +13.7 / +5.4%, funded share unchanged, every stress cell ahead; with no edge at all -9.7 / -2.0%. In the steps as well: fails the funded line (-1.4 points).
**b237 PASSED: the same, as the bot can trade it** (one direction at a time, core out for shorts): +16.5 / +5.9 and +14.0 / +7.1%; at 2.0 bp and a minute late still ahead. On the CFD's own prices the same answer on 95 to 97% of days, +4.3 / +3.7 bp. Built on branch closing-ticket (OFF, 27 tests), waits for Dru's OK.
**b238 NOT PASSED BY ONE LINE (BATCH238_PREREG.md, batch238.json, batch238_markets.json): THE OPENING OVERSHOOT.** Look 35 went through all 229,507 pushes of the Nasdaq's day in both eras; 26 cells stand in both (luck: under one), ten of them this one: the half hour before the open pushing on in the night's direction gives back after the open. Against it 09:28 to 09:40: +7.7 bp, t 5.7 (2010-20, 492 trades), +8.0, t 3.5 (2021-26, 278), a plateau over every start, end and exit nearby, the same on the CFD's own prices (98 to 99% of days). DAX, Euro Stoxx, FTSE, Nikkei: all four above 0, together t 2.1.
In the account +16.8 / -4.0 and +21.3 / +8.5% (funded only), +18.5 / -8.0 and +23.8 / +7.4% (every stage): behind in one of four cells, the line was none below -1%. An option for Dru, not a pass.
**Looks (seen data, nothing decided by them):** 17-21 (S&P taken out of the tickets, NQ/ES ratio, a learned day model, 29 markets in play), 25 (after hours, reopening gap, half-hour habits), 26 (noise trend spread over 13 settings, votes, second signals): nothing. 29/30 boosted trees on 70 to 94 numbers every 5 to 15 minutes: information .02 to .04 at 30 minutes, Sharpe .1 to .2 after costs: closed. 31: the closing minute is 1st and 2nd of the day's 380 minutes, the next best is far behind. 38: pushes with the night 05:00 to 07:00 give back 1 to 5 bp: too small. 43: a night that fell at least its usual size is bought back 06:00 to 07:30 (+3 to +4 bp), 41 times a year: small, open.
- Costs corrected: the account pays 0.71 to 0.79 bp for the Nasdaq at EVERY hour measured (04:41 and 19:26 New York too); 2.0 bp for the night was too much. EURUSD, GBPUSD and USDJPY are quoted at 0.0 spread in all 22 samples between 08:00 and 15:05 and at 19:26 New York: about 0.4 bp all in (commission), not 0.65 to 0.9.

**Morning of 25 Dec (main session, 07:20 to 08:45 UK): the currency day. b239-b242, looks 37, 39-42, 44, 45.**
**Look 37 (26 markets, one-minute middles 2012-26):** hundreds of small habits per currency pair where luck leaves 0 to 4, nearly all of one kind: a push that ends at a set minute comes back. **39-41:** the four best known (09:55 Tokyo, 16:02 London, 15:00 and 16:00 New York; gold at 16:00 New York), a 5-minute push of at least twice its usual size, against it for 10 minutes: Sharpe 1.6 / 1.9 at the account's cost, unrelated to the Nasdaq day (.03). **42h (5,845 signals on another broker's ticks):** no first-moment bounce: filled one second late keeps 95%, two seconds 88% of the ten minutes; spreads do not open there. **44:** EURUSD short 06:30 to 08:00 New York is the closed family of b199; USDJPY after the fix on other than Gotobi days dead since 2021.
**The5ers' own page (updated 28 Jul 2026) forbids several trades opened at the same time ("bulk trading"): at most ONE currency ticket at a minute, no baskets.** Look 45: the one pair with the largest expected gain: Sharpe 1.7 / 1.7.
**b239 FAILED for the majors as baskets (BATCH239_PREREG.md, batch239_unseen.json):** the same four minutes in 2005-11, never looked at: +.05 bp a trade at today's cost, t .1. Twelve new pairs 2012-26 confirm all four before costs (+1.1 to +2.0 bp, t 15 to 19). Gold holds (+1.1 bp net, t 1.25) but is worth 1% a year at most.
**b240 = THE PICK OF THE NASDAQ PARTS, not a clean pass (BATCH240_PREREG.md, batch240.json): night side + closing ticket + opening ticket, as the bot can do them.** One account, two years, against the waiting version: +41 / +12% (2015-20, full / half edge) and +89 / +56% (2021-26), all six lines. Its flaws: the night side missed one check of b214, the opening ticket one line of b238 - and see b242 part B.
**b241 (BATCH241_PREREG.md, batch241.json): one currency ticket at my four minutes, in the account.** Every arm and every stress cell ahead (3x +42 / +26 and +28 / +18%; 6x +76 / +43 and +34 / +27% on top of b240). By its own plan weak evidence, since the minutes were picked with all years in view -> b242.
**b242 part A HOLDS (BATCH242_PREREG.md, walkmin.py, batch242_fx.json): A MACHINE PICKS THE MINUTES, EACH 1 JANUARY FROM THE FIVE YEARS BEFORE, and only the year after counts.** Thirteen pairs together, every minute of three clocks, |t| >= 5, at most eight minutes, 20 minutes apart; one ticket a minute among five pairs at the account's cost. Sharpe 2.6 / 1.9 / 2.0 (2010-Aug 2015 / Sep 2015-2020 / 2021-26), t 6.1 / 4.5 / 4.9, about 300 tickets a year at +0.8 to +1.1 bp each after costs = 270 / 260 bp a year at 1x; 16 of 17 years above 0; half a basis point dearer and all 14 other settings still above 0. Every minute it ever picked is "against the push".
**b242 part B FAILS: the same machine on the Nasdaq's own minutes** (294,516 cells, from the past only): +1.2 bp after costs, t 1.7; 2024-26 all below 0. It finds the opening overshoot by itself from 2017 on, and that pays +1.8 bp on average after the choice, but -9 / -14 / -19 bp in 2024 / 25 / 26; the closing push it only finds in 2024. The closing push had its own clean test (b231: picked on 2010-20, +4.9 bp, t 4.1 on unseen 2021-26); the opening overshoot was found with both eras in view, so it stands on thin ground and stays out for now.
**b242 part C (batch242.json): every arm keeps all six lines with those tickets,** one line short: at half a basis point more cost 3x is level in 2015-20 on top of b240 (-0.5%). So everything hangs on the real cost:
**THE ACCOUNT'S OWN PAST QUOTES (flowticks.py, read-only; the server keeps bid and ask ticks since 10 Jun 2025):** 321 of the machine's tickets: the same push on 100%, spread at the minute 0.13 bp in the middle; bought at the real ask and sold at the real bid, commission off: +0.75 bp filled at the minute, +0.71 one second late, +0.56 two seconds late (the test assumes 0.53). Look 46, another broker's ticks 2012-26 (4,680 tickets): one second late keeps 92 to 97%.
**b243 PASSED, for Dru to decide: THE CURRENCY TICKETS (BATCH243_PREREG.md, batch243_fx.json, batch243.json).** The same machine, 17 pairs to choose from at the account's measured costs: 511 / 435 / 395 bp a year at 1x (2010-Aug 2015 / Sep 2015-2020 / 2021-26), Sharpe 2.2 / 2.3 / 2.6, t 5.3 / 5.4 / 6.3, 16 of 17 years above 0; half a basis point dearer still 254 / 237 / 225; all 14 other settings above 0. In the account at 3x a ticket, on top of the waiting version: +43 / +19 and +63 / +40%, more often and faster funded, all six lines, also half a point dearer and at two thirds of the edge; the same on top of b240. On the account's own quotes since June 2025: 341 tickets, +0.84 bp each one second late (2025 -0.1, 2026 +1.6). 6x makes more and breaks two lines in 2015-20.
**Look 47 (the tickets turned over):** 58% up, middle +1.1 bp; every day cut at 15 bp leaves 339 of 446 bp a year (t 12); no single pair, year or day carries it; deepest hole 159 bp at 1x (4.8% of the account at 3x), longest 275 trading days; the result rises step by step with the expected gain (0.4 to 2.9 bp).
Built on branch **flow-tickets** (prop/flows.py, MODE off / watch / trade, starts at 1x; night jobs, 57 tests with the closing and opening tickets below it). NOT live, waits for Dru.


**Gemini ideas not run (25 Dec, 09:45 UTC):** no new email since 06:29 UTC; nothing to run.

**Lab ideas considered (25 Dec, 09:45 UTC; ref = b206's pick, plus b213's funded cushion; the main session's b244 (final mix, size of a currency ticket) holds one slot, one free; the lab keeps 170-179; read first: the plans of the main session's b241-b244 and looks 37-47):**
- A second currency ticket one minute after the first, in the next-best pair (more from the same push): the two are mostly one bet on the same currency, and opening one ticket right behind another is what The5ers' page on several trades opened
  at the same time is there to stop; rule risk, not run.
- The currency minutes picked again every quarter instead of every 1 January (follows habits that move, such as London 15:58 / 16:02): one more setting of a machine whose 14 other settings all came out above 0 (b242 / b243), and every year it could be
  judged on has now been seen; only live fills can add anything; not run.
- Currency tickets paused after a losing half year (2019 lost, late 2017 made next to nothing): the dry spells are already known from look 47, so the rule would be fitted to them, and stopping after losses is the drawdown-brake family that has failed every
  time (b94, b108, b135, b180); not run.
- The same machine on silver and US oil (pushes into their own settlement minutes): a ticket costs about 4 bp there against 0.5 to 1.5 for the currencies, while gold, far cheaper at 1.85 bp, is worth 1% a year at most (b239); look 37's screen has also
  covered the other markets in both eras; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b244 is still running and is the main session's to judge and log.
**The bot's own code on the account's own minute bars (prop/flow_parity.py, read-only, 1 July to 24 December 2026):** 884 flow minutes; 65 of the test's 69 tickets taken, the same pair and side, none in another pair, 10 of its own; +1.8 bp each after commission.
**b244 (BATCH244_PREREG.md, batch244_size.json, batch244.json): THE FINAL MIX, for Dru to decide.** Part A failed: bigger tickets where more is expected lower the Sharpe (1.8 against 2.3, 2.5 against 2.6): the size stays flat. Part B, from the real account's state (Step 1, $5,192, two good days), two years, not replaced, full / half edge 2015-20 | 2021-26: today's bot $1,237 / 461 | 1,456 / 415 on average, $0 in the middle, funded 61 / 50 | 60 / 47%; waiting version + closing ticket $5,921 / 1,345 | 8,687 / 1,235; with currency tickets at 1x $6,761 / 1,433 | 10,350 / 1,398; **at 3x $7,776 / 1,501 | 13,853 / 1,714, middle $2,141 / 197 | 10,993 / 224, funded 80 / 65 | 85 / 64%, all six lines** (half a basis point dearer -1 / +26%, two thirds of the edge +8 / +33%). With the night side too $8,530 / 1,779 | 17,910 / 2,144.
From each of 31 start days since 2 November 2026: today's bot funded 8, lost 1, $419 from the first day; the waiting version 4 / 0, $129; the final mix 8 / 0, $262; with the night side 4 / 2, $148.
Branch **load-monday** holds the final mix with its switches set (closing ticket on for a funded account, currency tickets watching first, then 1x), 351 tests. NOT live, waits for Dru's yes.
**Midday of 25 Dec (main session, 12:00 to 13:30 UK; Dru: "look extremely deep into what to add and make sure its foolproof"): nine ways to make the currency machine stronger. NONE is kept: the simplest form is the best one.** (Batch 243's tickets make 511 / 435 / 395 bp a year at 1x in 2010-Aug 2015 / Sep 2015-2020 / 2021-26.)
**b245 NOT KEPT (BATCH245_PREREG.md):** longer pushes: 15 minutes held 20: 136 / 41 / 36 bp a year (t 1.7 / .5 / .7), 30 / 30: -41 / 86 / 82, 60 / 60: nothing chosen in most years. Set times without a push, chosen from five years: -565 / -528 / +95 (they do not last). A learned expectation (six numbers of the push, five years, ridge): 729 / 752 / 389: better up to 2020, not since; twice as sensitive to costs.
**b246 NOT KEPT (BATCH246_PREREG.md):** the learned expectation made careful: only above 1 bp: 603 / 593 / 379, 17 of 17 years above 0, dearer 397 / 436 / 229 (plain 254 / 237 / 225), but 2021-26 had to be 10% better; mean of both: 659 / 518 / 371.
**b247 NOT KEPT (BATCH247_PREREG.md): which pushes give back more?** A factor for the pair (506 / 453 / 368), for how many pairs are pushed at once (496 / 471 / 376), for the S&P 500 moving too (514 / 438 / 404), for the size of the push (508 / 483 / 392). All factors lie near 1: the same share comes back whatever the pair, the crowd, the stock market or the size.
**b248 NOTHING STANDS (BATCH248_PREREG.md): the same machine on FTSE, DAX, Nikkei, ASX, S&P 500, Dow and silver, each alone:** five never get a minute; the FTSE's 12:00 (look 37's best cell) only for 2022; silver at 16:00 New York 2021-25: -0.4 bp a ticket. The habit belongs to the currencies.
**b249 NO ARM KEEPS EVERY LINE (BATCH249_PREREG.md, batch249.json): the balance between the Nasdaq and the currencies,** against the final mix (x1 / 3x), one account over two years, full / half edge 2015-20 | 2021-26. Nasdaq x0.85 with currencies at 6x keeps all six lines (+9 / +4 | +24 / +32% money, funded +2 / +3 | +4 / +6 points, ladder +12 / +2 | +19 / +24%) and fails only when a currency ticket costs half a basis point more (-11% in 2015-20): **the size to look at once some thirty real tickets have shown the real cost.** x0.85 / 3x: same money, funded +2 to +5 points, alive +5 to +24, but slower and less for an account that is replaced. x0.7 / 6x, x0.5 / 6x: funded up to 97 / 85%, clearly slower.
**The program was then checked instead (branch load-monday, NOT live):** read line by line; run through 1,278 jobs of 2026 on the account's own past minutes (`prop/flow_replay.py`: 0 errors, nothing left open; without gold, whose three stops were the only ones and which is off now, 153 tickets, +2.1 bp each after costs, t 3.3, 11 of 12 months above 0: +315 bp at 1x); broken on purpose in some 25,000 made-up nights and days (`tests/test_prop_flows_chaos.py`, `test_prop_rules_chaos.py`, `test_gotobi.py`).
Found and repaired there: about twenty points, seven of them rare flaws that are in the live code too and need a lost answer or a refused closing to show: the core bought twice, or not bought back; a short next to the core; a ticket left open at 15:56, at the day stop or at the target; a second order whose answer is lost left without a stop.
The account answers two connections side by side (0 errors), its limit of five history requests a second counts per connection, and the UK server's clock is 1 ms off.
Numbers 250-259 are free for the main session; the 3-hourly lab keeps 170-179.


**Gemini ideas not run (25 Dec, 12:46 UTC; 09:52 and 12:39 UTC emails, both "none this pass"):** no ideas offered - recaps of b238, b242-b244 and the 09:45 UTC lab run.

**Lab ideas considered (25 Dec, 12:46 UTC; ref = b206's pick, plus b213's funded cushion, and b244's final mix; the main session's b249 (balance between the Nasdaq and the currencies) holds one slot, one free; the lab keeps 170-179; read first: the plans of the main session's b245-b249):**
- No currency ticket at a fixing minute when its own city is on holiday (no Tokyo fix orders on a Japanese holiday, thin London ones on a UK bank holiday, so a push there is not the order flow that comes back): the reason is clear, but it is some 16 Japanese
  and 8 UK days a year out of about 300 tickets on all minutes together, far too few to reach the 10% more a year that b245-b247 asked for; not run.
- Fade only the part of a pair's push that the other dollar pairs do not share (one pair alone is an order, all of them is news): the same question as b247's "crowd" version, which has finished and met only one of its five lines, and b247's plan closes
  the question when none of its versions passes; not run.
- Currency tickets alone right after funding, the Nasdaq side joining once a cushion is there (the steadier half builds it first): close to "core joins after +1%" (refused before) and to b213's funded cushion, and b249 is asking about the balance
  between the two right now; not run.
- The closing ticket in Step 2 only (half the target of Step 1, so one more small edge might shorten it): a slice of b235's "in the steps as well", which failed the funded line, on years that have all been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b245-b248 have finished and are the main session's to judge and log; b249 is still running.

**Gemini ideas not run (25 Dec, 15:45 UTC; 15:28 UTC email, "none this pass"):** no ideas offered - a recap of b245-b249 and the 12:46 UTC lab run.

**Lab ideas considered (25 Dec, 15:45 UTC; ref = b206's pick, plus b213's funded cushion, and b244's final mix; no batch running, both slots free; the lab keeps 170-179; read first: the plans of b243, b245, b247 and b249):**
- Currency ticket as a waiting order at the near side of the price instead of a market order (saves the spread): the spread at those minutes is only 0.13 bp in the middle, most of the cost is commission, and a waiting order is filled most surely when
  the push carries on, so it would miss some of the winners to save very little; not run.
- Currency ticket closed early once the expected give-back is in, instead of after the full ten minutes: caps the winners and keeps every loser; look 47 already shows how much sits in the good days (each day cut at 15 bp leaves 339 of 446 bp a year),
  and all years it could be judged on have been seen; not run.
- No currency ticket when a scheduled US release (10:00 New York) falls inside the five-minute push (news should stay, orders should come back): b247 asked this through its stand-ins for news (many pairs pushed at once, the S&P 500 moving too) and the
  same share came back either way; a close variant; not run.
- Currency tickets at double size on days the Nasdaq side has no rule ticket (its share of the day's risk is unused): the bot only knows such a day once the session is nearly over, after most of the currency minutes have passed, and it is a slice of
  b249's 6x question, which waits for the real cost of some thirty live tickets; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b245-b249 are already judged and logged by the main session.

**Evening of 25 Dec (main session; Dru 16:22 UK: "load it nd keep looking like theres gotta be smt analyse everything").**
**LOADED into the live bot at 16:56 UK (merge 2af1ab43): the final mix of b244.** Currency tickets only watch on Mon 28 Dec, real orders at 1x from Tue 29 Dec if that log is right; more than 1x needs a new OK. On the last read before loading, flaws in how the programs start: one refused connection ended a whole session (or the
Tokyo leg, or the daily job); a crash ended the session; a program killed between an order and the end of its minute forgot the order; a daily run that broke halfway counted as "already done", so a new core could stay without a stop over a weekend. All repaired; 459 tests; 2,000 made-up days with 14,000 deaths of the program and 36,000 made-up evenings without a fault.
**b251 NONE OF FOUR KEPT (BATCH251_PREREG.md, batch251.json): more places to look for the same currency tickets** (batch 243: 511 / 435 / 395 bp a year in 2010-Aug 2015 / Sep 2015-2020 / 2021-26). Every pair, also the dearer ones: 496 / 453 / 396. Each currency's own minutes (up to eight more a year): 514 / 382 / 428,
the 1,929 tickets at those minutes made -0.02 bp each. Minutes chosen every quarter: 487 / 443 / 378. Three lengths of push side by side: 992 / 422 / 346, t of the difference 3.1 but all of it before 2015; the 5,950 extra tickets made +0.8 / +0.2 / 0.0 bp. With b245 to b247 that is thirteen changes to the machine, none better: it is as good as this idea gets. Closed.
**b252 NOT KEPT (BATCH252_PREREG.md, batch252.json): the same risk for every currency ticket instead of the same size** (size x the pair's five-year mean push at that minute / its last 20 days', 0.5 to 2): Sharpe 2.12 / 2.20 / 2.46 against 2.21 / 2.34 / 2.57 flat; with the stop scaled as well 2.15 / 2.28 / 2.58; the square root 2.20 / 2.34 / 2.56.
Calm times do not give more per unit of risk. The size stays flat. (Sixteen changes to the currency machine today, none better.)
**b250 = THE ACCOUNT MATTERS MORE THAN ANY CHANGE TO THE STRATEGY (BATCH250_PREREG.md, plan2.c, planlib2.py, batch250.json).** Before the currency tickets the bot got 8 to 17% of the firm's cheap 3%-a-day accounts funded (b228). With them, and the Nasdaq side at 0.6: 81 / 60 / 85 / 57% of Summer 100Ks (2015-20 full / half edge, 2021-26 full / half).
Money a year, a lost account bought again (same order): 5K with the final mix $7,982 / 2,067 / 11,823 / 2,082; 25K ($176) 17,642 / 4,709 / 22,494 / 5,298; High Stakes 100K ($405) 34,764 / 11,281 / 41,669 / 12,066; Winter 100K ($139) 13,516 / 8,365 / 15,314 / 9,198; Summer 100K ($149) 25,668 / 12,383 / 22,155 / 8,881.
By the line set beforehand (twice the 5K in all four cells) only the High Stakes 100K is "clearly better". Bootcamp accounts fail (17 months to the first payout, nothing left at half a basis point more cost); one-step Summer 100K 20,864 / 8,767 / 19,687 / 7,746. The steps of a currencies-only account take 9 to 18 months: the Nasdaq side still does the passing.
**b253 = THE FINDING STANDS FOR THE HIGH STAKES 100K ($405) AND THE SUMMER 200K ($299) (BATCH253_PREREG.md, batch253.json),** twelve attacks (payouts refused, later, half the cap, day limit from the day's start, other draws, a flash crash, dearer, either edge gone, only the calm years 2024-26, all of it together): always at least 1.5 times the 5K. Summer 200K 39,943 / 21,570 / 34,767 / 15,712 a year,
funded 81 / 60 / 85 / 57%. The Summer 100K misses one cell of 41 (half the payout cap, 2021-26: 1.3 times), the Winter 100K several at the full edge (0.9 to 1.4 times) but not one at the half edge (2.3 to 5.8 times). The cautious person's cell (half of both edges, dearer, one payout in ten refused, half the cap, 2024-26 only): 5K $606 a year,
Winter 100K 2,380, Summer 100K 1,742, Summer 200K 2,865, High Stakes 100K 2,049.
The way there, purchases only out of payouts that cover the price twice, middle after three years (2015-20 full / half, 2021-26 full / half): 5K alone $19,325 / 4,637 / 29,375 / 4,596; 10K > 25K > 50K (look 16's ladder) 110,597 / 22,128 / 142,278 / 24,269; **Winter 100K > Summer 200K 150,319 / 54,821 / 155,046 / 45,144;** with a Summer 100K in between
213,501 / 72,170 / 209,583 / 56,848; cautious 1,471 / 3,112 / 6,370 / 5,910. The first purchase comes after 4 to 6.5 months in the middle. Both are offers for a limited time. Information for the owners (Dru's parents) only; no currency ticket has had a real fill yet; the bot can run one account until a part for several is built.
**Look 48 (look48.json), the parts of the mix on a new 5K bought once, two years:** without the always-on Nasdaq core nearly the same average ($6,050 / 1,188 / 11,196 / 1,807 against 6,990 / 1,225 / 11,915 / 1,315), a better middle, 42 / 12 / 76 / 28% alive against 16 / 4 / 37 / 7%; without the currency tickets 5,152 / 1,051 / 7,298 / 950; without the Tokyo leg 5,117 / 943 / 8,387 / 1,072;
without the Nasdaq tickets 3,383 / 648 / 3,679 / 631. Drawn from the calm years 2024-26 only: 6,859 / 649. -> b254.
**b254 NO MIX KEEPS EVERY LINE, one misses by a hair (BATCH254_PREREG.md, batch254.json): how much always-on Nasdaq is right next to the currency tickets?** 24 mixes on today's 5K against the final mix (two years, 2015-20 full / half edge | 2021-26). **The core as now in the steps, a third of it once funded, currencies at 4.5x:** money +20 / +10 | +13 / +40%, funded and speed the same,
lost accounts bought again +11 / +1 | +22 / +27%, ladder +6 / +2 | +29 / +25%, alive after two years 32 / 8 | 58 / 19% against 17 / 4 | 42 / 8%; its one miss: 0.9% behind in 2015-20 with half a basis point more cost (+2.0% in 2021-26). A third of the core with currencies left at 3x: +6 / +6 | -3 / +24%, alive 38 / 10 | 63 / 22%.
Every mix with a smaller funded core keeps more accounts alive; 6x makes more and falls 9 to 18% behind when tickets are dearer. Safest at the same money by the second question: core x0.5 in the steps, x1/3 funded, currencies 3x (+7 / +8 | 0 / +33%, alive 39 / 11 | 67 / 25%, but 4 points slower to the funded stage). -> b255 attacks the first one.


**Gemini ideas not run (25 Dec, 18:46 UTC; 18:36 UTC email, "none this pass"):** no ideas offered - a recap of b245-b249 and the 15:45 UTC lab run.

**Lab ideas considered (25 Dec, 18:46 UTC; ref = b244's final mix, live from 28 Dec, currency tickets watching first; the main session's b255 (attacking b254's nearest mix) holds one slot, one free; the lab keeps 170-179; read first: the plans of b243, b254 and b255):**
- No currency ticket at the 16:00 London fix on the last business day of a month (funds then adjust their currency hedges in large size, so the push may carry on instead of coming back): a clear reason, but at most 12 days a year among about 300 tickets,
  too few to show the 10% more a year b245-b247 asked for; the same lack of power as the holiday idea of 12:46 UTC; not run.
- Always-on Nasdaq at a third only until the first payout, then back to full (spend the calm where a new funded account is most fragile): a slice of b254's mixes on years that are used up for this question, while b255 is attacking the parent rule right now;
  "core joins later" was refused before too; not run.
- No more currency tickets that day once two have lost (a day on which pushes keep going is a news day): stopping after losses, the family refused again on 25 Dec for half years, and b247's two stand-ins for a news day (many pairs pushed, the S&P 500 moving too)
  gave the same share back either way; not run.
- Within half a percent of a Step's target only currency tickets, the Nasdaq side off (finish with the steadier half): so close to the target the loss floor is far away, so there is little left to protect, while one Nasdaq winner ends the Step at once;
  b226 wants the biggest size nearly everywhere and b254's smaller cores in the steps were slower to the funded stage; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b250-b254 are already judged and logged by the main session, b255 is the main session's to judge.
**b255 DOES NOT STAND (BATCH255_PREREG.md, batch255.json): fourteen attacks on b254's nearest mix** (core a third once funded, currencies 4.5x). Ahead in ten: 5-day blocks +8 | +22%, 63-day blocks +39 | +19, other draws +16 | +15, refused payouts +14 | +7, later payouts +18 | +15, day limit from the day's start +19 | +15, no Nasdaq edge +54 | +85, new account +18 | +15, three years +39 | +39, bought again +9 | +24%; dearer tickets -2 | +2%.
Broken by a flash crash in a thousand tickets (-10 | -1%), no currency edge (-22 | -10%) and the days since 2024 alone (-10%). The same with currencies at 3x breaks in nine. So the balance of the final mix stays; every difference between the mixes is within some 20%, while the account itself is worth a factor of 1.5 to 10 (b250, b253).
Bigger accounts, for the day one is there: Winter 100K best with the core x0.8 in the steps and none once funded (as in b250); Summer 200K with x0.6 and x0.5 (worst cell 0.96 of the best; b250's set 0.84).
**b256 NOT KEPT (BATCH256_PREREG.md, batch256.json): QuantLab's breakout trades left on once funded,** at most 2.5x: -6.0 / -5.3 | +2.2 / -2.1% (one account, two years, 2015-20 full / half edge | 2021 to Oct 2026), fewer alive; at most 1.25x: -3.8 / -3.0 | +2.1 / 0.0%. Asked because of 17 December; every day from November 2026 on was left out. Closed for the third time (b205, b206).
**Since 2 November, new against old (no test):** the steps are level (tickets +17.5 against +19.3%, funded 24 and 23 Nov). Once funded, to 23 Dec: tickets +2.0% against +10.3%, all of it QuantLab, most of it on 17 Dec (+4.2 against +9.4% that day). Core +2.7 and 0.0%, currency tickets at 3x -0.2 and +0.8%, Tokyo +0.8 and +0.8%, closing ticket +0.3%. The new version has had no payout by 23 Dec (too few days of +0.5%), the old one has.
Without the Nasdaq tickets the account would still be in step 1. **CORRECTION:** the "since 2 November" money in batch241/243/244.json counts open profit twice for funded accounts: the final mix made $111 (told Dru $262, corrected 20:10 UK), at 1x currencies $88, the old bot $419 as told. Nothing else used that function.
**Dru, 25 Dec 20:43 UK: NO BIGGER SIZES.** The currency tickets stay at 1x and the Tokyo leg at 1% also after the first real fills; nobody brings him a bigger size of anything again unless he asks. Something else, or nothing.
**b257 NOT PASSED (BATCH257_PREREG.md, batch257.json): no core over weekends and holidays,** its result booked on Friday. +10.6 / +3.8 | +3.5 / +2.5% (one account, two years, 2015-20 full / half | 2021 to Oct 2026), a few more accounts alive, but 5% was asked in both eras (+9.5 | +3.4), and with the average weekend move at zero 2015-20 is only level (+2.4 / -7.3). The booking itself is worth 1 to 2%.
Leaks (upper bounds): payouts without any profitable days -0.4 to -1.4%, steps without them +1 to +3%, payouts twice as often 0 to +2%: the firm's day rules cost nothing worth chasing. In this final mix the noise trend with the night's side only keeps every line: +9.7 / +18.5 | +30.5 / +29.9%, funded +1.7 / +3.4 | +4.8 / +5.0 points.
**b258 DOES NOT HOLD, by one market (BATCH258_PREREG.md, batch258.json): the night's side on seven stock markets never asked.** Together +0.093R between the two halves of the noise trend's trades (8,620 trades, luck 3.8%, to 2018 +0.099, from 2019 +0.089), but 4 of 7 right where 5 were asked: DAX +.18, FTSE +.25, Euro Stoxx +.16, CAC +.13; Nikkei -.04, ASX -.11, Hang Seng -.04. Read only: gold +.13, silver +.21, USDJPY +.18, oil -.04, EURUSD -.12, GBPUSD -.05. By its plan the question is closed: no other nights, lines, markets. The rule stays off.
**The real account against the test since 17 Dec:** the first morning's QuantLab trade was only written down, not placed (orders went live at 10:13 New York): about +$507 missed, the reason the test's Step 1 would be over and the real one is not. From 18 to 23 Dec the account made -0.4%, the old bot in the test -2.9%: no leak in the execution since.
**b259 NOT PASSED (BATCH259_PREREG.md, batch259.json): the core out from 09:45 on quiet mornings, once funded only:** +2.6 / +1.8 | -4.3 / -3.7% (one account, two years, 2015-20 full / half | 2021 to Oct 2026), better than by lot (-6 / -4 | -7 / -8%), no line met. b222's gain is gone next to the closing and currency tickets. Closed.
**The price of being wrong on the night rule (no test, for Dru's decision):** the final mix with as many noise-trend tickets (27%) dropped by lot, three draws: money -1.5 / -0.5 | +0.4 / +8.7% on average (single draws -12 to +22%), funded about the same, 1 to 6 points slower within three months. By the night's side: +9.7 / +18.5 | +30.5 / +29.9%. So if the rule is only luck it costs about nothing but some speed. It stays off by b258's plan unless Dru says otherwise, both failed checks named (b214's 04:00 range; b258's 4 of 7 markets).


**Gemini ideas not run (25 Dec, 21:55 UTC; 21:08 UTC email, "none this pass"):** no ideas offered - a recap of b255, b256 and the corrected November comparison.

**Lab ideas considered (25 Dec, 21:55 UTC; ref = b244's final mix, live from 28 Dec, currency tickets watching first; Dru's "no bigger sizes" of 20:43 UK kept; no batch running, both slots free; the lab keeps 170-179; read first: the plans of b234, b235, b248, b257-b259 and the cells of look 37):**
- With the day's move on the DAX over the last ten minutes before Frankfurt's 17:30 close (look 37's own screen shows it in both halves, funds still have to trade into the close; never followed up): +2.3 bp a trade before costs, about 104 days a year, 1.3 bp cost = some 100 bp
  a year at 1x, read from the very cells it was picked on, so the real figure is lower. The5ers' ban on opposite positions in markets that move together leaves only the long half next to the core, or takes the core out for each short. That is under gold's "1% a year at most" (b239), and bigger is ruled out; not run.
- Against the FTSE's last minutes right after London's 16:30 close (the closing orders are done, the push comes back; also in look 37 only): +3.2 to +3.3 bp before costs, 47 to 53 days a year, 1.6 bp cost = some 75 to 90 bp a year at 1x on the cells it was picked on, the same limit on opposite positions; b248's
  machine, which chose from the past only, never took this minute; not run.
- No closing ticket while a noise-trend ticket is open the same way (one bet twice in the last ten minutes): the bot already counts the open ticket towards the closing ticket's size and refuses a second one when the slots are full, and the noise trend is out at 15:55 anyway; nothing left to test; not run.
- No currency ticket when the spread on the screen is wider than the tested cost at the moment of the order (cost-aware): the account's quotes at those minutes only go back to June 2025, so neither era can judge a limit, and the middle spread there is 0.13 bp, so it would seldom act; the real fills from 29 December
  are what can answer it; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b255-b259 are already judged and logged by the main session.


**Gemini ideas (26 Dec, 00:55 UTC):** no new "ARGON LAB IDEAS" email since 21:08 UTC on 25 December (already handled) - nothing to run.

**Lab ideas considered (26 Dec, 00:55 UTC; ref = b244's final mix, live from 28 Dec, currency tickets watching first; Dru's "no bigger sizes" kept; the main session's b261 holds one slot, one free; the lab keeps 170-179; read first: the plan, code and numbers of b260, the plan of b261):**
- **b170 WITHDRAWN, never run (BATCH170_PREREG.md):** four of b260's events (gold past its twenty-day high or low, USDJPY past yesterday's, one-minute shocks in EURCHF, fifteen-minute shocks in EURGBP) on 2005-11, which nobody had asked. The plan was pushed, then b261 turned out to ask exactly
  the same of the same years, and more. No number was seen, the code is out again, no trial spent. b261 decides.
- Gold's break taken only if the last break, up or down, came to nothing (the old Turtle filter: after a false break fewer people are left on the right side): it halves some 57 tickets a year, so the difference could not be told from luck, and it is a filter on a rule that is still being tested; not run.
- No currency ticket against a dollar move in the hour after gold leaves its twenty-day range (the dollar is then moving for a reason and a push may not come back): some 57 hours a year, of which only a few hold one of the currency minutes; and b247's stand-ins for news already gave the same share back; not run.
- Currency tickets off in the weeks when New York and London change their clocks on different dates (the 16:00 London crowd and the New York crowd then meet an hour apart): about four weeks a year, some 20 to 25 of about 300 tickets, too few to show the 10% more a year that b245-b247 asked for; not run.
- Out of the always-on Nasdaq core just before the night on which three nights of financing are charged, back in after the break: the net cost is 0.73% a year, about 0.2 bp a night, so some 0.6 bp saved against at least 0.75 bp for getting out and in again; loses by arithmetic; not run.
- Result: no candidate left to run - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b260 has finished and b261 is running; both are the main session's to judge and log.

**b260 = EVENTS INSTEAD OF CLOCKS (main session, 26 Dec 00:41 UTC; BATCH260_PREREG.md, batch260.json):** shocks at a free moment, round prices (with a control a quarter step off), first close beyond yesterday / 5 / 20 days, beyond the Tokyo and London-morning range, weekend gaps, on 26 markets, 15,636 cells. 82 picked on 2012-18 (luck 2 to 5), 11 stand in 2019-26 (luck 0). Pooled over all currency pairs or indices nothing pays its cost;
round prices are no better than their control. One cell is large: gold beyond its 20-day high or low.
**b261 GOLD STANDS (BATCH261_PREREG.md, batch261.json): gold's first minute close of the New York day beyond the last 20 days' high or low goes on that way.** Years never asked, 2005-11: +8.0 bp after an hour, +10.9 after two, t 4.5 / 4.5, before 1.85 bp cost. After costs at two hours +9.1 / +5.2 / +7.4 bp (2005-11 / 2012-18 / 2019-26), 30 of 30 other lookbacks (10 to 55 days) above 0, longs and shorts alike, 19 of 22 years, two minutes late, 1 and 2 bp dearer, at Dukascopy's own spread. Silver the same way (+1.9 / +13.8 before 4 bp);
no share index or currency does it. The other survivors of b260 fall in 2005-11: USDJPY beyond yesterday +0.4 before 0.62 cost, EURCHF shocks the wrong way, EURGBP the wrong way. (Its line "without the ten best" at two hours was counted wrongly, done again in b262.)
**b262 NOT PASSED AND NOT VALID (BATCH262_PREREG.md, batch262.json): gold's break in the account at 1x with a 30 bp stop.** +3.3 / +4.3 | +12.5 / +9.3%, one line missed (alive -1.3 points, -1.0 allowed). But the stop was watched on minute closes: on the account's own ticks (goldticks.json, 87 breaks since July 2025) 30 bp is hit in 56% of the trades and leaves +0.8 bp, while the same trades without a stop make +6.6 bp after all costs.
**b263 GOLD HOLDS, AND THE HABIT IS WIDER THAN GOLD (BATCH263_PREREG.md, batch263.json), real highs and lows, 2005-26:** stop at twice gold's usual two-hour move (chosen on 2005-18), out after two hours: +9.3 / +5.2 bp, then 2019-26 +5.9 bp, t 3.1 (after 1.2 bp). All ten stop / hold pairs above 0 in all three periods, t 2.0 to 4.4; 14 of 15 lookback cells with t above 2; one, two, five minutes late fine. The same rule on WTI, Brent, gas, copper, platinum, palladium, Bitcoin, ether: above 0 before costs on all eight, pooled t 6.1. On random prices -0.3 (error 0.4).
Costs on the account (specs.json): gold 1.44 + 0.20; oil and crypto pay 6 bp commission on top of the spread (Brent 9.3 in all, WTI 9.7, Bitcoin 6.6, ether 10.0), silver 13, platinum 33, gas 30, palladium 110. After that only gold is left. Smallest gold trade: one ounce, 0.7x a 5K account. -> b264.
**b264 NOT PASSED (BATCH264_PREREG.md, batch264.json): gold's break in the account, one ounce, stop on real highs and lows, currency tickets at 1x next to it.** +1.3 / +2.7 | +4.9 / +3.9% (3% asked in both eras), alive -1.4 / -0.3 | -1.3 / +0.1 points (-1.0 allowed); ladder +5 to +6%, bought again +4 to +6%; -5 to -10% if it earned nothing. The habit is real, the smallest trade adds about 1.8% of the account a year and its swings cost nearly as much: on a 5K not worth a new program that has to watch gold round the clock. Kept for a bigger account.
On the same reference (what runs from Tuesday) the night rule alone: +11.2 / +19.6 | +34.8 / +28.4%, funded +2 to +5 points, alive +3 to +14; with gold +14 / +24 | +44 / +36%.


**Gemini ideas (26 Dec, 03:46 UTC):** no new "ARGON LAB IDEAS" email since 21:08 UTC on 25 December (already handled) - nothing to run.

**Lab ideas considered (26 Dec, 03:46 UTC; ref = b244's final mix, live from 28 Dec, currency tickets watching first; Dru's "no bigger sizes" kept; the main session's b267 (the opening line in the account) holds one slot, one free; the lab keeps 170-179; read first: the plans of b265-b267, the numbers of looks 53, 55, 57 and 59):**
- Closing ticket only when the 15:50 minute trades on heavy volume (a push made by real closing orders should carry on; the old futures data turns out to have volume): look 57 already splits it, 2010-15 / 2015-20: light +1.0 / +7.8 bp, middle +0.1 / 0.0, heavy +4.8 / +4.9.
  Light minutes were the best group in the ranking years, so the reason does not hold up, and a rule that only leaves out the middle would be fitted to the table; not run.
- Always-on Nasdaq smaller the day after a very busy session (forced trading may not be over): the day after a busy one made +11.7 bp in 2010-15 and -3.6 in 2015-20 (look 57, t 1.6 / -0.4), so the sign flips, and the core's size is closed (b194); not run.
- One straight line for the last ten minutes, as b267 does for the first twelve (the day's move, the 15:50 minute and its volume instead of two fixed limits): 2021-26 is used up for this question (b231, b235, b237), so nothing unseen is left to confirm it, and volume, its only new part,
  gives no steady order in the point above; not run.
- The opening ticket split half on the Nasdaq, half on the S&P 500 (the S&P shows the same habit on the years since 2021: +4.4 bp, t 2.8, b265; two indices should carry less chance than one): the ticket itself is not decided yet (b266 and b267 are the main session's to judge), it would take both of the two
  allowed tickets for one bet, and the same split was refused for the noise trend on 24 Dec because the two indices move together; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b265 and b266 have finished and b267 is running; all three are the main session's to judge and log.

**Night of 26 Dec (main session, 03:00 to 08:00 UK; Dru 02:58: "keep looking heavier into what to add analyse everything like a pro max it out go all out work overnight"; no bigger sizes of anything).**
**CORRECTION: the 2010-20 futures data has volume** (look 53: Nasdaq 253,000 contracts a session in 2010, 175,000 in 2016, 358,000 in 2020, no holes). Every idea refused with "no volume before 2021" can be asked again; the ones asked so far: nothing (looks 53, 57, 63, 72, 76, b265, b274).
**Looks 50-56 (why July 2026 lost, what losing tickets share):** July -15.3R is the worst month of 2021-26 and as bad as August 2012 and April 2017 (a usual month +4.8R, spread 10.6; months do not follow each other): a bad patch of ordinary size. Other markets at the signal (currencies, gold, Dow, DAX, VIX, bonds, dollar), 25 ways out early, volume at the signal, the order of the day's tickets, holiday weeks: nothing stable. Eight big shares moving together helps a little (t 1.6), not a filter.
**b265 NOT HELD:** the opening overshoot only on heavy mornings (1 of 3 other markets). **b266 NOT PASSED:** b238's opening ticket once funded, half size: all main lines, three stress lines missed by up to 2.8%.
**b267, b268 PASSED = THE OPENING LINE (BATCH267/268/270_PREREG.md):** one straight line on the night's move and the push from 09:00 to 09:28, each times how far the price travelled in the night (prices only), fitted once on 2010-20, says which way the Nasdaq goes from 09:28 to 09:40. Asked once of 2021-26: strongest third of the mornings +6.0 bp before costs (508 trades, t 3.6; another broker's CFD +6.6, t 4.0; S&P +2.9, Russell +7.4, Dow 0). The account's own ticks since July 2025: the same trades (moves .999 alike), +3.6 bp before and +1.6 after the real spread of 0.86 bp; its second halves of 2025 and 2026 lost.
**b270:** counted honestly (stepping the core aside is part of the edge) it still keeps all seven lines once funded at half a ticket: +18.9 / +14.9 | +16.7 / +10.3% (2 years, 2015-20 full / half | 2021-26), at two thirds of its edge +10.5 | +7.0%. In the steps: no. Look 69: its exact minutes are the best of their neighbourhood on 2021-26 (6.2 bp, the twenty windows around it 4.4), so about 70% of it is what to expect. Look 71: all of it comes from tickets against the night. b269 FAILED: the same line at the DAX, FTSE and ASX opens is nothing, Nikkei weak.
On branch opening-line, switched OFF, 28 tests; 22 sessions on the account's own minutes: the same forecast every time.
**b270 / b271 = TWO THIRDS OF THE ALWAYS-ON NASDAQ ONCE FUNDED (0.50x instead of 0.75x of the VXN weight), a smaller size:** with the night rule it stands in all sixteen attacks of b271 (blocks, refused and late payouts, no currency edge, no Nasdaq edge, a market that goes nowhere, 2024-26 alone, new account, three years, bought again): +11 | +42% money against what runs from Tuesday, accounts alive after two years +13 / +8 | +34 / +18 points, three years +29 | +87%. With the opening line on top +30 | +67%, three years +54 | +121%, ahead in fifteen, level in 2015-20 if the line is worth nothing and dearer. A third of the core is too little. **Not free of a question:** The5ers' prohibited list names sizes "substantially larger or smaller" between the evaluation and the funded account; the core's gap would go from 1.33x to 2x (all risk together about 1.4x to 1.6x). So it needs The5ers' word first, or a core of 0.75-0.8x in the steps too (b272: about the same money, a little slower). Nothing to do before the account is close to being funded.
**The night rule alone in the same sixteen:** +13 | +35%, ahead in all but "no Nasdaq edge at all" (-6% in 2021-26); one cell -1 point alive. **It waits for Dru; branch night-on, replayed over both eras: the same decision as the simulator on every trade.**
**b272 NONE PASSES:** smaller core or tickets in the steps with the night rule on: funded a little more often, slower, the ladder 3 to 17% lower. The steps stay.
**Look 68:** a machine that picks its own pre-open windows on the Nasdaq every year from the past (2010-20): +1.3% a year, all of it 2020: nothing. **Look 73:** the habits of look 37 on ten other markets for a trader who may only use the past (2016-26): together below zero; with a bar of t 4 after costs only the DAX's last twenty minutes with the day (+1.5 bp net, t 3.1) and the FTSE's 12:00 (+2.4, t 3.9) are left, 1 to 2% a year each, DAX shorts not allowed next to a long Nasdaq: too small. Baskets of small habits: closed. **Look 72:** one line for the last nine minutes is no better than the closing ticket as it is.
**Looks 70, 74 (inside the noise trend's tickets):** thirteen numbers with a direction, thirty-five splits: only the night's side holds everywhere.
**b275 DOES NOT HOLD (looks 77, 78; BATCH275_PREREG.md): no always-on Nasdaq over the night that follows a strong close up.** 2010-20: -2.8 / -10.7 bp (last ten minutes at least 1.5 times their usual size) against about +6 on other nights; 2021-26 +2.2 against +2.0. Read only: after a strong close DOWN the night made more in every period (+10 / +25 / +19 bp), but that is b232's E3 again (asked and closed on six other stock markets in b234) and worth about 0.9% of the account a year on a quarter of the core: closed. 08:30 shocks and the time after the bell to 18:30: nothing.
**Look 79, the trend ticket spread over near copies of itself** (five clocks, 27 settings, both = 135, three stops; one ticket by vote): NOTHING, one ticket on the :00 / :05 candles is as good as any crowd. Worth knowing: that clock is the best of the five in 2015-20 (31 R a year, the others 14 to 25) and in 2021-26 (31.5 against 22 to 29), so about three quarters to four fifths of the measured edge is what to count on; the mean of full and half edge, used here all along, says the same.
**The night rule on all those copies (a check, not a search): better in all 16 cells** (five clocks and 135 copies, Nasdaq and S&P 500, four periods; Nasdaq five clocks, Sharpe a year: -.38 to +.08, 1.19 to 1.35, 1.62 to 1.72, 1.32 to 1.73). Look 83: its cut at the middle of the overnight range is not touchy (from -.5 to 0 the same R a year), the far wrong half loses in 7 of 8 cells.
**Looks 80, 82, the ATR band:** its clock (5 to 60 minutes) and its line (.3 to .7 of a day's range) are a flat field, a crowd of them is no better; tickets from 15:00 on lose in all four 2010-20 cells, but that is 14 a year and +1 R: too small to open the bot for (next time it is opened for something else: no new ATR band ticket after 15:00, like the trend rule). R a year -9.4 / +3.3 / +12.1 / +6.9 (2010-15, 2015-20, 2021-23, 2024-26). Look 81: starting on a quarter or half hour, round numbers of the index: nothing.
**b273 DOES NOT HOLD:** no trend ticket that runs with a big push from before the open: on 2021-26 those are the better ones (+0.51R against +0.32R). **b274 DOES NOT HOLD:** QuantLab's breakouts only on busy mornings (volume, or prices): on 2021-26 the quiet ones earn as much (+0.20 against +0.18% of the account). Both looked right on 2010-20, both failed the one question to the unseen years that the night's side had passed with t 4.0 (b210).
**Look 84, the years as they were (look84.py): a new 5K on every real trading day since September 2015, the days in their real order, never replaced.** Funded within a year, money after one and two years (average), alive after two years: what runs from Tuesday 73%, $2,200, $8,120, 30%; with the night rule 79%, $2,531, $9,884, 36%; with two thirds of the core once funded as well 79%, $2,596, $9,408, 48%; the night rule and everything at 0.7 of the size 87%, $1,588, $6,092, 78%, but 3.4 months to get there instead of 2.2; at half size 88%, $737, $3,540, 97%, 5.3 months.
By the year they started the rule is ahead in 2018, 2019 and 2021 to 2025, behind in 2016 and level in 2017. Starts in autumn 2015 (8% funded) and in 2025 (64 / 67% funded, $264 / $396 after a year) did badly either way. **July 2026 took 22 of the 46 accounts that were still in their steps and none of the 73 funded ones** (with the rule 27 of 47 and none of 74; at 0.7 size 25 of 65; at half size none of 117). No sign of the rules wearing out: the trend tickets with the night made 12, 8, 29, 63, 15, 35, 37, 52, 5, 46, 14, 51 R in 2015 to 2026.
**What everything on the account costs (goldticks_specs_all.json, own ticks, 16 to 22 December, spread and commission of a round trip, bp):** US30 .6, DAX .6, NAS100 .7 (at night too), UK100 .8 (5 outside London hours), SP500 .8, JPN225 1.0, AUS200 1.6 to 1.9, CAC 2.1, Euro Stoxx, Hang Seng, Spain 3.3 to 3.6; gold in dollars 1.6, gold in euros .8; USDZAR 2.1, USDNOK and USDPLN 3.3 (London and New York hours), USDDKK .6 (a copy of the euro). The currency machine on the rand or the krone: their pushes are about twice as big, their cost four times; at 1x it could add half a percent a year at best; not run.
**Look 85, gold's 20-day break traded in euros (half the cost):** the same after costs (+6.9 / +6.4 / +7.4 bp against +8.4 / +4.9 / +7.6 in dollars, 2005-11 / 2012-18 / 2019-26), since the euro's part of the move is lost. The euro price's own 20-day break, where the dollar price did not break, is worth nothing (-1.8 / -2.5 / -3.8 before costs): the habit hangs on the chart everybody watches. Gold stays for a bigger account.
**Look 86, the Sharpe of the whole strategy (26 Dec; look86.json; day by day, after costs, idle days counted, no firm limits), steps' sizes / funded sizes:** with the night rule 1.88 / 2.10 (Sep 2015-20) and 2.26 / 2.48 (2021-26); without it 1.78 / 1.98 and 2.09 / 2.29. By year since 2021 (steps): 2.6, 2.5, 2.5, 3.1, 1.5, 1.7.
**CORRECTION to look 50:** its plain yearly sums read the Tokyo leg's setting -1 (= the tickets' share) as a size, so that leg counted backwards. 2026 to 23 December is +57% / +66% (without / with the night rule), not +48 / +56; July -21 / -19, not -25 / -22; 2025 +44 / +47. The account simulator (plan2.c) reads the setting correctly, so no batch changes.
(Numbers 279-289: see 27 Dec below.)


**Gemini ideas not run (26 Dec, 06:46 UTC):** one new email (03:59 UTC, "none this pass"): no ideas offered, a recap of b258 to b267.

**Lab ideas considered (26 Dec, 06:46 UTC; ref = b244's final mix, live from 28 Dec, currency tickets watching first; Dru's "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: b270-b275, the numbers of looks 77 and 79):**
- The ATR band as twelve small tickets with neighbouring settings instead of one (same total risk): the best number of this run. Look 79, R a year on the Nasdaq, one ticket / twelve: -2.1 / +0.4 (2010-15), +9.5 / +11.6 (2015-20), +18.5 / +22.1 (2021-23), +10.1 / +14.0 (2024-26); on the S&P 500 -4.3 / -4.5, +4.6 / +4.7, +15.2 / +16.2, +8.3 / +10.3.
  But the main session measured it minutes ago and may be about to ask it of the account (two plans for one question, as with b170), 2021-26 has now been read so nothing unseen is left to confirm it, and the bot allows two tickets at a time, not twelve. Left to the main session; not run by the lab.
- The noise trend's stop at 2.5 instead of 2 times the usual five-minute move (look 79: calmer): it earns less in the ranking years (26.0 against 31.1R a year, 2015-20) and in 2024-26 (27.1 against 32.5), and stops are closed (b28, b199); not run.
- With a big price jump at 08:30 New York (the hour of the economic figures), in at 08:45 and out at 10:30: look 77 has the Nasdaq from the jump to 10:30 at -3.0 bp in 2010-15 and +12.9 in 2015-20 (94 and 97 days, t -0.6 / 1.5), the S&P 500 -3.0 / +9.0: the sign flips; not run.
- More always-on Nasdaq over the night after a strong close down (b275's read-only lines: +18.7 bp on 141 nights of 2021-26, t 2.4): a bigger size, which Dru has ruled out, picked from a side line of another question; not run.
- The night rule in one stage only, all noise-trend tickets kept in the steps for speed: b272's two references show little speed to win (funded within three months 66.6 against 66.0% and 52.4 against 51.7% in 2015-20, and in 2021-26 the rule is the faster one) while the rule gets 2 to 5 points more accounts funded in the end; a slice of what already waits for Dru; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged. b275 (main session's, theirs to judge and log) has finished: the nights after a strong close up made +2.2 bp in 2021-26 where at most 0 was asked.


**Gemini ideas not run (26 Dec, 09:45 UTC):** one new email (09:32 UTC, "none this pass"): no ideas offered, a recap of b265 to b275 and look 79.

**Lab ideas considered (26 Dec, 09:45 UTC; ref = b244's final mix, live from 28 Dec, currency tickets watching first; Dru's "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the numbers of look 84 by start year, the plans of b271 and b272):**
- Everything at 0.7 of its size in the steps only until the account is 3% up, then the usual size (July 2026 took 22 of the 46 accounts still in their steps and none of the 73 funded ones, so the cushion is what saves an account): size by cushion in the steps is b211, which made accounts 2 to 8 points slower
  and worth less over three years; look 84 shows the same price for 0.7 all the way (3.4 months to funded instead of 2.2); not run.
- A new account started only after the bot's own tickets had a good quarter (accounts started in autumn 2015 were funded 8% of the time, those of 2017 99%): looks 50-56 found that months do not follow each other, waiting for a better start is the account-reset gate refused before,
  and all of autumn 2015 is one single bad spell however many start days it holds; not run.
- Closing ticket only when it points with the night's side (the one split that holds for the noise trend): the push at 15:50 comes from the closing orders, which know nothing of the night, so there is no reason behind it; the explanation of the night's side itself is not backed (b216); it would
  drop part of some 80 tickets a year of a rule that passed as it is; not run.
- Funded sizes cut to 0.7 once an account has been funded for nine months (with the night rule 79% of the 2018 starts were funded and none of them was alive a year after its start): the bad spell came from the calendar, not from the account's age, 2017 and 2021 starts would only lose money by it, and
  smaller for longer is Dru's choice from b225, not a new rule; not run.
- Currency tickets off in the first and last hour of the week (Sunday evening and Friday afternoon, thin books): the machine picks its minutes by clock over all weekdays, the weekday would be one more setting on years that have all been seen, and sixteen changes to it were tried without one being better; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b265-b275 and looks 50-85 are already judged and logged by the main session.


**Gemini ideas not run (26 Dec, 12:46 UTC):** one new email (12:01 UTC, "none this pass"): no ideas offered, a recap of the 09:45 UTC lab run.

**Lab ideas considered (26 Dec, 12:46 UTC; ref = b244's final mix plus the night rule, switched on 26 Dec 09:56 with Dru's OK, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; ideas aimed at what the night rule leaves open):**
- The always-on Nasdaq steps aside when the night rule refuses a short ticket (the signal still says down): the refused tickets lose, -0.12R each in 2021-26, longs and shorts alike (b214), so on average the market goes the other way and stepping aside would
  cost the core's move plus a round trip; loses by the numbers already known; not run.
- An S&P 500 trend ticket in the place of a refused Nasdaq one, when the S&P's own night points with the signal: the two indices mostly share the night's side, so it would come up rarely, and it is a slice of b147's S&P ticket and of "whichever of the two broke its band
  by more", both refused; not run.
- The night rule on the options-expiry short too: one day a month and only the months against the night's side, so a handful of trades a year and no power to test; b258's plan also closed the question for further markets and lines, and b216 does not back a general reason; not run.
- After a refused trend ticket, no trend ticket the other way later that day (the day has changed its mind once): the order of the day's tickets (looks 50-56) and thirty-five splits inside the trend tickets (looks 70, 74) found nothing stable besides the night's side, and it
  would drop tickets from the side that earns; not run.
- The account's swing brake set again now that about a quarter of the trend tickets are gone (a calmer account, so the brake may bite at the wrong level): looser means bigger sizes, which Dru has ruled out, b207 found every brake setting within 2%, and the rule's own account runs
  already had the brake in them; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (26 Dec, 15:46 UTC):** one new email (15:01 UTC, "none this pass"): no ideas offered, a recap of the 12:46 UTC lab run.

**Lab ideas considered (26 Dec, 15:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; the main session's b276 (the weak slices) is pre-registered and under way; the lab keeps 170-179; read first: the plan of b276, the numbers of looks 87 and 88):**
- Euro/yen bought at 11:00 New York and sold at 16:50, before the swap: the best number of this run. Look 88, after the account's cost: +2.0 / +3.4 / +1.5 / +1.5 bp a day (2005-11 / 2012-15 / 2016-20 / 2021-26, t 2.3 / 4.1 / 2.5 / 2.8), some 370 bp a year at 1x since 2021.
  But look 88 is the main session's, minutes old, and it may be about to ask the account (two plans for one question, as with b170); every year has now been read, so nothing unseen is left to confirm it; and Fridays give nothing (+0.15), a day filter that would be fitted. Left to the main session; not run by the lab.
- The always-on Nasdaq out over the last half hour (15:30 to 16:00; look 87: -1.3 / +1.2 | +0.1% a year in 2010-15 / 2015-20 | 2021-26 for some 2% of the swing): getting out and in again costs 0.72 bp a day, close to 2% of the account a year at full weight, to save a slice that is worth about nothing; loses by arithmetic; not run.
- The always-on Nasdaq by day only while a long ticket is open (without one it pays 0.65 in 2015-20 and 0.79 in 2021-26, with one 1.72 and 1.37): the part to be dropped still makes +3.2 and +7.7% a year, it adds a round trip on nearly every day, and it is a wider cut than b222 and b259, both not passed, while b276 asks about the weakest part of it now; not run.
- No rule tickets while yesterday's VXN is under 15 (pay -3.9 in 2010-15, 0.3 in 2015-20): since 2021 there was one such day with a ticket, so the confirmation years cannot answer it and the live bot would hardly ever use it; not run.
- No always-on Nasdaq over the weakest night of the week: the weakest one changes in every period (into Monday, Thursday, Monday, Tuesday), so there is no reason behind it, and the weekend version is b257, not passed; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b276 is the main session's to judge and log.

**Afternoon of 26 Dec (main session; Dru 15:26 UK: "we neeed to look deeper find our weaknesses nd supercharge our strategy"; no bigger sizes).**
**Look 87, the slice table (look87_*.json):** every slice of the strategy (core by night, day, side of the morning, weekday; tickets by rule, side, hour, calm or lively market, first or later of the day) with what it earns for the share of the swing it adds. About 97% of the swing is the Nasdaq: core some 40%, tickets 60%. Weak in most periods: the core by day after a morning in the lower half of the night, the ATR band, tickets from 14:00.
**b276 = NONE OF THE THREE IS CONFIRMED (BATCH276_PREREG.md):** on 2021-Oct 26 they earned 1.24, .79 and .53 of their keep (under .5 was asked). Nothing to cut. (Careful with the table: "lower half of the night" is known only when the opening candle has closed, 09:35, so the core's first five minutes in it are hindsight; the batch asked from 09:45.)
**Look 88 (look88.json), do currencies fall in their own working day, by year 2005-26, this account's costs:** yes, small: EURJPY bought 11:00-16:50 New York Sharpe .86 / 2.0 / 1.1 / 1.1 after costs (2005-11, never asked before / 2012-15 / 2016-20 / 2021-26), EURUSD sold 06:30-08:00 .84 / 1.5 / 1.4 / 1.3, USDJPY sold 09:55-11:25 Tokyo 1.5 / 1.4 / 2.0 / .8; GBPUSD and EURGBP nothing, EURUSD bought in the afternoon dead since 2021.
**b277 FAILED, closed for good (BATCH277_PREREG.md, batch277.json): a machine that picks such hours itself, every 1 January from all the years before** (17 pairs, 88,128 windows of 1 to 6 hours, |t| 5, at most four, never two at once): +1131 / +598 / +365 bp a year at 1x (2010-Aug 15 / Sep 15-2020 / 2021-26), Sharpe 2.1 / 1.0 / .7, t 1.8 since 2021 where 2 was asked, and -83 bp with half a basis point more cost. Every variant above 0, 15 of 17 years, unrelated to the Nasdaq (.07 / .11): the habit is real and wears thin, what a picker picks beside the three known ones loses. No other hours, holds, pairs or thresholds.
**Look 89 (look89_*.json), what kills accounts in the steps:** no single part. From the last high to the end (12 to 29 sessions, two or three days under -2%, the worst about -3.5%) the loss was the ATR band's and the core's in 2010-20, four fifths the core's in 2021-23, two thirds the noise trend's in 2024-26. Dropping any one part helps in one period and hurts in another; only less of everything makes accounts live longer (and slower, b272): the weakness is one market, not one rule.
**Not a trading idea, but the hole that would have stopped everything:** the login key at the broker lasts 30.4 days and was made on 9 December, and a server that is switched off lets the jobs wait in GitHub's queue without a word. `.github/workflows/prop-watch.yml` now watches both (and prop/STOP) and tells the owner through an issue; it never touches the account.
**Look 90 (look90_lockbox2010.json):** what the night rule never sees. Ten years hold six trend signals from inside the overnight range that later leave it, and 32 second tries after a stop at +.05R: nothing to gain by re-entering.
**b278 = NOT PASSED BY ONE LINE OF EIGHT, an option for Dru, not loaded (BATCH278_PREREG.md, looks 91 to 93): THE TOKYO TRADE LEAVES TOO EARLY.** Look 88 showed USDJPY falling until 11:25 Tokyo on every kind of day; the bot sells it at the 09:55 fix on Gotobi days and is out at 10:30.
Same trade, size and stop, out 55 minutes later. R a year, 10:30 -> 11:25 (minute middles, this account's costs): 2005-09, never asked before, 10.8 -> 15.0 (Sharpe 2.65 -> 2.71), 2010-Aug 15 3.2 -> 6.0, Sep 15-2020 6.5 -> 10.7 (1.55 -> 1.81), 2021-26 6.5 -> 9.5, but its own Sharpe there 1.47 -> 1.40, and "not lower" was asked: that is the missed line.
Look 92, real highs and lows since 2005: +.04R a trade, t 3.4 (1,575 trades), more in 18 of 22 years, no losing year (worst 0.0R, 2013); 2-5% stopped at 10:30, 6-11% at 11:25. The old trade itself is confirmed on 2005-09 (+3.9 bp, t 6.5).
In the account (batch278.json, information): money of one account over two years +23 / +16% (2015-20, full / half edge), +6 / +4% (2021-26), funded +2.1 / +2.3 and +.9 / +.3 points, alive up in all four; with the extra hour worth half +12 / +7 and +0 / 0%, worth nothing +2 / 0 and -5 / -5%.
Look 93, the real years day by day (2,280 starts since Sep 2015): funded within a year 79.0 -> 80.8%, money after two years 9,884 -> 11,307, better for the starts of seven years of ten, worse for 2019 and 2022. Ready on the branch `tokyo-late` (one switch, `LATE`). By its own plan no other exit, stop or hour of this trade may be looked at.
**Look 94 (look94.json), what living with it is like (all parts, steps' sizes, night rule on, after costs, without the firm's limits; Sep 2015-2020 / 2021-26):** the ten best days of a year bring as much as the whole year (1.04 / .93 of it), the ten worst take .59 / .47; 2.6 / 2.4 losing months a year, usual month +5 / +6%, worst -25 / -19%; longest wait for a new high 151 / 105 trading days; twelve days a year missed by chance cost 2.9 / 3.8% a year, one time in ten 7 to 8%.
Money by part, % a year: core 22 / 22, tickets 29 / 46, Tokyo 5.7 / 5.9 (out at 11:25: 10.0 / 7.8), currencies at 1x 3.9 / 3.7; swing 15 / 20, 27 / 25, 4.4 / 4.1 (6.1 / 6.2), 1.8 / 1.5; none of the small two moves with the core (-.1 to +.07). The small two are the best money per unit of risk in the account.
**The server, 26 Dec:** on 24 Dec at 06:01:22 UTC Ubuntu's daily update installed a new libc and restarted the GitHub runner, which kills whatever job is on it; nothing was, but from 29 Dec a currency ticket is open from 06:00 to 06:10 UTC. `server-updates.yml` (run the same day): the runner is left out of update restarts, both update timers stand at 03:40 and 04:00 UTC (no bot job between 02:45 and 05:40), the runner comes first for processor and disk.
**The watcher, 26 Dec:** a self-test showed that GitHub does not wake `prop-watch.yml` for jobs started by another workflow's token, which is every real job; the alarm chain now starts it itself.


**Gemini ideas not run (26 Dec, 18:46 UTC):** one new email (18:01 UTC, "none this pass"): no ideas offered, a recap of b276 to b278 and looks 89 to 94.

**Lab ideas considered (26 Dec, 18:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the plans of b277 and b278, the numbers of looks 88 and 94):**
- Euro/yen bought at 11:00 New York and sold at 16:50, asked of the account (left to the main session at 15:46 UTC): b277 has since answered for the whole family. A picker that knew only the past failed on 2021-26 (t 1.8, below zero with half a basis point more cost), and its plan allows no other hours or pairs.
  This one window was seen in every year before anybody could ask it, so a good account number would prove nothing new; not run.
- Half of the Tokyo trade out at 10:30 and half at 11:25 (keep most of b278's extra money and calm its Sharpe since 2021, the one line it missed): this repairs a failed line on the years that showed it, and b278's plan closes every other exit of this trade; not run.
- In the steps, after a day with a short ticket, buy the always-on Nasdaq back at 16:00 instead of 15:56 when the 15:50 minute pushed down (the closing push carries on to 16:00, b235): a clear reason and nothing to tune, but only some ten such days a year (rough estimate), with less than half of a 3.8 bp move left at 15:56,
  so about 0.2% of the account a year; far too small to measure; not run.
- The closing ticket on US half days (the same closing orders, three hours earlier): about three days a year and a ticket on roughly one in three of them, so one trade a year, no power; the bot's Nasdaq tickets also stay out on half days by design; not run.
- A currency ticket in another pair at 09:55 Tokyo on Gotobi days (the currency program skips that minute because the dollar/yen trade opens then): two trades opened at the same moment is what The5ers' page on several trades at the same time forbids, and waiting a minute or two is the same bet one step later (refused 25 Dec, 09:45 UTC); rule risk, not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b276-b278 are already judged and logged by the main session.


**Gemini ideas not run (26 Dec, 21:46 UTC):** one new email (21:13 UTC, "none this pass"): no ideas offered, a recap of the 18:46 UTC lab run.

**Lab ideas considered (26 Dec, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the code of the options-expiry rule, the numbers of looks 83 and 94):**
- The options-expiry morning short (NQ + ES, 09:31 to 12:00) on the other Fridays too, when the weekly options run out: the big monthly index options are settled at the open, which is the reason for a move back during that morning; the weekly ones are settled at the close, so on those Fridays the reason is missing.
  It would also be some 40 more mornings a year short, with the always-on Nasdaq out meanwhile. (The rule's code has a switch for the other Fridays, `placebo`, but no result of it is written down in research/ or here.) No reason behind it; not run.
- The night's side decided by a vote of the Nasdaq, the S&P 500 and the Dow instead of the Nasdaq alone: the three mostly share the night's side, so a vote would mainly change days near the middle of the range, and look 83 found the cut there is not touchy (from -.5 to 0 the same R a year); nothing to win; not run.
- A trend ticket sized by degrees with the night (full in the right half, half size a little on the wrong side, none far on the wrong side) instead of yes or no: look 83 again, the stretch where it would differ earns about nothing either way, and it brings two more settings on years that have all been seen; not run.
- Payout asked for right after one of the year's big days (look 94: the ten best days bring as much as the whole year), so the gain is out before it can be given back: payout timing, refused before; taking money out sooner lowers the cushion that keeps a funded account alive (every payout in full cost 15 to 16%), and nothing says a loss follows a big day; not run.
- Everything at half size the day after the account made 3% or more: the swing brake already makes sizes smaller after a wild day, looks 50-56 found no order in the results that could be used, and b275 asked it for the nights after strong closes and did not hold; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (27 Dec, 00:46 UTC):** one new email (00:22 UTC, "none this pass"): no ideas offered, a recap of the 21:46 UTC lab run.

**Lab ideas considered (27 Dec, 00:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the numbers of looks 84, 88 and 89, the notes on b278):**
- A limit for the week (down 5% since Monday: no new tickets until next Monday), because look 89 has accounts dying over 12 to 29 sessions and not in one day: stopping after losses is the drawdown-brake family that has failed every time (b94, b108, b135, b180),
  looks 50-56 found that bad months do not follow each other, and a pause makes the way back slower; not run.
- Part of the always-on Nasdaq held in the DAX or the Dow instead (look 89: the weakness is one market, and both cost only .6 bp a round trip): the same idea as the S&P 500 blend, which made less money everywhere (b110, refused again on 24 Dec); share indices tend to fall together on the days that hurt,
  so the swing would hardly shrink. A second market has to move on its own, like the yen and currency trades do; not run.
- The always-on Nasdaq's size set by the VXN of the moment instead of its last daily close (quicker to shrink on a wild day): we only hold daily VXN, so neither era can be rebuilt; not testable, and the core's size is closed (b194); not run.
- The later Tokyo exit (b278, waiting for Dru) not used on days the Bank of Japan announces its decision: 11:25 Tokyo normally comes before the announcement, there are only about eight such days a year and few of them are also fix days, and b278's plan closes every other exit of this trade; not run.
- Tickets only in the first Step's opening week, the always-on Nasdaq joining from the second Monday (no night risk while the account has no cushion): a new clock on "core joins later", refused on 25 Dec and before, and b272 found that a smaller core in the steps makes the ladder slower; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (27 Dec, 03:46 UTC):** one new email (03:07 UTC, "none this pass"): no ideas offered, a recap of the 00:46 UTC lab run.

**Lab ideas considered (27 Dec, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the numbers of looks 88 and 94, how the bot rounds its sizes):**
- The rounding left over from one currency ticket carried into the next (the smallest step is 1,000 units, so a 1x ticket on a 5K can be some 10% too big or too small): the bot already rounds to the nearest step, so the errors go both ways and mostly cancel,
  and the whole currency part makes about 4% of the account a year (look 94); too small to measure, and it would now and then make a ticket bigger; not run.
- No long trend ticket while the always-on Nasdaq is already down 1% on the day (look 94: on the ten worst days of a year the core and the tickets lose about half each): those ten days are only known afterwards; as a rule it is the daily loss guard (refused 20 Dec) and one more split of the trend tickets,
  after thirty-five that gave nothing but the night's side (looks 70, 74); not run.
- The Tokyo trade paused for some weeks after Japan steps in to buy yen (the dollar/yen then trades on other people's orders): as far as I know that happened only in 2022 and 2024 within our two eras, so the ranking years hold no case at all; no power; not run.
- The always-on Nasdaq at half size over the night of a US presidential election (a known date, a wide swing either way): three such nights in both eras together, no power; not run.
- The always-on Nasdaq of a new account bought in thirds over three closes (less hangs on one bad first night): the "core joins later" / ramp family, refused several times, most lately at 00:46 UTC today, and b272 found that less core in the steps makes the ladder slower; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (27 Dec, 06:46 UTC):** one new email (06:11 UTC, "none this pass"): no ideas offered, a recap of the 03:46 UTC lab run.

**Lab ideas considered (27 Dec, 06:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the plan of b278, the notes on looks 12, 50-56 and 83):**
- The night rule's range without the thin first hours after the 18:00 reopening: look 12 already has the range since 20:00, and it splits the 2015-20 tickets less well than the full night (+.20 against +.28R), while looks 12 and 83 closed the question of how to measure the night; close variant, not run.
- The trend ticket only when the Russell 2000 is also moving that way at the signal (a broad move should last longer): other markets at the moment of the signal gave nothing in looks 50-56, and it is one more split of the trend tickets after thirty-five that gave nothing but the night's side (looks 70, 74); not run.
- After the firm doubles a funded account, the old size in dollars until some profit is there (a new level starts without a cushion): in per cent that is a start at half size, the cushion / ramp family refused before, and our notes leave that point for one new look when the account reaches 10K; not run.
- The Tokyo fix trade only on the last such day of a quarter, when companies settle most (or sized up there): four days a year in place of some seventy gives no power, and the sized-up version is a bigger size, which Dru has ruled out; not run.
- No tickets while the US government is shut down (the economic figures that move the morning do not come out): as far as I know only a few such spells in both eras together, so no power, and a day without figures says nothing about the side; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (27 Dec, 09:45 UTC):** no new "ARGON LAB IDEAS" email since 06:11 UTC (already handled) - nothing to run.

**Lab ideas considered (27 Dec, 09:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b243, b247, b278 and look 94):**
- One currency ticket split in half over the two most pushed pairs, same total size (one pair's own noise counts for less): the two are mostly one bet on the same currency, the second half goes into the pair with the smaller expected gain, two orders in the same second is
  the rule risk that stopped the second ticket on 25 Dec, and the whole currency part is about 4% of the account a year (look 94); not run.
- Currency tickets off from 24 December to 2 January (thin books, the banks behind the fixes on holiday): some five trading days a year, no power, the same reason as every Christmas skip before; not run.
- No new Nasdaq ticket for the rest of a day on which US trading was halted for all shares (the 7% fall that stops the market): as far as I know that happened on four days, all in March 2020, so none in the confirmation years; no power; not run.
- The Tokyo trade in two halves, dollar/yen and euro/yen (less hangs on dollar news during the night): the trade rests on importers buying dollars, so euro/yen carries the reason only second-hand; the yen crosses beside this trade were refused before for that,
  and it would again be two orders at once; not run.
- After a payout, tickets at a smaller size until the money taken out has been earned back (the cushion is thinnest then): the funded cushion of b213 already ties the tickets' size to the room that is left, and a second clock on the same thing is the cushion / ramp family refused before; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (27 Dec, 12:46 UTC):** no new "ARGON LAB IDEAS" email since 06:11 UTC (already handled) - nothing to run.

**Lab ideas considered (27 Dec, 12:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, currency tickets watching first; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: look 10 on the size of the night, look 83, the notes on b257, b258 and b278):**
- The night rule left out when the overnight range is very narrow (the side of a tiny range should say little): look 10 found the size of the overnight range tells nothing stable, look 83 found the rule not touchy around its cut, and it would bring back tickets from a group that lost 0.12R each in 2021-26 (b214); one more setting on years that have all been seen; not run.
- The always-on Nasdaq out only over the three-day weekends (the longest time without a way out) instead of over every weekend: a slice of b257, which already took weekends and holidays together and did not pass; some eight nights a year (rough estimate), so no power of its own; not run.
- The Tokyo fix trade left out on the days when the payment date falls on a weekend and moves to Friday, or only taken on those: some seventy trades a year cut into two uneven groups, a filter on a trade that is confirmed as it stands, and the other side of the "stacked Gotobi" size-up refused before; not run.
- The Tokyo fix trade only while US interest rates are well above Japan's (holding dollars pays, so importers might wait less): the gap was close to nothing for the first years of 2010-20 and moves in one or two long waves, so it splits the calendar into eras and not into comparable days, and the reason could as well point the other way; not run.
- Tickets smaller for the rest of a week in which the account is already up 4% (keep a good week): the results after good weeks were asked before (a little less, p .05, then nothing) and closed with "no size tilts by recent results", and look 94 has the ten best days bringing as much as the whole year, so any cap on good spells risks missing them; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (27 Dec, 15:46 UTC):** one new email (15:03 UTC, "none this pass"): no ideas offered, a recap of the 06:46, 09:45 and 12:46 UTC lab runs.

**Lab ideas considered (27 Dec, 15:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade now out at 11:25; "no bigger sizes" kept; one batch running (b281, the main session's), one slot free; the lab keeps 170-179; read first: the plans of b279 to b281, looks 95 to 102, the answers of b279 on 2021-26):**
- Of the clock book only the half-past-one habit, and only when the VXN is above its year's median (look 102: +14.5 / +6.6 bp against +.2 / +.9): some 15 to 25 trades a year, picked as the best of many splits on years already seen, and it is a slice of b281, which is running now; its answer comes first; not run.
- The closing ticket kept from 16:00 to 16:45 when the last two minutes go its way (no extra round trip; look 99: +3.5 / +2.0 bp before costs): the same bet as b281's fifth habit, on a part of its days and only once funded; a close variant of a running batch, not run.
- Each habit of the clock book only when the S&P 500 makes the same push at that minute: look 102 already splits it and the halves disagree (six o'clock: just as strong +1.4 / +6.1 bp, weaker +6.1 / +2.0); one more filter with nothing steady behind it; not run.
- QuantLab's breakout left out only when the price is just inside yesterday's range (up to a quarter of it; look 98: -.86 / -.54 R): b279 asked all of "inside yesterday's range" of 2021-26 and those tickets earned as much as the others there (+.35 against +.34 R); a narrower slice after that answer is fishing; not run.
- The Tokyo trade's stop raised to its entry price at 10:30 Tokyo for the added 55 minutes (the extra time can then no longer turn a gain into a loss): break-even stops on this trade failed before (b136, b137), and the longer hold was tested with the stop left where it is; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. b279, b280 and b281 belong to the main session, which is still working on them (b281's account step was running at 15:46 UTC), so their verdicts are left to it and are not judged here.

**27 Dec 2026, afternoon (main session; Dru 13:57 UTC: "fine also keep looking look for more on the nasdaq itself use everything weve looked at before try combining strategies look for more asw use all ur power"; "fine" = his yes to the later Tokyo exit, on main since 14:02 UTC; no bigger sizes of anything).**
**Looks 95 to 98 (2010-20 only), combining what is known.** Look 95: the proven clock effects used to time what is held already (tickets kept to 16:00 on a strong 15:50 push, QuantLab five minutes later, the core out while the clock points down): about +4% of the account a year in both halves. Look 96: the ATR band only with the night's side and a high VXN, QuantLab's breakout 5 to 20 minutes later. Look 97: about 2,000 pairs of 33 facts known at the entry, for each rule, with luck measured by shuffling: nothing beyond luck for the trend rule; for the ATR band "with the night's side and VXN over its year median" (11 of 11 years above 0 on the Nasdaq), for QuantLab "the 09:35 price still inside yesterday's range" (loses). Look 98: both are plateaus, not points.
**b279 = THREE OF FOUR DO NOT HOLD (BATCH279_PREREG.md, asked once of 2021-26, 14:33 UTC):** the ATR band's best pair: kept +.074R, left out +.062R, four markets +.01, t .2; QuantLab inside yesterday's range earns +.20% a ticket, past it +.18%; tickets kept to 16:00 +3.9 bp in 2021-23, -3.3 in 2024-26. The best pairs of two thousand looked perfect for eleven years and are nothing since: trimming tickets by pairs of facts is closed. HOLDS: the always-on Nasdaq out from 15:51 to 16:00 after a strong 15:50 minute down (+3.3 bp after its round trip, t 2.2, both halves, about 40 days a year).
**b280 NOT PASSED, BY A HAIR (BATCH280_PREREG.md, batch280.json).** Step 1: QuantLab waiting to 09:40 when the opening line is against it: +.01% a ticket, t .2: every wait of QuantLab is closed. Step 2, the core steps aside at two moments (opening line down 09:28 to 09:40, strongest third; strong closing push down 15:51 to 16:00): money of one account over two years +9.3 / +5.1 | +8.9 / +7.0% (2015-20 full / half edge | 2021-26), but funded -.67 points in one cell where -.5 was allowed. The opening aside alone keeps every line (+9.5 / +5.1 | +8.0 / +6.6%), the closing aside alone is worth nothing (+.1%). In all ten attacks no cell ever had less money (+5.3 to +12.7% on average).
**Look 99 and part of b281, AFTER THE BELL, DOES NOT HOLD:** the push of the last two minutes before 16:00 carried on to 16:45 in all eleven years of 2010-20 on the Nasdaq and the S&P 500 (+2.4 bp from 16:01, t 3.9); 2021-26 from 16:01 +1.8 (t 1.6), S&P +1.2, Dow -.2, Russell +.9: what is left happens in the first minute after the bell.
**Look 100 (six o'clock):** the night's move at 06:00 New York, at least its usual size, is partly given back until 07:30 (+2.2 / +5.3 bp in the two halves of 2010-20, S&P +.8 / +2.4). **Look 101, THE CLOCK BOOK:** eleven small habits of the Nasdaq at fixed minutes, each at 1x after 1 bp: unrelated to each other (largest .32) and to the live strategy (-.09 to .03); the four picked on 2010-Aug 15 alone made +9.9% a year at 4.8% swing (Sharpe 2.05) in Sep 15-2020. Look 102: the S&P's agreement, bigger pushes and a high VXN make each of them better before costs; no limit needed.
**b281 PASSED, for Dru to decide: THE CLOCK BOOK (BATCH281_PREREG.md, batch281.py, openticks_clock.json, batch281.json).** Four small habits at fixed New York minutes, always at the size of the always-on Nasdaq of that day: the clock points up = one more ticket of that size (server stop half the 14-day range), down = the always-on Nasdaq steps out; never a short; nothing while a short rule ticket is open.
- *Six o'clock*: the night so far at least its usual size (20 sessions), faded 06:00 to 07:30. 2021-26, asked once: +2.9 bp before costs (558 nights, t 2.6; 2021-23 +4.9, 2024-26 only +1.0), S&P +2.2, Dow +1.1, Russell +3.4, another broker's CFD +2.7: holds.
- *Half past one*: the push 13:29 to 13:34 at least twice its usual size, followed to 14:19: +8.2 bp (189, t 2.8), S&P +6.2, Dow +1.6, Russell +5.9, CFD +8.9: holds. *Opening line* (b268) and *closing push* (b235; in the steps only) as they are. After the bell: out (above).
- Real cost on the account's own ticks since July 2025: spread .84 to .86 bp at 06:00, 07:30, 13:34 and 14:19; six o'clock +1.4 bp after it (137 nights), half past one +2.2 (49): right sign, small, the second half of 2026 below zero.
- Account (1.1 bp a round trip, one 5K, two years, 2015-20 full / half edge | 2021-26): money +30.6 / +17.5 | +24.6 / +14.4%, funded +1.7 / +.3 | +2.1 / +1.8 points, within three months +3.0 / +1.1 | +4.6 / +1.8, alive +4.1 / +1.0 | +3.3 / +1.9: every line met. All parts together 64.8 -> 72.6% and 81.3 -> 89.6% a year at the same swing (Sharpe 2.00 -> 2.23, 2.31 -> 2.53).
- Attacks (money never lower in any cell): 1 bp dearer +12.1 and two thirds of the edge +11.0 (both miss the funded line in one cell), a minute late +19.1, 2020 left out +14.9, other draws +21.4, blocks of 5 / 63 days +19.8 / +25.1, three years +23.4, without the opening line +8.8, without half past one +19.5, without the closing push +21.5, without six o'clock +13.1 (funded line missed).
- Only the stepping aside, no extra tickets: +14.1 / +8.1 | +10.5 / +7.4%, passes too.
**Look 103 (real days in their real order, a new 5K every day since Sep 2015):** funded within three months 57 -> 62%, within a year 81 -> 85%; money after one year $2,755 -> $3,634, after two $11,307 -> $11,743 (middle 11,401 -> 13,889). The book by year in % of the account: 2016 +5.4, 2017 +1.7, 2018 +8.6, 2019 +4.6, 2020 +20.6, 2021 +11.2, 2022 +17.7, 2023 +6.7, 2024 -4.3, 2025 +9.7, 2026 +7.7; since 2 November 2026 -2.5%.
**Look 104 (placebo minutes):** six o'clock stands on a hill (05:40 to 07:00 in 2010-20, 04:30 to 06:20 in 2021-23) that has nearly gone flat in 2024-26; half past one is only about two scatters above the other five-minute marks: the least certain part. **Look 105 (simpler versions, average of the four cells):** six o'clock + opening line alone +19.2% with every line met (+9.6 at two thirds of the edge, 0 at one third, -8.2 with no edge at all); opening line alone +10.5; the opening line only stepping aside +6.3 (+.4 with no edge at all). So the offer to Dru is six o'clock + opening line. Built on branch clock-book, OFF.
**Look 107 (the version on offer, six o'clock + opening line, with everything the whole book was asked):** money +29.4 / +18.0 | +19.6 / +9.7%, funded +1.4 / +.6 | +1.3 / +.6 points, every line met; two thirds of the edge +9.6 (every line), a minute late +16.0, 2020 left out +13.8, 1 bp dearer +10.7 (-2.0 in the weakest cell), no edge at all -8.2. All parts together 64.8 -> 71.8% and 81.3 -> 87.1% a year at the same swing (Sharpe 2.00 -> 2.22, 2.31 -> 2.47).
Real days in their real order: funded within three months 57 -> 62%, a year 81 -> 84%; money after one year $2,755 -> $3,559, after two $11,307 -> $11,395, so level there. By year 2016 to 2026: 5.5, 2.4, 8.8, 4.5, 15.5, 10.2, 12.0, 3.9, -4.0, 5.8, 6.1% of the account; since 2 November 2026 -1.8%. Dress rehearsal of the program itself on the account's own past minutes (339 sessions since 29 July 2025, clock_replay.py on the branch): 336 the same decision, the other three are the first days, when the 14-day range does not exist yet;
six o'clock 132 trades, +1.1 bp each after the spread, the opening line 124, +2.7: about 3% of the account a year on his own prices.
**Look 108 (Dru: "see if it truly works"; six lines written down before the run, 2021-26 after costs): SIX O'CLOCK FAILS THREE OF SIX, THE OPENING LINE MEETS ALL SIX.** Six o'clock: 95% range of the net average -.3 to +4.0 bp, without its ten best trades below cost (+.8), chance of being above cost since 2024 47%; the first half of its history was real (best of 250 like cells by luck t 2.6, it 5.3), it has worn off: offer withdrawn, stays OFF.
The opening line: net +4.9 bp (508 mornings, 95% range +1.7 to +8.3), +5.9 with the market's own drift taken off, still +3.9 before cost without its ten best, stronger half +8.8 against +3.3, since 2024 +4.0 before cost (91% above cost), DAX +2.2, Nikkei +2.9, FTSE +.2 at the same New York minutes with their own night (2010-20 +1.6, +3.7, +2.2). Alone in the account +10.5% on average, funded line missed in one cell (look 105).
**Looks 109 and 110 (27 Dec, evening): THE OPENING LINE IS REAL BUT LESS THAN HALF AS BIG AS TOLD: offer withdrawn, stays OFF.** Correction: its minutes were found with both eras in view (look 69), so look 108's luck figures did not count the picking. Look 109, a machine that fits weights and picks minutes from the past only, 2013-26: net +3.3 bp (1,165, t 3.5), but +2.2 in 2021-26 (t 1.5) against +5.2 for the fixed minutes, which are the best of all 74 windows there; all windows as one +1.6 in 2021-26 (t 1.8, 2 asked), +.1 in 2024-26: two of three lines.
Look 110: nearly all of it comes from about 23 mornings a year after nights with a path over 1.5 times usual: Nasdaq net +4.5 / +14.4 | +17.2 / +10.7, Russell +18.0 (t 4.0), S&P +5.1, Dow +.3; all other mornings since 2024 -.1. Three of four lines (all windows as one on such nights t 1.9, 2 asked), and a split seen after the fact: not for the bot on these numbers; the lead worth keeping.
**b282 FAILED (BATCH282_PREREG.md; Dru: "adjust it then"): the opening line after wild nights only, every setting chosen on 2010-20 alone** (line, path over 1.35 times usual, 09:31 to 09:40). 2010-20 net +13.1 bp (288, t 6.0); 2021-26 +3.5 (187, t 1.1 where 2 was asked; +4.1 / +2.9 in the halves; +.1 without its five best). DAX +4.1 (t 2.9), Nikkei +4.7 (t 2.6), FTSE +.5 on 2013-26, so the habit exists, but on the Nasdaq it is too small now. Step 2 (the account) not run, as planned. The opening line is closed until there is new data.
**Look 106 (the first hour of a ticket, 2010-20):** no cheaper way in: QuantLab runs on from the first minute (three minutes later costs .3 to .45R), the trend rule and the ATR band stand still for a quarter of an hour (waiting, or a limit 10 to 50% of the stop cheaper: -.06 to +.005R). Closed.
Numbers 283-289 are free for the main session; the 3-hourly lab keeps 170-179.

**Gemini ideas not run (27 Dec, 18:45 UTC):** no new "ARGON LAB IDEAS" email since 15:03 UTC (already handled) - nothing to run.

**Lab ideas considered (27 Dec, 18:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: b279 to b281, looks 103 to 108, the numbers of look 108 on 2021-26):**
- The opening line only on the stronger half of its mornings (look 108: +8.8 against +3.3 bp before costs): the weaker half still earns more than the 1.1 bp a round trip costs, so leaving it out gives money away, and the split was read on 2021-26, so nothing unseen is left to confirm it; not run.
- The opening line fitted again every January on all the years before, instead of once on 2010-20 (2023 and 2024 were its weakest years, +1.5 and +.6 bp before costs): b277's yearly picker did not hold for the currencies, the line stands as it is, and 2021-26 has been read year by year already; not run.
- The opening line on the Nikkei next to the Nasdaq at the same New York minutes (look 108: +2.9 bp before costs, t 2.6): it costs about 1.0 bp, so less than half of the Nasdaq's gain is left, for a second order at the same moment, which is the rule risk that stopped the second currency ticket on 25 Dec; not run.
- The opening line left out on options-expiry mornings (the expiry short starts at 09:31, inside its twelve minutes): one morning a month and a signal on about a third of them, so some four trades a year; no power; not run.
- The opening line only as an extra ticket when it points up, the always-on Nasdaq never stepping aside (one round trip less to go wrong): the mornings it points down are the better ones (+8.7 against +4.3 bp, look 108) and look 105 has the stepping aside alone worth +6.3 of the +10.5%, so it drops the stronger half; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b279 to b281 and looks 95 to 108 are already judged and logged by the main session.

**Gemini ideas not run (27 Dec, 21:46 UTC):** two new emails (18:46 and 21:41 UTC, both "none this pass"): no ideas offered, recaps of the 18:45 UTC lab run and of b282.

**Lab ideas considered (27 Dec, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: looks 97, 109 and 110, the note on b282):**
- The opening habit after wild nights on the DAX and the Nikkei instead of the Nasdaq (b282: +4.1 bp, t 2.9, and +4.7, t 2.6): the two are picked from four markets after seeing the answer, and those figures already cover 2013-26, so nothing unseen is left to confirm it; b282 closed the opening line until there is new data; not run.
- The trend and ATR band tickets only after wild nights (b282's path measure on the tickets instead of the opening minutes): look 97 already had the busy night, by the same path, among its 33 facts for each rule, nothing beyond luck for the trend rule, and b279 closed trimming the tickets by such facts; not run.
- No new short ticket in the last half hour (the always-on Nasdaq must step out and come back, so a short time pays two extra trades): earlier last-entry times cost money in both eras (b130), and leaving the always-on Nasdaq in during the short would be two opposite positions, which the firm forbids; not run.
- The Tokyo trade only on evenings when the Nasdaq is falling (dollar/yen often falls with it, so the trade would cushion the always-on Nasdaq): a filter on what the market did just before the fix, the family b131 closed (the filtered days were not the better ones), and it drops a good part of some seventy trades a year; not run.
- QuantLab left out on the first session after a US holiday (yesterday's range and the night's range then span a longer break): some nine mornings a year and a ticket on only part of them, so no power, and looks 50-56 found nothing in holiday weeks; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b282 and looks 109 and 110 are already judged and logged by the main session.

**Gemini ideas not run (28 Dec, 00:46 UTC):** one new email (00:34 UTC, "none this pass"): no ideas offered, a recap of the 21:46 UTC lab run.

**Lab ideas considered (28 Dec, 00:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b103, b131, b209, b282, looks 50-56 and 90):**
**Look 111 (look111.py/json, 28 Dec, information for Dru, no strategy change): his 2027 plan from today's account, a 50K bought out of payouts at twice its price, by mid April or from July.** Paid out by the end of 2027 at three quarters of the edge, middle (2015-20 | 2021-26 | 2024-26): 5K alone $1,769 | 1,820 | 1,238; with the $99 Summer 50K 1,978 | 1,985 | 1,548 (bought by April 41 | 39 | 38%); with the $249 High Stakes 50K 1,513 | 1,559 | 943 (13 | 10 | 9%). By the end of 2028: 4,817 | 5,896 | 4,184; 13,486 | 13,505 | 9,598; 17,198 | 19,073 | 13,216. Nothing paid out: 5 to 7% (half edge 15 to 19%), the 5K replaced at most twice.
**Look 112 (look112.py/json, 28 Dec, information for Dru, no strategy change): which second account.** At three quarters of the edge, bought any time at twice its price, paid out by the end of 2027 / 2028, middle (2015-20 | 2021-26): 5K alone 1,769 / 4,817 | 1,820 / 5,896; $99 Summer 50K 2,118 / 13,825 | 2,120 / 13,786; $139 Winter 100K 1,834 / 16,006 | 1,940 / 18,534; $149 Summer 100K 1,863 / 21,486 | 1,898 / 20,621; $99 then $149 2,214 / 29,654 | 2,310 / 28,042. Blocking the exam weeks only costs a little (1,978 | 1,985 for the $99 one in 2027). The5ers' own FAQ (updated 30 Jul 2026): own trades may be copied across own accounts, several Bootcamp accounts excepted.
**Look 113 (look113.py/json, 28 Dec, information for Dru, no strategy change): FTMO 2-Step Swing in the 2027 plan.** Three quarters of the edge, middle paid out by the end of 2027 / 2028 (2015-20 | 2021-26): 5K then FTMO 50K 1,149 / 15,952 | 1,333 / 18,132, against the $149 Summer 100K 1,863 / 21,486 | 1,898 / 20,621; as the third account (5K > $149 > FTMO 50K) 32,630 | 32,802 by the end of 2028 against 29,654 | 28,042 for 5K > $99 > $149; with each firm failing one year in ten 25,562 | 26,028 against 24,181 | 23,326. Not for this bot: FTMO forbids 'one-sided bets', judges them case by case and recommends 1 to 1.5% risk a trade; the core is always long the Nasdaq with a stop about 3.7% away.

**28 Dec 2026, evening (main session; Dru 19:52 UK: "do a heavy look for strategies without overfitting look deep and hard").** Rule of the night: only questions never asked, on years or data never opened where they exist; plan first, then the numbers.
**Arithmetic first (goldticks_specs_all.json, the account's 63 markets):** no shares; a currency costs about 0.9 bp a night whichever way it is held (3 to 4% a year on both sides), so every slow currency strategy (trend over weeks, carry, value, positions of the big traders, interest rates) is closed by cost before it starts. Whatever is new has to be opened and closed inside one trading day.
**b283 = NO VERDICT (BATCH283_PREREG.md, batch283.json): trend tickets and the night rule on the daily bars of SPY, QQQ, DIA, IWM, 1993 to June 2010, years nobody had opened.** The stand-in from daily bars does not even see the night rule where minutes do (2010-26 +.018 of a day's range, t 1.2; t 2 was asked), so by the plan the old years say nothing. Read only: with the gap against the gap 1993-2010 +.036, t 2.1 (QQQ +.042, t 1.9; QQQ above 0 in all five periods), which is on the rule's side. Daily bars see no trend premium in any period, also not in the control: the tickets live from minutes and stops. For the always-on Nasdaq: nights pay in every period (QQQ week nights +5.7 / +6.5 / +4.0 bp in 1999-2010 / 2010-20 / 2021-26), days hardly (-5.9 / +2.2 / +1.5), weekends +5.0 / +1.6 / +3.1: no part that is never paid. T-8 to T-4 before a month's end is weak only before 2010.
**b284 = FAILED, nothing left to look at (BATCH284_PREREG.md, batch284.json): a day cut into blocks (Tokyo, London, New York morning, afternoon), does a block go on with or against the 1 to 60 days, the block or the hours before it?** 17 cheap currency pairs, gold and seven stock indices, both directions, 360 cells, chosen on 2012-18 only (t >= 2.5 after cost), so that 2019-26 could be the untouched exam. Not one cell got through (tossed days: none either), so 2019-26 was never opened for it. What is real is smaller than its cost: the strongest currency of the last hour gives back .51 bp in the next against the weakest (t 5.6; 2005-11 .89, t 7.0) and costs 1.7; the same half hour repeats itself by .18 bp (t 4.2; .38, t 6.0) and costs 1.1. Nearest: gold in the New York morning after a big five-day move, +5.2 bp before cost (t 2.6; 2005-11 +7.6, t 2.5), +3.3 after it (t 1.7). Closed: no other blocks, days, holds or limits.
**b285 (BATCH285_PREREG.md, batch285.json, batch285_luck.json, look114.json): three hours of the currency day on 2000-2004, minutes nobody here had opened (HistData.com, bid; second source Dukascopy from August 2003).** The three from look 88, to the minute, nothing else tried; b277 had closed the family for lack of a machine that finds them, not for lack of money in them. **A mistake, found and put right the same evening:** the first run read the old files with HistData's stated clock (EST all year), but they run on New York's own clock (look 114: in summer the 08:30 numbers sat at 09:30, 60 minutes away from Dukascopy); its numbers (H1 +2.61, H3 +.03 before cost) do not count. With the right clock, same plan, same lines: **H1 HOLDS: EURUSD sold 06:30-08:00 New York +1.72 bp a day after today's cost, t 3.5, all five years up (+.9 to +3.1), 19 of 24 neighbours up, second source +1.24 (t 1.6).** With look 88 that is 26 years: +1.72 / +.86 / +1.27 / +1.07 / +.97 bp a day in 2000-04 / 2005-11 / 2012-15 / 2016-20 / 2021-26, picked on 2012-26 only; 24 of 27 years up. H2 (EURJPY bought 11:00-16:50) +1.72, t 1.57 where 1.65 was asked, 14 of 14 neighbours up: not confirmed by a hair, stays closed. H3 (USDJPY sold 09:55-11:25 Tokyo on every weekday) +.11, t .2: not confirmed, stays closed. Luck on 2005-26, every day's sign tossed for all 70,336 windows at once: the best |t| is 4.0 in a middling world, 4.95 in 1 of 100; H1 has 8.1, H2 7.8, H3 9.0 before cost.
**b286 = PASSES (BATCH286_PREREG.md, batch286.json): H1 in the account at 1x, next to what runs now.** Money of one 5K over two years +10.3 / +4.1 / +11.4 / +9.5% (2015-20 full / half edge, 2021-26 full / half), funded .6 points more often in every cell, nothing paid out .7 to 1.0 points less often, first year +3 to +8%. Attacks: twice the cost +3.9 / 0 / +5.0 / +4.1%; a minute late +6.9 / +2.5 / +7.7 / +6.8%; other draws the same. If the habit were dead it would cost 4 to 7% of the money. By itself 2.2% a year at a swing of 2%, Sharpe 1.1 to 1.2, no link with the core (.02 / -.05), the tickets, Tokyo or the currency tickets; whole mix Sharpe 2.00 to 2.07 and 2.31 to 2.36. Lately weaker: +.26, +.97, -.66 bp a day in 2024, 2025, 2026. **Flagged for Dru; not live.**
**b287 = HOLDS (BATCH287_PREREG.md, batch287.json): the live Tokyo trade on 2000-2004, an exam it had never sat.** As live since 28 Dec (Gotobi days, sold 09:55, stop a quarter of a range, out 11:25): +4.3 R a year, t 1.75 (1.65 asked), four of five years up, second source +5.1 (t 1.3). Out at 10:30 as before 28 Dec: +2.0, t 1.1, so the later exit is also the better one there. Ordinary weekdays: +1.1, t .3. Same clock mistake in its first run (silent, +.6), same correction. The leg now stands on 26 years instead of 21.
**Look 115, H1 as it would really be traded (look115.json, 2005-26, after cost):** worst day at 1x -.98%, deepest hole 5.5% of the account in 22 years; a 60 bp server stop would have been hit on 21 days and changes nothing. Out at 07:57, clear of the German prices that come out at 08:00 on some twelve days a year, it keeps only +.57 of the +.93 bp: a good part of the habit is the last three minutes before 14:00 in Frankfurt, when many firms fix their rate. **Lately it hardly pays: 2024-26 +.19 bp a day (774 days, t .6), the last twelve months -.67.** So: real, old, small, and worn thin; my advice to Dru is to leave it on paper for 2027.
**lab/NURSERY.md, new:** seven frozen near-misses (H1, H2, H3, the opening line, six o'clock, half past one, gold's 20-day break) that are judged only on prices from 29 December 2026 on, on 31 March, 30 June, 30 September and 31 December 2027, with the ways up and out written down now. The 3-hourly lab does not touch it and does not add to it.
**b288 = FAILED, nothing chosen (BATCH288_PREREG.md, batch288.json): the rand, the krone and the zloty in their own working day,** the only instruments of the account whose prices nobody had ever opened (Dukascopy bid and ask; krone 2008-26, zloty from 2011, rand from 2012; the years before could not be had). The habit of the big currencies is there and larger before cost: 2008-16 the dollar rises 09:00 to 12:00 Warsaw +5.5 bp (t 5.4), 11:30 to 13:00 Oslo +2.6 (t 5.2), 10:15 to 11:15 Johannesburg +3.0 (t 4.4). But a round trip costs 3.3 to 4 bp here, the best window after cost has t 1.9 where 3 was asked, so 2017-26 was never opened for the search. The theory's own windows (read in both halves as planned) are flat before cost since 2017. Closed: no other hours, holds or limits.
**Look 116 (28 Dec, 21:43 UTC): the currency program's first day was right.** All six minutes on time (.003 to .005 s behind the server), 17 pairs each, and another broker's prices give the same pushes at every one of them (Tokyo 15:00: USDJPY 3.1 / 3.2 bp, EURJPY 3.9 / 3.9, GBPJPY 3.9 / 3.9); nothing was worth a ticket. `MODE = 'trade'` at 1x since 22:06 UTC (Dru's OK of 25 Dec), all 466 tests passed on it. First real minute: 29 Dec 00:00 UTC.
- The always-on Nasdaq out until the close once a long trend ticket has been stopped (the market has just gone against the day's side): the daily loss guard (refused 20 Dec) with a new trigger, two extra trades each time, and second tries after a stop earned next to nothing either way (look 90, +.05R); not run.
- A trend ticket closed at 11:30 New York if it is behind when London goes home (one large crowd of traders leaves): one more way out early, and looks 50-56 tried 25 of those and found nothing; the rule time stop at 13:00 was refused for the same reason; not run.
- The Tokyo fix trade also on the last working day before Japan's long holidays (companies settle ahead of the break): a clear reason, but only a few days a year and some are fix days already; no power; not run.
- The always-on Nasdaq booked at the day's end only when that turns the day into one of the 3 profitable days, instead of every day: the wait for those days is only 2 to 3% of the Step's days (leak finder) and the cost of trading the core is a thin slice (b115), so too small to measure; not run.
- The trend ticket on the DAX on days when the US market is shut (the bot is idle then): some nine days a year and a signal on only part of them, so no power, and the night's side on other stock markets did not hold (b258); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (28 Dec, 03:46 UTC):** one new email (03:33 UTC, "none this pass"): no ideas offered, a recap of the 00:46 UTC lab run.

**Lab ideas considered (28 Dec, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b110, b217, b231, b235, b237 and look 108):**
- The closing ticket only on days when the Nasdaq is at least 1% away from yesterday's close (leveraged funds must then trade with the day's move before the close): a clear forced buyer or seller, but 2021-26 is used up for the last ten minutes (b231, b235, b237), so nothing unseen is left to confirm it; not run.
- With the day's move on the Nikkei into Tokyo's own close (leveraged Nikkei funds do the same there): b217 already searched the whole day on the indices, follow and fade, at the account's costs and failed, and Tokyo moved its close from 15:00 to 15:30 in November 2024, so the minute itself changed inside the confirming years; not run.
- Gold around Shanghai's morning price setting (10:15 Beijing, Chinese buyers meet there): as far as I know it only began in April 2016, after the ranking years start, nothing says beforehand which way gold should go, and b217 already searched gold's whole day; not run.
- The always-on position in the Dow instead of the Nasdaq while the Nasdaq's expected swing is unusually far above the S&P 500's (calmer nights in the steps): a new switch on the blend with another index that made less money everywhere (b110), and the size already shrinks when the VXN is high; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (28 Dec, 06:46 UTC):** one new email (06:43 UTC, "none this pass"): no ideas offered, a recap of the 03:46 UTC lab run.

**Lab ideas considered (28 Dec, 06:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b28, b150, b247, b275 and b276, looks 50-56, 74 and 77, the account's costs per market):**
- A trend ticket closed as soon as the price falls back into the wrong half of the night's range (the reason the night rule let it in is then gone): one more early way out, the family that failed in b28 and in the 25 tried in looks 50-56, and the night's side was only shown to matter at the entry; not run.
- The Norwegian krone with the central bank's daily buying or selling for the state (as far as I know the daily amount is announced a month ahead, so the side is known beforehand): a real forced trader, but known to everybody in advance, a round trip in the krone costs 3.3 bp on the account, and we hold no history of the announced amounts; not run.
- The always-on Nasdaq out from 08:29 to 08:31 on the mornings of the US jobs report (no jump against a new account): some twelve mornings a year, no historical release calendar in the repo, a round trip each time for a jump with no known side, and look 77 found the moves after such jumps unsteady; not run.
- No currency ticket at 10:00 New York on days when large currency options run out at that hour (their hedging can hold the price in place): it needs the size and level of those options, which we do not have for either era, and b247 found the same share of a push comes back whatever the pair, the crowd or the size; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (28 Dec, 09:46 UTC):** one new email (09:22 UTC, "none this pass"): no ideas offered, a recap of the 06:46 UTC lab run.

**Lab ideas considered (28 Dec, 09:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b159, b242 to b247 and b278, look 47, the test on the account's own past quotes):**
- No currency ticket when the same pair was pushed the same way at the same minute the day before (a big order worked over several days should not come back): a clear reason, but one more split of the same pushes after b245 to b247 kept none, and every year it could be judged on has been seen; not run.
- Currency tickets back to a smaller size by themselves if the first 60 real fills cost more than the test assumed: a sound thing to watch from 29 December, but history has no fills of ours, so no batch can judge it; it is a watch for Dru and the main session, not a strategy test; not run.
- The currency machine learns the Swiss franc pairs only from after January 2015 (the central bank held the franc to the euro until then, so the old minutes mislead): it could only change the tickets of 2015 to 2020; the five years the live bot learns from no longer reach back that far, so nothing would change for the account; not run.
- The Tokyo trade left out when the US was on holiday the day before (importers' dollar orders may shift by a day): only a handful of such fix days a year; no power; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (28 Dec, 12:46 UTC):** one new email (12:37 UTC, "none this pass"): no ideas offered, a recap of the 09:46 UTC lab run.

**Lab ideas considered (28 Dec, 12:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b231 to b237, b242 to b247, b251, look 102):**
- The closing ticket left out on the big index reshuffle days (third Friday of March, June, September and December, and the Russell day in June: the closing orders then belong to a known swap of single shares, not to a view on the index): a clear reason, but five days a year and a ticket on only part of them; no power; not run.
- No currency ticket in the weeks when New York and London have changed their clocks but not together (a crowd that sits in one city then acts an hour off for a minute learned in the other city's time): about four weeks a year, and the machine already looks for each habit on three clocks of its own, so most minutes should sit on the right one; one more slice of the same pushes after b245 to b247 and b251 kept none, all years seen; not run.
- The closing ticket only when the S&P 500 makes the same push in the 15:50 minute (orders for the whole market, not for a few Nasdaq shares): a sound reason, but the two nearly always move together so it would cut little, and 2021-26 is used up for the last ten minutes (b231, b235, b237), so nothing unseen is left to confirm it; not run.
- No currency ticket in the first Tokyo morning after a weekend (a push then may be weekend news and not a fixing order): a weekday split of pushes that b247 already sorted by its stand-ins for news without keeping any, and every year has been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged (look 112 of the main session is still running).

**Gemini ideas not run (28 Dec, 15:45 UTC):** one new email (15:29 UTC, "none this pass"): no ideas offered, a recap of the 12:46 UTC lab run.

**Lab ideas considered (28 Dec, 15:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; read first: the notes on b146 to b148, b194, b247, looks 106, 112 and the plan of look 113):**
- The always-on Nasdaq smaller in the weeks before the quarterly results, when many US companies pause buying back their own shares (a large steady buyer is away): those weeks are roughly a third of the year, so it cuts a third of the core's gain unless they really are weak, it is a calendar tilt of the core (that family failed, and the core's size is closed, b194), and we hold no dates of each company's pause; not run.
- The noise trend's band from the median instead of the average of the last 14 days (one wild day then no longer widens it for 14 sessions): a close variant of the clean-up refused on 24 Dec (Fed days and half days left out of that average); b146 found the neighbouring settings all alike, and b147 / b148 closed variants of this rule on these eras; not run.
- No euro currency ticket on the days the European Central Bank announces its rates (a push is then news and not a fixing order): some eight days a year and a euro ticket on only part of them, so no power, no calendar of those dates in the repo, and b247 already sorted the pushes by stand-ins for news without keeping any; not run.
- With a second account (the 2027 plan), its Nasdaq tickets a few minutes after the first account's, so that one bad fill does not hit both: look 106 found waiting costs QuantLab .3 to .45R and gains nothing for the other two rules, and minutes apart the two still hold the same bet, so they would fail together anyway; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged (look 113 of the main session has its code in the repo but no result yet).

**Gemini ideas (28 Dec, 18:46 UTC):** no new "ARGON LAB IDEAS" email since 15:29 UTC (already handled) - nothing to run.

**Lab ideas considered (28 Dec, 18:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b115, b212, b245 to b247, looks 11, 112 and 113):**
- No trend ticket when the Nasdaq has already covered a full usual day's range by the time of the signal (little room may be left before the close): one more split of the same trades by what is known at the entry; look 11 tried twenty of those (past yesterday's range among them) and found nothing stable, and its one lead, entries past the 20-day extreme, turned round on the unseen years (b212); not run.
- The currency ticket only when a third pair shows clearly which of the two currencies got the order (dollar/yen up with euro/yen up points to the yen, with euro/dollar down to the dollar): a sound reading of the push, but close to b247's count of pairs pushed at once, which changed nothing (the same share comes back whatever the crowd), and every year it could be judged on has been seen; not run.
- With a second account (the 2027 plan), its currency ticket in the next-best pair instead of the same one (the two accounts then hang less on one pair): the two pairs are mostly one bet on the same currency, the second has the smaller expected gain, and at 1x I expect these tickets to be a small part of what can lose an account next to the Nasdaq side, which both would still share; not run.
- The always-on Nasdaq's daily booking in two halves some minutes apart (one bad closing price then counts for less): it only evens out noise and earns nothing by itself, trading costs of the core are a thin slice (b115), and it adds orders close together, which The5ers' page on several trades opened at the same time looks at; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; look 113 has finished and is logged by the main session.

**Gemini ideas not run (28 Dec, 21:46 UTC):** one new email (21:23 UTC, "none this pass"): no ideas offered, a recap of the 18:46 UTC lab run and of Monday's live logs.

**Lab ideas considered (28 Dec, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; the main session's b288 (rand, krone, zloty) holds one slot, one free; the lab keeps 170-179; read first: the notes on b242 to b247, b277, b283 to b287, look 115, the waiting room and the plan of b288):**
- The Brazilian real around its own daily price setting (the central bank asks the banks for prices several times between 10:00 and 13:00 in Brazil, and contracts settle on the average): a real reason and a currency no batch has opened, but a round trip costs about 4.4 bp on the account, nothing says beforehand which way the push goes, we hold no minutes of it, and b288 is asking the same theory of three cheaper currencies right now; not run.
- The Hong Kong dollar bought or sold at the edge of the band its central bank defends (the bank must take the other side there, so little can be lost): a known forced trader, but the price moves so little there that I expect about .9 to 1 bp of cost for the trade plus about 1 bp a night to eat the gain, it would be held for weeks, and the edge is only reached in some years; not run.
- The currency tickets' minutes asked of 2000-2004, the old minutes opened today for b285 and b287 (picked on 2005-09, traded backwards): a fair exam of a part that already trades, not a way to beat it, the old files hold only one side of the price, and no answer would change the bot by itself; left to the main session, which holds those files; not run.
- The euro hour (b286) only on days when the euro has risen since the day before (companies sell more of it when it is dear): a filter on what the market did just before, the family b131 closed, on years that have all been seen; and the habit is frozen in the waiting room until new prices come; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged; b283 to b287 are already judged and logged by the main session, b288 is still running.

**29 Dec 2026, night (Dru, 23:08 UK: "yh nd look harder"; yes to the public archive FutureSharks/financial-data in the lab): the Nasdaq trades on years nobody here had opened.**
**b289 = THE TREND SIDE HOLDS, TWO RULES DO NOT (BATCH289_PREREG.md, batch289.json, batch289_control.json): January 2005 to 4 June 2010** (Oanda's one-minute prices from the archive; control on 2010-20 against the futures: correlation .95, the habits the same size). All tickets as live +24% of the account a year, t 2.25, Sharpe .99, deepest hole 30%, most of it 2008 (+86; 2005 +3, 2006 +21, 2007 -2, 2009 -10, 2010 +26). **Night rule: noise trend with the night's side +.233R (461, t 2.5), against it -.134R (243): .37R apart, t 2.7: holds.** Expiry short Nasdaq +.41R (t 2.8), S&P +.60 (t 3.8), Russell +.57 (t 3.6): holds.
**QuantLab beyond the night -.13R (160); ATR band +.004R (805)** and -.02R in 2010-20: both earn only in 2021-26, the years they were found on. The shelf after 1.1 bp: six o'clock HOLDS (+4.2 bp, t 2.8, S&P and Russell the same; but about +1.0 before cost since 2024), after the bell, opening line, half past one and the Nasdaq's closing push do not (closing push on the S&P +7.9 bp, t 3.1, Russell +7.6, t 2.8, before cost). The always-on Nasdaq alone lost about half in 2008. Eight made-up worlds: no bias in the programs.
**b290 = QUANTLAB OUT PASSES, THE ATR BAND OUT MISSES ONE LINE (BATCH290_PREREG.md, batch290.json): the account on four stretches, 2005-10 / 2010-15 / 2015-20 / 2021-26,** money of one 5K over two years against the live mix. Without QuantLab +3.5 / +2.4 / +.9 / +1.3%, funded +.65 points, all attacks ahead: PASSES. Without the ATR band too +25 / +185 / +19 / -17% (12% allowed), funded +5.8 points (7 of 8 cells), nothing paid -7, alive +12, in three months -4.3; Sharpe 2.06 / 1.33 / 2.45 / 2.17 against 1.81 / .68 / 2.00 / 2.28. Six o'clock at core size +10 / +6 / +7 / +7% but funded -1.3 points in one cell and -2.6% in 2010-15 at 2.1 bp: not passed. The brake (core at half under the 200-day average) -4 / -4 / +4 / -5%: not passed, closed on four stretches.
**b291 = SAYS LITTLE (BATCH291_PREREG.md, batch291_*.json): the ATR band on the Nasdaq's sisters, 2021-26:** S&P +.034R (t 1.3), Dow -.01, Russell -.04, together -.01 by day (t -.3): "luck" by the plan. But the noise trend, which does stand on unseen Nasdaq years, shows next to nothing there too (t .5), so the sisters are a poor judge. The Nasdaq's own sixteen years before 2021 (0 and -.02R) weigh more.
**Look 117 (LOOK117_PLAN.md, look117.json): the live settings and their neighbours on 2005 to June 2010, nothing to be adopted from it.** Noise trend with the night's side: all 30 neighbours (path, break, averages, band, look-back, stop, exit; two steps each way, one at a time) above 0, average +.232R against +.233R for the live setting, with the side better than against it in 30 of 30: a plateau. The two averages (EMA and its slope) change nothing at all. Expiry short, three markets: 17 of 17 other entry and exit times above 0 (average three quarters of the live one), the same short on other Fridays +.09R (t 1.2).
**b293 = STEP 1 DOES NOT HOLD, closed (BATCH293_PREREG.md, batch293_step1.json): the expiry short on Tokyo's and Sydney's own settlement mornings** (second Friday, third Thursday; index options settled on the opening prices, as in New York), the archive to May 2020: Nikkei -.08R (101, t -.8), ASX +.11R (168, t 1.4), together +.04R (t .6; 2.0 asked), other Fridays and Thursdays +.01. No climb into the opening there either. London (read only): climb +20 bp (t 2.9) on the American day, the short after it +.06R (t .9). The habit belongs to New York. Not asked of 2020-26, as planned; no other market, day or hour.
**b292 = PASSES, for Dru to decide (BATCH292_PREREG.md, batch292.json, batch292n.json): NO QUANTLAB, ATR BAND TICKETS AT HALF SIZE,** on the same twenty-one years, money of one 5K over two years against the live mix, 2005-10 / 2010-15 / 2015-20 / 2021-26: **+19 / +53 / +11 / +5%,** funded more often in all eight cells (+3.2 points on average, 68.7 to 71.8%), more accounts alive after two years in all eight (20 to 28%), never paid -4.0; slower (funded within three months -2.6 points), first year's money level. Ahead in every stretch with other draws, blocks of 5 and 63 days, three years, a new account; neighbours a third (+25 / +77 / +12 / +5) and two thirds (+15 / +32 / +9 / +4) as well. The ATR band only in the steps passes too, with less. Smaller, nothing bigger. Built and tested as lab/ready_half_atr.patch, not live.
**b271 on twenty-one years = DOES NOT STAND (in b292):** two thirds of the always-on Nasdaq once funded: the same dollars, 13 points more accounts alive, but -14% in 2010-15. No longer an open pass; it stays a question of taste (longer life against money in quiet years).
**What the twenty-one years say about the bot itself:** two years, full and half edge together: funded 66 / 52 / 80 / 77%, never paid 42 / 61 / 27 / 28%. In a market like 2010-15 it is funded about every second time.

**b294 = STEP 1 DOES NOT HOLD, closed (BATCH294_PREREG.md, batch294.json; the 3-hourly lab): the options-expiry morning short on a third market, the Russell 2000.** The live trade unchanged, the public archive, June 2010 to May 2020: -.12R a morning after 2.3 bp (116, t -1.4; +2.0 asked), +.09R to August 2015 and -.35R (55, t -3.8) from September 2015, other Fridays -.06R: none of the three lines met. 2021-26 was not opened. The good +.57R of 2005-10 (b289) did not last. No Dow, no other time or stop.
Read only, and a correction: the plan calls the expiry short the one rule that stood on every stretch of years. In June 2010 to May 2020 it did so only weakly: Nasdaq +.12R (116, t 1.3, the same as b289's control), **S&P 500 -.05R (92 tickets after the cost cap, t -.5)**; the 2005-10 numbers are much better than the ten years after. Not a verdict on the live S&P ticket (it was not the question), but worth knowing.

**Gemini ideas not run (29 Dec, 00:45 UTC):** one new email (00:14 UTC, "none this pass"): no ideas offered, a recap of the 21:46 UTC lab run.

**Lab ideas considered (29 Dec, 00:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; the lab leaves the expiry family, QuantLab and the ATR band's size to the main session after this run; read first: the notes on b289 to b293, look 117):**
- The expiry short on the Russell 2000 as well (its monthly options are settled on the same opening): same reason, same morning, no setting of its own, 2010-26 never asked: RUN as b294, failed (above).
- The expiry short without its S&P 500 ticket (it made nothing in 2010-20, seen in b294): thought of only after seeing those years, it was good in 2005-10 (+.60R) and above 0 in 2021-25, and all of its years are now seen, so nothing is left to confirm it; a question for the main session, not a lab batch; not run.
- The ATR band ticket at full size alone and at half only when the noise trend already holds the same side: picking a third shape on the same four stretches b292 has just been judged on, and de-stacking two trend tickets was refused before; not run.
- Each rule's size set every January from its own last five years (the ATR band would have started small): sizing rules by their own past results was refused before (three rules are no cross-section, and past R did not carry on), and on the ATR band it would only repeat what b290 and b292 already said; not run.
- A new account bought only when the last months were lively, since in years like 2010-15 it is funded only every second time (b292): waiting for the right market to buy was run in b136 (waiting for calm) and only made it slower, a stretch like that lasts years, and an account costs little next to the time lost; not run.
- Result: one candidate survived and was run (b294, failed); queue empty. b289 to b293 were already judged and logged by the main session.

**Gemini ideas not run (29 Dec, 03:46 UTC):** one new email (03:09 UTC, "none this pass"): no ideas offered, a recap of the 00:45 UTC lab run.

**Lab ideas considered (29 Dec, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b231 to b237, b258, b289 to b294, look 117):**
- The closing ticket on the S&P 500 instead of the Nasdaq (in 2005-10 the closing push held on the S&P, +7.9 bp before cost, t 3.1, and not on the Nasdaq, b289): picked after seeing which market won in those years, and 2021-26 is used up for the last ten minutes (b231, b235, b237), so nothing unseen is left to confirm it; not run.
- The options-expiry short only when the price climbed during the night into the opening (the climb is what the short expects to be given back): a clear reason, but twelve mornings a year at most and only part of them, close to the night's side on the same ticket (refused before for no power), and every year of it on the Nasdaq and S&P has been seen; not run.
- The ATR band at full size in Step 1 and at half from Step 2 on (win back the 2.6 points of speed b292 gives up): one more shape on the same four stretches b292 was just judged on, and it widens the size difference between Step 1 and funded, which is meant to shrink; not run.
- The noise trend without its two averages (look 117: they change nothing on 2005-10): a simpler rule, but by the same finding there is nothing to gain in money, speed or survival, and look 117 was read on the condition that nothing is adopted from it; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (29 Dec, 06:46 UTC):** no new "ARGON LAB IDEAS" email since 03:09 UTC (already handled) - nothing to run.

**Lab ideas considered (29 Dec, 06:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b102, b285 to b294, looks 97, 106, 115 and 117):**
- The options-expiry short on the Thursday when the third Friday is a US market holiday (the monthly options then settle a day early; the live rule only knows Fridays, so it does nothing that month): the same reason as the live ticket, but by the calendar only seven such months in 2005-28 (18 April 2014, 15 April 2022, 18 April 2025, 19 June 2026 among them; next 18 June 2027), so no power to test it; not run. Worth knowing for June 2027: no expiry ticket will come that month, and that is not a fault.
- Only the last three minutes of the euro hour (07:57 to 08:00 New York, just before Frankfurt's 14:00, where look 115 found a good part of the habit): those minutes hold about .36 bp a day (.93 less .57), less than a round trip in the euro costs, they were picked after seeing the answer, and the habit is frozen in the waiting room until new prices come; not run.
- A noise trend ticket only when its trading cost is at most a twentieth of its stop instead of a tenth (small-stop tickets pay the most in costs): a tighter setting of the live cost cap; tighter caps of that kind were slower and made less money in both eras (b102, the small-stop tickets were net winners); not run.
- After a noise trend ticket is stopped, no ATR band ticket the same way for the rest of that day (the market has just refused that side): one more split of the ATR band's tickets by what is known at the entry, where look 97 found nothing beyond luck, and that ticket's size is waiting for Dru's answer on b292; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (29 Dec, 09:45 UTC):** one new email (09:41 UTC, "none this pass"): no ideas offered, a recap of the 03:46 and 06:46 UTC lab runs.

**Lab ideas considered (29 Dec, 09:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on looks 11 and 50-56, b130, b217, b289 to b294, the waiting room):**
- No Nasdaq rule tickets on the days when the US bond market is shut but shares trade (Columbus Day and Veterans Day; no yields to move the Nasdaq, thinner trading): a clear reason, but at most two days a year and a ticket on only part of them, so no power, like every holiday skip before; not run.
- The options-expiry short only in the eight months without a futures expiry (in March, June, September and December the index futures settle on the same opening, so the orders there are a different mix), or only in those four: cuts twelve mornings a year into eight and four, nothing says beforehand which group should be better, and all Nasdaq and S&P years have been seen; not run.
- Gold on the day its monthly options run out in New York (dealers' hedging may hold the price near the big strikes in the last hours): the reason speaks of a price that stays put and gives no side to trade, we hold no record of the strikes, twelve days a year, and b293 and b294 have just failed to carry the index expiry habit elsewhere; not run.
- A trend ticket sized by the time left until the close (a late one has less room to run): look 11 found nothing stable by time of day at the entry, an earlier last entry cost money in both eras (b130), and it would be one more split of trades that have all been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (29 Dec, 12:46 UTC):** one new email (12:32 UTC, "none this pass"): no ideas offered, a recap of the 09:45 UTC lab run.

**Lab ideas considered (29 Dec, 12:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no batch running, both slots free; the lab keeps 170-179; read first: the notes on b194, b217, b242 to b247, b278, b289 to b294, the rejections in LOG.md):**
- The currency machine learns the London minutes only from June 2024 on (US shares have been paid for one day after the trade instead of two since 28 May 2024, so foreign buyers may need their dollars at another hour): a real change in a real flow, but it can only be judged on 2024-26, which has all been seen, 2015-20 can say nothing about it, and about two years is short for a machine that learns from five; not run.
- No Tokyo trade on the morning after a Fed decision (the decision comes a few hours before the fix, and the dollar is then moving for its own reason): eight decisions a year and some seventy fix days, so about two or three trades a year; no power, like the Bank of Japan version refused before; not run.
- The always-on Nasdaq's size corrected for weekends and holidays (the VXN dips a little before a long break because fewer trading days lie ahead, so the bot then holds slightly more): a sound clean-up, but the correction should be small next to the one-year median it is compared with, it is one more way to size the core, and the core's size is closed (b194); not run.
- The noise trend's short stops moved out by the spread (a short is bought back at the ask, so a wide spread alone can trigger its stop): sensible for real fills, but the minute history the lab ranks on is futures prices without the account's bid and ask (the account's server keeps those only since June 2025), so the case it should cure cannot be judged in either era, and wider or narrower stops as such are closed (b28); a thing to check on the real fills, not a batch; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (29 Dec, 15:46 UTC):** no new "ARGON LAB IDEAS" email since 12:32 UTC (already handled) - nothing to run.

**Lab ideas considered (29 Dec, 15:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; read first: the notes on b214, b217, b247, b289 to b294, looks 12, 79 and 83, LOG.md):**
- The night's side read from the average price traded during the night instead of the middle of its range (one thin spike then no longer moves the line): a sensible clean-up, but look 12 found all 15 ways of measuring the night alike in 2021-26, look 83 found the cut not touchy, and the years both eras cover have all been seen; nothing to win; not run.
- The trend signal checked a few minutes off the usual :00 / :05 clock (away from the crowd that acts on the same candles): look 79 already ran five clocks and the live one was the best in both eras, so a change could only cost money; not run.
- No currency ticket at the London 16:00 on the four days a year when the MSCI indices change (a push is then a known order from index funds and may not come back): a clear reason, but four days a year and a ticket on only part of them, and b247 found that the same share of a push comes back whatever its size or the crowd; no power; not run.
- The night's range cut to the hours before any new round-the-clock share trading in New York (more people trading at night could change what the night's side says): a fair worry for the future, but there is no history of such a market in either era, and look 12 found shorter night ranges weaker in 2015-20; something to watch on live results, not a batch; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (29 Dec, 18:46 UTC):** one new email (15:48 UTC, "none this pass"): no ideas offered, a recap of the 12:46 and 15:46 UTC lab runs.

**Lab ideas considered (29 Dec, 18:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; read first: the notes on b231 to b237, b242 to b247, b289 to b294, the waiting room, LOG.md, the live currency minutes for 2027):**
- A trend ticket closed at 15:51 when the closing push goes against it, instead of at 15:55 (known closing orders are then working against the ticket): a clear reason, but it is a question about the last ten minutes, where 2021-26 is used up (b231, b235, b237), and it could save only about four minutes of a push worth some 5 bp on part of the tickets; nothing unseen left to confirm it; not run.
- A currency minute kept only if it paid in at least four of the five years it was picked from (so one wild year cannot carry it): sensible, but one more setting of a machine whose 14 other settings all came out above 0 (b242, b243), and all its years have been seen; not run.
- Newer years counted more than older ones when the currency minutes are picked (habits move, such as London 15:58 / 16:02): close to picking them again every quarter, refused on 25 Dec, and again only live fills can add anything; not run.
- No dollar/yen currency ticket while the Tokyo trade is open (two trades in one pair could cancel each other): nothing to cure: the bot already skips the Tokyo 09:55 currency ticket on Gotobi days, and none of the other minutes picked for 2027 falls between 09:55 and 11:25 Tokyo; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (29 Dec, 21:46 UTC):** one new email (18:49 UTC, "simulator check on Dec 29 night-rule debut"): no new strategy offered, one note on the live night rule:
- The opening candle closed only 1.6 points above the middle of the night (its figures, not checked here), so the account's prices and the futures could fall on different sides on such a morning: a fair thing to watch on live fills, but the two already agreed on 42 of 43 sessions (b214) and look 83 found the cut not touchy around the middle, so there is no rule to test; not run.

**Lab ideas considered (29 Dec, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; read first: the notes on b205, b214, b242 to b248, b289 to b294, looks 12, 47, 79 and 83, LOG.md):**
- The night's side judged by the price at the moment of the trend signal instead of by the opening candle (a long that starts below the middle of the night is often above it by the time it breaks out): it would mostly let back in the tickets b214 took out, which lost .12R each in 2021-26 and .13R in 2005-10 (b289), and all of those years have been seen; not run.
- A trend ticket only when the night before leaned the same way too (two nights in a row for one side): one more split of the same trades by what is known at the entry, where only the night's side itself has ever held, it leaves far fewer tickets and so a slower Step 1, and no unseen years are left to confirm it; not run.
- No second currency ticket in a pair whose earlier ticket that day ended in a loss (that push stayed, so perhaps the pair is moving on news): with about 300 tickets a year over 17 pairs the same pair rarely comes twice in a day, and stopping after losses has been refused every time (last on 25 Dec, after two losing tickets); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (30 Dec, 00:46 UTC):** two new emails (29 Dec 21:48 and 30 Dec 00:42 UTC, both "none this pass"): no ideas offered, recaps of the 21:46 UTC lab run and of Tuesday's live logs.

**Lab ideas considered (30 Dec, 00:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the notes on b28, b214, b247, b289 to b294, looks 12, 50-56 and 83, the waiting room):**
- After a US holiday or a weekend, the night's side read from the whole break since the last regular close instead of the last night only (all the news of the break then counts): a clear reason, but after holidays it is some nine mornings a year (no power), after weekends it is one more way to measure the night, where look 12 found all 15 ways alike, and all those years have been seen; not run.
- A currency minute taken off by hand when the price setting behind it is abolished or moved (as far as I know the Bank of Canada ended its noon rate in 2017): a clear reason, but it touches one or two currencies in a year or two, the yearly picking drops a dead habit by itself over time, and we hold no list of such changes to test it on; something to watch for the live minutes, not a batch; not run.
- The options-expiry short with its stop moved to the entry price once it is well ahead (the give-back it lives on comes early): one more early way out, the family that failed in b28 and looks 50-56, on twelve mornings a year, and all Nasdaq and S&P years have been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (30 Dec, 03:46 UTC):** one new email (03:35 UTC, "none this pass"): no ideas offered, a recap of the 00:46 UTC lab run.

**Lab ideas considered (30 Dec, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the notes on b123, b129, b214, b289 to b294, looks 12 and 83, LOG.md):**
- No trend ticket against an options-expiry short that is still open (a long breakout and the short on the same index partly cancel and pay costs twice): a clear reason, but there are twelve such mornings a year at most and a long breakout on only part of them, so no power, and all Nasdaq and S&P years have been seen; not run.
- The S&P 500's night side as the judge when the Nasdaq's opening candle closes very near the middle of its night (such a close says little by itself): it touches only the few mornings close to the line, look 83 found the cut not touchy there and look 12 found the ways of measuring the night much alike in 2021-26, and it needs a chosen width for "near" on years that have all been seen; not run.
- No Tokyo trade when the dollar already fell hard against the yen during the New York evening before (importers may have bought early, and the fall may go on): one more filter on a passed trade by what the market did just before (that family was closed in b131), on a few of some seventy fix days a year, and the real fills are the evidence still missing for that trade; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (30 Dec, 06:46 UTC):** one new email (06:21 UTC, "none this pass"): no ideas offered, a recap of the 03:46 UTC lab run.

**Lab ideas considered (30 Dec, 06:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the notes on b214, b242, b247, b289 to b294, looks 12, 50-56 and 83, the waiting room, LOG.md):**
- A currency ticket closed as soon as the price is back where the push began, instead of at its fixed time (the order that made the push is then fully undone): a clear reason, but it can only cut the best tickets short, on an edge of about 1 bp after costs, and 2010-26 has all been seen for these tickets, so nothing unseen is left to confirm it; not run.
- The night rule left out on mornings after Tokyo was shut (a night without Japanese traders is thinner, so its middle may say less): a clear reason, but some 16 mornings a year (rough count) and a trend ticket on only part of them, so no power, and it is one more split of tickets that have all been seen; not run.
- A long trend ticket still open at the end of the day kept as part of the always-on Nasdaq, instead of closing one and buying the other back (one trade less to pay for): it saves only a part of a round trip of about .7 bp on the days with an open long ticket, too little to move funding or survival, and the kept part would leave the day's gain unbooked, which the profitable-day rule needs; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (30 Dec, 09:46 UTC):** one new email (09:34 UTC, "none this pass"): no ideas offered, a recap of the 06:46 UTC lab run and of the live logs.

**Lab ideas considered (30 Dec, 09:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the lessons, the notes on b285 to b294, look 106, the lab's notes since 28 Dec, the end of LOG.md):**
- No currency ticket at the London minutes on days when only Britain is on holiday: a repeat, already refused in an earlier run (no ticket when the minute's own city is on holiday); not run.
- The Tokyo trade sold in three parts around 09:55 (09:54, 09:55, 09:56) instead of all at once: it would only even out the luck of one price, nothing says it earns more, it adds orders close together, which The5ers looks at, and the trade's years since 2000 have all been seen (b287); not run.
- The DAX around Frankfurt's own midday auction (13:00 there, a daily moment when orders are gathered): a real meeting point, but nothing says beforehand which way the price should go, b217 already searched the whole day on the indices, follow and fade, and b248 gave the DAX its own fade machine without a result; not run.
- A trend ticket bought in two parts, half at the signal and half five minutes later (one bad fill then counts for less): look 106 found that waiting costs QuantLab money and gains nothing for the other two rules, so the second half could only cost, and it adds orders; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (30 Dec, 12:46 UTC):** no new "ARGON LAB IDEAS" email since 09:34 UTC (already handled) - nothing to run.

**Lab ideas considered (30 Dec, 12:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the lab's notes since 28 Dec, the notes on b263, b277, b288 to b294, the account's market list, LOG.md):**
- The dollar against the Singapore dollar in Singapore's own working day (its central bank steers the currency inside a band, so big moves should come back): not on the account's list of 63 markets, so the bot could not trade it; not run.
- Copper around London's midday price setting (metal producers and users settle on it): nothing says beforehand which way the push goes, and the account's spread alone is about 3.1 bp (b263 reckoned 6 bp in all for a round trip), the cost level that finished the small currencies (b288); not run.
- The New Zealand dollar after the country's big dairy auction (about every two weeks, as far as I know; exporters then have dollars to sell): some 25 days a year, the dates and results are not in the repo, and b277 closed picking further currency hours; not run.
- No trend ticket in the first minutes after 10:00 New York on days with a big 10:00 US report (the break may be only the first jolt): no such reports in the repo's release calendars, and one more split of the same tickets by what is known at the entry, on years that have all been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (30 Dec, 15:46 UTC):** no new "ARGON LAB IDEAS" email since 09:34 UTC (already handled) - nothing to run.

**Lab ideas considered (30 Dec, 15:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lab's notes since 28 Dec, the notes on b289 to b294):**
- The currency machine learns the London 16:00 minutes only from after February 2015 (as far as I know the price setting there was then widened from one minute to five, so older minutes show another habit): a real change, but it could only alter the tickets of 2015 to 2020; the five years the live bot learns from start long after it, so nothing would change for the account (the same answer as for the Swiss franc on 28 Dec); not run.
- No new trend ticket shortly before 13:00 New York on the days the US sells 10-year and 30-year bonds (the result can turn yields, and the Nasdaq with them, within a minute): a clear reason, but some two days a month and a new ticket in that hour on only part of them, no calendar of these sales in the repo, and one more split of the same tickets by what is known at the entry; not run.
- The always-on Nasdaq at half size for a day after the futures have hit the exchange's price limit at night (trading stops there, so the position cannot be closed when it matters): a real danger for an account with a daily loss limit, but I know of only a handful of such nights, most of them in March 2020, so no power in either era, and by then the size is already well down because the VXN is high; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (30 Dec, 18:46 UTC):** one new email (18:24 UTC, "none this pass, live KeyError alert"): no ideas offered, a recap of the 12:46 and 15:46 UTC lab runs and two live-log notes, both checked here:
- The live bot's errors are real: from 12:47 to 12:51 New York on 30 Dec Yahoo's answer came without timestamps, five checks in a row failed, and the rules were stopped for the rest of the day (no rule ticket was open). Dru was notified; the lab changed nothing on the live bot.
- The 260 points between the night's close (27,786) and the ticket's entry (28,047): not a fault, the night is read in the account's own prices and the entry in futures prices; the log shows the same kind of gap on 23 Dec (offset 290 points).

**Lab ideas considered (30 Dec, 18:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lab's notes since 28 Dec, the end of LOG.md, today's live log):**
- The rules carried on with the account's own minutes when Yahoo's feed fails (today it cost the afternoon): worth having, but it is plumbing and not a strategy; the minute history has no record of outages, so there is nothing to rank (the same answer as for the restart idea of 21 Dec); put to Dru as a repair, not a batch; not run.
- No currency ticket in the few weeks a year when the US and Europe have changed their clocks on different dates (New York's and London's habits then fall at an unusual distance from each other): a clear reason, but some 20 trading days a year and a ticket on only part of them, so no power, and all those years have been seen for these tickets; not run.
- A Nasdaq trend ticket only when the S&P 500's opening candle is on the same side of its own night: S&P confirmation again (b10), one more split of the same tickets by what is known at the entry, and all those years have been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (30 Dec, 21:46 UTC):** one new email (21:29 UTC, "none this pass"): no ideas offered, a recap of the 18:46 UTC lab run.

**Lab ideas considered (30 Dec, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the notes on b283 to b294, the lab's notes since 28 Dec, LOG.md, the last live log lines):**
- No trend ticket when the gap between the account's Nasdaq price and the futures price has jumped since the morning (one of the two feeds is then wrong or late, and the night's side is read from one and the entry from the other): a sound safety check, but the test eras hold no quotes of this account, so neither can judge a limit; plumbing and not a strategy; not run.
- The options-expiry short on the Dow (its index options are, as far as I know, also settled on the opening prices): b294 closed the question in writing ("no Dow, no other time or stop") after the Russell failed; not run.
- The trend tickets left out on days when London is shut and New York is open (a breakout without European traders may carry less far): a few days a year and a ticket on only part of them, so no power, the same answer as for the Tokyo holidays at 06:46 UTC, and all those years have been seen for these tickets; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (31 Dec, 00:46 UTC):** no new "ARGON LAB IDEAS" email since 30 Dec 21:29 UTC (already handled) - nothing to run.

**Lab ideas considered (31 Dec, 00:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the notes on b289 to b294, the lab's notes since 28 Dec, the end of LOG.md, the last live log lines, the currency minutes for 2027):**
- The currency ticket sent as a resting order in the middle of the price for a second or two, instead of paying the spread at once: the spread at the minute is only 0.13 bp, so at best some 0.07 bp is saved, while being one second late already costs .04 bp and two seconds .19 (flowticks.py), and such an order fills most easily when the push goes on against it; loses by arithmetic; not run.
- The always-on Nasdaq made smaller at the 09:30 opening when the VXN has jumped since the day before, instead of waiting for the daily resize near the close: a clear reason, but the lab only holds daily VXN values, so the jump at the opening cannot be seen in either era, and the core's size is closed (b194); not run.
- The always-on Nasdaq smaller while the Tokyo trade is open (two bets at once in the night): nothing to cure as far as the reason goes: that trade is short dollar/yen, which I expect to gain rather than lose when shares fall in a scare, it is open for about an hour and a half on some seventy days a year, and cutting the core and buying it back costs two extra trades each time; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (31 Dec, 03:46 UTC):** one new email (03:00 UTC, "none this pass"): no ideas offered, a recap of the 30 Dec 21:46 and 31 Dec 00:46 UTC lab runs and of the live account.

**Lab ideas considered (31 Dec, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md for each idea; read first: the top of this file, the lab's notes since 29 Dec, the end of LOG.md, the last live log lines):**
- No currency ticket that sells the yen while dollar/yen is near its highest in decades (it stood near 162.7 on 30 Dec; Japan's finance ministry may then step in and the yen can jump by several per cent in minutes): a clear danger, but as far as I know there were only a handful of such days, in 2022 and 2024 and none in 2015-20, so the ranking era can say nothing and 2021-26 has been seen; the Tokyo trade itself is short dollar/yen and would gain from it; something to watch on live tickets, not a batch; not run.
- The night's side read from which end came last (the night's high made after its low = buyers finished stronger) instead of from the middle: one more way to measure the night, where look 12 found all 15 ways alike in 2021-26, and all those years have been seen; not run.
- No currency ticket at the Tokyo minutes during the Lunar New Year days (banks in China, Hong Kong and Singapore are shut, so a push has fewer usual orders behind it): about a week a year and a ticket on only part of those days, so no power, and a close variant of the holiday idea already refused (no ticket when the minute's own city is on holiday); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (31 Dec, 06:46 UTC):** one new email (06:36 UTC, "none this pass"): no ideas offered, a recap of the 03:46 UTC lab run and of the live account.

**Lab ideas considered (31 Dec, 06:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the notes on b242 to b247, the lab's notes since 28 Dec, the end of LOG.md, the last live log lines, flows.py and the currency minutes for 2027):**
- The 2027 minute London 21:02 traded at New York 16:02 in the few weeks when the two cities' clocks are an hour out of step (it then falls at 17:02 New York, in the daily break, where flows.py already sends no ticket, so that minute is lost for those weeks): a real gap but a harmless one, some 20 trading days a year and a ticket on only part of them, so no power, close to the clock-change idea refused on 30 Dec 18:46, and all those years have been seen; not run.
- A currency minute traded only when it was picked two years in a row (a habit found once may be luck): the 2027 list would lose its new minutes and start late on every new habit, one more setting of a machine whose 14 other settings all came out above 0 (b242, b243), and all its years have been seen; not run.
- A currency push measured after taking off what that pair usually does in those five minutes (only the unusual part is an order): the usual one-way drift over five minutes should be a small part of a push big enough for a ticket, b247 found the same share comes back however the pushes are sorted, and all those years have been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (31 Dec, 09:46 UTC):** one new email (09:30 UTC, "none this pass"): no ideas offered, a recap of the 06:46 UTC lab run and of the live account.

**Lab ideas considered (31 Dec, 09:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the notes on b239 to b251 and b283 to b294, the lab's notes since 29 Dec, the end of LOG.md, the last live log lines):**
- A currency ticket only when the push runs against the pair's own move of the day so far (a push along with the day's move may be news still working through and not a fixing order): new as a split, but b247 found the same share of a push comes back whatever the pair, the crowd, the stock market or the size, it would cut deep into some 300 tickets a year, and 2010-26 has all been seen for these tickets; not run.
- The currency minutes picked without the weeks around Christmas and New Year (a few pushes in empty markets could make a minute look like a habit): a sound clean-up, but it takes out only some ten of about 260 days a year, a minute already has to pass |t| of 5 over five years, and it is one more setting of a machine whose 14 other settings all came out above 0 (b242, b243); not run.
- The always-on Nasdaq sized by the average VXN of the last five days instead of the last close (one jumpy close then no longer makes the bot sell and buy back): it saves only part of the resizing, a thin slice of cost (b115), it holds the position too big in the first days of a real scare, and the core's size is closed (b194); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas (31 Dec, 12:46 UTC):** no new "ARGON LAB IDEAS" email since 09:30 UTC (already handled) - nothing to run.

**Lab ideas considered (31 Dec, 12:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the notes on b244 to b294, the lab's notes since 30 Dec, the end of LOG.md, the last live log lines, the bot's rounding of sizes):**
- No currency ticket when US Treasury futures jump in the same five minutes as the push (then it is interest-rate news and not a fixing order): a clear reason and a new gauge, but as far as I can find the lab has Treasury prices by the day only, not by the minute, so neither era can be asked, and b247's stand-ins for news (many pairs pushed at once, the S&P 500 moving too) changed nothing; not run.
- A trend signal missed while the price feed was down, taken late when the feed is back and the price is no worse than at the signal: the history has no record of outages, look 106 found waiting costs QuantLab .3 to .45R and gains nothing for the other two rules, and it would matter on a few days a year at most; the repair of the feed itself is already with Dru; not run.
- The always-on Nasdaq's size always rounded down to the account's step instead of to the nearest one (a little less risk near the loss limits): the position is 21 steps on this account, so rounding moves it by at most some 2.4% either way and the errors mostly cancel; far too small to measure; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (31 Dec, 15:46 UTC):** two new emails (12:52 UTC, "none this pass"; 15:13 UTC, live alert): no strategy offered, a recap of the 09:46 and 12:46 UTC lab runs and one live-log note, checked here:
- The alert is right, and it is worse than the email says: from 09:31 to 09:35 New York five checks in a row failed (Yahoo's one-minute prices came without timestamps, the same error as on 30 Dec), so the bot marked the day as halted. The restart at 09:37 did not lift that: no rule tickets for the rest of 31 Dec, none was open. Dru was notified; the lab changed nothing on the live bot.

**Lab ideas considered (31 Dec, 15:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lab's notes since 27 Dec, the waiting room, the top of LOG.md, today's live log):**
- Long trend tickets only when the Nasdaq is close to its highest price of the past year (nobody is then left waiting to sell at break-even, so a break may run further): a clear reason, but a close variant of b212 (tickets past the 20-day extreme): there the longs at new highs did very well in 2024-26 (+.78R), yet not in the older years, which was judged a change of regime and closed for 5 to 40 sessions; a year instead only stretches the window on years that have all been seen; not run.
- The always-on Nasdaq smaller in the first sessions of January (holders of the year's winners wait for the new tax year before they sell): a clear reason, but one window a year, so about five in each era and no power, a calendar tilt of the core (that family failed), and the core's size is closed (b194); not run.
- A new account started so that its first weeks hold the most options-expiry and Tokyo fix days (more chances early in Step 1): no new edge, only the order of the same trades; twelve expiry mornings and some seventy fix days a year are spread nearly evenly, so I expect too little to measure, and waiting for a start date costs time (close to the starts on a fix day and at the turn of the month, both refused before); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.


**Gemini ideas not run (31 Dec, 18:46 UTC):** one new email (18:36 UTC, "none this pass"): no ideas offered, a recap of the 15:46 UTC lab run and of today's halt (already with Dru).

**Lab ideas considered (31 Dec, 18:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lab's notes since 29 Dec, the end of LOG.md, the waiting room, today's live log):**
- The noise trend's band from the last 14 sessions of the same weekday instead of the last 14 sessions (a Monday morning may move differently from a Friday one): new as a setting, but it reaches back 14 weeks, so the band follows a change from calm to wild far too late, b146 found the neighbouring settings all alike, and all those years have been seen; not run.
- No long trend ticket when a big round Nasdaq number lies just above the price (sell orders may wait there), and the mirror for shorts: b260 found round prices no better than its control prices, the account's price and the futures price differ by some 260 to 290 points, so the history shows the round numbers in the wrong place, and it is one more split of the same tickets by what is known at the entry; not run.
- The options-expiry short left out in December (that Friday the Nasdaq-100's yearly reshuffle also takes effect at the close, as far as I know, so the day's orders are a different mix): one morning a year, so no power in either era, and close to the futures-expiry split refused on 29 Dec; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (31 Dec, 21:46 UTC):** one new email (21:08 UTC, "none this pass"): no ideas offered, a recap of the 18:46 UTC lab run.

**Lab ideas considered (31 Dec, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md for each idea; read first: the top of this file, the lessons, the lab's notes since 30 Dec, the end of LOG.md, the waiting room, flows.py and the last live log lines):**
- The "usual" push of a currency minute counted without the days from Christmas to New Year (the last 20 weekdays then hold several quiet ones, so in January an ordinary push may look twice as big as usual): a sound clean-up, but it only matters for about four weeks a year and on part of their tickets, so no power, it is one more setting of the same machine (b242 to b247, b251 kept none), and all those years have been seen; something to keep in mind when January's live tickets are read; not run.
- A currency ticket only when the push was spread evenly over its five minutes (a fixing order is worked bit by bit, news jumps in one minute): a clear reason and, as far as a search shows, a new split, but b247 already sorted the pushes by stand-ins for news and the same share came back every time, and 2010-26 has all been seen for these tickets, so nothing is left to confirm it; not run.
- The always-on Nasdaq smaller when the VXN stands unusually far above the VIX (fear that sits in the big technology shares and not in the whole market): new as a gauge and testable on daily values, but it is one more timing rule for the core, whose size is closed (b194) and already falls when the VXN rises, and the neighbouring fear gauges on the core failed (b58); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (1 Jan, 00:46 UTC):** one new email (00:23 UTC, "none this pass"): no ideas offered, a recap of the 31 Dec 21:46 UTC lab run and of the live account.

**Lab ideas considered (1 Jan, 00:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the notes on b290 to b294, the lab's notes since 30 Dec, the end of LOG.md, flows.py):**
- The noise trend's band in the first half of January widened by hand (its 14 sessions then hold the quiet days around Christmas, so the band may be too narrow and the signals too easy): a clear reason, but some ten sessions a year, close to the clean-ups of that average already refused (Fed days and half days, wild days), b146 found the neighbouring settings all alike, and all those years have been seen; not run.
- The night rule left off on the first session after a US holiday (the night's range then holds the thin holiday trading as well, so its middle says less): some nine mornings a year and a ticket on only part of them, so no power, the same answer as for QuantLab after a holiday; not run.
- A currency ticket only in a pair that is out of line with its two sister pairs (say EURGBP against EURUSD and GBPUSD, so the push is that pair's own order): a clear reason, but I expect such gaps between big pairs to be closed by machines within moments and to be smaller than the 1 bp or more a cross costs, one-minute bars cannot show them reliably, and 2010-26 has all been seen for these tickets; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (1 Jan, 03:46 UTC):** no new "ARGON LAB IDEAS" email since 00:23 UTC (already handled) - nothing to run.

**Lab ideas considered (1 Jan, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the lab's notes since 29 Dec, the end of LOG.md, the settings in flows.py, the last live log lines):**
- The noise trend's band set from last night's VXN (the move the options market expects today) instead of the average of the last 14 sessions: a clear reason, as it would follow a change from calm to wild at once and not be fooled by the quiet Christmas days, but b146 found the neighbouring settings of that band all alike, option-market data as a filter or a size for the rules is closed, and all those years have been seen for these tickets; not run.
- The options-expiry short only when the Nasdaq rose over the week before (more call options then end in the money, so more hedges are let go at the opening): a clear reason and, as far as a search shows, a new split, but twelve mornings a year at most and only part of them, so no power, and all Nasdaq and S&P years have been seen; not run.
- The options-expiry short left out when the Fed decided in that same week (part of the hedges may already have been let go on the Wednesday): only a few of the twelve mornings a year, so no power in either era, close to the futures-expiry and December splits already refused, and all those years have been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (1 Jan, 06:46 UTC):** one new email (06:13 UTC, "none this pass"): no ideas offered, a recap of the 03:46 UTC lab run.

**Lab ideas considered (1 Jan, 06:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the notes on b187, b239 to b252 and b290 to b294, the lab's notes since 31 Dec, the top of LOG.md, flows.py, the last live log lines):**
- A currency ticket only when it goes the same way as the pair's own last 20 days (a push against a longer trend should come back more fully): new as a split as far as a search shows, but it throws away about half of some 300 tickets a year, b247 found the same share comes back however the pushes are sorted, and 2010-26 has all been seen for these tickets, so nothing is left to confirm it; not run.
- No currency ticket that buys dollars against the yen in the weeks when Japan's finance ministry may step in (a sudden fall of several yen could run through the 30 bp stop): a clear danger, but as far as I know such days came only in 2022 and 2024, so the ranking years 2015-20 hold none and no rule for "may step in" can be judged; the ticket is at 1x and the server stop is there; not run.
- The always-on Nasdaq smaller in the first half of April (Americans sell shares to pay their yearly tax): one window a year, so about five in each era and no power, a calendar tilt of the core (that family failed), and the core's size is closed (b194); not run.
- Looked at again and left closed: booking the core's open loss so that the next day's loss room is full again. The live account shows the effect now (balance $5,190, equity $5,025), but b187 tested it and the corrected day left only +5 / +1%.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (1 Jan, 09:46 UTC):** one new email (09:35 UTC, "none this pass"): no ideas offered, a recap of the 06:46 UTC lab run.

**Lab ideas considered (1 Jan, 09:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the waiting room, the lab's notes since 31 Dec, the end of LOG.md, flows.py, the last live log lines):**
- Each currency minute's expected share (how much of a push usually comes back there) pulled halfway towards the average of all picked minutes, because a minute picked for its good past looks better than it is: a sound reason and, as far as a search shows, new, but it only changes the few tickets close to the 0.5 bp line, b247 found about the same share whichever way the pushes are sorted, it is one more setting of a machine whose 14 other settings all came out above 0 (b242, b243), and 2010-26 has all been seen for these tickets; the real fills will show whether the shares are too high; not run.
- No trend tickets on the first session of a new quarter (pension and index money is put to work that day, so a break may be somebody's order and not news): four sessions a year and a ticket on only part of them, so no power in either era, close to the calendar flags that failed (b29), and all those years have been seen; not run.
- Short trend tickets at half size on the day after the Nasdaq fell while the VXN fell too (the options market was not afraid of the drop): testable on daily values and, as far as a search shows, a new split, but it is option-market data used to size the rules (that family is closed), lesson 2 says such filters mostly cut the big winners, and all those years have been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (1 Jan, 12:46 UTC):** no new "ARGON LAB IDEAS" email since 09:35 UTC (already handled) - nothing to run.

**Lab ideas considered (1 Jan, 12:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the waiting room, the lab's notes since 30 Dec, the end of LOG.md, flows.py, the last live log lines):**
- A currency ticket only when the push has already slowed in its last minute (the order is then done; a push still running may go on): a clear reason and, as far as a search shows, a new split, but b247 found about the same share comes back however the pushes are sorted, and 2010-26 has all been seen for these tickets, so nothing is left to confirm it; not run.
- The always-on Nasdaq's yardstick for "normal" fear (the VXN's median) taken over three years instead of one (after a long wild stretch the one-year median is high, so the bot then holds more than the calm years would allow): new as a setting, but it is one more way to size the core, which is closed (b194), and part of the time it would mean a bigger size; not run.
- The Tokyo trade closed early once dollar/yen has fallen as far as it usually does by 11:25 (the order flow is then spent): a clear reason, but b278's plan closed every other exit of that trade, and its years since 2000 have all been seen (b287); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (1 Jan, 15:46 UTC):** two new emails (12:50 and 15:43 UTC, both "none this pass"): no ideas offered. The first is a recap of our 12:46 and 09:46 UTC runs; the second lists three ideas Gemini turned down itself (an order of priority for the two trade slots, a weekend Bitcoin / ether rule, a short Nasdaq rule for lunch or the last hour).

**Lab ideas considered (1 Jan, 15:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md for each idea; read first: the top of this file, the lessons, the notes on b239 to b247 and b290 to b294, the lab's notes since 31 Dec, the end of LOG.md, flows.py, the 2027 currency minutes):**
- A currency push measured against how lively that pair has been today as well as against the last 20 weekdays (on a wild day almost every five minutes looks twice as big as usual, so the push need not be one big order): a clear reason and, as far as a search shows, a new yardstick, but b247 found the same share comes back whatever the size of the push, it is one more setting of a machine whose 14 other settings all came out above 0 (b243), and 2010-26 has all been seen for these tickets; not run.
- A brake for each currency minute on its own (one minute set to watching only after a run of losing tickets there, while the others trade on), instead of waiting for the new pick on 1 January: a clear reason, as a habit can die during the year, but after a few dozen tickets bad luck looks just like a dead habit, kill switches on the rules failed before (b26), the 200 bp brake on all of them together is already there, and those years have been seen; not run.
- The Tokyo trade left out when the Nikkei has climbed strongly by 09:55 (the yen then tends to weaken with rising shares, against the trade): a clear reason and, as far as a search shows, a new split, but it keeps only part of some seventy fix days a year, it is a filter on what the market did just before (the family b131 closed), and the trade's years since 2000 have all been seen (b287); not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (1 Jan, 18:46 UTC):** no new "ARGON LAB IDEAS" email since 15:43 UTC (already handled) - nothing to run.

**Lab ideas considered (1 Jan, 18:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the rejected list and lessons, the lab's notes since 31 Dec, the end of LOG.md, flows.py, the last live log lines):**
- The options-expiry short in one index only, the one that climbed more during the night (more is then there to be given back), at the two tickets' joint risk: a clear reason and, as far as a search shows, a new split, but twelve mornings a year at most, the two indices mostly fall together so the gain from choosing is small, it puts all of the morning's risk on one ticket, and all Nasdaq and S&P years have been seen; not run.
- The noise trend's band measured from the average price of the first five minutes instead of the opening price (one odd first price then no longer shifts the whole band for the day): new as far as a search shows, but it moves the band only a little on most days, b146 found the neighbouring settings of that band all alike, and all those years have been seen for these tickets; not run.
- No further currency ticket on a day when one has already lost (news may be running and not fixing orders): a clear reason, but it is a small version of the brake by past results (refused at 15:46 UTC; kill switches failed in b26), there is often no second ticket that day, and 2010-26 has all been seen for these tickets; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.
- Seen in the live log, read only: when the trend rules are halted for the day, the currency tickets stop too. Both session jobs end early, and prop-rules.yml then stops prop/flows.py after about 13 minutes. So London 20:00 and New York 16:02 were not watched on 30 Dec, nor New York 10:58 on 31 Dec. The price-feed fault behind both halts was fixed on main on 31 Dec, 22:41 UTC (missing prices no longer end the day). What is left: a halt for any other reason would still stop the currency tickets too. The notification of this run first said there was no fix; that was wrong and was corrected. The lab changed nothing on the live bot.

**Gemini ideas (1 Jan, 21:46 UTC):** no new "ARGON LAB IDEAS" email since 15:43 UTC (already handled) - nothing to run.

**Lab ideas considered (1 Jan, 21:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md for each idea; read first: the top of this file, the rejected list and lessons, the lab's notes of 1 Jan, the end of LOG.md, flows.py, the last live log lines):**
- The "usual" push of a currency minute taken as the median of the last 20 weekdays instead of their average (one news day then no longer hides the next real pushes for four weeks): a clear reason and, as far as a search shows, new, but it is the same clean-up already refused for the noise trend's band, one more setting of a machine whose 14 other settings all came out above 0 (b242, b243), and 2010-26 has all been seen for these tickets; not run.
- No currency ticket on Good Friday and Easter Monday (London and most of Europe are shut, so few fixing orders stand behind a push; the bot only leaves out Christmas and New Year): new as a date, but two days a year and a ticket on only part of them, so no power in either era, and the same answer as for bank holidays and the Christmas weeks; not run.
- QuantLab left out on Mondays (the opening then also works off two days of weekend news, so the first five minutes may say less): new for this rule as far as a search shows, but it is a weekday filter that throws away a fifth of the tickets, no reason says beforehand that Monday breaks are worse and not better, lesson 2 says such filters mostly cut the big winners, and all those years have been seen; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (2 Jan, 00:46 UTC):** one new email (1 Jan 21:54 UTC, "none this pass"): no ideas offered, a recap of the 15:46, 18:46 and 21:46 UTC lab runs.

**Lab ideas considered (2 Jan, 00:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the rejected list and lessons, the notes on b289 to b294, the lab's notes since 31 Dec, the end of LOG.md, flows.py, the last live log lines):**
- The currency pair chosen by its expected gain against its own usual ten-minute swing, instead of by the expected gain alone (the steadier pair may be the safer ticket): a clear reason and, as far as a search shows, a new way to choose, but b252 already found that weighing these tickets by the pair's own liveliness gives nothing, it is one more setting of a machine whose 14 other settings all came out above 0 (b242, b243), and 2010-26 has all been seen for these tickets; not run.
- A Nasdaq noise-trend ticket only when dollar/yen moved the same way during the night (both up = traders are taking risk, both down = they are leaving it): testable on the minutes we hold and, as far as a search shows, a new gauge, but it is a second market asked to confirm the same tickets (S&P confirmation failed, b10), one more split by what is known at the entry, and all those years have been seen; not run.
- The options-expiry short on the DAX and Euro Stoxx at their own settlement (as far as I know around midday in Frankfurt, not at the opening): a real reason, but b293 closed the family in writing ("no other market, day or hour") after Tokyo and Sydney failed, b294 did the same after the Russell, and twelve days a year are few; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (2 Jan, 03:46 UTC):** one new email (03:38 UTC, "none this pass"): no ideas offered, a recap of the 00:46 UTC lab run.

**Lab ideas considered (2 Jan, 03:46 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md and LOG.md for each idea; read first: the top of this file, the lessons, the lab's notes since 31 Dec, both ends of LOG.md, flows.py, the last live log lines):**
- The always-on Nasdaq smaller in the last three days before each payout request (a bad day just then shrinks the money about to be taken out): new as far as a search shows, but it adds no edge, only gives up part of the gain on those days, the core's size is closed (b194), and the leak finder found little to win in the payout days (payouts twice as often: 0 to +2%); not run.
- The night rule left off on Mondays (Sunday's night comes straight after the weekend gap, so its range may show the gap and not a view): new as far as a search shows, but it is a weekday split of the same tickets with nothing to say beforehand that Mondays are worse, close to the after-a-holiday version refused on 1 Jan, and all those years have been seen; not run.
- A currency ticket only when the pair had not already been moving the same way in the half hour before the push (a push on top of a move may be news still running): a clear reason and, as far as a search shows, a new split, but b247 found about the same share comes back however the pushes are sorted, and 2010-26 has all been seen for these tickets, so nothing is left to confirm it; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas (2 Jan, 06:45 UTC):** no new "ARGON LAB IDEAS" email since 03:38 UTC (already handled) - nothing to run.

**Lab ideas considered (2 Jan, 06:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md, LOG.md and NURSERY.md for each idea; read first: the top of this file, the lessons, the notes on b289 to b294, the lab's notes since 31 Dec, LOG.md since 26 Dec, flows.py and its 2027 minutes, the last live log lines):**
- The currency minute "London 21:02" kept on the New York clock in the weeks when only one side has changed its clocks (it is two minutes after the New York close; in those weeks it falls at 17:02 New York, inside the daily break, and the bot skips it): a clear reason and, as far as a search shows, new, but it concerns only 15 weekdays in 2027 and a ticket on only part of them, so no power in either era, the skip costs at most a few tickets and risks nothing, and 2010-26 has all been seen for these tickets; not run.
- Long Nasdaq trend tickets only when the price is close to its highest level ever (nobody above is then waiting to get out at break-even): a clear reason and, as far as a search shows, a new split, but it is a filter that throws away many tickets (lesson 2: such filters mostly cut the big winners), and all those years have been seen; not run.
- A currency ticket shared between the two best pairs at half size each (one odd quote or one pair's own news then weighs less): new for one account as far as a search shows, but two orders in the same second are what the bot avoids because of The5ers' rule on several trades opened at the same time, the second pair has the smaller expected gain, and the two are often one bet on the same currency; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**Gemini ideas not run (2 Jan, 09:45 UTC):** one new email (06:56 UTC, "none this pass"): no ideas offered, a recap of the 03:46 and 06:45 UTC lab runs.

**Lab ideas considered (2 Jan, 09:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md, LOG.md and NURSERY.md for each idea; read first: the top of this file, the lessons, the notes on b144, b146 and b289 to b294, the lab's notes since 31 Dec, the end of LOG.md, flows.py, the noise trend's code, the last live log lines):**
- The noise trend's five-minute candles closed two minutes off the usual marks (say 10:02 instead of 10:00, so the order does not go out together with everyone else's five-minute systems): a clear reason and, as far as a search shows, new, but it is one more neighbouring setting of a rule whose 14 tested neighbours were all positive in both eras (b146), any small difference would be mostly luck in the same tickets, and all those years have been seen; not run.
- No currency ticket that makes the same bet as the open Nasdaq position (buying the Australian or New Zealand dollar, or selling the yen, while the account holds the Nasdaq: both fall together in a scare): a clear reason and, as far as a search shows, a new split, but a ticket lasts ten minutes at 1x with a 30 bp stop, so there is little shared loss to save, b247 found about the same share comes back however the pushes are sorted, and 2010-26 has all been seen for these tickets; not run.
- No currency ticket when the same pair was pushed the same way at the same minute the day before (one large order may be worked over several days, so the push may go on): a clear reason and, as far as a search shows, a new split, but two such days in a row are rare, so it touches few tickets and has little power, and 2010-26 has all been seen for these tickets, so nothing is left to confirm it; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.

**2 Jan 2027, midday (main session; Dru 11:08 UK: "look hard into what to improve in the strategy max it out dont overfit tho look as hard as u can"). Nothing bigger, nothing live.**
**b295 = PASSES, AND MEASURES THE OVERFITTING (BATCH295_PREREG.md, batch295.json): THE BEST MIX OF THE BOT'S OWN PARTS, CHOSEN BLIND.** A machine may shrink or drop every part (always-on Nasdaq and tickets by stage, QuantLab, ATR band, S&P expiry, closing ticket, currencies, Tokyo, Step 2, day stop) and add only the euro hour (b286); it climbs on three stretches of years and is judged on the fourth. 467 mixes. On the years it saw +36% money, **on the years it did not see +10.0%** (+12.4 / +69.8 / +21.6 / -3.5%) and funded +12.6 points, but within three months 6 to 25 points less often. So about seven tenths of what such a search finds is luck: the number to divide any "best of many" in this file by.
**Picked every time, whichever stretch was hidden: QuantLab out, ATR band at half or less, always-on Nasdaq at half or less IN THE STEPS, the euro hour in.** Never touched: trend tickets, Tokyo, currency tickets, closing ticket at full size. Dropped once of four: the S&P expiry ticket. Pick on all four: those, and three quarters of the always-on Nasdaq once funded: +31.8% (seen), funded +13 points, alive +23, first year +4%, ahead in all six attacks, all eighteen neighbours ahead of today's.
It does not beat b292's mix (chosen with all years in view) by the 3% asked: 4,648 against 4,673 dollars on the unseen stretches. By the plan b292 stands. The common core of the four picks goes on as b298.
One at a time, dollars over the four stretches: euro hour +10.6, ATR at half once funded +7.7, always-on Nasdaq at half in the steps +4.7 (funded +4.5 points), at three quarters once funded +4.1, QuantLab out +.8, Tokyo out -35, currencies out -11.5, closing ticket out -8.1, day stop at 3% -8.1.
A repair went in with it: the funded stage's always-on Nasdaq used to step out at the STEPS' short tickets (105 / 49 / 61 days of an era); each stage now has its own (batch295.lib). Today's mix against b292's hardly moves by it.
**b296 = STEP 1 FAILS, closed (BATCH296_PREREG.md, batch296_*.json): the trend ticket's last hour.** From outside: on the S&P the last hour used to earn most of the day's trend profit and turns more often since 2023. Ours, 15:00 to 15:55, tickets with the night still open: 2021-26 +.010R (260, t .2), 2023-26 +.027 (173), where 0 or less was asked. 2005-10 -.069 (207), 2010-15 -.180 (96, t -2.5), 2015-20 +.158 (213, t 2.0): over 21 years +.006R, nothing either way. The exit stays at 15:55, no other minute.
**b297 = STEP 1 FAILS, closed (BATCH297_PREREG.md, batch296_*.json): the trend ticket and month-end rebalancing** (stocks ahead of bonds this month = funds must sell stocks: shorts go with that flow). With it against against it +.14R (2005-10), +.35 (2010-15), +.08 (2015-20): the right sign in all three, together +.145R, t 1.2 where 2.0 was asked. The ATR band has the same sign and is smaller. 2021-26 was not opened. Thirty-sixth split of these tickets, thirty-fifth that gives nothing.
**b298 = ALL THREE EXAMS HOLD, for Dru to decide (BATCH298_PREREG.md, batch298.json): THE CHANGES EVERY BLIND PICK OF b295 AGREED ON.** M = QuantLab out, ATR band at half, **the always-on Nasdaq at half its size until the account is funded**, the euro hour at 1x. Nothing bigger. It replaces b292's mix as the offer.
(1) Real days in their real order, an account as ours stands now started on 950 days from Oct 2005 to Oct 2024, two years each, full / half edge: funded 86.3 / 64.0% against 71.2 / 51.1% (b292's mix 75.5 / 51.2), money 10,651 / 1,823 against 7,818 / 1,634 dollars on average and 7,408 / 270 against 994 / 0 in the middle, nothing ever paid out 18.7 / 46.6 against 34.3 / 55.9%. Slower: funded after 3.6 months in the middle, not 2.4; within three months 35 against 44%, within six 69 against 64%; first year's money +13 / +2%.
(2) Eight exams instead of four, only five yes-or-no changes: on the unseen blocks +28.7% money, every block above 0 (+15 to +77%), funded +13.3 points; the same machine with only b292's two changes +9.0% and +4.1 points. It picks M in every block, in seven of eight with three quarters of the always-on Nasdaq once funded as well.
(3) With the euro hour worth nothing (it then costs .54 bp a day): money +6.2%, funded +9.7 points against today's.
Without the euro hour: +17.2% money, funded +11.3 points, all eight blocks above 0 (+5 to +49%), real order funded 84.7 / 60.6%. The euro hour itself has paid next to nothing since 2024 (b286), so it stays in the waiting room until the exam of 31 March; **what is ready to load is the size change alone: lab/ready_mix.patch** (QuantLab off, ATR band half, always-on Nasdaq half in the steps; every test passes), not live. Three quarters of the always-on Nasdaq once funded: the same money, accounts live longer (62 / 29 against 53 / 17%): a question for the day the account is funded.
Since 2 Nov 2026: day by day today's mix made more (+21.7 against +10.8%), but on the account's own rules it lost 6 of 37 accounts started since then and the new one none. No edge at all anywhere: all alike (funded 30 to 32%).
The new account program gives the old one's answer to the last cent when asked the same (six cases).

**Gemini ideas (2 Jan, 12:45 UTC):** no new "ARGON LAB IDEAS" email since 06:56 UTC (already handled) - nothing to run.

**Lab ideas considered (2 Jan, 12:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; the smaller mix of b298 waits for Dru; "no bigger sizes" kept; the main session's addendum to b298 is still running and is its own to judge, one slot free; the lab keeps 170-179; checked by searching TRIED.md and NURSERY.md for each idea; read first: the top of this file, the notes on b295 to b298, b298's plan and the ready patch, the end of LOG.md):**
- With the smaller mix, an ATR-band ticket at half size counts as half a place in the limit of two open Nasdaq tickets (so a trend ticket is shut out less often): a clear reason and, as far as a search shows, new, but the limit is there because of The5ers' rule on the number of trades open together, which does not look at their size, and the leak finder puts the whole limit at only +2 to +5%; not run.
- The account that is running keeps the full always-on Nasdaq until its present Step is done and takes the half size from the next stage on (the smaller mix is slower, and this account is already under way): new as a way to change over, but it only mixes the two arms b298 has just compared, on the same years, and by its real-order exam the account as it stands is funded more often with the half size from the start; not run.
- The always-on Nasdaq at the same half size once funded as well, instead of going up to .75 (no size step between the Steps and the funded account at all): smaller than today and a clear reason, but next to the .56 b295's pick used and b298 has already read (same money, accounts live longer), and b298 leaves that question for the day the account is funded; not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged.
**Addendum (batch298s.json): the size change alone STANDS in the same eight blind exams** (16 mixes, no euro hour to choose): +16.5% money on the unseen blocks, all eight above 0 (+6 to +54%), funded +11.7 points; on the seen ones +21%, so here only a fifth of the gain is luck, not seven tenths: few choices, few mistakes. Batch 292's two changes alone +9.0% and +4.1 points. QuantLab off, ATR band half and always-on Nasdaq half in the steps were picked in all eight, three quarters once funded in seven.

**Gemini ideas not run (2 Jan, 15:45 UTC):** one new email (12:57 UTC, "none this pass"): no ideas offered, a recap of b295 to b298 and of the 09:45 and 12:45 UTC lab runs.

**Lab ideas considered (2 Jan, 15:45 UTC; ref = b244's final mix plus the night rule, live from 28 Dec, with the Tokyo trade out at 11:25; the smaller mix of b298 waits for Dru; "no bigger sizes" kept; no lab batch running, both slots free; the lab keeps 170-179; checked by searching TRIED.md, LOG.md and NURSERY.md for each idea; read first: the top of this file, the lessons, the notes on b295 to b298 with the addendum, the lab's notes since 1 Jan, the end of LOG.md, the ready patch, b295's list of parts):**
- The smaller mix with the always-on Nasdaq at half in Step 1 only and back at full size in Step 2 (Step 2 has the shorter way to go, so the slower pace would cost less time overall): new for this mix as far as a search shows, but sizes that differ between the two Steps have been refused again and again (b162's plateau, Tokyo and QuantLab by Step), a full core is the risk b298 has just taken out, and the same years would be asked again; not run.
- The always-on Nasdaq once funded at half until the first payout is in, only then three quarters (a young funded account has no cushion yet): a clear reason, but it is the "smaller right after funding" family (b134 failed, half size until the first payout was refused before), and b298 leaves the funded size for the day the account is funded; not run.
- No new ATR-band ticket after 15:00, put in together with the smaller mix (an earlier look said: take it along the next time the bot is opened for that rule): a clear reason and already read on 2010-20, but it is some 14 tickets a year worth about 1 R, half of that at the new half size, so no batch could tell it from luck; left as a note beside the ready patch, not run.
- Result: no candidate survived the filters - no lab batch dispatched; queue empty. No lab batch was waiting to be judged (the addendum to b298 was judged by the main session).
