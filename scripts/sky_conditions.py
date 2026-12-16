"""Astronomical phase and bounded, optional Open-Meteo weather retrieval."""
from dataclasses import dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from urllib.error import URLError
import json
import math
import ephem
from wind_conditions import optional_number, rain_slant, wind_label

ZONE = ZoneInfo("America/Sao_Paulo")
# Rounded public city-center coordinates, not a personal address.
LATITUDE, LONGITUDE = -18.65, -48.19
URL = "https://api.open-meteo.com/v1/forecast?"
CODES = {
    0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Fog", 51: "Drizzle", 53: "Drizzle", 55: "Drizzle",
    56: "Freezing drizzle", 57: "Freezing drizzle",
    61: "Rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain", 67: "Freezing rain",
    71: "Snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Showers", 81: "Showers", 82: "Heavy showers", 85: "Snow showers",
    86: "Snow showers", 95: "Thunderstorm", 96: "Thunderstorm", 99: "Thunderstorm",
}
SNOW = {71,73,75,77,85,86}
RAIN = {51,53,55,56,57,61,63,65,66,67,80,81,82,95,96,99}
STORM = {95,96,99}
FOG = {45,48}

@dataclass(frozen=True)
class Weather:
    time: datetime
    temperature: float
    code: int
    cloud: float
    wind_speed: float | None = None
    wind_direction: float | None = None
    wind_gust: float | None = None
    humidity: float | None = None
    dew_point: float | None = None

    @property
    def label(self):
        return CODES[self.code]

def parse_weather(payload, now):
    c = payload["current"]
    timestamp = datetime.fromisoformat(c["time"])
    timestamp = (timestamp.replace(tzinfo=timezone.utc) if timestamp.tzinfo is None
                 else timestamp.astimezone(timezone.utc))
    age = (now.astimezone(timezone.utc)-timestamp).total_seconds()
    if age > 5400 or age < -900:
        raise ValueError("Stale model time")
    code, temp, cloud = c["weather_code"], c["temperature_2m"], c["cloud_cover"]
    if type(code) is not int or code not in CODES:
        raise ValueError("Unsupported WMO code")
    if not all(type(v) in (float,int) and math.isfinite(v) for v in (temp,cloud)):
        raise ValueError("Invalid model values")
    if not -80 <= temp <= 65 or not 0 <= cloud <= 100:
        raise ValueError("Out-of-range model values")
    dew = c.get('dew_point_2m')
    dew = float(dew) if type(dew) in (int,float) and math.isfinite(dew) and -100 <= dew <= temp + 1 else None
    return Weather(timestamp,float(temp),code,float(cloud),
                   optional_number(c.get('wind_speed_10m'), 500),
                   optional_number(c.get('wind_direction_10m'), 360),
                   optional_number(c.get('wind_gusts_10m'), 500),
                   optional_number(c.get('relative_humidity_2m'), 100), dew)

