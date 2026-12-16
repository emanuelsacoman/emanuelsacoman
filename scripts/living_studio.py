"""Render the living seasonal studio from immutable SVG templates."""
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from html import escape
import calendar
import json
import math
import re
import xml.etree.ElementTree as ET
from detect_season import transitions, detect_season
from sky_conditions import moon_phase, moon_svg, cloud_svg, weather_overlay, sky_label, SNOW, RAIN, FOG
from special_dates import is_programmer_day, is_coffee_day
from wind_conditions import wind_css
from developer_activity import plant_growth, monitor_art, developer_card
from easter_eggs import egg_art, foreground_egg_art, CSS as EGG_CSS
from room_environment import thermal_mode, appliance_art, drink_art, glass_art, shadow_art, CSS as ROOM_CSS
from lunar_conditions import lunar_sky, moon_window_position, lunar_position_label, lunar_events_label
from solar_conditions import solar_period, solar_state, solar_lighting, sun_window_position, solar_summary, mix_color

ROOT = Path(__file__).resolve().parents[1]
ZONE = ZoneInfo("America/Sao_Paulo")
PALETTES = json.loads((ROOT / "scripts/palettes.json").read_text(encoding="utf-8"))
SKY = json.loads((ROOT / "scripts/studio_sky.json").read_text(encoding="utf-8"))
TOKEN = re.compile(r"\{\{([A-Z_]+)\}\}")
PERIODS = ("night", "morning", "afternoon", "evening")

def period_for(local):
    return solar_period(local)

def season_window(now):
    now = now.astimezone(timezone.utc)
    events = sorted((instant, name) for year in range(now.year - 1, now.year + 2)
                    for name, instant in transitions(year))
    previous = max(e for e in events if e[0] <= now)
    following = min(e for e in events if e[0] > now)
    progress = min(100, max(0, (now - previous[0]).total_seconds() / (following[0] - previous[0]).total_seconds() * 100))
    days = math.ceil((following[0] - now).total_seconds() / 86400)
    return previous, following, progress, days

def holiday_for(local):
    day = (local.month, local.day)
    if is_programmer_day(local):
        return "programmer"
    if is_coffee_day(local):
        return "coffee"
    if day == (11, 3):
        return "birthday"
    if day == (10, 31):
        return "halloween"
    if day[0] == 12 and 19 <= day[1] <= 25:
        return "christmas"
    if (day[0] == 12 and 26 <= day[1] <= 31) or day == (1, 1):
        return "new-year"
    return "none"

def birthday_art(accent):
    """Small indoor celebration, kept clear of the name, clock and window."""
    accent = "#" + accent
    garland = '<path d="M185 13Q285 36 395 13" fill="none" stroke="#F4D5A1" stroke-width="1.2"/>'
    for i, color in enumerate((accent, "#F4D5A1", "#E8A5B7", "#A8C69F", accent, "#F4D5A1", "#E8A5B7")):
        x = 194 + i * 31
        y = 13 + 11 * math.sin((i + 1) * math.pi / 8)
        garland += f'<path d="M{x} {y:.1f}l12 1 -7 10Z" fill="{color}"/>'
    sparkles = ''.join(
        f'<g class="star" style="animation-delay:-{i*.7:.1f}s" transform="translate({x} {y})">'
        f'<path d="M0-3V3M-3 0H3" stroke="{color}" stroke-width="1.2" stroke-linecap="round"/></g>'
        for i, (x, y, color) in enumerate(((179,34,accent),(405,31,"#F4D5A1"),(420,16,accent),(166,10,"#F4D5A1")))
    )
    cake = (
        '<g transform="translate(503 223)">'
        '<ellipse cy="13" rx="27" ry="4" fill="#15231F" opacity=".35"/>'
        '<rect x="-25" y="8" width="50" height="4" rx="2" fill="#F4D5A1"/>'
        '<rect x="-19" y="-10" width="38" height="18" rx="4" fill="#B98067"/>'
        '<path d="M-19-9H19V-3Q13 2 7-3Q0 4-7-3Q-13 2-19-3Z" fill="#FFF4E6"/>'
        '<path d="M-13 4H13" stroke="#F4D5A1" stroke-width="2" stroke-dasharray="2 4"/>'
        '<rect x="-2" y="-22" width="4" height="12" rx="1" fill="#E8A5B7"/>'
        '<path d="M-2-18L2-16M-2-13L2-11" stroke="#FFF4E6" stroke-width=".8"/>'
        '<g class="star"><ellipse cy="-27" rx="7" ry="9" fill="#F4CE71" opacity=".18"/>'
        '<path d="M0-32Q7-23 0-23Q-6-23 0-32Z" fill="#FFD782"/></g></g>'
    )
    return (
        '<g id="holiday-birthday">' + garland + sparkles
        + '<text x="290" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold" fill="#F4D5A1">Happy Birthday!</text>'
        + cake + '</g>'
    )

