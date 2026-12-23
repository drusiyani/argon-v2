# Batch 184 pre-registration (main session, 23 Dec 2026 ~14:14 UTC) - trying to break b182's guard result

b182, step 1: the live bot closes everything and stops for good when equity falls under 91.5% of the start balance; the firm's real floor is 90%. Without that own stop the same bot earns +29% / +43% on the score. That is larger than anything a trading
idea ever gave, so it gets its own attempt to break it. Why it could be real: an account the bot has given up is as lost as one the firm has closed, both cost $45 to replace, and 1.5 of the 10 points of room is a lot of room. Why it could be wrong: one
strange year, the random draw, or a cliff at exactly 91.5%.
Model b of b182 on the bot's rule set (base 0.9 / 0.7), carried core loss counted, both eras:
1. The curve: own stop at 91.5 / 91.2 / 90.9 / 90.6 / 90.3% / none. 2. The 11 stress cells of b182, none against 91.5%, full edge. 3. The same two on q25 (QuantLab at most 2.5x).
4. Diagnostic only, not candidates: day stop at 3.5% and 4.5% instead of 4% (with no own total stop).
HOLDS if none beats 91.5% in at least 20 of 22 cells and is never worse than -3%, the curve rises towards 90% in both eras at full and half edge (each step may fall back by at most 1%), and q25 shows the same sign in both eras.
What would go live, with Dru's yes only: prop/bot.py GUARD_TOTAL from 0.915 to 0.90, the firm's own floor. The day stop at 4% and every ticket's own stop stay as they are.
