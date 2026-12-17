"""Headless Chrome smoke test of SVG documents in two viewport sizes.
No network and no extra dependencies. This is not a phone FPS benchmark.
"""
import json
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from html import escape
from living_studio import render_studio
from sky_conditions import Weather
from generate_readme import ROOT
from performance import optimize_snake

HTML="""<!doctype html><meta charset="utf-8">
<body><pre id="result">PENDING</pre>
<script>
const frames=[];
const images=[];
function frame(name,src,width,height) {
  const f=document.createElement("iframe");
  f.width=width; f.height=height;
  document.body.append(f);
  const ready=new Promise((resolve,reject)=>{
    f.onload=()=>resolve([name,f]);
    f.onerror=()=>reject(Error("frame load "+name));
  });
  f.src=src; frames.push(ready);
  const img=document.createElement("img");
  img.width=width;img.height=height;
  document.body.append(img);
  images.push(new Promise((resolve,reject)=>{
    img.onload=()=>resolve(img.naturalWidth>0 && img.naturalHeight>0);
    img.onerror=()=>reject(Error("img load "+name));
    img.src=src;
  }));
}
frame("wide","header.svg",900,300);
frame("compact","header.svg",390,130);
frame("snakeWide","snake.svg",880,192);
frame("snakeCompact","snake.svg",390,85);
Promise.all([Promise.all(frames),Promise.all(images)]).then(([pairs,loaded])=>{
  const out={loaded};
  for(const [name,f] of pairs) {
    const d=f.contentDocument,w=f.contentWindow;
    const css=(selector,prop)=>w.getComputedStyle(d.querySelector(selector))[prop];
    const info={narrow:w.matchMedia("(max-width:600px)").matches,
                animations:d.getAnimations().length};
    if(name.startsWith("snake")) {
      info.cellAnimation=css(".c","animationName");
      info.snakeDisplay=css(".s","display");
      info.cells=d.querySelectorAll(".c").length;
    } else {
      info.keys=css(".ws-key","animationName");
      info.equalizer=css(".ws-eq","animationName");
      info.rain=css(".weather-rain-layer","animationName");
      info.drop=css(".weather-rain","animationName");
      info.layers=d.querySelectorAll(".weather-rain-layer").length;
      info.scenes=d.querySelectorAll(".ws-scene").length;
      const anim=d.getAnimations().filter(a=>a.animationName && a.animationName.startsWith("ws-slot-"));
      for(const a of anim){a.pause();a.currentTime=0;}
      const visible=()=>[...d.querySelectorAll(".ws-scene")].filter(e=>w.getComputedStyle(e).visibility==="visible" && Number(w.getComputedStyle(e).opacity)>.5).map(e=>e.id);
      info.first=visible();
      for(const a of anim){a.currentTime=8500;}
      info.second=visible();
    }
    out[name]=info;
  }
  document.getElementById("result").textContent=JSON.stringify(out);
}).catch(e=>document.getElementById("result").textContent="ERROR "+e);
</script></body>"""

def main():
    chrome=shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise RuntimeError("Chrome is required for the push-only SVG smoke test")
    now=datetime(2026,12,17,15,tzinfo=timezone.utc)
    weather=Weather(now,26,95,95,25,90,40,99,25.9,precipitation=5)
    svg=render_studio("spring",now,weather=weather)["header-living.svg"]
    snake=optimize_snake((ROOT/"assets/seasons/spring/snake.svg").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        (root/"header.svg").write_text(svg,encoding="utf-8")
        (root/"snake.svg").write_text(snake,encoding="utf-8")
        (root/"index.html").write_text(HTML,encoding="utf-8")
        result=subprocess.run([chrome,"--headless","--no-sandbox","--disable-dev-shm-usage",
              "--allow-file-access-from-files","--disable-background-networking","--disable-sync",
              "--no-first-run","--user-data-dir="+str(root/"chrome"),"--window-size=1200,1200",
              "--virtual-time-budget=6000","--dump-dom",(root/"index.html").as_uri()],
              capture_output=True,text=True,timeout=45,check=True)
        import re
        from html import unescape
        match=re.search(r'<pre id="result">(.*?)</pre>',result.stdout,re.S)
        if not match:
            raise RuntimeError("Missing browser result")
        data=json.loads(unescape(match.group(1)))
    print("Browser SVG smoke:",json.dumps(data,sort_keys=True))
    assert all(data["loaded"])
    wide,compact=data["wide"],data["compact"]
    assert not wide["narrow"] and compact["narrow"]
    assert wide["keys"]=="ws-key" and compact["keys"]=="none"
    assert wide["equalizer"]=="ws-eq" and compact["equalizer"]=="none"
    assert wide["rain"]==compact["rain"]=="wind-rain-layer"
    assert wide["drop"]==compact["drop"]=="none"
    assert wide["layers"]==compact["layers"]==4
    assert wide["scenes"]==compact["scenes"]==10
    for v in (wide,compact):
        assert len(v["first"])==len(v["second"])==1 and v["first"]!=v["second"]
    assert compact["animations"]<wide["animations"]
    a,b=data["snakeWide"],data["snakeCompact"]
    assert not a["narrow"] and b["narrow"] and a["cells"]==b["cells"]>0
    assert a["snakeDisplay"]!="none" and b["snakeDisplay"]=="none"
    assert b["animations"]<a["animations"]
    print("Browser adaptive SVG smoke passed")

if __name__=="__main__":
    main()
