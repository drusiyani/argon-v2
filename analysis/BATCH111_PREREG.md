# Batch 111: more on the core, the brake, and cheap restarts (pre-registered 10 Dec 2026)

Base = `mid + flat` (batch 110's adoption: middle setup, core out during noise-band / ATR-band Nasdaq shorts), bot-like
trades. Same simulator, seed, campaigns, real profitable-day rule. Candidates (one change each):
1. `flat all shorts` - the core is out during EVERY rule short on the Nasdaq (quantlab and expiry too).
2. `out rest of day` - once a noise-band / ATR-band short fires, the core stays out until the close.
3. `brake unit` - the vol brake measures the account's swing per unit of size (return / today's size multiplier), so
   a quiet day at small size isn't read as calm and a loud day isn't double counted (Gemini A4a).
4. `brake down` - the same, downside swings only (x2 to keep the scale) (Gemini A4b).
5. `abandon 5%` / `abandon 6%` - a Step 1 at -5% / -6% or worse at the close is given up and a new $45 Step 1 starts
   next session (Gemini A2; never Step 2 or funded). Single-attempt pass rate is not a fair check for these
   (abandoning IS failing), so for them that check is replaced by: accounts bought <= base + 0.5.
6. `Gemini stage split` - steps: rules 0.9%, no vol brake, Step 2 x0.85, core 1x; funded: rules 0.6%, core 0.35x,
   funded-only throttle (gap 1.5x) (Gemini A3).
**Fixed in advance:** eligible if, in BOTH eras, half-edge campaign net $ >= base's, median months to funded <= base's
+ 0.1, single-attempt funded % >= base's - 3 (except 5), November replay at least as good; and for 1-2 the core's own
Sharpe in 2010-2020 must rise vs base. Among eligible, the highest 2021-26 half-edge net wins; it is added to the bot.
