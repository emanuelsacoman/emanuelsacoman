"""Small optional scenic effects, deliberately separate from astronomical facts."""
import math
import ephem
from solar_conditions import observer_at, solar_state
from sky_conditions import RAIN, FOG, SNOW, ZONE
from sky_observatory import clear_sky

CSS="""
.v3-meteor{animation:v3-meteor 26s linear infinite;opacity:0}
.v3-dust{animation:v3-dust 10s ease-in-out infinite alternate}
.v3-bird{animation:v3-bird 16s ease-in-out infinite alternate}
@keyframes v3-meteor{0%,91%,100%{opacity:0;transform:translate(0,0)}93%{opacity:.8}97%{opacity:0;transform:translate(22px,10px)}}
@keyframes v3-dust{to{transform:translate(5px,-7px);opacity:.25}}
@keyframes v3-bird{to{transform:translate(12px,-3px)}}
@media(prefers-reduced-motion:reduce){.v3-meteor,.v3-dust,.v3-bird{animation:none!important}.v3-meteor{opacity:0}}
"""

def light_art(now,weather):
    if weather is None or weather.code in RAIN|FOG|SNOW:
        return ""
    sun=ephem.Sun(observer_at(now))
    alt=math.degrees(float(sun.alt))
    if alt<=3: return ""
    strength=(1-weather.cloud/100)*min(1,alt/15)
    if weather.radiation is not None: strength*=min(1,weather.radiation/450)
    if strength<.08: return ""
    # Whole-sky east-west room projection, not an architectural ray trace.
    shift=math.sin(float(sun.az))*min(230,100/max(.35,math.tan(math.radians(alt))))
    x=max(280,min(735,650-shift))
    dust=''.join(f'<circle class="v3-dust" cx="{x+18+i*29%140:.1f}" cy="{165+i*17%73}" r=".8" fill="#FFF0C5" style="animation-delay:-{i*.7:.1f}s"/>' for i in range(9))
    return (f'<g id="sunlight-volumetric" opacity="{strength*.21:.3f}"><path d="M555 32L865 32L{x+140:.1f} 246L{x:.1f} 246Z" fill="#FFE3AC"/><path d="M{x:.1f} 246L{x+140:.1f} 246L{x+165:.1f} 277L{x-20:.1f} 277Z" fill="#FFE3AC"/>{dust}</g>')

def exterior_art(now,weather):
    if weather is None: return ""
    state=solar_state(now)
    parts=[]
    if weather.visibility is not None and weather.visibility<10000:
        opacity=min(.34,(1-weather.visibility/10000)*.32)
        parts.append(f'<rect id="visibility-haze" y="65" width="320" height="90" fill="#D1DCE0" opacity="{opacity:.3f}"/>')
    if weather.aerosol is not None and weather.aerosol>.25:
        parts.append(f'<rect id="aerosol-haze" y="48" width="320" height="90" fill="#D6C5A8" opacity="{min(.12,weather.aerosol*.08):.3f}"/>')
    if weather.soil is not None:
        parts.append(f'<path id="soil-moisture-tint" d="M0 175Q160 160 320 175V190H0Z" fill="#597F66" opacity="{min(.14,weather.soil*.28):.3f}"/>')
    wet=weather.wetness or 0
    if weather.precipitation is not None and weather.code in RAIN:
        wet=max(wet,min(1,weather.precipitation/2))
    if weather.code not in RAIN:
        drying=(weather.radiation or 0)/1400 + max(0,weather.temperature-20)/90
        if weather.humidity is not None: drying+=max(0,65-weather.humidity)/180
        wet*=1-min(.8,drying)
    if wet>.09:
        parts.append(f'<g id="residual-puddles" fill="#ADC7CB" opacity="{.12+wet*.33:.3f}"><ellipse cx="126" cy="181" rx="{12+wet*24:.1f}" ry="{1+wet*3:.1f}"/><ellipse cx="218" cy="174" rx="{5+wet*14:.1f}" ry="{1+wet*2:.1f}"/></g>')
    if clear_sky(weather) and 16<=weather.temperature<=34:
        if state in ("Civil dawn","Daylight") and now.astimezone(ZONE).hour<9:
            parts.append('<g id="nature-birds" class="v3-bird" fill="none" stroke="#B6C7CB" stroke-width="1"><path d="M103 55q4-5 8 0q4-5 8 0M134 64q3-4 6 0q3-4 6 0"/></g>')
        if state=="Civil dawn" and weather.humidity is not None and weather.humidity>=85:
            parts.append('<g id="nature-dew" fill="#DCEBE5" opacity=".6"><circle cx="60" cy="174" r="1.2"/><circle cx="186" cy="179" r="1.2"/><circle cx="259" cy="171" r="1.2"/></g>')
    if clear_sky(weather) and state=="Night" and weather.temperature>=22:
        parts.append('<g id="nature-cricket" transform="translate(89 181)" fill="#879878" opacity=".65"><ellipse rx="3.8" ry="1.8"/><path d="M-1 0l-4 -3M2 0l3 -3M3 -1l5 -4" stroke="#879878" stroke-width=".65" fill="none"/></g>')
    return "".join(parts)

def barometer_art(weather):
    if weather is None or weather.pressure is None:
        return ""
    # Surface pressure, not sea-level pressure or a weather forecast.
    angle=max(-110,min(110,(weather.pressure-940)*2))
    return (f'<g id="shelf-barometer" transform="translate(115 38)"><circle r="10" fill="#B99B77" stroke="#E4CFAB" stroke-width=".6"/>'
            '<circle r="7.5" fill="#273A37"/><path d="M-5 3L-6 0M0-6V-4M5 3L6 0" stroke="#DCCAA9" stroke-width=".7"/>'
            f'<path d="M0 1V-5" transform="rotate({angle:.1f})" stroke="#F0D5A7" stroke-width=".9" stroke-linecap="round"/><circle r="1" fill="#F0D5A7"/><path d="M-7 10H7" stroke="#B99B77" stroke-width="2"/><title>Surface pressure {weather.pressure:.0f} hPa</title></g>')

def glass_reflection(now,weather):
    if solar_state(now) not in ("Night","Civil dusk"): return ""
    return '<g id="night-glass-reflection" opacity=".09"><path d="M555 25H575L625 237H605Z" fill="#FBE2B9"/><path d="M567 25L617 237" stroke="#FFF0C5" stroke-width="1"/></g>'
