"""Scheduled daily run: wait until the daily-legs window opens (15:40 New York; 12:40 on half days), then exit."""
import os, sys, time, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'engine'))
from run_days import half_day
NY = ZoneInfo('America/New_York')
def opens(d): return 12 * 60 + 40 if half_day(d) else 15 * 60 + 40
if __name__ == '__main__':
    while True:
        n = dt.datetime.now(NY)
        if n.hour * 60 + n.minute >= opens(n.date()): break
        time.sleep(30)
