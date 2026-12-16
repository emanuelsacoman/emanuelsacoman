"""Astronomical seasons for the southern hemisphere; all instants are UTC."""
from datetime import datetime, timezone
import ephem

SEASONS = ("autumn", "winter", "spring", "summer")

def transitions(year: int):
    """Return the four transition instants for a UTC calendar year."""
    jan = ephem.Date(datetime(year, 1, 1, tzinfo=timezone.utc))
    march = ephem.next_equinox(jan)
    june = ephem.next_solstice(march)
    september = ephem.next_equinox(june)
    december = ephem.next_solstice(september)
    return tuple((name, d.datetime().replace(tzinfo=timezone.utc))
                 for name, d in zip(SEASONS, (march, june, september, december)))

def detect_season(now=None):
    now = datetime.now(timezone.utc) if now is None else now
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    now = now.astimezone(timezone.utc)
    season = "summer"
    for name, start in transitions(now.year):
        if now >= start:
            season = name
    return season
