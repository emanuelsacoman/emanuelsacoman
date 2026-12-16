"""Topocentric lunar position and geometric horizon events for Araguari."""
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
import math
import ephem
from solar_conditions import observer_at, as_local
from sky_conditions import ZONE

@dataclass(frozen=True)
class LunarSky:
    altitude: float
    azimuth: float
    next_rise: datetime
    next_set: datetime

    @property
    def above_horizon(self):
        return self.altitude > 0

@lru_cache(maxsize=32)
def _lunar_sky(utc):
    observer = observer_at(utc)
    moon = ephem.Moon(observer)
    altitude = math.degrees(float(moon.alt))
    azimuth = math.degrees(float(moon.az)) % 360
    # Use the same geometric center/horizon and zero pressure as the position.
    rise = observer_at(utc).next_rising(ephem.Moon(), use_center=True)
    setting = observer_at(utc).next_setting(ephem.Moon(), use_center=True)
    return LunarSky(altitude, azimuth, as_local(rise), as_local(setting))

def lunar_sky(now):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    return _lunar_sky(now.astimezone(timezone.utc))

def moon_window_position(sky):
    """Project the whole sky onto an artistic east-west window, not a camera FOV."""
    alt = max(0,min(90,sky.altitude))
    east = math.sin(math.radians(sky.azimuth))*math.cos(math.radians(alt))
    return round(160+128*east,2),round(87-63*alt/90,2)

def lunar_position_label(sky):
    status = "Above horizon" if sky.above_horizon else "Below horizon"
    return f"Moon · {status} · Alt {sky.altitude:.0f}° · Az {sky.azimuth:.0f}°"

def lunar_events_label(sky):
    return f"Next moonrise {sky.next_rise:%d %b %H:%M} · Moonset {sky.next_set:%d %b %H:%M} BRT"
