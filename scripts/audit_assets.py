"""Validate the published asset graph; used after generating the profile."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from generate_readme import ROOT, PALETTES, render

def audit_svg(text):
    if len(text.encode("utf-8")) > 256_000:
        raise ValueError("Dynamic SVG exceeds size budget")
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet",text,re.I):
        raise ValueError("External or entity declarations forbidden")
    root = ET.fromstring(text)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Expected SVG root")
    ids = [el.get("id") for el in root.iter() if el.get("id")]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate SVG IDs")
    if re.search(r"\{\{[A-Z0-9_]+\}\}|##[0-9a-fA-F]{3,8}",text):
        raise ValueError("Unresolved token or invalid color")
    for raw in re.findall(r"url\s*\(([^)]*)\)",text,re.I):
        ref=raw.strip().strip("\"'")
        if not ref.startswith("#") or ref[1:] not in ids:
            raise ValueError(f"Unsafe or unresolved SVG reference {ref}")
    if re.search(r"@import\b",text,re.I):
        raise ValueError("External CSS import forbidden")
    for el in root.iter():
        if el.tag.split("}")[-1] in ("script","foreignObject","image","iframe","a","animate","set","animateTransform","animateMotion","mpath"):
            raise ValueError("Unsupported active SVG content")
        for attr in el.attrib:
            name=attr.split("}")[-1].lower()
            if name.startswith("on"):
                raise ValueError(f"Event handler {attr}")
            if name in ("href","src") and (not el.attrib[attr].startswith("#") or el.attrib[attr][1:] not in ids):
                raise ValueError(f"Unsafe SVG link {attr}")
    return root

def audit_assets(root=ROOT):
    count=0
    for season in PALETTES:
        render(season,root)
        for path in (root/"assets"/"seasons"/season).glob("*.svg"):
            # Legacy artwork is parsed too; stricter checks apply to active dynamic scene assets.
            if path.name in {"header-living.svg","calendar-living.svg","footer-dynamic.svg","observatory.svg"}:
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
