"""Artistic room responses to local outdoor weather and solar geometry."""
import math
import ephem
from solar_conditions import observer_at
from sky_conditions import RAIN, FOG, SNOW

CSS = """
.room-fan-blades{transform-origin:0 0;transform-box:view-box;animation:room-spin 1.2s linear infinite}
.room-heat{animation:room-heat 3s ease-in-out infinite}
.glass-drop{animation:glass-slide 9s ease-in infinite}
@keyframes room-spin{to{transform:rotate(360deg)}}
@keyframes room-heat{0%,100%{opacity:.3}50%{opacity:.8}}
@keyframes glass-slide{0%{transform:translateY(0);opacity:0}20%{opacity:.7}80%{opacity:.7}100%{transform:translateY(14px);opacity:0}}
@media(prefers-reduced-motion:reduce){.room-fan-blades,.room-heat,.glass-drop{animation:none!important}.glass-drop{opacity:.6}}
"""

def thermal_mode(weather):
    if weather is None:
        return "neutral"
    t = weather.apparent if weather.apparent is not None else weather.temperature
    return "hot" if t >= 28 else "cold" if t <= 15 else "neutral"

def appliance_art(mode):
    if mode == "hot":
        return ('<g id="room-fan" transform="translate(300 235)">'
                '<path d="M0 15V24M-11 25H11" stroke="#C1CDD1" stroke-width="3" stroke-linecap="round"/>'
                '<circle r="15" fill="#263C46" stroke="#D0DDE0" stroke-width="1.5"/>'
                '<g class="room-fan-blades" fill="#A6C9D3">' +
                ''.join(f'<path d="M0 0Q-12-13 1-12Q8-9 0 0Z" transform="rotate({a})"/>' for a in (0,120,240))+
                '</g><circle r="3" fill="#E7EEE8"/><circle r="11" fill="none" stroke="#D0DDE0" stroke-width=".5" opacity=".7"/></g>')
    if mode == "cold":
        return ('<g id="room-heater" transform="translate(300 240)">'
                '<ellipse cy="21" rx="17" ry="3" fill="#18262D" opacity=".4"/>'
                '<rect x="-14" y="-17" width="28" height="35" rx="4" fill="#303D43" stroke="#C1B5A2"/>'
                '<rect x="-10" y="-13" width="20" height="25" rx="2" fill="#29292C"/>'
                '<g class="room-heat" stroke="#F2AB68" stroke-width="3" stroke-linecap="round">'
                '<path d="M-6-8V7M0-8V7M6-8V7"/></g><circle cx="9" cy="15" r="1.5" fill="#F4CE71"/></g>')
    return ""

def drink_art(mode):
    if mode == "hot":
        return ('<g id="room-iced-drink" transform="translate(696 235)">'
                '<ellipse cy="24" rx="23" ry="4" fill="#192C33" opacity=".4"/>'
                '<path d="M-14-13H14L10 23Q0 27-10 23Z" fill="#C5E5E8" stroke="#F2F6FA" stroke-width="1.2"/>'
                '<path d="M-11-3H11L8 21H-8Z" fill="#75B5C7"/>'
                '<g fill="#E5F6F7" opacity=".85"><rect x="-8" y="-6" width="8" height="8" rx="1" transform="rotate(15)"/><rect x="2" y="0" width="7" height="7" rx="1"/></g>'
                '<path d="M3 4L10-25" stroke="#F4CE71" stroke-width="2.5"/><ellipse cy="-13" rx="14" ry="3" fill="none" stroke="#F2F6FA"/></g>')
    if mode == "cold":
        return ('<g id="room-hot-coffee" transform="translate(696 242)">'
                '<ellipse cy="17" rx="30" ry="5" fill="#192C33" opacity=".4"/>'
                '<path d="M-20-7H20L17 15Q0 23-17 15Z" fill="#F4E3CD" stroke="#A98755"/>'
                '<path d="M20-4Q40-5 30 10L18 12" fill="none" stroke="#F4E3CD" stroke-width="5"/>'
                '<ellipse cy="-7" rx="17" ry="4" fill="#503025"/>'
                '<g class="steam" fill="none" stroke="#FFF4E6" stroke-width="2" stroke-linecap="round">'
                '<path d="M-7-13Q-17-22-5-31T-5-48M8-13Q18-25 7-34T10-50"/></g></g>')
    return ""

def condensation_strength(weather, state):
    # Outdoor dew point is real model data; glass temperature is a proxy.
    if weather is None or weather.humidity is None or weather.dew_point is None:
        return 0
    if weather.humidity < 80:
        return 0
    cooling = 2.5 if state != "Daylight" else 1.0
    if weather.code in RAIN | FOG | SNOW:
        cooling += 1
    glass_temp = weather.temperature - cooling
    if weather.dew_point < glass_temp:
        return 0
    return max(0,min(1,(weather.dew_point-glass_temp)/3 + .15))

def glass_art(weather, state):
    strength = condensation_strength(weather,state)
    if strength <= 0:
        return ""
    # Separate plane on the glass, above landscape but below muntins.
    drops = []
    count=8+int(strength*32)
    for phase in range(4):
        layer=[]
        for i in range(phase,count,4):
            x=8+(i*73)%304
            y=7+(i*37)%165
            layer.append(f'<path transform="translate({x} {y})" d="M0-3Q-3 1 0 3Q3 1 0-3Z" fill="#D8EDF1" stroke="#F2F6FA" stroke-width=".35"/>')
        drops.append(f'<g class="glass-drop" style="animation-delay:-{phase*2.25:.2f}s">{"".join(layer)}</g>')
    return (f'<g id="glass-condensation" clip-path="url(#outside)"><rect width="320" height="190" fill="#D8E7E9" opacity="{.04+.22*strength:.3f}"/>'
            f'<g opacity="{.25+.55*strength:.3f}">{"".join(drops)}</g></g>')

def shadow_parameters(now, weather):
    sun = ephem.Sun(observer_at(now))
    altitude=math.degrees(float(sun.alt))
    azimuth=float(sun.az)
    if altitude <= 0:
        return 0,0,0
    length=min(70,10/max(.13,math.tan(math.radians(altitude))))
    dx=-math.sin(azimuth)*length
    opacity=.30*min(1,altitude/10)
    if weather is not None:
        opacity *= 1-.82*weather.cloud/100
        if weather.code in RAIN | FOG | SNOW:
            opacity *= .35
    return dx,length,opacity

def shadow_art(now, weather):
    dx,length,opacity=shadow_parameters(now,weather)
    if opacity <= 0:
        return ""
    # Compress depth to fit the narrow desk plane, behind the objects.
    paths=[]
    for x,width in ((158,78),(334,22),(413,22),(480,16),(696,20),(812,30)):
        end=x+dx
        depth=min(7,2+length*.075)
        paths.append(f'<path d="M{x-width} 260L{x+width} 260L{end+width*.55:.2f} {260+depth:.2f}L{end-width*.55:.2f} {260+depth:.2f}Z"/>')
    return f'<g id="solar-shadows" fill="#101820" opacity="{opacity:.3f}">{"".join(paths)}</g>'
