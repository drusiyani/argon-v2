# Batch 180 pre-registration (main session, 23 Dec 2026 ~14:50 UTC) - once funded: should the size depend on how far the account has grown, and on how close the loss floor is?

Never tried here. Once funded the bot risks the same share of the account at $5K and at $30K. But a lost $5K account is replaced for $45, a lost $20K one means starting again at $5K, so the same risk is not worth the same. A rough model (random walk with
drift, 3 years, lost accounts replaced; no private data) says: full size on the small account, smaller as it is scaled up, smaller near the floor than in profit; worth perhaps 5-20%.
Setup: b183's pick with b185's real-life details (no QuantLab, 1.3 / 0.9%, no own total stop, carried core loss, halt, 2 idle days), 0.73% financing. Only the funded stage changes: size = k x (account / $5K)^-a, and with "t" also x (0.4 + 0.6 x share of the
10% loss room still there), between 0.4 and 1.2. k 1 / 1.15 / 1.3, a 0 / 0.25 / 0.5, with and without t: 17 arms against ref (k 1, a 0, no t). Above 1.2 the day records of the steps' size are used, so the 8x cap is counted.
An arm QUALIFIES if: score (mean of full and half edge, net a year, 3 years) >= 1.05 x ref in 2015-20; full and half >= ref in 2021-26; accounts bought <= ref + 0.1 in all four cells (more money must not come from buying more accounts); poor-luck tenth >= ref in
both eras; and score >= ref in both eras over 5 years. PICK: within 2% of the best qualifying 2015-20 score, the smallest k, then a, then t. The pick then faces b183's 11 stress cells in both eras: PASSED if better in at least 20 of 22, never worse than -3%.
A pass is flagged for Dru for the day the account is funded; nothing changes in the steps.
