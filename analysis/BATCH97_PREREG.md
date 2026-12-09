# Batch 97: the bot's setup combined with risk parity + crypto (pre-registered 9 Dec 2026)

Dru asked to combine the current setup with "risk parity + crypto", which made about +20% from 1 Nov but passed only 33%
of the time in 2015-20 (batch 86 F). Risk parity here is Argon's own four rules weighted by inverse risk instead of
equally (all_tests T4), and that version has no Nasdaq core - which is exactly the 2022 weak spot found in diag_years.
Base B3 = the bot as it stands (lead L, quantlab 1-minute wait, Fed-day skip, vol brake, funded x1.5, rule risk x VXN
multiplier 0.5-2). Configs, all with the same sizing pieces:
- `B3 rules as risk parity`: core and crypto x2 as now, the rules weighted by risk parity instead of equally;
- `B3 half core + risk parity`: as above with the core at half;
- `risk parity + crypto x2, no core`: batch 86 F with crypto x2 and every sizing piece.
Same simulator, account rules, costs, histories, seed, honest crypto. Caveat fixed in advance: risk parity's intraday
worst point is not modelled (close-to-close only), which flatters configs that use it.
Bar (Dru's): against B3, 2021-26 half-edge expected $ higher AND half-edge funded % no more than 2 points lower, AND
2015-20 half-edge expected $ no lower AND half-edge funded % no more than 2 points lower. Several pass: the higher 2021-26
half-edge expected $ wins.
