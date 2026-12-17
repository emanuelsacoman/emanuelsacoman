"""Adaptive presentation only: never changes environment or daily event selection."""
from pathlib import Path
import xml.etree.ElementTree as ET

# SVG media queries use the image viewport, not the physical device type.
# Wide and narrow embeds keep the same scene and scheduled data.
COMPACT_CSS = """
@media (max-width:600px){
.ws-key,.ws-eq,.ws-cursor,.v3-dust,.egg-butterfly-wing,.lamp-glow{animation:none!important}
.ws-key{opacity:.65}
.clock-hour{animation-timing-function:steps(720,end)}
.clock-minute{animation-timing-function:steps(60,end)}
}
"""
SNAKE_MARKER="/* lofi-adaptive-snake-v1 */"
# Keep original contribution colors/grid; the animation remains on wide screens.
# Freeze also for accessibility regardless of viewport.
SNAKE_CSS=SNAKE_MARKER+"""
@media (max-width:600px), (prefers-reduced-motion:reduce){
.c,.s,.u{animation:none!important}
.s,.u{display:none!important}
}
"""

def optimize_snake(svg):
    if SNAKE_MARKER in svg:
        return svg
    if "</style>" not in svg or "@keyframes" not in svg:
        raise ValueError("Unexpected contribution SVG format")
    out=svg.replace("</style>",SNAKE_CSS+"</style>",1)
    ET.fromstring(out)
    return out

def optimize_snakes(root: Path):
    pending=[]
    for path in sorted((root/"assets"/"seasons").glob("*/snake.svg")):
        old=path.read_text(encoding="utf-8")
        new=optimize_snake(old)
        if new!=old:
            pending.append((path,new))
    for path,new in pending:
        tmp=path.with_suffix(".tmp")
        tmp.write_text(new,encoding="utf-8")
        tmp.replace(path)
    return len(pending)
