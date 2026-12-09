# Batch 98: crypto at The5ers' real holding costs (pre-registered 9 Dec 2026)

`prop/bot.py check` on Dru's account (9 Dec) read the real swaps, charged daily in price points per coin, weekends
included, no triple day: BTCUSD -68.8 long / -60.0 short, ETHUSD -4.1 both ways. At 9 Dec prices (BTC ~49,770,
ETH ~1,478) that is about 50.5% a year long / 44.0% short on Bitcoin and 101% a year both ways on Ether. Every batch
since 81 assumed 22% a year on longs and nothing on shorts. (NAS100: -3.6 points a day long, about 4.9% a year: inside
the 6% already used.)
Same simulator, account rules, histories, seed and every sizing piece of the bot as it stands (B3); the crypto sleeve is
rebuilt with these financing rates (as a share of the position's value, so they scale with price over the history).
Configs: `crypto x2` (the bot now), `crypto x1`, `no crypto`.
Decision fixed in advance: the config with the higher half-edge expected $ per attempt in BOTH eras against each other
one is used; if none wins both, the higher half-edge expected $ in 2021-26. Nothing trades crypto until this is in.
