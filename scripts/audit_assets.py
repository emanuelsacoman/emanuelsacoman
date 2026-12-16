"""Validate the published asset graph; used after generating the profile."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from generate_readme import ROOT, PALETTES, render

def audit_svg(text):
    root = ET.fromstring(text)
    ids = [el.get("id") for el in root.iter() if el.get("id")]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate SVG IDs")
    if re.search(r"\{\{[A-Z0-9_]+\}\}|##[0-9a-fA-F]{3,8}",text):
        raise ValueError("Unresolved token or invalid color")
    for ref in re.findall(r"url\(#([^)]+)\)",text):
        if ref not in ids:
            raise ValueError(f"Unresolved SVG reference {ref}")
    for el in root.iter():
        if el.tag.split("}")[-1] in ("script","foreignObject"):
            raise ValueError("Unsupported active SVG content")
        for attr in el.attrib:
            if attr.lower().startswith("on"):
                raise ValueError(f"Event handler {attr}")
    return root

def audit_assets(root=ROOT):
    count=0
    for season in PALETTES:
        render(season,root)
        for path in (root/"assets"/"seasons"/season).glob("*.svg"):
            # Legacy artwork is parsed too; stricter checks apply to active dynamic scene assets.
            if path.name in {"header-living.svg","calendar-living.svg","footer-dynamic.svg","developer-living.svg"}:
                audit_svg(path.read_text(encoding="utf-8"))
            else:
                ET.parse(path)
            count+=1
    readme=(root/"README.md").read_text(encoding="utf-8")
    if not any(readme==render(season,root) for season in PALETTES):
        raise ValueError("Published README differs from generated template")
    print(f"Asset audit passed: {count} SVGs, four README themes, published README matches template")
    return count

if __name__=="__main__":
    audit_assets()