def christmas_art():
    lights = ''.join(
        f'<circle cx="{185+i*25}" cy="{14+int(14*math.sin(i*math.pi/8))}" r="3" fill="{color}" class="star" style="animation-delay:-{i*.45:.2f}s"/>'
        for i, color in enumerate(("#F8D88C","#E89593","#8BC9A2","#F8D88C","#E89593","#8BC9A2","#F8D88C","#E89593","#F8D88C"))
    )
    return (
        '<g id="holiday-christmas"><path d="M185 14Q285 42 385 14" stroke="#90A88A" stroke-width="2" fill="none"/>'
        + lights
        + '<text x="285" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold" fill="#F8D88C">Merry Christmas!</text>'
        + '<g transform="translate(504 234)"><ellipse rx="26" ry="3" fill="#142B27" opacity=".4"/>'
        '<rect x="-4" y="-11" width="8" height="11" fill="#9F7155"/>'
        '<path d="M0-58L-12-39H-7L-19-22H-12L-24-7H24L12-22H19L7-39H12Z" fill="#386C50" stroke="#83A67C" stroke-width=".7"/>'
        '<path d="M-12-36Q0-25 14-22M-17-20Q0-7 20-9" stroke="#E7BE7D" stroke-width="1.1" fill="none"/>'
        '<path d="M0-65L2-60L7-60L3-57L5-52L0-55L-5-52L-3-57L-7-60L-2-60Z" fill="#FFD782" class="star"/>'
        '<circle cx="-8" cy="-29" r="2.4" fill="#E89593"/><circle cx="9" cy="-19" r="2.4" fill="#F8D88C"/>'
        '<circle cx="-12" cy="-13" r="2.4" fill="#F8D88C"/><circle cx="3" cy="-37" r="2.4" fill="#E89593"/>'
        '<rect x="13" y="-8" width="12" height="8" rx="1" fill="#B85F54"/><path d="M19-8V0M13-4H25" stroke="#F8D88C"/>'
        '</g></g>'
    )

def new_year_art():
    sparkles = ''.join(
        f'<g class="star" transform="translate({x} {y})" style="animation-delay:-{i*.6:.1f}s" stroke="{color}" stroke-width="1.2" stroke-linecap="round"><path d="M0-5V5M-5 0H5M-3-3L3 3M3-3L-3 3"/></g>'
        for i, (x,y,color) in enumerate(((194,21,"#F8D88C"),(222,13,"#FFF4E6"),(350,14,"#F8D88C"),(382,25,"#FFF4E6"),(409,12,"#F8D88C")))
    )
    return (
        '<g id="holiday-new-year">' + sparkles
        + '<path d="M207 28H365" stroke="#F8D88C" stroke-opacity=".6"/>'
        '<text x="286" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold" fill="#F8D88C">New beginnings</text>'
        '<g transform="translate(505 234)"><ellipse rx="23" ry="3" fill="#142B27" opacity=".4"/>'
        '<rect x="-17" y="-17" width="34" height="17" rx="3" fill="#E8D8B7" stroke="#F8D88C"/>'
        '<path d="M0-17V0M-17-9H17" stroke="#B38A4A" stroke-width="1.8"/>'
        '<path d="M0-17Q-15-30-12-19Q-7-15 0-17Q15-30 12-19Q7-15 0-17Z" fill="#F8D88C"/>'
        '</g></g>'
    )

