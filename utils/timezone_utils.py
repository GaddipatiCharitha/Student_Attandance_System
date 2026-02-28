"""
Timezone helpers for Indian Standard Time (IST).
All business logic "today" and display use APP_TIMEZONE; DB continues to store UTC.
"""
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:
    from backports.zoneinfo import ZoneInfo  # type: ignore


def get_app_tz(app=None):
    """Return ZoneInfo for app timezone (default Asia/Kolkata)."""
    if app is None:
        from flask import current_app
        app = current_app
    name = app.config.get('APP_TIMEZONE', 'Asia/Kolkata')
    return ZoneInfo(name)


def now_utc():
    """Current time in UTC (for DB storage)."""
    return datetime.now(timezone.utc)


def now_app(app=None):
    """Current time in app timezone (IST)."""
    return datetime.now(get_app_tz(app))


def app_today_start_end_utc(app=None):
    """
    Return (start_utc, end_utc) for "today" in app timezone (IST).
    Use these to query records where marked_at is within today IST.
    """
    tz = get_app_tz(app)
    now = datetime.now(tz)
    start_ist = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_ist = start_ist + timedelta(days=1) - timedelta(microseconds=1)
    start_utc = start_ist.astimezone(timezone.utc)
    end_utc = end_ist.astimezone(timezone.utc)
    return start_utc, end_utc


def app_day_start_end_utc(dt_in_tz, app=None):
    """
    Given a datetime in app timezone, return (start_utc, end_utc) for that calendar day in UTC.
    dt_in_tz: datetime (naive in app tz, or timezone-aware).
    """
    tz = get_app_tz(app)
    if dt_in_tz.tzinfo is None:
        dt_in_tz = dt_in_tz.replace(tzinfo=tz)
    start_ist = dt_in_tz.replace(hour=0, minute=0, second=0, microsecond=0)
    end_ist = start_ist + timedelta(days=1) - timedelta(microseconds=1)
    return start_ist.astimezone(timezone.utc), end_ist.astimezone(timezone.utc)


def parse_datetime_as_app_then_utc(iso_or_naive_str, app=None):
    """
    Parse a datetime string (e.g. from datetime-local: "2026-02-10T09:00").
    Treat it as in app timezone (IST) and return UTC datetime for storage.
    """
    if not iso_or_naive_str or not isinstance(iso_or_naive_str, str):
        return None
    raw = iso_or_naive_str.strip().replace('Z', '+00:00')
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    tz = get_app_tz(app)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    return dt.astimezone(timezone.utc)


def utc_to_app_str(dt_utc, fmt='%Y-%m-%d %H:%M', app=None):
    """Convert UTC datetime to app-timezone string for display."""
    if dt_utc is None:
        return ''
    if getattr(dt_utc, 'tzinfo', None) is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    return dt_utc.astimezone(get_app_tz(app)).strftime(fmt)


def utc_to_app_date_str(dt_utc, app=None):
    """Return date string (YYYY-MM-DD) in app timezone."""
    if dt_utc is None:
        return ''
    if getattr(dt_utc, 'tzinfo', None) is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    return dt_utc.astimezone(get_app_tz(app)).strftime('%Y-%m-%d')


def utc_to_app_time_str(dt_utc, app=None):
    """Return time string (HH:MM:SS) in app timezone."""
    if dt_utc is None:
        return ''
    if getattr(dt_utc, 'tzinfo', None) is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    return dt_utc.astimezone(get_app_tz(app)).strftime('%H:%M:%S')
