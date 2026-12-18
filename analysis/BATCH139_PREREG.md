# Batch 139 pre-registration (main session, 18 Dec 2026 ~23:20 UTC) - conflict_priority

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched. analysis/challenge.py gains one
optional build flag (`prio`); with it absent the build is byte-for-byte the old one (the ref below uses no prio).

Live evidence (18 Dec): the 09:31 options-expiry SHORTS (NQ + ES) were open, so the 09:35 QuantLab LONG was skipped
(The5ers: no opposing positions). Both shorts were stopped out; QuantLab would have won. b117 tested only "opposing
allowed" vs "skip the newcomer" - never WHICH rule should win a clash.

Reference ("ref: G") = live config = batch133 'G steps' + f_tflat on the 0.9% exposure build (g9: expor 0.009, 8x cap,
noopp, maxopen 2), Gotobi as b136-b138. b137's funded Gotobi parity is not in the ref (on at funding only; orthogonal).

Candidates (0 free parameters each):
1. ql_wins (prio=ql): when a QuantLab signal is opposite to open Nasdaq/S&P rule tickets, those tickets are closed at
   the QuantLab entry minute's open (paying 2 ticks), and QuantLab is taken. Any other clash: newcomer skipped (as now).
   Mechanism: QuantLab/Opening Drive is the book's highest-R rule and the one that catches the big trend days; it
   should not be locked out by an earlier, weaker ticket.
2. new_wins (prio=new): ANY newcomer opposite to open tickets wins - the open ones are closed the same way. Mechanism:
   the newer signal sees more of the day's information.
The core keeps stepping aside only while a short is actually open (it comes back earlier when a short is cut).
The cap of 2 Nasdaq tickets is applied after the clash step, exactly as before.

Pass (copied from b138, both eras): safety floor - funded 1-yr survival >= ref - 1 pt and accounts bought <= ref + 0.10 -
AND either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or the speed path
(funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%, databento full edge >= 95%). No separate
1.5x cost run: the clash touches only a few % of rule days and the extra close is costed explicitly (2 ticks + the
round-trip spread already charged). Two candidates are tested, so a pass by only one of them on the speed path at the
bar's edge is reported as weak. Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation.
Diagnostics (not judged): number of clashes won / skipped per era.
A pass is only flagged for Dru; nothing goes near the live bot without his OK.
