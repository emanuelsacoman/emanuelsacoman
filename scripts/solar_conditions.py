"""Local solar events and artistic lighting driven by astronomical time."""
from dataclasses import dataclass
from datetime import datetime, time, timezone, timedelta
from functools import lru_cache
import math
import ephem
from sky_conditions import LATITUDE, LONGITUDE, ZONE

def observer_at(now, horizon="0"):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    observer = ephem.Observer()
    observer.lat = str(LATITUDE)
    observer.lon = str(LONGITUDE)
    observer.pressure = 0
    observer.horizon = horizon
    observer.date = ephem.Date(now.astimezone(timezone.utc))
    return observer

@dataclass(frozen=True)
class SolarDay:
    dawn: datetime
    sunrise: datetime
    noon: datetime
    sunset: datetime
    dusk: datetime

def as_local(event):
    return event.datetime().replace(tzinfo=timezone.utc).astimezone(ZONE)

@lru_cache(maxsize=32)
def solar_day(day):
    midnight = datetime.combine(day, time.min, tzinfo=ZONE)
    # Standard apparent sunrise/set: solar center at -0.8333 degrees.
    horizon = observer_at(midnight, "-0:50")
    civil = observer_at(midnight, "-6")
    sun = ephem.Sun()
    return SolarDay(
        as_local(civil.next_rising(sun, use_center=True)),
        as_local(horizon.next_rising(sun, use_center=True)),
        as_local(horizon.next_transit(sun)),
        as_local(horizon.next_setting(sun, use_center=True)),
        as_local(civil.next_setting(sun, use_center=True)),
    )

def solar_period(now):
    local = now.astimezone(ZONE)
    day = solar_day(local.date())
    if local < day.dawn or local >= day.dusk:
        return "night"
    if local < day.noon:
        return "morning"
    if local < day.sunset - timedelta(minutes=45):
        return "afternoon"
    return "evening"

def solar_state(now):
    local = now.astimezone(ZONE)
    day = solar_day(local.date())
    if local < day.dawn or local >= day.dusk:
        return "Night"
    if local < day.sunrise:
        return "Civil dawn"
    if local < day.sunset:
        return "Daylight"
    return "Civil dusk"

def sun_altitude(now):
    return math.degrees(float(ephem.Sun(observer_at(now)).alt))

def mix_color(a,b,t):
    t=max(0,min(1,t))
    return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02X}" for i in (1,3,5))

def solar_lighting(now, palette):
    """Smooth transitions sampled by the scheduled renderer, not a live clock."""
    local = now.astimezone(ZONE)
    day = solar_day(local.date())
    state = solar_state(local)
    altitude = sun_altitude(local)
    dawn1,dawn2,day1,day2 = palette
    night = ("#101A36","#34466A")
    sunset = ("#735476","#E9A47C")
    if state == "Night":
        colors = night
        brightness = 0
    elif state == "Civil dawn":
        t = (local-day.dawn)/(day.sunrise-day.dawn)
        colors = tuple(mix_color(a,b,t) for a,b in zip(night,(dawn1,dawn2)))
        brightness = .48*t
    elif state == "Civil dusk":
        t = (local-day.sunset)/(day.dusk-day.sunset)
        colors = tuple(mix_color(a,b,t) for a,b in zip(sunset,night))
        brightness = .48*(1-t)
    else:
        if local < day.noon:
            t = min(1,(local-day.sunrise).total_seconds()/3600)
            colors = tuple(mix_color(a,b,t) for a,b in zip((dawn1,dawn2),(day1,day2)))
        else:
            t = max(0,1-(day.sunset-local).total_seconds()/2700)
            colors = tuple(mix_color(a,b,t) for a,b in zip((day1,day2),sunset))
        brightness = .48 + .52*min(1,max(0,altitude)/12)
    darkness = 1-brightness
    return (*colors, f"{.43*darkness:.3f}", f"{.34*darkness:.3f}",
            f"{.035+.245*darkness:.3f}", f"{.14*darkness:.3f}")

def project_sky(altitude, azimuth):
    """Shared artistic sky projection: east is right, west is left."""
    alt = max(0,min(90,altitude))
    east = math.sin(math.radians(azimuth))*math.cos(math.radians(alt))
    return round(160+128*east,2),round(87-63*alt/90,2)

def sun_window_position(now):
    sun = ephem.Sun(observer_at(now))
    return project_sky(math.degrees(float(sun.alt)),math.degrees(float(sun.az)))

def solar_summary(now):
    local = now.astimezone(ZONE)
    day = solar_day(local.date())
    return f"{solar_state(local)} · Rise {day.sunrise:%H:%M} · Set {day.sunset:%H:%M} BRT"
