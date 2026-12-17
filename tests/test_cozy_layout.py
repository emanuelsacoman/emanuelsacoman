import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from living_studio import render_studio, PALETTES
from audit_assets import audit_svg
from sky_conditions import Weather
from solar_conditions import solar_day
from easter_eggs import CHANCES

class CozyLayoutTest(unittest.TestCase):
    def test_all_seasons_keep_effects_and_layering(self):
        now=solar_day(datetime(2027,8,15).date()).noon
        for season in PALETTES:
            for temp in (10,23,30):
                with self.subTest(season=season,temp=temp):
                    w=Weather(now,temp,61,90,20,90,40,99,temp-.1)
                    with patch("easter_eggs.daily_eggs",return_value=frozenset(CHANCES)):
                        svg=render_studio(season,now,weather=w)["header-living.svg"]
                    root=audit_svg(svg)
                    elements=list(root.iter())
                    ids={el.get("id"):el for el in elements if el.get("id")}
                    for name in ("cozy-desk-surface","cozy-desk-mat","cozy-lamp-pool","cozy-lamp-beam","workstation","workstation-keyboard","desk-plant","glass-condensation","weather-rain","solar-shadows"):
                        self.assertIn(name,ids)
                    self.assertEqual(root.get("viewBox"),"0 0 900 300")
                    pot=ids["cozy-flower-pot"]
                    self.assertEqual(pot.get("transform"),"translate(480 239)")
                    self.assertTrue(any(el.get("d")=="M-18-3H18L14 21H-14Z" for el in pot))
                    # Pot bottom is on the tabletop, before the front lip.
                    self.assertEqual(239+21,260)
                    self.assertLess(260,284)
                    window=ids["studio-window"]
                    self.assertEqual(window.get("viewBox"),"0 0 320 190")
                    self.assertEqual(window.get("height"),"216")
                    self.assertEqual(ids["workstation"].get("transform"),"translate(35 146) scale(1.2 1.38)")
                    self.assertIn("studio-shelf",ids)
                    top=ids["top-shelf-plant"]
                    self.assertEqual(top.get("transform"),"translate(427 41)")
                    self.assertIn(top,list(ids["studio-shelf"].iter()))
                    self.assertEqual({i for i in ids if i.startswith("seasonal-top-plant-")},{"seasonal-top-plant-"+season})
                    self.assertIn(ids["seasonal-top-plant-"+season],list(top.iter()))
                    self.assertIn("seasonal-shelf-ornament",ids)
                    self.assertEqual({i for i in ids if i.startswith("seasonal-plant-")},{"seasonal-plant-"+season})
                    self.assertIn(ids["seasonal-plant-"+season],list(ids["desk-plant"].iter()))
                    self.assertIn("studio-lamp",ids)
                    self.assertEqual("room-fan" in ids,temp>=28)
                    self.assertLess(elements.index(ids["cozy-desk-mat"]),elements.index(ids["workstation"]))
                    self.assertLess(elements.index(ids["cozy-lamp-pool"]),elements.index(ids["workstation"]))
                    self.assertEqual("room-fan" in ids,temp>=28)
                    self.assertEqual("room-heater" in ids,temp<=15)
                    self.assertIn('class="clock-hour"',svg)
                    self.assertIn('id="ws-scene-',svg)
                    self.assertNotIn('id="sky-status"',svg)
                    self.assertNotIn("Sync ",svg)
