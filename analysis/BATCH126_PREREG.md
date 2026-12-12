# Batch 126 pre-registration: Gemini's "base-fast" sizing and the Gotobi / US guard coupling

Written 2026-12-12 ~23:55 UK, before any result. Reference = the bot (pf + tflat) + USDJPY Gotobi leg B (1.00% steps /
0.75% funded, exit 01:30, holiday calendar; flows.py `usdjpy30`).

Checked first: base's realized eval/funded ratios are ~1.0 (batch119b: core 1.01, rules 1.11) because Step 2 runs at
0.6x and the 1% vol brake throttles the steps - the live bot does the same (prop/bot.py size_mult).

Candidates: ref; step 2 0.85 (from 0.6); eval vol target 1.4% (funded stays 1.0%); both ("base-fast"); base-fast +
coupling; ref + coupling. Coupling: on a day the Gotobi leg loses, US rule risk x clip((4% + Gotobi P&L) / 4%, 0.5, 1).

Decision:
1. base-fast is adopted if vs ref: lockbox2010 half-edge net >= +3%, full-edge net not lower, databento full-edge net
   >= 90%, realized core and rule ratios <= 1.30 in both eras, and 1-year funded survival not more than 2 points lower
   in either era.
2. Coupling (a safety rule) is adopted if it keeps >= 99% of net in both eras on the chosen sizing.
3. step 2 0.85 and eval vol 1.4% alone are diagnostics.
