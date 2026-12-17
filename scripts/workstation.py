"""Decorative editor workstation, shared by all seasonal templates."""
from html import escape
CSS = """
.ws-code-a{animation:ws-a 24s steps(1,end) infinite}
.ws-code-b{opacity:0;animation:ws-b 24s steps(1,end) infinite}
.ws-cursor{animation:ws-blink 1.2s steps(1,end) infinite}
.ws-key{animation:ws-key 3.6s ease-in-out infinite}
@keyframes ws-a{0%,100%{opacity:1}50%,99%{opacity:0}}
@keyframes ws-b{0%,100%{opacity:0}50%,99%{opacity:1}}
@keyframes ws-blink{50%{opacity:0}}
@keyframes ws-key{0%,100%{opacity:.35}50%{opacity:.9}}
@media(prefers-reduced-motion:reduce){.ws-code-a,.ws-code-b,.ws-cursor,.ws-key{animation:none!important}.ws-code-a{opacity:1}.ws-code-b{opacity:0}}
"""

def workstation(palette, programmer=False):
    accent="#"+palette["icon"]
    fg="#"+palette["text"]
    frame="#"+palette["bg1"]
    edge="#"+palette["border"]
    bits=['<g id="workstation" transform="translate(31 155)">',
          '<ellipse cx="104" cy="82" rx="105" ry="4" fill="#101820" opacity=".4"/>',
          f'<rect width="205" height="71" rx="5" fill="{frame}" stroke="{edge}" stroke-width="1.4"/>',
          '<rect x="4" y="4" width="197" height="62" rx="2" fill="#111B25"/>',
          '<rect x="4" y="4" width="197" height="11" rx="2" fill="#293843"/>',
          '<circle cx="10" cy="9.5" r="1.6" fill="#E89593"/><circle cx="15" cy="9.5" r="1.6" fill="#F4CE71"/><circle cx="20" cy="9.5" r="1.6" fill="#8BC9A2"/>',
          '<g font-family="monospace" font-size="5.8" fill="#A9B9C1"><text x="103" y="11.5" text-anchor="middle">EvS Studio</text></g>',
          '<rect x="4" y="15" width="46" height="44" fill="#202D36"/>',
          f'<rect x="50" y="15" width="53" height="9" fill="#19252E"/><path d="M50 15H103" stroke="{accent}" stroke-width=".9"/>',
          '<g font-family="monospace" font-size="5.8" fill="#A9B9C1"><text x="8" y="22">EXPLORER</text><text x="8" y="30">src/</text><text x="12" y="38">main.ts</text><text x="12" y="46">world.ts</text><text x="12" y="54">assets/</text></g>',
          f'<text x="57" y="21.5" font-family="monospace" font-size="6" fill="{fg}">main.ts</text>',
          '<path d="M50 24V59M190 24V59" stroke="#344650" stroke-width=".6"/>',
          '<g stroke="#627883" stroke-width=".8" opacity=".55"><path d="M193 28H198M193 31H197M193 34H199M193 37H196M193 40H199M193 43H197"/></g>']
    def lines(items,klass):
        result=[f'<g class="{klass}" font-family="monospace" font-size="6.8">']
        for i,(line,color) in enumerate(items):
            y=32+i*8
            result.append(f'<text x="55" y="{y}" fill="#6F838E" font-size="5.8">{i+1}</text><text x="65" y="{y}" fill="{color}">{escape(line)}</text>')
        result.append('</g>')
        return ''.join(result)
    if programmer:
        bits.append(lines([("// day 256",accent),("const passion = true;","#C6A1DB"),("build(something);","#A8C69F"),("// happy coding!",fg)],"ws-holiday-code"))
    else:
        bits.append(lines([("import { World }", "#C6A1DB"),("const studio = new World();","#91C9D5"),("studio.render();","#A8C69F"),("// little steps, daily",accent)],"ws-code-a"))
        bits.append(lines([("function create() {","#C6A1DB"),("  const idea = learn();","#91C9D5"),("  return build(idea);","#A8C69F"),("}",fg)],"ws-code-b"))
    bits.extend([f'<rect class="ws-cursor" x="161" y="50" width="2.5" height="6" rx=".5" fill="{accent}"/>',
                 f'<rect x="4" y="59" width="197" height="7" fill="{edge}" opacity=".32"/>',
                 '<g font-family="monospace" font-size="5.3" fill="#DBE8E5"><text x="9" y="64.3">main · TypeScript</text><text x="196" y="64.3" text-anchor="end">UTF-8</text></g>',
                 f'<circle cx="194" cy="68.5" r="1.2" fill="{accent}"/><path d="M103 72V77M87 78H119" stroke="{edge}" stroke-width="3" stroke-linecap="round"/>',
                 f'<path id="workstation-keyboard" d="M37 80H155L161 87H31Z" fill="#26343D" stroke="{edge}" stroke-width=".6"/>'])
    for row in range(2):
        for col in range(15):
            bits.append(f'<rect class="ws-key" x="{38+col*7.6:.1f}" y="{81.3+row*2.8:.1f}" width="5.7" height="1.9" rx=".45" fill="{accent}" style="animation-delay:-{(col+row)*.18:.2f}s"/>')
    bits.append(f'<g id="workstation-mouse" transform="translate(183 82)"><rect x="-5" y="-3" width="10" height="10" rx="4" fill="#26343D" stroke="{edge}" stroke-width=".6"/><path d="M0-2V1" stroke="{accent}" stroke-width="1.2" stroke-linecap="round"/></g></g>')
    return ''.join(bits)
