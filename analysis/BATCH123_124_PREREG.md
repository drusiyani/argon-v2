# Batches 123-124 pre-registration (Gemini's 8th pass)

Written 2026-12-12 19:30 UK, before any result. Prop bot only. Bot = pf + tflat (base sizes, compliant, early entry,
faster check). Specs are fixed in analysis/flows.py. Data: Dukascopy free 1-minute bid (Actions only).

Note: the sleeve sizes below were chosen AFTER b122 showed leg B was real but too small at 0.40%. Gemini derived them
from 2010-14 only (1/20 Kelly + daily-loss cap); that is still a choice made after seeing b122, so 2021-26 confirmation
matters more than usual here.

## Batch 123: Gotobi leg B, sized, with a Japanese holiday calendar
Leg B: sell USDJPY 00:55 UTC, stop 0.25 x ATR14, exit 01:15 UTC. Dates 5/10/15/20/25/30 and the last day of
February; weekend or Japanese national holiday -> previous Tokyo business day. ATR14 now ignores Sunday stub bars.
Candidates: 1.00% steps / 0.75% funded; 0.75% / 0.50%; exit 01:30 at 1.00/0.75 (one pre-set check); USDJPY + EURJPY
50/50 split of the same 1.00/0.75 budget; 1.5x cost stress.
Decision:
1. Leg B must stay positive in 2010-14 and 2015-20 and over 2010-20 at 1.5x cost.
2. The better size on lockbox2010 half-edge net is adopted if, vs the bot: half-edge net >= +5%, full-edge net not
   lower, databento full-edge net >= 90%.
3. 01:30 replaces 01:15 only if (size 1.00/0.75 chosen) it passes rule 2 and beats 01:15 on lockbox2010 half edge.
4. The EURJPY split only if EURJPY alone has t >= 2.0 over 2010-20 at 1.2 pips, is positive at 1.5x cost, and the split
   beats USDJPY-only on lockbox2010 half edge.

## Batch 124: WTI post-EIA momentum (Wen et al. 2023)
EIA day = Wednesday (Thursday if that week's Monday is a US federal holiday). r = C[10:59 NY] / O[10:30 NY] - 1; if
|r| >= 0.35 x ATR14 / previous close, trade sign(r) at O[11:00 NY], stop at O[10:30 NY] capped at 0.60 x ATR14, flat at
O[14:25 NY]. $0.08 a barrel all-in (x1.5 stress). Risk 0.75% steps / 0.50% funded.
Adopted only if: t >= 2.0 over 2010-20, positive over 2010-20 at 1.5x cost, and vs the bot lockbox2010 half-edge net
>= +3%, full-edge net not lower, databento full-edge net >= 90%.

## Live gates (before any real order): The5ers all-in cost measured on the server - USDJPY <= 1.0 pip at 00:55 UTC,
EURJPY <= 1.2 pips, XTIUSD <= $0.08 at 11:00-14:25 NY.
