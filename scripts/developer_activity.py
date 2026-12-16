"""Public-only developer activity. Never publish tokens or private repository data."""
from collections import Counter
from datetime import datetime, timezone, date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from html import escape
import json
import os
import re
from sky_conditions import ZONE

ROOT = Path(__file__).resolve().parents[1]
OWNER = "emanuelsacoman"
PROFILE = OWNER + "/" + OWNER
SNAPSHOT = ROOT / "assets" / "developer-snapshot.json"
API = "https://api.github.com"
NAME = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")

def request_json(path, params=None):
    url=API+path+("?" + urlencode(params) if params else "")
    headers={"Accept":"application/vnd.github+json","User-Agent":"LofiSeasons-Public-Activity"}
    token=os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"]="Bearer "+token
    try:
        with urlopen(Request(url,headers=headers),timeout=12) as r:
            return json.loads(r.read(4_000_000))
    except HTTPError as exc:
        if not token or exc.code not in (401,403,404,429):
            raise
        # A scoped installation token may not permit this public endpoint.
        headers.pop("Authorization",None)
        with urlopen(Request(url,headers=headers),timeout=12) as r:
            return json.loads(r.read(4_000_000))

def parse_instant(value):
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Missing offset")
    return dt.astimezone(timezone.utc)

def public_repositories():
    rows=[]
    for page in range(1,11):
        batch=request_json("/users/"+OWNER+"/repos",{"type":"owner","per_page":100,"page":page})
        if not isinstance(batch,list):
            raise ValueError("Repository list unavailable")
        for r in batch:
            name=r.get("name")
            if (r.get("private") is not False or r.get("fork") is not False or
                r.get("owner",{}).get("login","").lower()!=OWNER or
                not isinstance(name,str) or not NAME.fullmatch(name) or
                name.lower()==OWNER):
                continue
            created=parse_instant(r["created_at"]).date().isoformat()
            stars=r.get("stargazers_count")
            if type(stars) is not int or stars<0:
                raise ValueError("Invalid stars")
            lang=r.get("language")
            lang=lang[:28] if isinstance(lang,str) else None
            rows.append({"name":name,"created":created,"stars":stars,"language":lang})
        if len(batch)<100:
            return sorted(rows,key=lambda r:r["name"].lower())
    raise ValueError("Repository pagination limit exceeded")

def public_commits(now):
    year=now.astimezone(ZONE).year
    # GitHub Search counts indexed commits, not the entire contribution graph.
    query=f"author:{OWNER} is:public -repo:{PROFILE} author-date:{year}-01-01..{year}-12-31"
    data=request_json("/search/commits",{"q":query,"sort":"author-date","order":"desc","per_page":20})
    if data.get("incomplete_results") is not False:
        raise ValueError("Incomplete commit index")
    total=data.get("total_count")
    if type(total) is not int or total<0 or not isinstance(data.get("items"),list):
        raise ValueError("Invalid commit result")
    latest=None
    for item in data["items"]:
        repo=item.get("repository",{})
        full=repo.get("full_name","")
        author=item.get("author") or {}
        sha=item.get("sha","")
        if (repo.get("private") is not False or full.lower()==PROFILE or
            not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",full) or
            author.get("login","").lower()!=OWNER or not re.fullmatch(r"[0-9a-f]{40}",sha)):
            continue
        authored=parse_instant(item["commit"]["author"]["date"])
        if authored>now+timedelta(minutes=15):
            continue
        latest={"repo":full,"sha":sha[:7],"date":authored.isoformat()}
        break
    return total,latest

def load_snapshot(now,path=SNAPSHOT):
    try:
        data=json.loads(path.read_text(encoding="utf-8"))
        stamp=parse_instant(data["fetched_at"])
        age=now-stamp
        if not timedelta(0)<=age<=timedelta(hours=24) or data.get("year")!=now.astimezone(ZONE).year:
            return None
        if not isinstance(data.get("repos"),list):
            return None
        return data
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        return None

def refresh_activity(now,path=SNAPSHOT):
    prior=load_snapshot(now,path)
    if prior and now-parse_instant(prior["fetched_at"])<timedelta(hours=6):
        return prior
    try:
        repos=public_repositories()
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
        print("Public repository data unavailable:",type(exc).__name__)
        return prior
    try:
        commits,latest=public_commits(now)
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
        print("Public commit index unavailable:",type(exc).__name__)
        commits,latest=None,None
    data={"fetched_at":now.astimezone(timezone.utc).isoformat(),"year":now.astimezone(ZONE).year,
          "repos":repos,"commits":commits,"latest":latest}
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    tmp.replace(path)
    print(f"Public developer data: {len(repos)} repositories; indexed commits: {commits if commits is not None else 'unavailable'}")
    return data

def anniversaries(repos,now):
    today=now.astimezone(ZONE).date()
    events=[]
    for repo in repos:
        created=date.fromisoformat(repo["created"])
        for year in (today.year,today.year+1):
            if year<=created.year:
                continue
            # Feb 29 anniversaries use Feb 28 in non-leap years.
            try:
                event=created.replace(year=year)
            except ValueError:
                event=date(year,2,28)
            if event>=today:
                events.append((event,repo["name"],year-created.year))
                break
    return sorted(events,key=lambda x:(x[0],x[1].lower()))

def short(value,n):
    value=str(value)
    return escape(value if len(value)<=n else value[:n-1]+"…",quote=True)

def plant_growth(data):
    count=data.get("commits") if data else None
    return .85 if count is None else .48+.52*min(1,count/1000)