def new_year_fireworks():
    """Decorative bursts; inserted inside the outdoor clipping group only."""
    bursts = []
    for i, (x,y,color) in enumerate(((87,41,"#F8D88C"),(166,24,"#E8C7F1"),(272,55,"#FFF4E6"))):
        rays = ''.join(
            f'<path d="M{math.cos(j*math.pi/6)*6:.2f} {math.sin(j*math.pi/6)*6:.2f}L{math.cos(j*math.pi/6)*15:.2f} {math.sin(j*math.pi/6)*15:.2f}"/>'
            for j in range(12)
        )
        bursts.append(f'<g transform="translate({x} {y})"><g class="star" style="animation-delay:-{i*1.3:.1f}s" stroke="{color}" stroke-width="1.1" stroke-linecap="round">{rays}</g></g>')
    return '<g id="holiday-fireworks">' + ''.join(bursts) + '</g>'

def programmer_art(accent):
    accent = "#" + accent
    digits = ''.join(
        f'<text x="{189+i*13}" y="{20+(i%2)*3}" fill="{accent}" opacity=".75" class="star" style="animation-delay:-{i*.27:.2f}s">{digit}</text>'
        for i, digit in enumerate("00000001 00000000")
        if digit != " "
    )
    return (
        '<g id="holiday-programmer"><g font-family="monospace" font-size="10">'
        + digits + '</g>'
        '<text x="286" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold" fill="#FFF0D6">Happy Programmer&apos;s Day!</text>'
        '<g transform="translate(56 175)"><rect width="174" height="44" rx="2" fill="#131E26"/>'
        '<g font-family="monospace" font-size="8.5" fill="#DDE9D8">'
        f'<text x="8" y="12" fill="{accent}">// day 256</text>'
        '<text x="8" y="24">const passion = true;</text>'
        '<text x="8" y="36">build(something);</text></g>'
        f'<rect x="112" y="28" width="4" height="9" rx="1" fill="{accent}" class="cursor"/></g>'
        '<g transform="translate(505 213)"><rect x="-24" y="-16" width="48" height="36" rx="5" fill="#18282E" stroke="#D6D9C4"/>'
        f'<text y="8" text-anchor="middle" font-family="monospace" font-size="18" font-weight="bold" fill="{accent}">256</text>'
        '<path d="M-18 22H18" stroke="#BCA98D" stroke-width="2" stroke-linecap="round"/></g></g>'
    )

def coffee_art(accent):
    accent = "#" + accent
    beans = ''.join(
        f'<g transform="translate({x} {y}) rotate({angle})"><ellipse rx="4.2" ry="6" fill="#A16A46" stroke="#E5B98A" stroke-width=".6"/><path d="M0-5Q-2-1 0 1T0 5" stroke="#503025" fill="none" stroke-width="1.2"/></g>'
        for x,y,angle in ((478,229,-42),(486,234,25),(523,231,55),(532,234,-20))
    )
    return (
        '<g id="holiday-coffee"><path d="M190 29H382" stroke="#D7A26A" stroke-opacity=".65"/>'
        '<g transform="translate(274 17)"><ellipse rx="5" ry="8" fill="#A16A46" transform="rotate(28)"/><path d="M-2-6Q-4 0 2 6" stroke="#503025" fill="none" stroke-width="1.2"/></g>'
        '<g transform="translate(293 17)"><ellipse rx="5" ry="8" fill="#C18A5D" transform="rotate(-28)"/><path d="M2-6Q4 0-2 6" stroke="#503025" fill="none" stroke-width="1.2"/></g>'
        '<text x="286" y="43" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="bold" fill="#F4D5A1">International Coffee Day</text>'
        '<g transform="translate(505 221)"><ellipse cy="13" rx="22" ry="3" fill="#E7C49A"/>'
        '<rect x="-15" y="-12" width="30" height="23" rx="5" fill="#C89160" stroke="#F4D5A1"/>'
        '<path d="M15-7Q29-8 24 3L15 5" stroke="#E7C49A" stroke-width="3" fill="none"/>'
        '<ellipse cy="-12" rx="15" ry="4" fill="#E7C49A"/><ellipse cy="-12" rx="12" ry="2.8" fill="#503025"/>'
        f'<path d="M-5-1Q-5-7 0-5Q5-7 5-1Q0 4-5-1Z" fill="{accent}"/>'
        '<g class="steam" fill="none" stroke="#FFF0D6" stroke-width="1.5" stroke-linecap="round">'
        '<path d="M-5-18Q-14-26-5-34T-5-45"/><path d="M7-18Q16-26 7-34T7-45"/></g></g>'
        + beans + '</g>'
    )

