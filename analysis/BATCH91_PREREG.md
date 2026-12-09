# Batch 91: four deeper ideas on top of the realistic lead (pre-registered 9 Dec 2026)

Base: lead L (crypto x2 + guard + throttle + lock-in + Step 2 x0.6) with rule trades entered 1 minute late (`delay1`,
batch 90's live case). Same simulator, account rules, costs, histories, seed, honest crypto risk.
1. **Confirmation** (`delay1c`): at the 1-minute-late entry, skip a trade if price has already moved more than 0.25R
   against Argon's entry. The quick stop-outs that cost so much (batch 89) usually start this way; uses only what is
   known at entry.
2. **No rule trades on Fed decision days** (`delay1nf`): FOMC days are the most violent and The5ers' news rule bites
   hardest then.
3. **Pay out every 28 days instead of 14** (`L pay28`): profit left in the account is a cushion above the 10% floor.
4. **Account volatility brake** (`L volt1%`): size x clip(1% / recent daily swing, 0.5, 1), the swing measured as an
   exponentially weighted (0.94) average of the account's own daily returns - smaller when the account is swinging hard.
Bar (as before, against base L on `delay1`): half-edge expected $ per attempt higher in BOTH eras AND half-edge funded %
no more than 2 points lower in both. Each idea that passes is adopted for the prop bot; ideas are judged one at a time
(no combination is adopted without its own test).
