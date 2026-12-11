"""US trading days (same calendar as the book)."""
import datetime as dt, calendar_us
def trading(d): return d.weekday() < 5 and d.isoformat() not in calendar_us.HOLIDAYS
def half_day(d): return d.isoformat() in getattr(calendar_us, 'HALF_DAYS', set())   # 13:00 New York close
def next_session(d):
    d += dt.timedelta(days=1)
    while not trading(d): d += dt.timedelta(days=1)
    return d
def prev_session(d):
    d -= dt.timedelta(days=1)
    while not trading(d): d -= dt.timedelta(days=1)
    return d
