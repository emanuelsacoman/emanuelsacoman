"""Rare, deterministic daily decorative events; not astronomical observations."""
from datetime import datetime
from hashlib import sha256
from sky_conditions import ZONE, RAIN, FOG, SNOW

# Independent daily draws; integer thresholds out of 10,000.
CHANCES = {"butterfly": 500, "meteor": 300, "robot": 200, "ufo": 50}

CSS = """
.egg-butterfly-flight{animation:egg-flight 12s ease-in-out infinite alternate}
.egg-butterfly-wing{transform-box:fill-box;transform-origin:center;animation:egg-wing .8s ease-in-out infinite alternate}
.egg-meteor-trail{animation:egg-meteor 14s linear infinite;opacity:0}
.egg-robot-eye{animation:egg-eye 5s steps(1,end) infinite}
.egg-ufo-float{animation:egg-ufo 16s ease-in-out infinite alternate}
@keyframes egg-flight{0%{transform:translate(0,0)}50%{transform:translate(35px,-9px)}100%{transform:translate(70px,3px)}}
@keyframes egg-wing{to{transform:scaleX(.35)}}
@keyframes egg-meteor{0%,70%,100%{opacity:0;transform:translate(0,0)}72%{opacity:.9}85%{opacity:0;transform:translate(105px,37px)}}
@keyframes egg-eye{0%,88%,94%{opacity:1}89%,93%{opacity:.25}}
@keyframes egg-ufo{to{transform:translate(-30px,8px)}}
@media(prefers-reduced-motion:reduce){.egg-butterfly-flight,.egg-butterfly-wing,.egg-meteor-trail,.egg-robot-eye,.egg-ufo-float{animation:none!important}.egg-meteor-trail{opacity:.8}}
"""

def daily_eggs(now):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    day = now.astimezone(ZONE).date().isoformat()
    return frozenset(name for name, threshold in CHANCES.items()
                     if int.from_bytes(sha256(f"lofi-seasons-eggs-v1:{day}:{name}".encode()).digest()[:8], "big") % 10000 < threshold)

def eligible_eggs(now, state, weather):
    chosen = daily_eggs(now)
    sky_clear = weather is None or (weather.code not in RAIN | FOG | SNOW and weather.cloud < 70)
    return frozenset(name for name in chosen if
                     name == "robot" or
                     (name == "butterfly" and state == "Daylight") or
                     (name in ("meteor", "ufo") and state == "Night" and sky_clear))

def butterfly_art(accent):
    return (
        '<g id="easter-butterfly" transform="translate(270 129)"><g class="egg-butterfly-flight">'
        f'<g class="egg-butterfly-wing" fill="#{accent}" stroke="#FFF4E6" stroke-width=".6">'
        '<path d="M0 0Q-15-17-17-6Q-18 4-7 3Q-12 11-4 10L0 2Z"/>'
        '<path d="M0 0Q15-17 17-6Q18 4 7 3Q12 11 4 10L0 2Z"/></g>'
        '<path d="M0-5V7M0-5L-3-9M0-5L3-9" stroke="#342D2D" stroke-width="1.2" stroke-linecap="round"/>'
        '</g></g>'
    )

def robot_art(accent):
    return (
        '<g id="easter-robot" transform="translate(606 234)">'
        '<ellipse rx="20" ry="3" fill="#18262D" opacity=".45"/>'
        '<path d="M-10-4V-1M10-4V-1" stroke="#9BA7AC" stroke-width="5" stroke-linecap="round"/>'
        '<rect x="-12" y="-23" width="24" height="20" rx="4" fill="#84969E" stroke="#D7DDE1"/>'
        '<path d="M-12-18L-19-12M12-18L19-12" fill="none" stroke="#B4C4CA" stroke-width="3" stroke-linecap="round"/>'
        '<rect x="-15" y="-41" width="30" height="19" rx="5" fill="#C2CDD0" stroke="#EAF2FF"/>'
        '<rect x="-11" y="-37" width="22" height="11" rx="3" fill="#253C43"/>'
        f'<g class="egg-robot-eye" fill="#{accent}"><circle cx="-5" cy="-31.5" r="2.1"/><circle cx="5" cy="-31.5" r="2.1"/></g>'
        f'<circle cy="-13" r="3" fill="#{accent}"/><path d="M0-41V-47" stroke="#C2CDD0" stroke-width="1.5"/>'
        '<circle cy="-48" r="2.5" fill="#F4CE71"/></g>'
    )

def meteor_art():
    return (
        '<g id="easter-meteor" transform="translate(28 18)"><g class="egg-meteor-trail">'
        '<path d="M0 0L42 15" stroke="#EDF3FF" stroke-width="1.5" stroke-linecap="round" opacity=".65"/>'
        '<path d="M18 6L42 15" stroke="#FFF4DB" stroke-width="2.3" stroke-linecap="round"/>'
        '<circle cx="42" cy="15" r="3" fill="#FFF4DB"/><circle cx="42" cy="15" r="6" fill="#EDF3FF" opacity=".15"/>'
        '</g></g>'
    )

def ufo_art():
    return (
        '<g id="easter-ufo" transform="translate(258 34)"><g class="egg-ufo-float">'
        '<ellipse rx="17" ry="5" fill="#C5D6E3" stroke="#EAF2FF" stroke-width=".7"/>'
        '<path d="M-8-2Q-7-12 0-12Q8-12 9-2Z" fill="#98C8C3" stroke="#E1F2F2" stroke-width=".6"/>'
        '<ellipse cy="3" rx="10" ry="2" fill="#627F8A"/>'
        '<g class="egg-robot-eye" fill="#F4CE71"><circle cx="-10" r="1.3"/><circle r="1.3"/><circle cx="10" r="1.3"/></g>'
        '</g></g>'
    )

def egg_art(now, state, weather, accent):
    selected = eligible_eggs(now, state, weather)
    indoor = (butterfly_art(accent) if "butterfly" in selected else "")
    indoor += robot_art(accent) if "robot" in selected else ""
    sky = (meteor_art() if "meteor" in selected else "")
    sky += ufo_art() if "ufo" in selected else ""
    return indoor, sky
