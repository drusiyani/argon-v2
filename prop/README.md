# Argon on a prop firm account (The5ers High Stakes $5K, cTrader)

Plan from `analysis/batch85.py` (Classic $39, `crypto1_then_half`): during the challenge the Nasdaq core at 1 x Argon's
`w` plus BTC/ETH trend x1; once funded, both at half. Separate from the book and from the Capital.com demo mirror.

| Part | File | Status |
|---|---|---|
| cTrader connection | `ctrader.py` | built, offline-tested; not yet run against a real account |
| Core + crypto, daily at ~15:50 New York | `bot.py` (`trade`) | built; manual runs only |
| Loss guards (4% day, 8.5% total; the firm's are 5% / 10%) | `bot.py` (`guard`) | built; manual runs only |
| Intraday rules at 0.5% risk | - | not built yet (port of `mirror/intraday.py`) |

**Secrets** (GitHub only, never in chat or files): `CTRADER_CLIENT_ID`, `CTRADER_CLIENT_SECRET`, `CTRADER_ACCESS_TOKEN`,
optional `CTRADER_ACCOUNT` (the cTrader login number). From an app registered at openapi.ctrader.com by the account holder.

**Switching on, in order:** run `check` (account, symbols, minimum sizes) -> `dry` -> one `trade` by hand -> add the
schedule (15:50 NY daily + guard every 30 min) only with Dru's explicit OK.

**Phase:** `state.json` -> `"phase": "challenge"` or `"funded"` (set by hand when funded; funded = half size).
`STOP` = kill switch (written by the total guard; delete by hand to restart).

**Known limits:** small account -> the broker's minimum sizes may round the legs (shown by `check`); The5ers forbids
executing orders 2 minutes either side of high-impact news (the 15:50 job avoids the usual times); access tokens
expire after about 30 days and must be renewed in the secret.
