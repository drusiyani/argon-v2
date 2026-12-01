# Argon mirror (Capital.com DEMO)

Copies Argon onto a Capital.com **demo** CFD account (£200 fake money) at **2x** Argon's risk, to see how the book
behaves with real-world spreads, overnight fees and timing. Since 1 Dec 2026 the **rule trades follow the AI desk's
morning call**: size = 2 x the call (0 = no rule trades that day, 0.5, 1, 1.5, 2), capped like the desk's scoring
(call x trades that day <= 6); no call by 9:35 New York = 1x, as the desk itself does for a late call. So the demo
tests the AI's sizing with real-world costs. The core ignores the desk (as in the books). Separate from the book: nothing here changes Argon's rules,
ledger or site. The live (real-money) API address is not in the code.

| Part | File | When |
|---|---|---|
| Rules (quantlab, noiseband, atrband, expiry) | `intraday.py` via `mirror-intraday.yml` | alarm chain 13:15 UTC; loop 9:31-15:56 New York |
| Core (long Nasdaq, VXN-sized) | `run.py` (called by the loop at 15:56) | backup job `mirror.yml` at 21:12 UTC |
| Broker connection | `capital.py` | secrets `CAPITAL_API_KEY`, `CAPITAL_LOGIN`, `CAPITAL_PASSWORD` |

**How the rules are copied:** Yahoo's futures bars are ~10 minutes late, so each minute the loop extends them with
Capital.com's real-time US100/US500 bars, shifted onto futures levels by the measured futures-minus-cash gap (~45-60 NQ
points), and runs the official book code on that, sized like the ledger (0.5% from Amendment 13). New trade -> CFD
position with Argon's stop sent to Capital.com; Argon exits -> position closed. A check takes ~65-100 s.

**Checked before going live (30 Nov - 1 Dec 2026):** 15 offline tests (`tests/test_mirror.py`); a demo self-test (hedging
mode on, a short with a stop leaves the core untouched, US500 works, everything closed again); replays of 25 and 30 Nov
(`replay_*.json`): every rule trade matched the official ledger (entries within ~2 points, same exits, the same skipped
trade), first seen one minute after entry.

**Safety:** demo only; US100/US500 only; core long-only, <= 3x (2 x 1.5); no entry more than 6 min late or 0.5R past
Argon's entry; total exposure <= 10x equity; rules closed by 15:56 every day; if equity < £100 everything closes and
`STOP` is written (delete it to restart).

**Logs:** `intraday_state.json` (today's rule trades), `intraday_log.jsonl` (every open/close/skip), `log.jsonl` (core).

**Not copied:** the pre-FOMC leg and T-bill interest.

Replay a past day (no orders): Actions -> "Mirror - Argon rules live on the Capital.com demo" -> mode `replay`, day,
every, window.
