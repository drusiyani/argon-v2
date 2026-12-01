"""Record Dru's own morning call (0, 0.5, 1, 1.5 or 2) for today, before the New York open. Run from GitHub Actions
(workflow 'Dru's morning call') so the time comes from GitHub's clock, not from anyone's device. A call made at or after
09:30 New York, on a weekend or on a market holiday is saved but marked late, and late calls are never scored."""
import os, sys, json, datetime as dt
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'engine'))
import calendar_us
SIZES = {'0', '0.5', '1', '1.5', '2'}

def main(size, note=''):
    if size not in SIZES: sys.exit(f'size must be one of {sorted(SIZES)}')
    now = dt.datetime.now(ZoneInfo('America/New_York')); d = now.date()
    late = now.hour * 60 + now.minute >= 9 * 60 + 30 or d.weekday() >= 5 or d.isoformat() in calendar_us.HOLIDAYS
    rec = dict(date=d.isoformat(), size=float(size), at_ny=now.strftime('%H:%M:%S'), late=late, note=str(note)[:200])
    with open(os.path.join(ROOT, 'data', 'human_calls.jsonl'), 'a') as f: f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec)); print('LATE: saved but not scored (calls count only before 09:30 New York on trading days)' if late else 'Saved. It counts for today.')

if __name__ == '__main__':
    main(sys.argv[1], ' '.join(sys.argv[2:]))