def fetch_weather(now):
    query = urlencode({"latitude":LATITUDE,"longitude":LONGITUDE,
                       "current":"temperature_2m,weather_code,cloud_cover,wind_speed_10m,wind_direction_10m,wind_gusts_10m,relative_humidity_2m,dew_point_2m",
                       "wind_speed_unit":"kmh",
                       "timezone":"GMT","temperature_unit":"celsius"})
    try:
        with urlopen(Request(URL+query,headers={"User-Agent":"LofiSeasons/4.0"}),timeout=10) as response:
            weather = parse_weather(json.loads(response.read(65536)),now)
        print(f"Weather: {weather.label}; {weather.temperature:.1f} C; model {weather.time.isoformat()}")
        print(wind_label(weather))
        return weather
    except (OSError, URLError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print(f"Weather unavailable: {type(exc).__name__}")
        return None

def moon_phase(now):
    date = ephem.Date(now.astimezone(timezone.utc))
    fraction = float(ephem.Moon(date).phase)/100
    waxing = ephem.previous_new_moon(date) > ephem.previous_full_moon(date)
    if fraction < .02:
        name = "New moon"
    elif fraction > .98:
        name = "Full moon"
    elif .45 <= fraction <= .55:
        name = "First quarter" if waxing else "Last quarter"
    elif fraction < .5:
        name = "Waxing crescent" if waxing else "Waning crescent"
    else:
        name = "Waxing gibbous" if waxing else "Waning gibbous"
    return fraction, waxing, name

def moon_svg(fraction, waxing, x=236, y=39, daylight=False):
    # Stylized southern-hemisphere convention, not the actual parallactic angle.
    r = 17
    shape = ""
    if fraction > .9995:
        shape = '<circle r="17" fill="#EAF2FF"/>'
    elif fraction > .0005:
        rx = abs(2*fraction-1)*r
        terminator = "L0 -17" if rx < .001 else f"A{rx:.4f} 17 0 0 {0 if fraction>.5 else 1} 0 -17"
        shape = f'<path d="M0 -17A17 17 0 0 0 0 17{terminator}Z" fill="#EAF2FF"/>'
    opacity = .55 if daylight else 1
    halo = 0 if daylight else .03 + .12*fraction
    return (f'<g id="moon" transform="translate({x:g} {y:g}) scale(.82)" opacity="{opacity:g}">'
            f'<circle r="26" fill="#DDE8F5" opacity="{halo:.3f}"/>'
            '<circle r="17" fill="#16213E" stroke="#8296B4" stroke-width=".5" opacity=".25"/>'
            f'<g transform="scale({1 if waxing else -1} 1)">{shape}</g></g>')

def cloud_svg(weather, period):
    if weather is None or weather.cloud < 15:
        return ""
    dark = weather.code in RAIN or weather.code in FOG or period in ("night","evening")
    color = "#65758A" if dark else "#E6EAF0"
    opacity = min(.96,.35+weather.cloud/155)
    count = 2 if weather.cloud < 50 else 4 if weather.cloud < 80 else 6
    return '<g id="weather-clouds">' + ''.join(
        f'<g transform="translate({(i*71+15)%320} {22+(i*19)%40})"><g class="cloud" fill="{color}" opacity="{opacity:.2f}"><ellipse rx="44" ry="11"/><ellipse cx="-17" cy="-9" rx="22" ry="15"/><ellipse cx="10" cy="-12" rx="26" ry="19"/></g></g>'
        for i in range(count)
    ) + '</g>'

def weather_overlay(weather):
    if weather is None:
        return ""
    code = weather.code
    parts = []
    if code in RAIN:
        count = 52 if code in {65,82,95,96,99} else 32 if code not in {51,53,55,56,57} else 16
        parts.append('<g id="weather-rain" stroke="#C7E0F2" stroke-width="1.15" stroke-linecap="round" opacity=".65">' + ''.join(
            f'<g transform="translate({(i*67)%330-5} {(i*43)%225-25})"><path class="weather-rain" d="M0 0l{rain_slant(weather):.2f} 13" style="animation-delay:-{(i%17)*.071:.3f}s"/></g>'
            for i in range(count)) + '</g>')
    if code in STORM:
        parts.append('<g id="weather-storm"><path class="weather-flash" d="M198 20l-15 31 18-5-12 30 37-44-18 7 9-19Z" fill="#F9F0D7"/></g>')
    if code in FOG:
        parts.append('<g id="weather-fog" fill="#D7E2E6" opacity=".42">' + ''.join(
            f'<rect class="cloud" x="-30" y="{80+i*24}" width="380" height="23" rx="11" style="animation-delay:-{i*2}s"/>' for i in range(4)) + '</g>')
    if code in SNOW:
        parts.append('<g id="weather-snow" fill="#F2F6FA">' + ''.join(
            f'<g transform="translate({i*47%320} {i*31%210-20})"><circle class="weather-snow" r="{1+(i%3)*.4:g}" style="animation-delay:-{i*.28:.2f}s"/></g>' for i in range(38)) + '</g>')
    return ''.join(parts)

def sky_label(now, weather, phase):
    fraction, _, name = phase
    if weather is None:
        weather_text = "Weather unavailable"
    else:
        weather_text = f"{weather.temperature:.0f}°C · {weather.label} · {weather.time.astimezone(ZONE):%H:%M} BRT · Open-Meteo"
    return f'<g id="sky-status"><rect x="24" y="245" width="852" height="19" rx="6" fill="#101B26" opacity=".88"/><text x="38" y="258" font-family="system-ui,Arial,sans-serif" font-size="10" fill="#F1EDE1">Araguari, MG · {weather_text}</text><text id="wind-status" x="510" y="258" text-anchor="middle" font-family="system-ui,Arial,sans-serif" font-size="10" fill="#F1EDE1">{wind_label(weather)}</text><text x="862" y="258" text-anchor="end" font-family="system-ui,Arial,sans-serif" font-size="10" fill="#F1EDE1">Moon · {name} · {fraction*100:.0f}% lit</text></g>'