def holiday_art(kind, accent):
    if kind == "programmer":
        return programmer_art(accent)
    if kind == "coffee":
        return coffee_art(accent)
    if kind == "birthday":
        return birthday_art(accent)
    if kind == "halloween":
        return '<g id="holiday-halloween" transform="translate(237 25)"><ellipse cx="14" cy="10" rx="14" ry="9" fill="#E68C48"/><ellipse cx="14" cy="10" rx="8" ry="9" fill="none" stroke="#B85B32"/><path d="M14 1V-3" stroke="#83A67C" stroke-width="3"/><path d="M6 7l3-3 3 3M16 7l3-3 3 3M9 13q5 4 10 0" fill="#38241F"/></g>'
    if kind == "christmas":
        return christmas_art()
    if kind == "new-year":
        return new_year_art()
    return ""

def header_values(season, now, weather=None, developer=None):
    local = now.astimezone(ZONE)
    period = period_for(local)
    p = PALETTES[season]
    state = solar_state(local)
    top, bottom, room, window, lamp, halo = solar_lighting(local, SKY[season])
    phase = moon_phase(now)
    moon = lunar_sky(now)
    if period == "night":
        celestial = ''.join(f'<circle cx="{8+(i*47)%303}" cy="{5+(i*29)%75}" r="{1.2 if i%4==0 else .65}" fill="#F1F5F9" class="star" style="animation-delay:-{i*.21}s"/>' for i in range(24))
    elif state == "Daylight":
        x,y = sun_window_position(now)
        celestial = f'<g id="sun"><circle cx="{x}" cy="{y}" r="34" fill="#FFDCA0" opacity=".18"/><circle cx="{x}" cy="{y}" r="23" fill="#FFF0C5"/></g>'
    else:
        celestial = ""  # Sun is below the horizon in civil twilight.
    if moon.above_horizon:
        x, y = moon_window_position(moon)
        celestial += moon_svg(phase[0], phase[1], x, y, daylight=state=="Daylight")
    if weather is not None:
        visibility = max(.12, 1-.86*weather.cloud/100)
        if weather.code in RAIN | FOG | SNOW:
            visibility *= .55
        celestial = f'<g id="celestial-visibility" opacity="{visibility:.3f}">{celestial}</g>'
    indoor_eggs, sky_eggs = egg_art(now, state, weather, p["icon"])
    celestial += sky_eggs
    outdoor = ""
    if season == "summer" and state in ("Civil dusk","Night") and (weather is None or weather.code not in RAIN | FOG | SNOW):
        outdoor = ''.join(f'<g transform="translate({20+(i*47)%280} {115+(i*19)%65})"><circle r="1.8" fill="#F8E995" class="firefly" style="animation-delay:-{i*.71}s"/></g>' for i in range(11))
    elif season == "summer" and state == "Daylight" and (weather is None or weather.code not in RAIN | FOG | SNOW):
        outdoor = '<g class="cloud" fill="#F4CE71"><path d="M136 110q-8-10-9-1q0 6 9 2q9 4 9-2q-1-9-9 1Z"/><path d="M200 132q-6-8-7-1q0 5 7 2q7 3 7-2q-1-7-7 1Z"/></g>'
    if holiday_for(local) == "new-year" and state in ("Civil dusk", "Night"):
        outdoor += new_year_fireworks()
    if weather is not None and weather.code in RAIN | FOG | SNOW:
        # Blend storm tint with solar light, avoiding a hard color jump at sunrise.
        from solar_conditions import sun_altitude
        daylight = max(0,min(1,(sun_altitude(now)+6)/18))
        top = mix_color(top,"#778A9C",daylight*.8)
        bottom = mix_color(bottom,"#B2BCC5",daylight*.8)
        window = str(max(float(window), .18))
    outdoor += foreground_egg_art(now, state, weather)
    outdoor += weather_overlay(weather)
    mode = thermal_mode(weather)
    # Seasonal object on the indoor shelf, not on the window plane.
    shelf = {
        "spring": '<path d="M96 16V5" stroke="#A8C69F"/><g fill="#E8A5B7"><circle cx="96" cy="3" r="4"/><circle cx="92" cy="6" r="3"/><circle cx="100" cy="6" r="3"/></g>',
        "summer": '<circle cx="96" cy="7" r="5" fill="#F4CE71"/><path d="M96-1V-4M96 15V18M88 7H85M104 7H107" stroke="#F4CE71"/>',
        "autumn": '<path d="M96 16Q82 3 97 0Q111 7 96 16Z" fill="#D48C4E"/><path d="M96 16V3" stroke="#F3CB86"/>',
        "winter": '<path d="M96 0V16M89 4L103 12M103 4L89 12" stroke="#BCD9E8" stroke-width="1.6"/>',
    }[season]
    return {
        "DEV_PLANT_SCALE":f"{plant_growth(developer):.3f}",
        "DEV_MONITOR":monitor_art(developer,p) if holiday_for(local)!="programmer" else "",
        "SKY_TOP":top,"SKY_BOTTOM":bottom,"CELESTIAL":celestial + cloud_svg(weather, period),
        "SKY_STATUS":sky_label(now, weather, phase),
        "WIND_CSS":wind_css(weather),
        "EGG_CSS":EGG_CSS, "INDOOR_EGGS":indoor_eggs,
        "ROOM_CSS":ROOM_CSS, "CONDENSATION":glass_art(weather,state),
        "SOLAR_SHADOWS":shadow_art(now,weather), "APPLIANCE":appliance_art(mode),
        "DRINK":drink_art(mode), "DEFAULT_DRINK_OPACITY":"1" if mode=="neutral" else "0",
        "SNOW_OPACITY":"1" if weather is not None and weather.code in SNOW else "0",
        "WINTER_GROUND":"#D2E3ED" if weather is not None and weather.code in SNOW else "#556F70",
        "OUTDOOR_DETAILS":outdoor,"ROOM_SHADE":room,"WINDOW_SHADE":window,
        "LAMP_OPACITY":lamp,"LAMP_HALO":halo,
        "HOUR_ANGLE":f"{(local.hour%12)*30+local.minute*.5+local.second/120:.6f}",
        "MINUTE_ANGLE":f"{local.minute*6+local.second*.1:g}",
        "SECOND_ANGLE":str(local.second*6),"CLOCK_LABEL":local.strftime("%H:%M"),
        "MONTH":calendar.month_abbr[local.month].upper(),"DAY":str(local.day),
        "SHELF":shelf,"HOLIDAY":holiday_art(holiday_for(local),p["icon"]),
    }

