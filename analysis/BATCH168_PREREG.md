# Batch 168 pre-registration (main session, 23 Dec 2026 ~12:58 UTC) - the bot's news windows, as they really are

Second live-against-simulator difference found by reading both codes side by side. The live bot sends no order from 09:43 to 09:47, 09:58 to 10:02 and 13:58 to 14:02 New York time on EVERY day, because The5ers takes back
the profit of orders within 2 minutes of a red-folder release. The simulator has only the last two (the 09:45 one was added to the bot on 10 Dec), and nobody has asked what "every day" costs: a 09:45 release (flash PMIs) comes
about once a month, a 10:00 one on roughly a third of the days, a 14:00 one (Fed minutes; Fed decision days are off anyway) 8 times a year. The noise-trend rule enters at 5-minute marks from 09:40, so 09:45 and 10:00 are among its
busiest minutes, and it has been waiting 3 minutes there.
Arms, all with the 8x cap counted as the bot counts it, model b of b165 (3 years, lost accounts replaced, harsh scale-ups, 0.73% financing), both eras, full and half edge:
- now3 (reference): the three windows every day = the bot today. now2: the two windows the simulator had.
- cal: the three windows only on days with a scheduled release. Past calendar by date rules, fixed here: 10:00 on the 1st and 3rd trading day of the month (ISM), the last Tuesday (Consumer Confidence), the first Tuesday (JOLTS) and
  the second Friday (Michigan); 09:45 on the first trading day from the 22nd (flash PMI); 14:00 three weeks after each Fed decision (minutes).
- none: no windows at all. An upper bound only, never a candidate (it would break the firm's rule).
- q3 and qcal: now3 and cal with a QuantLab ticket of at most 4x (b165's pick).
cal PASSES if: score (mean of full and half edge) >= 1.02 x now3 in 2015-20; full and half not below now3 in 2021-26; the poor-luck tenth >= 0.9 x now3 in both eras; and qcal >= q3 on the score in both eras.
A pass is only flagged for Dru: the live version needs a real calendar (checked every morning, with today's three windows as the fallback whenever the calendar cannot be read), and his OK. Saved as diagnostics: how many entries each window
delays, per rule, and what the wait does to them in R.
