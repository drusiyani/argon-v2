# Batch 95: a trend sleeve on markets The5ers actually offers, aimed at 2022 (pre-registered 9 Dec 2026)

The year-by-year look found the 2021-26 weak spot is the Nasdaq core in 2022. The core trend filter (batch 94) fixed 2022
but cost 2015-20. Trend following across other markets is the classic thing that made money in 2022 (strong dollar,
oil, short-rate moves). The 22-market sleeve (batch 66) cannot be traded at The5ers (no bonds or grains), so this uses
only its markets that The5ers lists as CFDs: euro, yen, pound, Australian and Canadian dollars (currency futures 6E 6J 6B
6A 6C), gold (GC), silver (SI) and crude oil (CL) - 8 markets, batch 66's exact rule and costs (signs over 21/63/126/252
days, 2% volatility target per market, cap 2, re-set every 5 days, 0.02% per trade, 0.01% per roll).
Base B'' = the bot as it stands (lead L, quantlab 1-minute wait, Fed-day skip, vol brake, funded x1.5). Same simulator,
account rules, costs, histories, seed, honest crypto risk; the sleeve's worst point is its close-to-close loss.
Configs: B''; B'' + trend8 x1; B'' + trend8 x2 (funded legs scale with the rest).
Bar (Dru's: better 2021-26 without lowering 2015-20), against B'': 2021-26 half-edge expected $ higher AND half-edge
funded % no more than 2 points lower, AND 2015-20 half-edge expected $ no lower AND half-edge funded % no more than 2
points lower. If both pass, the higher 2021-26 half-edge expected $ wins.
