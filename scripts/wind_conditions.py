"""Bounded, stylized wind motion projected onto an east-west window axis."""
from dataclasses import dataclass
import math

COMPASS = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")

def optional_number(value, maximum):
    if type(value) not in (int, float) or not 0 <= value <= maximum or not math.isfinite(value):
        return None
    return float(value)

def wind_label(weather):
    if weather is None or weather.wind_speed is None:
        return "Wind unavailable"
    if weather.wind_speed < .5:
        label = "Wind calm"
    elif weather.wind_direction is None:
        label = f"Wind {weather.wind_speed:.0f} km/h"
    else:
        direction = COMPASS[int((weather.wind_direction+22.5)//45)%8]
        label = f"Wind {weather.wind_speed:.0f} km/h {direction}"
    if weather.wind_gust is not None:
        label += f" · Gust {weather.wind_gust:.0f} km/h"
    return label

@dataclass(frozen=True)
class WindMotion:
    drift: float
    bend: float
    swing: float
    period: float
    cloud_period: float

def wind_motion(weather):
    if weather is None or weather.wind_speed is None:
        return WindMotion(0,0,0,8,22)
    speed = min(65,weather.wind_speed)
    gust = min(85,max(speed,weather.wind_gust or 0))
    # Meteorological bearing is where wind comes FROM, not where it goes.
    # East is right in this artistic scene, so wind FROM east moves left.
    component = -math.sin(math.radians(weather.wind_direction)) if weather.wind_direction is not None else 0
    if abs(component) < 1e-10:
        component = 0
    drift = component * min(125, speed*2)
    bend = component * min(10,speed*.15)
    swing = min(5,speed*.07+max(0,gust-speed)*.09)
    return WindMotion(drift,bend,swing,max(2.4,8-speed*.075),max(5,22-speed*.24))

def rain_slant(weather):
    return wind_motion(weather).drift * 13 / 205

def wind_css(weather):
    m = wind_motion(weather)
    # All selectors are restricted to the exterior group; indoor ornaments are unchanged.
    return (
        f'#outdoor-scene .sway{{animation:wind-sway {m.period:.2f}s ease-in-out infinite alternate;transform-origin:50% 100%;transform-box:fill-box}}'
        f'@keyframes wind-sway{{from{{transform:rotate({m.bend-m.swing:.2f}deg)}}to{{transform:rotate({m.bend+m.swing:.2f}deg)}}}}'
        f'#outdoor-scene .cloud{{animation:wind-cloud {m.cloud_period:.2f}s ease-in-out infinite alternate}}'
        f'@keyframes wind-cloud{{from{{transform:translateX(0px)}}to{{transform:translateX({m.drift*.48:.2f}px)}}}}'
        f'#outdoor-scene .fall{{animation-name:wind-fall}}'
        f'@keyframes wind-fall{{0%{{transform:translate(0,-35px);opacity:0}}15%{{opacity:.9}}85%{{opacity:.85}}100%{{transform:translate({m.drift:.2f}px,205px);opacity:0}}}}'
        '#outdoor-scene .weather-rain,#outdoor-scene .weather-snow{animation:none}'
        '#outdoor-scene .weather-rain-layer{animation:wind-rain-layer 1.2s linear infinite}'
        f'@keyframes wind-rain-layer{{0%{{transform:translate(0,-14px);opacity:0}}15%{{opacity:1}}85%{{opacity:1}}100%{{transform:translate({m.drift*48/205:.2f}px,34px);opacity:0}}}}'
        '#outdoor-scene .weather-snow-layer{animation:wind-snow-layer 8s linear infinite}'
        f'@keyframes wind-snow-layer{{0%{{transform:translate(0,-12px);opacity:0}}15%{{opacity:1}}85%{{opacity:1}}100%{{transform:translate({m.drift*.85*36/205:.2f}px,24px);opacity:0}}}}'
        f'#outdoor-scene .firefly{{animation-name:wind-firefly}}'
        f'@keyframes wind-firefly{{to{{transform:translate({m.drift*.12:.2f}px,-7px);opacity:.3}}}}'
        '@media(prefers-reduced-motion:reduce){#outdoor-scene .sway,#outdoor-scene .cloud,#outdoor-scene .fall,#outdoor-scene .weather-rain,#outdoor-scene .weather-snow,#outdoor-scene .weather-rain-layer,#outdoor-scene .weather-snow-layer,#outdoor-scene .firefly{animation:none!important}}'
    )