def calendar_values(season, now):
    local = now.astimezone(ZONE)
    previous, following, progress, days = season_window(now)
    active = previous[1]
    preview = season != active
    return {
        "SEASON_LABEL":f'{PALETTES[season]["label"]} {local.year}' + (" · preview" if preview else ""),
        "COUNTDOWN":(f"Active {active} · " if preview else "") + f'{days} {"day" if days == 1 else "days"} until {following[1]}',
        "PROGRESS":str(int(progress)),"PERIOD":solar_summary(local),
        "LUNAR_POSITION":lunar_position_label(lunar_sky(now)),
        "LUNAR_EVENTS":lunar_events_label(lunar_sky(now)),
        "BAR_WIDTH":str(round(856*progress/100, 2)),
    }

def render_template(template, values):
    out = TOKEN.sub(lambda m: values[m.group(1)], template)
    if "{{" in out:
        raise ValueError("Unresolved living studio token")
    ET.fromstring(out)
    return out

def render_studio(season, now, root=ROOT, weather=None, developer=None):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    source = root / "templates" / "studio"
    return {
        "header-living.svg":render_template((source / f"{season}.svg.template").read_text(encoding="utf-8"), header_values(season, now, weather, developer)),
        "developer-living.svg":developer_card(PALETTES[season],now,developer),
        "calendar-living.svg":render_template((source / f"{season}-calendar.svg.template").read_text(encoding="utf-8"), calendar_values(season, now)),
    }

def update_studio(now, selected, root=ROOT, weather=None, developer=None):
    # All four previews stay synchronized, while the README selects one season.
    if selected not in PALETTES:
        raise ValueError("Unknown season")
    pending = []
    for season in PALETTES:
        for name, new in render_studio(season, now, root, weather, developer).items():
            path = root / "assets" / "seasons" / season / name
            if not path.exists() or path.read_text(encoding="utf-8") != new:
                pending.append((path,new))
    for path,new in pending:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(new,encoding="utf-8")
        tmp.replace(path)
    return len(pending)
