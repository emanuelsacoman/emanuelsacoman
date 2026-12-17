"""Bounded astronomical decorations; whole-sky artistic projection, not a camera."""
from datetime import timedelta, timezone
from functools import lru_cache
import math
import ephem
from solar_conditions import observer_at, project_sky, sun_altitude, solar_day, as_local
from sky_conditions import moon_phase, ZONE, RAIN, FOG, SNOW
from lunar_conditions import lunar_sky

# Selected bright stars and illustrative asterism links, not IAU boundaries.
# PyEphem's built-in catalog supplies the positions and proper motions.
ASTERISMS = (
    ("Acrux","Gacrux"), ("Mimosa","Delta Crucis"),
    ("Betelgeuse","Bellatrix"), ("Betelgeuse","Alnitak"),
    ("Bellatrix","Mintaka"), ("Alnitak","Alnilam"), ("Alnilam","Mintaka"),
    ("Alnitak","Saiph"), ("Mintaka","Rigel"), ("Saiph","Rigel"),
    ("Antares","Dschubba"), ("Antares","Shaula"),
    ("Alpha Centauri","Hadar"),
)
STAR_NAMES = tuple(sorted({n for pair in ASTERISMS for n in pair} |
    {"Sirius","Canopus","Achernar","Fomalhaut","Spica","Arcturus","Vega",
     "Altair","Deneb","Capella","Aldebaran","Procyon","Regulus","Pollux",
     "Castor","Peacock","Miaplacidus","Alnair","Sadr","Alphard"}))
PLANETS = (("Mercury",ephem.Mercury),("Venus",ephem.Venus),("Mars",ephem.Mars),
           ("Jupiter",ephem.Jupiter),("Saturn",ephem.Saturn))

def position(body):
    return math.degrees(float(body.alt)),math.degrees(float(body.az))%360

@lru_cache(maxsize=128)
def sky_objects(now):
    observer=observer_at(now)
    stars=[]
    for name in STAR_NAMES:
        try:
            star=ephem.star(name)
        except KeyError:
            continue
        star.compute(observer)
        alt,az=position(star)
        if alt>5:
            stars.append((name,alt,az,float(star.mag)))
    planets=[]
    for name,factory in PLANETS:
        body=factory(observer)
        alt,az=position(body)
        if alt>5:
            planets.append((name,alt,az))
    return tuple(stars),tuple(planets)

def clear_sky(weather):
    return weather is not None and weather.cloud<70 and weather.code not in RAIN|FOG|SNOW

def meteor_season(now):
    # Approximate recurring peak windows, not a live detection or exact ZHR.
    m,d=now.astimezone(ZONE).month,now.astimezone(ZONE).day
    if m==12 and 4<=d<=20: return "Geminids"
    if (m==4 and d>=25) or (m==5 and d<=12): return "Eta Aquariids"
    if (m==7 and d>=20) or (m==8 and d<=5): return "Southern Delta Aquariids"
    if m==10 and 10<=d<=30: return "Orionids"
    return None

def night_sky_art(now,weather):
    if sun_altitude(now)>-9:
        return ""
    stars,planets=sky_objects(now)
    pts={name:project_sky(alt,az) for name,alt,az,_ in stars}
    lines=[]
    for a,b in ASTERISMS:
        if a in pts and b in pts:
            x,y=pts[a]; xx,yy=pts[b]
            if math.hypot(xx-x,yy-y)>5:
                lines.append(f'<path d="M{x} {y}L{xx} {yy}"/>')
    art='<g id="astronomical-stars"><g stroke="#A6B9D7" stroke-width=".45" opacity=".28" fill="none">'+''.join(lines)+'</g>'
    for name,alt,az,mag in stars:
        x,y=pts[name]
        r=max(.5,min(1.5,1.12-mag*.18))
        art+=f'<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="#F1F5F9"><title>{name}</title></circle>'
    art+='</g><g id="visible-planets">'
    for name,alt,az in planets:
        x,y=project_sky(alt,az)
        art+=f'<circle cx="{x}" cy="{y}" r="1.8" fill="#F4CE91" stroke="#FFF4DC" stroke-width=".35"><title>{name}</title></circle>'
    art+='</g>'
    if clear_sky(weather) and meteor_season(now):
        art+='<g id="seasonal-meteors" stroke="#F2E8D2" stroke-width="1" stroke-linecap="round"><path class="v3-meteor" d="M62 20l19 8"/><path class="v3-meteor" style="animation-delay:-13s" d="M232 29l17 7"/></g>'
    return art

