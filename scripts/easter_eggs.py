"""Rare, deterministic daily decorative events; not astronomical observations."""
from datetime import datetime
from hashlib import sha256
from sky_conditions import ZONE, RAIN, FOG, SNOW

# Independent daily draws; integer thresholds out of 10,000.
CHANCES = {"butterfly": 500, "meteor": 300, "robot": 200, "ufo": 50, "airplane": 500, "owl": 400, "ladybug": 300,
           "balloon": 200, "ghost": 100, "dragon": 50, "portal": 10}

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
                     name in ("robot", "ladybug") or
                     (name == "butterfly" and state == "Daylight") or
                     (name in ("meteor", "ufo", "owl", "portal") and state == "Night" and sky_clear) or
                     (name in ("airplane", "balloon", "dragon") and state == "Daylight" and sky_clear) or
                     (name == "ghost" and state == "Night"))

def butterfly_art(accent):
    return (
        '<g id="easter-butterfly" transform="translate(274 140)"><g class="egg-butterfly-flight">'
        f'<g class="egg-butterfly-wing" fill="#{accent.lstrip(chr(35))}" stroke="#FFF4E6" stroke-width=".6">'
        '<path d="M0 0Q-15-17-17-6Q-18 4-7 3Q-12 11-4 10L0 2Z"/>'
        '<path d="M0 0Q15-17 17-6Q18 4 7 3Q12 11 4 10L0 2Z"/></g>'
        '<path d="M0-5V7M0-5L-3-9M0-5L3-9" stroke="#342D2D" stroke-width="1.2" stroke-linecap="round"/>'
        '</g></g>'
    )

def robot_art(accent):
    return (
        '<g id="easter-robot" transform="translate(552 260)">'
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
    indoor += ladybug_art() if "ladybug" in selected else ""
    indoor += ghost_art() if "ghost" in selected else ""
    sky += airplane_art() if "airplane" in selected else ""
    sky += balloon_art() if "balloon" in selected else ""
    sky += dragon_art() if "dragon" in selected else ""
    return indoor, sky


CSS += """
.egg-airplane{animation:egg-plane 22s linear infinite;opacity:0}
.egg-balloon{animation:egg-balloon-drift 18s ease-in-out infinite alternate}
.egg-ghost{animation:egg-ghost-float 7s ease-in-out infinite alternate}
.egg-dragon{animation:egg-dragon-flight 15s ease-in-out infinite alternate}
.egg-portal{transform-box:fill-box;transform-origin:center;animation:egg-portal-glow 6s ease-in-out infinite alternate}
@keyframes egg-plane{0%{opacity:0;transform:translate(-30px,0)}10%,90%{opacity:.8}100%{opacity:0;transform:translate(275px,-8px)}}
@keyframes egg-balloon-drift{to{transform:translate(20px,-10px)}}
@keyframes egg-ghost-float{to{transform:translateY(-9px)}}
@keyframes egg-dragon-flight{to{transform:translate(50px,-8px)}}
@keyframes egg-portal-glow{to{opacity:.45;transform:scale(.92)}}
@media(prefers-reduced-motion:reduce){.egg-airplane,.egg-balloon,.egg-ghost,.egg-dragon,.egg-portal{animation:none!important}.egg-airplane{opacity:.8}}
"""

def airplane_art():
    return ('<g id="easter-airplane" transform="translate(22 15)"><g class="egg-airplane" fill="#EDF3F5">'
            '<path d="M-14 0L-2-2L-8-10L-4-10L4-3L14-3Q19-1 14 1L5 2L-3 10H-7L-3 2L-11 3Z"/>'
            '<path d="M-20 1H-38" stroke="#EDF3F5" stroke-width=".8" opacity=".5"/></g></g>')

def balloon_art():
    return ('<g id="easter-balloon" transform="translate(72 24)"><g class="egg-balloon">'
            '<path d="M0-13C-19-13-19 6-5 12L-3 17H3L5 12C19 6 19-13 0-13Z" fill="#D99577" stroke="#F2D4AE" stroke-width=".7"/>'
            '<path d="M0-13C-8-12-8 7-2 12H2C8 7 8-12 0-13Z" fill="#F2D4AE"/>'
            '<path d="M-4 14L-3 20M4 14L3 20" stroke="#8C7058"/><rect x="-4" y="20" width="8" height="5" rx="1" fill="#99744F"/></g></g>')

def dragon_art():
    return ('<g id="easter-dragon" transform="translate(143 62)"><g class="egg-dragon" fill="#41515C">'
            '<path d="M-23 3Q-12-5-6 0L0-3L-12-18Q-1-17 7-8L11-15L13-5L21-6L25-2L18 0L12 7Q-5 12-23 3Z"/>'
            '<path d="M-18 5Q-28 12-35 5" fill="none" stroke="#41515C" stroke-width="2"/></g></g>')

def ladybug_art():
    return ('<g id="easter-ladybug" transform="translate(751 260)"><ellipse rx="5" ry="3.8" fill="#C95E59" stroke="#392C30" stroke-width=".6"/>'
            '<circle cx="5" r="2" fill="#392C30"/><path d="M-4 0H4" stroke="#392C30" stroke-width=".7"/>'
            '<g fill="#392C30"><circle cx="-2" cy="-1.7" r="1"/><circle cx="1" cy="1.7" r="1"/></g></g>')

def ghost_art():
    return ('<g id="easter-ghost" transform="translate(514 153)"><g class="egg-ghost" opacity=".7">'
            '<path d="M-13 8V-4Q-13-18 0-18Q13-18 13-4V8Q7 14 3 8Q0 14-4 8Q-8 14-13 8Z" fill="#DFE6EF"/>'
            '<g fill="#465360"><circle cx="-4" cy="-5" r="2"/><circle cx="4" cy="-5" r="2"/><path d="M-3 2Q0 5 3 2" stroke="#465360" fill="none"/></g></g></g>')

def owl_art():
    return ('<g id="easter-owl" transform="translate(287 81)"><path d="M-9 10H9" stroke="#886D56" stroke-width="2"/>'
            '<path d="M-9-12L-5-7Q0-11 5-7L9-12V2Q9 11 0 11Q-9 11-9 2Z" fill="#79614E" stroke="#BFA88C" stroke-width=".7"/>'
            '<g fill="#F2D4AE"><circle cx="-4" cy="-3" r="4"/><circle cx="4" cy="-3" r="4"/></g>'
            '<g class="egg-robot-eye" fill="#283039"><circle cx="-4" cy="-3" r="1.6"/><circle cx="4" cy="-3" r="1.6"/></g><path d="M-2 0H2L0 3Z" fill="#E4B46B"/></g>')

def portal_art():
    return ('<g id="easter-portal" transform="translate(202 132)"><g class="egg-portal">'
            '<ellipse rx="18" ry="29" fill="#8D78CE" opacity=".15"/><ellipse rx="12" ry="24" fill="#263352" stroke="#B7A1F0" stroke-width="2"/>'
            '<ellipse rx="8" ry="20" fill="#74BAC4" opacity=".6"/><path d="M-7 12Q9-2-5-15" stroke="#DDF6EC" fill="none" opacity=".8"/></g></g>')

def foreground_egg_art(now,state,weather):
    selected=eligible_eggs(now,state,weather)
    return (owl_art() if "owl" in selected else "") + (portal_art() if "portal" in selected else "")
