# Batch 189 pre-registration (main session, 23 Dec 2026 ~17:20 UTC) - the noise trend always gets its place

Seen before this was written (analysis/leaks.py, 23 Dec 16:42 UTC, both eras; first-come, first-served, at most 2 Nasdaq rule tickets, 8x cap, today's sizes in the steps):
- Noise-trend signals refused because two tickets were already open: 21 and 38, worth +0.80R and +0.65R each; refused for lack of room under the cap (QuantLab's ticket fills it): 24 and 63, worth +0.77R and +0.60R. The average noise-trend signal is worth
  +0.30R / +0.26R. So the best rule is locked out on its best days, and on today's bot it books 113R and 104R of the 178R and 198R it signals.
- b186's recipe (QuantLab at most 2.5x in the steps, off once funded) already ends the lack of room; the two-ticket refusals stay (steps only). QuantLab still earns: +31R and +174R at today's sizes, 16R of the rules' 24R since 2 November.
b139 tested who wins when two rules want OPPOSITE sides (failed). This is another question: same side, and the newcomer is the rule with the largest edge. It has not been tested.
Idea, 0 tuned numbers: when a noise-trend signal comes and there is no slot or no room, a weaker ticket is closed at market in that same minute and the noise trend takes its place. Order of who goes: QuantLab, ATR band, expiry.
 h1 = only when both slots are taken. h2 = also when its full size does not fit under the cap (then QuantLab's ticket goes). h3 = QuantLab's ticket always goes when the noise trend comes (QuantLab is the early ticket, the noise trend relieves it).
Arms (steps set and % per ticket / funded set and %), total stop at the firm's 10%: F0 base .9 / base .7 (the bot plus the stop fix). F2 base+h2, F3 base+h3 at the same sizes. **R0 = b186's recipe, the reference** (q25 1.1 / no QuantLab .9). R1 q25+h1 1.1 /
no QuantLab .9; R3 q25+h3 1.1 / no QuantLab .9; Q3 q25+h3 in both stages 1.1 / .9; M3 base+h3 in both stages 1.1 / .9; S3 base+h3 1.1 / no QuantLab .9.
Model: b188's (day walked minute by minute, every real-life detail). Two day stops for every arm: once a minute at 4% (the bot as it is) and on the server at 4.6%. The decision is read on the server stop if b188 passes, else on the one-minute stop.
An arm QUALIFIES if, against R0: score (mean of full and half edge, net $ a year) at least +3% in 2015-20; full and half edge not lower in 2021-26; accounts bought not higher anywhere (+0.1 allowed); funded within 3 months at most 3 points lower anywhere;
the bad-luck tenth not more than 5% lower at full edge in either era. PICK = the qualified arm with the best 2015-20 score. PASSES if it is then better than R0 in at least 20 of the 22 stress cells of b183 (full edge) and never worse than -3%, and if with the noise
trend at half its edge it is not behind R0 in either era.
For the case that Dru takes only the stop fix: F2 or F3 replaces F0 under the same lines against F0, with +5% instead of +3%.
Diagnostics: R of the tickets handed over, at the hand-over and if kept; the noise trend worth nothing at all; 2 Nov - 22 Dec (one path, 15 start days). They decide nothing. Goes live only with Dru's yes, after a replay of the changed live code.
