import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from dataclasses import replace
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from sky_conditions import Weather
from living_studio import PALETTES, render_studio
from solar_conditions import solar_day
from workstation import scene_order
from performance import optimize_snake, SNAKE_MARKER, COMPACT_CSS
from audit_assets import audit_svg
from easter_eggs import CHANCES

def count_class(root, name):
    return sum(name in (e.get("class") or "").split() for e in root.iter())

class PerformanceTest(unittest.TestCase):
    def test_full_weather_budget_all_themes(self):
        day=solar_day(datetime(2026,12,17).date())
        for now in (day.noon,day.dusk):
            for season in PALETTES:
                for code in (0,61,95,73):
                    w=Weather(now,30,code,85,25,90,40,99,29.9,precipitation=10)
                    with patch("easter_eggs.daily_eggs",return_value=frozenset(CHANCES)):
                        svg=render_studio(season,now,weather=w)["header-living.svg"]
                    root=audit_svg(svg)
                    self.assertLessEqual(count_class(root,"weather-rain-layer"),4)
                    self.assertLessEqual(count_class(root,"weather-snow-layer"),4)
                    self.assertLessEqual(count_class(root,"glass-drop"),4)
                    self.assertEqual(count_class(root,"ws-key"),2)
                    self.assertEqual(count_class(root,"ws-eq"),4)
                    self.assertLessEqual(len(list(root.iter())),900)
                    self.assertLess(len(svg.encode()),95000)
                    self.assertIn(COMPACT_CSS,svg)
                    ids={e.get("id") for e in root.iter()}
                    self.assertTrue({"ws-scene-"+n for n in scene_order(now)}<=ids)
                    if code in (61,95):
                        self.assertGreater(count_class(root,"weather-rain"),50)
                        self.assertEqual(count_class(root,"weather-rain-layer"),4)
                    if code==73:
                        self.assertEqual(count_class(root,"weather-snow"),38)
                        self.assertEqual(count_class(root,"weather-snow-layer"),4)
    def test_snake_idempotence_and_preserves_data(self):
        for season in PALETTES:
            old=(ROOT/"assets"/"seasons"/season/"snake.svg").read_text()
            new=optimize_snake(old)
            self.assertEqual(optimize_snake(new),new)
            self.assertIn(SNAKE_MARKER,new)
            a,b=ET.fromstring(old),ET.fromstring(new)
            self.assertEqual([e.attrib for e in a.iter()],[e.attrib for e in b.iter()])
            self.assertEqual(new.count("@keyframes"),old.count("@keyframes"))
            self.assertIn("(prefers-reduced-motion:reduce)",new)
    def test_visibility_and_holiday_fallback(self):
        now=datetime(2026,12,25,15,tzinfo=timezone.utc)
        for season in PALETTES:
            svg=render_studio(season,now)["header-living.svg"]
            root=audit_svg(svg)
            self.assertEqual(count_class(root,"ws-first"),1)
            self.assertIn("visibility:visible",svg)
            self.assertIn("ws-scene-christmas",svg)
