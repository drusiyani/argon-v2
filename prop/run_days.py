"""US trading days (same calendar as the book)."""
import datetime as dt, calendar_us
def trading(d): return d.weekday() < 5 and d.isoformat() not in calendar_us.HOLIDAYS
def next_session(d):
    d += dt.timedelta(days=1)
    while not trading(d): d += dt.timedelta(days=1)
    return d
def prev_session(d):
    d -= dt.timedelta(days=1)
    while not trading(d): d -= dt.timedelta(days=1)
    return d