@lru_cache(maxsize=128)
def eclipse_geometry(now):
    """Approximate local apparent solar overlap and geocentric lunar umbra.
    Not a contact-time prediction or a safe-solar-viewing guide.
    """
    o=observer_at(now)
    sun,moon=ephem.Sun(o),ephem.Moon(o)
    sa,saz=position(sun); ma,maz=position(moon)
    rs,rm=float(sun.size)/7200,float(moon.size)/7200
    sep=math.degrees(float(ephem.separation((sun.az,sun.alt),(moon.az,moon.alt))))
    solar=None
    if sa>0 and ma>0 and sep<rs+rm:
        dx=((maz-saz+180)%360-180)*math.cos(math.radians(sa))
        dy=ma-sa
        solar=(dx/rs,dy/rs,rm/rs)
    # Geocentric shadow cone at lunar distance; atmospheric enlargement omitted.
    anti_ra=float(sun.g_ra)+math.pi
    anti_dec=-float(sun.g_dec)
    cosine=math.sin(anti_dec)*math.sin(float(moon.g_dec))+math.cos(anti_dec)*math.cos(float(moon.g_dec))*math.cos(anti_ra-float(moon.g_ra))
    distance=math.degrees(math.acos(max(-1,min(1,cosine))))
    moon_km=float(moon.earth_distance)*149597870.7
    umbra=max(0,math.degrees(math.asin(min(1,6378.137/moon_km)))-rs)
    lunar=max(0,min(1,(umbra+rm-distance)/(2*rm))) if ma>0 else 0
    return solar,lunar

def eclipse_art(now):
    solar,lunar=eclipse_geometry(now)
    art=""
    if solar:
        x,y=project_sky(*position(ephem.Sun(observer_at(now))))
        dx,dy,ratio=solar
        # Existing sun disk is artistic scale; clip the local occultation to it.
        art+=f'<g id="solar-eclipse-estimate"><defs><clipPath id="eclipse-disk"><circle cx="{x}" cy="{y}" r="23"/></clipPath></defs><circle cx="{x+23*dx:.2f}" cy="{y-23*dy:.2f}" r="{23*ratio:.2f}" fill="#23334B" clip-path="url(#eclipse-disk)"/></g>'
    if lunar>0:
        moon=lunar_sky(now)
        x,y=project_sky(moon.altitude,moon.azimuth)
        art+=f'<circle id="lunar-eclipse-estimate" cx="{x}" cy="{y}" r="13.9" fill="#A14F42" opacity="{.8*lunar:.3f}"/>'
    return art

def upcoming_phases(now):
    date=ephem.Date(now.astimezone(timezone.utc))
    events=(("New",ephem.next_new_moon(date)),("First quarter",ephem.next_first_quarter_moon(date)),
            ("Full",ephem.next_full_moon(date)),("Last quarter",ephem.next_last_quarter_moon(date)))
    return sorted(((name,as_local(event)) for name,event in events),key=lambda item:item[1])

