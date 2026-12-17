"""Animated, fictional project scenes for the EvS Studio monitor."""
from html import escape
from hashlib import sha256
from sky_conditions import ZONE

# Each scene lasts eight seconds; only one is visible at a time.
CSS = """
.ws-scene{opacity:0;visibility:hidden}
.ws-first{opacity:1;visibility:visible}
.ws-cursor{animation:ws-blink 1.2s steps(1,end) infinite}
.ws-key{opacity:.65;animation:ws-key 3.6s ease-in-out infinite}
.ws-eq{transform-box:fill-box;transform-origin:bottom;animation:ws-eq .9s ease-in-out infinite alternate}
.ws-pong-ball{animation:ws-pong 4s linear infinite}
@keyframes ws-blink{50%{opacity:0}}
@keyframes ws-key{0%,100%{opacity:.35}50%{opacity:.9}}
@keyframes ws-eq{to{transform:scaleY(.35)}}
@keyframes ws-pong{0%,100%{transform:translate(0,0)}25%{transform:translate(50px,-12px)}50%{transform:translate(100px,5px)}75%{transform:translate(50px,12px)}}
"""
for i in range(10):
    start,end=i*10,(i+1)*10
    first="opacity:1;visibility:visible" if i==0 else "opacity:0;visibility:hidden"
    stops = ["0%{"+first+"}"]
    if i:
        stops.append(f"{start}%{{opacity:1;visibility:visible}}")
    if end<100:
        stops.append(f"{end}%{{opacity:0;visibility:hidden}}")
    stops.append("100%{"+first+"}")
    CSS+=f".ws-slot-{i}{{animation:ws-slot-{i} 80s steps(1,end) infinite}}@keyframes ws-slot-{i}{{{''.join(stops)}}}"
CSS+="@media(prefers-reduced-motion:reduce){.ws-scene,.ws-key,.ws-cursor,.ws-eq,.ws-pong-ball{animation:none!important}.ws-scene{opacity:0;visibility:hidden}.ws-first{opacity:1;visibility:visible}}"

PROJECTS = {
    "deckfall": ("Deckfall", "deck.ts", "TypeScript", ('const card = draw();','card.rarity = "epic";','deck.add(card);','battle.start();')),
    "square-waves": ("Square Waves", "Player.cs", "C#", ('var blade = Equip();','player.Dash();','wave.Spawn();','// one more wave')),
    "cafe-sacoman": ("Café Sacoman", "coffee.ts", "TypeScript", ('const roast = "medium";','brew(roast);','grind("beans");','// from farm to cup')),
    "codebucket": ("CodeBucket", "bot.js", "JavaScript", ('bot.on("interaction", i);','/docs angular','/translate pt-BR','// help developers')),
    "earth-jukebox": ("Earth Jukebox", "earth.ts", "TypeScript", ('const earth = load();','sonify(earth.image);','globe.render();','// listen to Earth')),
    "editor": ("EvS Studio", "main.ts", "TypeScript", ('const idea = learn();','const app = build(idea);','ship(app);','// little steps, daily')),
}
HOLIDAYS = {
    "programmer": ("Happy Programmer's Day!", "day 256", "build something meaningful"),
    "coffee": ("International Coffee Day", "from coffee to code", "brew. focus. create."),
    "birthday": ("Happy Birthday, Emanuel!", "03 November", "another level unlocked"),
    "halloween": ("Happy Halloween!", "spooky studio", "hello, world... boo!"),
    "christmas": ("Merry Christmas!", "cozy coding season", "peace and good coffee"),
    "new-year": ("Happy New Year!", "new beginnings", "create something wonderful"),
}
QUOTES = (
    ("small steps, daily", "build what matters"),
    ("from coffee to code", "ideas into reality"),
    ("focus. create. improve.", "enjoy the little things"),
    ("build slowly.", "ship consistently."),
    ("stay curious", "keep creating"),
)
RARE = ("pong","snake","retro","matrix","ai","glitch")

