import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from living_studio import render_studio, PALETTES
from audit_assets import audit_svg
from workstation import workstation, CSS

class WorkstationTest(unittest.TestCase):
    def test_editor_all_seasons(self):
        for season,p in PALETTES.items():
            svg=render_studio(season,datetime(2026,12,16,15,tzinfo=timezone.utc))["header-living.svg"]
            root=audit_svg(svg)
            ids={e.get("id") for e in root.iter()}
            self.assertTrue({"workstation","workstation-keyboard","workstation-mouse","desk-plant"}<=ids)
            self.assertNotIn("public-commit-monitor",ids)
            self.assertIn("EvS Studio",svg)
            self.assertIn("class=\"ws-code-a\"",svg)
            self.assertIn("class=\"ws-code-b\"",svg)
            self.assertIn("prefers-reduced-motion",CSS)
            self.assertIn("#"+p["icon"],workstation(p))
    def test_programmer_screen(self):
        for season in PALETTES:
            svg=render_studio(season,datetime(2027,9,13,15,tzinfo=timezone.utc))["header-living.svg"]
            self.assertIn("holiday-programmer",svg)
            self.assertIn("ws-holiday-code",svg)
            self.assertNotIn('class="ws-code-a"',svg)
            self.assertIn("day 256",svg)
            audit_svg(svg)
