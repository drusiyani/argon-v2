# Batch 116: last simulator checks before U1 (Gemini's 4th pass) - diagnostics only (11 Dec 2026)

1. Scale-up bug: when the account scales, a kept payout buffer was re-read as a % of the bigger account (inflated).
   Fixed: the kept dollars stay the same. Re-print `U1`, `U1 + buf 2%`, `U1 + buf 4%` (and `base`) at 252 and 504
   funded sessions.
2. "Bulk trading" (The5ers bans several trades open at once): how many days have 2, 3, 4 Nasdaq rule tickets open
   together; then `U1 + buf 4%` and `base` with at most 1 or 2 Nasdaq rule tickets open (later entries skipped).
Same simulator as b115 (published scaling, conditional booking, flat-core hull and flip costs). No choice is made here;
U1 goes into the bot only if the fixed numbers still put it ahead of `base` in both eras on net $ and 3-month funding.
