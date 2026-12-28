#!/bin/bash
# Batch 290: run on a COPY only. Lets the account simulator see 2005 to 2015: the old volatility index and bill in front of the new, the scheduled Fed days of 2005-09, no cut at September 2015, Tokyo days from 2004.
cd "$1"
python3 - <<'P'
import csv
def glue(old, new, col):
    A = [r for r in csv.reader(open(old))][1:]; B = [r for r in csv.reader(open(new))]; first = B[1][0]; A = [r for r in A if len(r) > 1 and r[1] not in ('', '.') and r[0] < first]; csv.writer(open(new, 'w')).writerows([B[0]] + A + B[1:]); print(new, len(A), 'older rows')
glue('analysis/vxn_2003_2010.csv', 'analysis/vxn.csv', 'vxn'); glue('analysis/tbill_2003_2010.csv', 'analysis/tbill_dtb3.csv', 'dtb3_pct')
p = 'research/calendar_hist.py'; s = open(p).read(); F = '2005-02-02 2005-03-22 2005-05-03 2005-06-30 2005-08-09 2005-09-20 2005-11-01 2005-12-13 2006-01-31 2006-03-28 2006-05-10 2006-06-29 2006-08-08 2006-09-20 2006-10-25 2006-12-12 2007-01-31 2007-03-21 2007-05-09 2007-06-28 2007-08-07 2007-09-18 2007-10-31 2007-12-11 2008-01-30 2008-03-18 2008-04-30 2008-06-25 2008-08-05 2008-09-16 2008-10-29 2008-12-16 2009-01-28 2009-03-18 2009-04-29 2009-06-24 2009-08-12 2009-09-23 2009-11-04 2009-12-16'.split()
assert 'FOMC_HIST=[' in s; s = s.replace('FOMC_HIST=[', 'FOMC_HIST=[' + ', '.join(repr(d) for d in F) + ', ', 1); open(p, 'w').write(s)
for p in ('analysis/batch86.py', 'analysis/batch188.py'): s = open(p).read(); n = s.count('2015-09-01'); open(p, 'w').write(s.replace('2015-09-01', '2005-01-01')); print(p, n, 'cuts moved')
p = 'analysis/flows5.py'; s = open(p).read(); s = s.replace('range(2010, 2027)', 'range(2004, 2027)').replace('years=range(2009, 2028)', 'years=range(2003, 2028)'); open(p, 'w').write(s)
P