def observatory_svg(now,palette,weather):
    local=now.astimezone(ZONE)
    day=solar_day(local.date())
    moon=lunar_sky(now)
    phase,_,phase_name=moon_phase(now)
    _,planets=sky_objects(now)
    solar,lunar=eclipse_geometry(now)
    lines=["Sunrise "+day.sunrise.strftime("%H:%M")+"  /  Sunset "+day.sunset.strftime("%H:%M")+" BRT",
           f"Moon: {phase_name} | {phase*100:.0f}% lit | altitude {moon.altitude:.0f} deg",
           "Planets above 5 deg (not guaranteed visible): "+(", ".join(n for n,_,_ in planets) or "None"),
           "Meteor season: "+(meteor_season(now) or "No selected shower"),
           "Next moonrise "+moon.next_rise.strftime("%d %b %H:%M")+" / moonset "+moon.next_set.strftime("%d %b %H:%M")+" BRT"]
    if solar or lunar: lines.append("Approximate eclipse geometry active")
    if weather:
        lines.append(f"Model: {weather.time.astimezone(ZONE):%d %b %H:%M} BRT | {weather.label} | {weather.temperature:.1f} C")
        values=[("Feels like",weather.apparent," C"),("Pressure",weather.pressure," hPa"),("UV",weather.uv,""),("Visibility",None if weather.visibility is None else weather.visibility/1000," km")]
        lines.append(" / ".join(f"{n}: {v:.1f}{u}" for n,v,u in values if v is not None) or "Extended model data unavailable")
        values=[("Rain/"+(f"{weather.interval_seconds//60} min" if weather.interval_seconds else "interval"),weather.precipitation," mm"),("Radiation",weather.radiation," W/m2"),("Soil moisture",weather.soil," m3/m3"),("Aerosol AOD",weather.aerosol,"")]
        lines.append(" / ".join(f"{n}: {v:.2g}{u}" for n,v,u in values if v is not None) or "Additional data unavailable")
        if weather.aerosol_time is not None:
            lines.append(f"Aerosol model: {weather.aerosol_time.astimezone(ZONE):%d %b %H:%M} BRT")
    else:
        lines.append("Weather unavailable; astronomical calculation remains active")
    # Altitude versus elapsed daylight time, unlike the decorative window projection.
    points=[]
    span=(day.sunset-day.sunrise).total_seconds()
    for i in range(49):
        t=day.sunrise+timedelta(seconds=span*i/48)
        alt,_=position(ephem.Sun(observer_at(t)))
        points.append(f"{20+280*i/48:.2f},{90-max(0,alt)*.85:.2f}")
    from html import escape
    text=''.join(f'<text x="34" y="{190+i*23}" font-size="14">{escape(line)}</text>' for i,line in enumerate(lines))
    icons={"New":'', "Full":'<circle r="6" fill="#F4CE91"/>',
           "First quarter":'<path d="M0-6A6 6 0 0 0 0 6Z" fill="#F4CE91"/>',
           "Last quarter":'<path d="M0-6A6 6 0 0 1 0 6Z" fill="#F4CE91"/>'}
    phases=''.join(f'<g transform="translate({34+i*212} 458)"><g transform="translate(9 -4)"><circle r="6" fill="#263443" stroke="#C2CCDB" stroke-width=".5"/>{icons[name]}</g><text x="22" font-size="12">{name} · {event:%d %b}</text></g>' for i,(name,event) in enumerate(upcoming_phases(now)))
    sun=ephem.Sun(observer_at(now)); alt,az=position(sun)
    x=20+280*(local-day.sunrise).total_seconds()/span
    y=90-max(0,alt)*.85
    marker=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="#F4CE91"/>' if day.sunrise<=local<=day.sunset else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500" role="img" aria-label="Sky Observatory, Araguari">'
            f'<rect x="1" y="1" width="898" height="498" rx="12" fill="#{palette["bg1"]}" stroke="#{palette["border"]}"/>'
            f'<g fill="#{palette["text"]}" font-family="system-ui,Arial,sans-serif"><text x="34" y="32" font-size="22" font-weight="bold" fill="#{palette["title"]}">Sky Observatory</text>'
            f'<text x="34" y="51" font-size="11">Araguari, Brazil | sampled {local:%d %b %Y %H:%M} BRT</text>{text}'
            '<g transform="translate(34 65)"><path d="M20 90H300" stroke="#8C9DAB" opacity=".6"/><polyline points="'+ " ".join(points)+'" fill="none" stroke="#F4CE91" stroke-dasharray="3 3"/>'+marker+
            '<text x="20" y="106" font-size="10">Sunrise</text><text x="300" y="106" text-anchor="end" font-size="10">Sunset</text><text x="320" y="28" font-size="12">Solar altitude through the day</text><text x="320" y="48" font-size="11">Calculated, not a directional sky map</text></g>'
            '<path d="M34 430H866" stroke="#8C9DAB" opacity=".5"/><text x="34" y="445" font-size="10" opacity=".85">NEXT LUNAR PHASES · BRT</text>'+phases+'<text x="34" y="485" font-size="10" opacity=".8">Calculated sky / artistic projection | Open-Meteo weather and CAMS aerosol model | IMO seasonal windows</text></g></svg>')
