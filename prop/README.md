# Argon on a prop firm account (The5ers High Stakes $5K, cTrader)

Plan from `analysis/batch85.py` (Classic $39, `crypto1_then_half`): during the challenge the Nasdaq core at 1 x Argon's
`w` plus BTC/ETH trend x1; once funded, both at half. Separate from the book and from the Capital.com demo mirror.

| Part | File | Status |
|---|---|---|
| cTrader connection | `ctrader.py` | built, offline-tested; not yet run against a real account |
| Core + crypto, daily at ~15:50 New York | `bot.py` (`trade`) | built; manual runs only |
| Loss guards (4% day, 8.5% total; the firm's are 5% / 10%) + server-side stops | `bot.py` (`guard`) | built; manual runs only |
| Intraday rules at 0.5% risk | - | not built yet (port of `mirror/intraday.py`) |

**Secrets** (GitHub only, never in chat or files): `CTRADER_CLIENT_ID`, `CTRADER_CLIENT_SECRET`, `CTRADER_ACCESS_TOKEN`,
optional `CTRADER_ACCOUNT` (the cTrader login number). From an app registered at openapi.ctrader.com by the account holder.

**Switching on, in order:** run `check` (account, symbols, minimum sizes) -> `dry` -> one `trade` by hand -> add the
schedule (15:50 NY daily + guard every 30 min) only with Dru's explicit OK.

**Phase:** `state.json` -> `"phase": "challenge"` or `"funded"` (set by hand when funded; funded = half size).
`STOP` = kill switch (written by the total guard; delete by hand to restart).

**Safety (each one has a test that fails if it is removed - checked by breaking each in turn, 8 Dec 2026):**
equity = balance + net open P/L counted once (the Capital.com double-count bug); today's loss measured from the higher of
balance and equity at the day's first look (as the firm does); day guard 4%, total guard 8.5% + `STOP`; server-side
stops on every position so that all stopping at once still leaves the account above the firm's limits less 0.4%; refuses
a different account than `state.json`, a non-USD account, a balance >20% from the start, exposure > 2.5x equity, or any
broker whose name lacks "5ers" (so a real-money account on the same cTrader ID is never touched); waits for its own fill
(not another position's stop-out); answers heartbeats; reads Yahoo/VXN before opening the session; logs every error
(never a secret). Offline tests: `tests/test_prop.py` (29, incl. the wire protocol against a fake server).

**Schedule when switched on:** trade at 15:50 New York; guard at :15 and :45 (never on the hour/half hour - US news
times, when The5ers forbids executing orders), plus one run just after server midnight to set the day reference.

**Known limits:** small account -> the broker's minimum sizes may round the legs (shown by `check`); The5ers forbids
executing orders 2 minutes either side of high-impact news (the 15:50 job avoids the usual times); access tokens
expire after about 30 days and must be renewed in the secret.
