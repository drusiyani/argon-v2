# Batch 194 pre-registration (main session, 23 Dec 2026 ~18:10 UTC) - how much always-on Nasdaq does the new recipe still need?

b151 (23 Dec 00:40 UTC) closed "core against rules" for the setup of that hour: rules 0.9 / 0.5%, QuantLab at full size in every stage, the harsh day stop, the bot's own total stop, core losses carried overnight not counted. All of that has changed since. Seen today, before this was written:
- leaks.py: an extra leg that is unrelated to the rules, with Sharpe 1.0 and 0.6% a day of swing, is worth +4 / -9% and -6 / -10%; with Sharpe 0.5 it costs 14 to 22%. The core is such a leg: about 1.3% a day of swing at 1x, Sharpe 0.8-1.0 in 2015-20 and 0.3-0.6 in 2021-26.
- Lost accounts on b186's recipe: the core takes 1.7 to 3.5 of the 9.5 points, in 2021-26 more than any rule. b187: core losses carried overnight eat the next day's room (booking them earns +6 to +13%).
- For the core: it is the only thing that earns when the rules do not, and it helped in 2015-20 in b151.
So the question is asked once more, on b186's recipe and the corrected day (b188, dgt). No new rule; one number, the core's size (x the usual VXN weight), per stage.
Arms, core in the steps / once funded: 1.00 / 0.75 = R, the reference; 0.75 / 0.50; 0.50 / 0.50; 0.50 / 0.25; 0.25 / 0.25; 0 / 0; 1.00 / 0; 0 / 0.75. Tickets 1.1 / 0.9% in all of them. With the freed room in the tickets: 0 / 0 and 0.25 / 0.25 at 1.3 / 1.1%. The 8x cap leaves room for the arm's own core size.
Without a core there is no pre-FOMC leg either.
An arm QUALIFIES if, against R: score (mean of full and half edge, net $ a year, 3 years) at least +5% in 2015-20; full and half edge not lower in 2021-26; accounts bought not higher anywhere (+0.1); funded within 3 months at most 3 points lower anywhere; bad-luck tenth at most 5% lower at full edge; and the next arm on
each side of it on the line 1.00/0.75 - 0.75/0.50 - 0.50/0.50 - 0.25/0.25 - 0/0 is not below R in 2015-20 by more than 3%.
PICK: among the qualified, the one nearest to today's core within 3% of the best 2015-20 score.
PASSES if the pick is better than R in at least 20 of the 22 stress cells of b183, never under -3%, and - because the core is the safety net if the rules fade - not behind R in either era with the noise trend at half its edge and at most 10% behind with the noise trend worth nothing.
Goes live only with Dru's yes, after a replay.
