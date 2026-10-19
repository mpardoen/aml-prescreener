"""Swedish banking calendar and time handling (spec section 2).

Banks are closed on public holidays and on Midsummer Eve, Christmas Eve and New Year's Eve.
All timestamps are Europe/Stockholm; internally they are held as UTC epoch seconds.
"""
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache

from config import BATCH_HOUR, PAYDAY, TZ, WINDOWS


def easter(y):
    """Gregorian Easter Sunday (anonymous algorithm)."""
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(y, month, day)


@lru_cache(maxsize=None)
def bank_holidays(y):
    e = easter(y)
    midsummer_eve = next(date(y, 6, d) for d in range(19, 26) if date(y, 6, d).weekday() == 4)
    all_saints = next(date(y, 10, 31) + timedelta(days=i) for i in range(7)
                      if (date(y, 10, 31) + timedelta(days=i)).weekday() == 5)
    return frozenset({
        date(y, 1, 1), date(y, 1, 6), e - timedelta(days=2), e, e + timedelta(days=1),
        date(y, 5, 1), e + timedelta(days=39), date(y, 6, 6), midsummer_eve,
        midsummer_eve + timedelta(days=1), all_saints, date(y, 12, 24), date(y, 12, 25),
        date(y, 12, 26), date(y, 12, 31),
    })


def is_banking_day(d):
    return d.weekday() < 5 and d not in bank_holidays(d.year)


def prev_banking_day(d):
    while not is_banking_day(d):
        d -= timedelta(days=1)
    return d


def next_banking_day(d):
    while not is_banking_day(d):
        d += timedelta(days=1)
    return d


def payday(y, m):
    """Salary and pension day: the 25th, or the banking day before."""
    return prev_banking_day(date(y, m, PAYDAY))


def to_epoch(d, seconds_of_day):
    """Local date plus seconds since local midnight -> UTC epoch seconds. Non-existent local times
    on the spring-forward night are shifted forward by an hour, as a wall clock would read them."""
    hh, rem = divmod(int(seconds_of_day), 3600)
    mm, ss = divmod(rem, 60)
    dt = datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=TZ)
    return int(dt.astimezone(timezone.utc).timestamp())


def epoch(dt):
    return int(dt.astimezone(timezone.utc).timestamp())


def to_local(ts):
    return datetime.fromtimestamp(ts, timezone.utc).astimezone(TZ)


def iso(ts):
    return to_local(ts).isoformat()


def local_date(ts):
    return to_local(ts).date()


def days(start, end):
    """Local dates in [start, end)."""
    d = start
    while d < end:
        yield d
        d += timedelta(days=1)


def window_dates(w):
    start, end = WINDOWS[w]
    last = end.date() if (end.hour, end.minute) != (0, 0) else end.date() - timedelta(days=1)
    return list(days(start.date(), last + timedelta(days=1)))


def window_of(ts):
    for i, (s, e) in enumerate(WINDOWS):
        if epoch(s) <= ts < epoch(e):
            return i
    return None


@lru_cache(maxsize=None)
def batch_times():
    """06:00 on every banking day inside a window, as (window, epoch). The first batch of a window
    covers everything from the window start."""
    out = []
    for w, (s, e) in enumerate(WINDOWS):
        for d in days(s.date(), e.date() + timedelta(days=1)):
            if is_banking_day(d):
                t = epoch(datetime(d.year, d.month, d.day, BATCH_HOUR, tzinfo=TZ))
                if t <= epoch(e):
                    out.append((w, t))
    return tuple(out)


def batch_period(t):
    """(previous batch time or window start, t] for batch time t."""
    bts = batch_times()
    for i, (w, bt) in enumerate(bts):
        if bt == t:
            if i > 0 and bts[i - 1][0] == w:
                return bts[i - 1][1], t
            return epoch(WINDOWS[w][0]), t
    raise KeyError(t)