def monitor_art(data,palette):
    if not data or not data.get("latest"):
        return ""
    latest=data["latest"]
    accent="#"+palette["icon"]
    return ('<g id="public-commit-monitor"><rect x="6" y="6" width="174" height="44" rx="2" fill="#131E26"/>'
            f'<g font-family="monospace" font-size="8" fill="#{palette["text"]}">'
            f'<text x="15" y="18" fill="{accent}">Latest public commit</text>'
            f'<text x="15" y="29">{short(latest["repo"].split("/")[-1],28)}</text>'
            f'<text x="15" y="40">{short(latest["sha"],7)} · {parse_instant(latest["date"]).astimezone(ZONE):%d %b %Y}</text>'
            '</g></g>')

def developer_card(palette,now,data=None):
    bg,wall,accent,fg,border=("#"+palette[k] for k in ("bg1","bg2","icon","text","border"))
    repos=data["repos"] if data else []
    commits=data.get("commits") if data else None
    stars=sum(r["stars"] for r in repos) if data else None
    langs=Counter(r["language"] for r in repos if r["language"])
    events=anniversaries(repos,now)
    stamp=parse_instant(data["fetched_at"]).astimezone(ZONE).strftime("%d %b %H:%M BRT") if data else "Data unavailable"
    stale=" · cached" if data and now-parse_instant(data["fetched_at"])>=timedelta(hours=6) else ""
    # Stable readable labels. Missing metrics are never represented as zero.
    fmt=lambda v: "—" if v is None else f"{v:,}"
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="174" viewBox="0 0 900 174" role="img" aria-label="Living Developer public GitHub activity">',
           f'<rect x="1" y="1" width="898" height="172" rx="10" fill="{bg}" stroke="{border}"/>',
           f'<rect x="12" y="12" width="876" height="150" rx="7" fill="{wall}" opacity=".55"/>',
           f'<g font-family="system-ui,sans-serif" fill="{fg}"><text x="24" y="30" font-family="Georgia,serif" font-size="18" font-weight="bold">Living Developer</text><text x="876" y="28" text-anchor="end" font-size="10">Public GitHub · {stamp}{stale}</text>',
           f'<text x="24" y="48" font-size="10" fill="{accent}">Indexed public commits · {now.astimezone(ZONE).year} · profile automation excluded</text>',
           f'<text x="24" y="74" font-size="23" font-weight="bold">{fmt(commits)}</text><text x="24" y="89" font-size="10">Commits this year</text>',
           f'<text x="190" y="74" font-size="23" font-weight="bold">{fmt(len(repos) if data else None)}</text><text x="190" y="89" font-size="10">Public projects</text>',
           f'<text x="340" y="74" font-size="23" font-weight="bold">{fmt(stars)}</text><text x="340" y="89" font-size="10">Project stars</text>',
           f'<text x="515" y="48" font-size="11" fill="{accent}">Achievement shelf</text>']
    for i,(label,value,threshold) in enumerate((("100",commits,100),("500",commits,500),("1k",commits,1000),("100 ★",stars,100))):
        x=539+i*62
        unlocked=value is not None and value>=threshold
        color=accent if unlocked else "#78858A"
        parts.append(f'<g id="developer-award-{i}" opacity="{1 if unlocked else .48}"><path d="M{x-9} 55H{x+9}V64Q{x+9} 72 {x} 74Q{x-9} 72 {x-9} 64Z" fill="{color}"/><path d="M{x-9} 57H{x-15}Q{x-15} 66 {x-8} 67M{x+9} 57H{x+15}Q{x+15} 66 {x+8} 67M{x} 74V80M{x-6} 80H{x+6}" fill="none" stroke="{color}" stroke-width="2"/><text x="{x}" y="94" text-anchor="middle" font-size="10">{label}</text></g>')
    parts.append(f'<path d="M24 101H876" stroke="{border}" opacity=".5"/><text x="24" y="119" font-size="10" fill="{accent}">Language bookshelf · primary language per public project</text>')
    if langs:
        for i,(lang,count) in enumerate(sorted(langs.items(),key=lambda x:(-x[1],x[0]))[:4]):
            x=24+i*116
            parts.append(f'<rect x="{x}" y="128" width="8" height="23" rx="1" fill="{accent}" opacity="{1-i*.15:.2f}"/><text x="{x+13}" y="139" font-size="10">{short(lang,13)}</text><text x="{x+13}" y="151" font-size="9">{count} repos</text>')
    else:
        parts.append('<text x="24" y="140" font-size="11">Language data unavailable</text>')
    if events:
        event,name,age=events[0]
        today=now.astimezone(ZONE).date()
        label=f"Today · {age} yr" if event==today else f"{event:%d %b} · {age} yr"
        parts.append(f'<text x="515" y="119" font-size="10" fill="{accent}">{"Project birthday!" if event==today else "Next project anniversary"}</text><text x="515" y="136" font-size="11" font-weight="bold">{short(name,30)}</text><text x="515" y="151" font-size="10">{label}</text>')
    else:
        parts.append(f'<text x="515" y="129" font-size="10">Project calendar unavailable</text>')
    # Decorative turntable; does not assert Spotify playback.
    parts.append(f'<g id="developer-turntable" transform="translate(799 113)"><rect width="70" height="39" rx="4" fill="{bg}" stroke="{border}"/><circle cx="25" cy="19" r="15" fill="#18232C" stroke="{accent}"/><circle cx="25" cy="19" r="10" fill="none" stroke="{accent}" opacity=".5"/><circle cx="25" cy="19" r="4" fill="{accent}"/><path d="M60 7L48 12L42 25" stroke="{fg}" fill="none" stroke-width="2"/><circle cx="60" cy="7" r="3" fill="{accent}"/></g></g></svg>')
    return "".join(parts)
