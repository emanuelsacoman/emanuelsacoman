"""Render the profile from a single template without changing its content."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTES = json.loads((ROOT / "scripts/palettes.json").read_text(encoding="utf-8"))
TOKEN = re.compile(r"\{\{([A-Z0-9]+)\}\}")
ASSET = re.compile(r'src="\./(assets/seasons/[^"]+)"')

def render(season: str, root: Path = ROOT) -> str:
    if season not in PALETTES:
        raise ValueError(f"Invalid season: {season}")
    template = (root / "templates/README.template.md").read_text(encoding="utf-8")
    values = {k.upper(): v for k, v in PALETTES[season].items() if isinstance(v, str)}
    values["SEASON"] = season
    content = TOKEN.sub(lambda m: values[m.group(1)], template)
    if "{{" in content or "}}" in content:
        raise ValueError("Unresolved template token")
    assets = ASSET.findall(content)
    if len(assets) != 21 or len(set(assets)) != 21:
        raise ValueError("Expected 21 distinct seasonal assets")
    for asset in assets:
        if not asset.startswith(f"assets/seasons/{season}/") or ".." in Path(asset).parts:
            raise ValueError("Unexpected seasonal asset path")
        path = root / asset
        if not path.is_file():
            raise FileNotFoundError(path)
        ET.parse(path)
    return content

def write_readme(season: str, root: Path = ROOT) -> bool:
    content = render(season, root)
    target = root / "README.md"
    if target.exists() and target.read_text(encoding="utf-8") == content:
        return False
    temporary = root / ".README.season.tmp"
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(target)
    return True
