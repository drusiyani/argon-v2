# Batch 220: the account in the real order of days

Written 24 Dec 2026, 23:30 UK, before any code ran on real data.

**Question.** Every number about the account (how often it gets funded, what it earns) comes from history that is cut
into blocks of about 21 days and reshuffled. Real markets have good and bad seasons that last longer than a month, and
reshuffling hides them. Do the numbers hold when the days are walked in the order they really came?

**How.** Same day records, same account rules, same costs as batch 215. No random draw: one path for every start day that
has two years (504 sessions) of its own era ahead of it, walking the real days one after the other. Eras: Sep 2015 to Dec
2020 and Jan 2021 to Dec 2026. Three bots: `now` (live today), `new` (batch 206's pick plus batch 213's funded sizes, the
version that waits for Dru) and `new + night side` (with batch 214's option). Full and half edge. One account from today's
state ($5,192.20, 2 of 3 profitable days), not replaced, two years; and the long run (three years, lost accounts replaced).

**How much is luck?** The windows overlap, so an era holds only two or three independent ones. The same sum is therefore
done on 100 made-up eras of the same length (blocks of about 21 days), each walked from every fifth start day. That shows how
far one era can be off by luck alone.

**Judgement, fixed now.** Nothing is picked here.
1. *In line*: for `new`, money (one account) and the share that gets funded in the real order lie inside the middle 90% of the
   100 made-up eras, at full edge, in both eras.
2. *Still ahead*: in the real order `new` makes more than `now` for one account in both eras at full and at half edge.
3. If 1 fails on the low side in an era, the real-order figures replace the ones told to Dru for that era. If 2 fails, the
   recommendation of `new` is withdrawn.

Also written down, for reading only: the results by the year of the start day.
