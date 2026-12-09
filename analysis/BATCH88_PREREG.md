# Batch 88: honest crypto risk, and lower size in Step 2 (pre-registered 9 Dec 2026)

Same simulator, account rules, costs, histories and seed as batches 86/87.
**Crypto intraday risk.** Until now the crypto sleeve's worst point in a session was its close-to-close loss. Here it is
measured from Yahoo's daily highs and lows of BTC-USD and ETH-USD: on each calendar day a long position's worst is
weight x (low / previous close - 1), a short's weight x (high / previous close - 1); over the calendar days that make
up one session the worst is the lowest point of the running total. Returns are unchanged (same rule, costs and 22% long
financing as batch 81), so only the breach checks get harsher.
**Step 2 at lower size.** Step 2 needs +5%, half of Step 1: everything x 0.6 while in Step 2.
Configs (all with guard + throttle + lock-in, as led after batch 87):
1. `B91 close-only` (crypto x1, crypto risk as before: the reference);
2. `B91 honest`; 3. `C91 honest` (crypto x2); 4. `B91 honest + step2 0.6`; 5. `C91 honest + step2 0.6`.
Decision rule fixed in advance: among 2-5, the lead is the config with the higher expected $ per attempt at half edge in
BOTH eras against each other one; if no config wins both eras, the one with the higher funded % at half edge in
2021-26. Also reported: how much the honest crypto risk changes config 1 vs 2 (the size of the old optimism).
