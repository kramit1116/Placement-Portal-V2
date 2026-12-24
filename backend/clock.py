"""One place for time. The database keeps UTC without a zone, the API sends UTC with a Z, people read Indian time."""
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def make_naive_utc(value):
    if value is None:
        return None
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def to_ist(value):
    return value.replace(tzinfo=timezone.utc).astimezone(IST)


def from_ist(value):
    """A naive Indian time, as a naive UTC time for the database."""
    return make_naive_utc(value.replace(tzinfo=IST))


def iso(value):
    return value.isoformat() + 'Z' if value else None


def show_time(value):
    return to_ist(value).strftime('%d %b %Y, %I:%M %p') if value else ''


def show_day(value):
    return value.strftime('%d %b %Y') if value else ''
