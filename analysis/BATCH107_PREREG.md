# Batch 107: what the bot really does that the simulator doesn't (pre-registered 10 Dec 2026)

b105 found one gap between the bot and the simulator worth ~$60-70 a campaign. Two more are known and unmodelled:
1. **News windows.** The bot places no order 09:58-10:02 and 13:58-14:02 New York; a rule entry signalled inside a window
   waits until the minute after it (10:03 / 14:03) at that price, and is skipped if price is past the stop or (not
   quantlab) more than 0.5R past Argon's entry. The noise band checks at :00 and :30, so 10:00 and 14:00 signals are hit.
2. **Exposure cap.** The bot skips a rule trade if the account's notional would pass RULE_EXPO_MAX (8x equity) - a trade
   with a tight stop is a big notional (0.75% risk on a 15-point stop is ~13x). Modelled as core w + this trade's
   notional (rule risk x VXN multiplier x price / stop distance) > cap. Also tested: cap 4x (proposed for The5ers'
   "overexposure" wording), and "fit" (shrink the trade to fit the cap instead of skipping it).
Variants: `base`; `news`; `news + cap 8` (current sizing, 0.5%); for `mid` (0.75%): `news + cap 8`, `cap 4`, `cap 8 fit`,
`cap 4 fit`. Setups: `current` and `mid` (batch 106), same simulator, seed, campaigns.
**Fixed in advance:** the bot-like variant (news + cap 8 skip) becomes the new baseline. For mid: "fit" replaces "skip"
if its half-edge campaign net $ is >= skip's in BOTH eras (same cap); cap 4 replaces cap 8 if its half-edge net is >=
95% of cap 8's (same handling) in BOTH eras.