def scene_order(now, holiday="none"):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    if holiday in HOLIDAYS:
        return (holiday,)
    local=now.astimezone(ZONE)
    digest=sha256(f"evs-monitor-v1:{local.date().isoformat()}".encode()).digest()
    # Stable selection during the entire local day. One rare screen on 10% of days.
    entries=["editor","lofi-radio","deckfall","square-waves","cafe-sacoman","codebucket","earth-jukebox","terminal","quote-a","quote-b"]
    if int.from_bytes(digest[:4],"big")%1000<100:
        entries[7]=RARE[digest[4]%len(RARE)]
    offset=(local.hour*4+local.minute//15+digest[5])%len(entries)
    return tuple(entries[offset:]+entries[:offset])

def text(x,y,value,color="#DBE8E5",size=7,extra=""):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{color}" {extra}>{escape(value)}</text>'

def status(left,right):
    return ('<rect x="4" y="59" width="197" height="7" fill="#293843"/>'+
            text(9,64.3,left,size=5.3)+text(196,64.3,right,size=5.3,extra='text-anchor="end"'))

def editor(name,accent,fg):
    title,file,lang,lines=PROJECTS[name]
    bits=['<rect x="4" y="15" width="46" height="44" fill="#202D36"/>',
          f'<rect x="50" y="15" width="65" height="9" fill="#19252E"/><path d="M50 15H115" stroke="{accent}" stroke-width=".9"/>',
          text(8,22,"EXPLORER","#A9B9C1",5.8),text(8,30,"src/","#A9B9C1",5.8),
          text(12,38,file,fg,5.8),text(12,46,"assets/","#A9B9C1",5.8),
          text(57,21.5,file,fg,6),text(186,21.5,title,accent,5.8,'text-anchor="end"'),
          '<path d="M50 24V59M190 24V59" stroke="#344650" stroke-width=".6"/>',
          '<path d="M193 28H198M193 31H197M193 34H199M193 37H196M193 40H199M193 43H197" stroke="#627883" stroke-width=".8" opacity=".55"/>']
    for i,(line,color) in enumerate(zip(lines,("#C6A1DB","#91C9D5","#A8C69F",accent))):
        y=32+i*8
        bits.extend([text(55,y,str(i+1),"#6F838E",5.8),text(65,y,line,color,6.8)])
    bits.append(f'<rect class="ws-cursor" x="182" y="50" width="2" height="6" fill="{accent}"/>')
    bits.append(status("main · "+lang,"UTF-8"))
    return "".join(bits)

def center_message(title,line,caption,accent,fg):
    return (text(102,29,title,accent,9,'text-anchor="middle" font-weight="bold"')+
            text(102,42,line,fg,8,'text-anchor="middle"')+
            text(102,53,caption,"#A9B9C1",6,'text-anchor="middle"')+
            status("EvS Studio","creative mode"))

def scene_art(name,now,accent,fg):
    if name in PROJECTS:
        return editor(name,accent,fg)
    if name in HOLIDAYS:
        title,line,caption=HOLIDAYS[name]
        return center_message(title,line,caption,accent,fg)
    if name.startswith("quote-"):
        day=now.astimezone(ZONE).date().toordinal()
        a,b=QUOTES[(day+(name=="quote-b"))%len(QUOTES)]
        return center_message(a,b,"a quiet moment",accent,fg)
    if name=="lofi-radio":
        # Every bar shares the same baseline; four phase groups replace 22 animations.
        bars="".join(f'<g class="ws-eq" style="animation-delay:-{phase*.19:.2f}s">' +
                     "".join(f'<rect x="{80+i*5}" y="{49-(5+i*7%20)}" width="3" height="{5+i*7%20}" rx=".6" fill="{accent}"/>' for i in range(phase,22,4)) +
                     '</g>' for phase in range(4))
        return (f'<circle cx="38" cy="37" r="17" fill="#26343D" stroke="{accent}"/><circle cx="38" cy="37" r="12" fill="none" stroke="#536A73"/><circle cx="38" cy="37" r="5" fill="{accent}"/>'+
                text(65,25,"Lofi Radio",fg,10)+text(65,34,"night coding session",accent,6.5)+bars+status("lofiradio.web.app","visual demo"))
    if name=="terminal":
        return (text(12,26,"$ npm run create",accent,8)+text(12,36,"  ideas -> code",fg,8)+
                text(12,46,"$ keep building",accent,8)+text(12,55,"  one step at a time","#A8C69F",7)+status("EvS Terminal","demo"))
    if name=="pong":
        return (text(102,23,"PONG",accent,7,'text-anchor="middle"')+
                '<path d="M102 27V56" stroke="#536A73" stroke-dasharray="2 2"/><path d="M30 30V43M174 42V55" stroke="#DBE8E5" stroke-width="3" stroke-linecap="round"/>'+
                f'<g transform="translate(48 42)"><circle class="ws-pong-ball" r="2.8" fill="{accent}"/></g>'+status("arcade mode","demo"))
    if name=="snake":
        return (text(102,24,"SNAKE",accent,7,'text-anchor="middle"')+
                f'<path d="M65 48H85V38H115V31H131" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="145" cy="35" r="2.5" fill="#E89593"/>'+status("arcade mode","demo"))
    if name=="matrix":
        return ("".join(text(10+i*14,25+j*8, str((i*7+j*3)%2),"#83CDA0",6.5) for i in range(13) for j in range(4))+status("digital rain","demo"))
    if name=="retro":
        return (text(12,27,"EvS DOS 1.0", "#A8C69F",8)+text(12,40,"C:\\> run dream.exe",fg,8)+text(12,53,"C:\\> _",accent,8)+status("retro mode","demo"))
    if name=="ai":
        return center_message("JARVIS","creative assistant","imagination mode",accent,fg)
    if name=="glitch":
        return (text(99,36,"REALITY.EXE","#C6A1DB",11,'text-anchor="middle"')+
                text(104,38,"REALITY.EXE",accent,11,'text-anchor="middle"')+
                text(102,52,"alternate dimension",fg,7,'text-anchor="middle"')+status("glitch mode","fiction"))
    raise ValueError(f"Unknown monitor scene: {name}")

def workstation(palette, now, holiday="none"):
    accent="#"+palette["icon"]
    fg="#"+palette["text"]
    frame="#"+palette["bg1"]
    edge="#"+palette["border"]
    bits=['<g id="workstation" transform="translate(35 146) scale(1.2 1.38)">',
          '<ellipse cx="104" cy="82" rx="105" ry="4" fill="#101820" opacity=".4"/>',
          f'<rect width="205" height="71" rx="5" fill="{frame}" stroke="{edge}" stroke-width="1.4"/>',
          '<rect x="4" y="4" width="197" height="62" rx="2" fill="#111B25"/>',
          '<rect x="4" y="4" width="197" height="11" rx="2" fill="#293843"/>',
          '<circle cx="10" cy="9.5" r="1.6" fill="#E89593"/><circle cx="15" cy="9.5" r="1.6" fill="#F4CE71"/><circle cx="20" cy="9.5" r="1.6" fill="#8BC9A2"/>',
          '<g font-family="monospace" font-size="5.8" fill="#A9B9C1"><text x="103" y="11.5" text-anchor="middle">EvS Studio</text></g>'
]
    for i,name in enumerate(scene_order(now,holiday)):
        klass=f"ws-scene ws-slot-{i}" if holiday not in HOLIDAYS else "ws-scene"
        if i==0:
            klass+=" ws-first"
        bits.append(f'<g id="ws-scene-{name}" class="{klass}">{scene_art(name,now,accent,fg)}</g>')
    bits.extend([f'<circle cx="194" cy="68.5" r="1.2" fill="{accent}"/><path d="M103 72V77M87 78H119" stroke="{edge}" stroke-width="3" stroke-linecap="round"/>',
                 f'<path id="workstation-keyboard" d="M37 80H155L161 87H31Z" fill="#26343D" stroke="{edge}" stroke-width=".6"/>'])
    for row in range(2):
        bits.append(f'<g class="ws-key" style="animation-delay:-{row*.45:.2f}s">')
        for col in range(15):
            bits.append(f'<rect x="{38+col*7.6:.1f}" y="{81.3+row*2.8:.1f}" width="5.7" height="1.9" rx=".45" fill="{accent}"/>')
        bits.append('</g>')
    bits.append(f'<g id="workstation-mouse" transform="translate(183 82)"><rect x="-5" y="-3" width="10" height="10" rx="4" fill="#26343D" stroke="{edge}" stroke-width=".6"/><path d="M0-2V1" stroke="{accent}" stroke-width="1.2" stroke-linecap="round"/></g></g>')
    return ''.join(bits)
