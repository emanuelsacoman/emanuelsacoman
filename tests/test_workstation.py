import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from living_studio import render_studio, PALETTES
from audit_assets import audit_svg
from workstation import workstation, CSS, scene_order, scene_art, HOLIDAYS, PROJECTS, RARE

class WorkstationTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,16,15,tzinfo=timezone.utc)
    def test_editor_all_seasons(self):
        for season,p in PALETTES.items():
            svg=render_studio(season,self.now)["header-living.svg"]
            root=audit_svg(svg)
            ids={e.get("id") for e in root.iter()}
            self.assertTrue({"workstation","workstation-keyboard","workstation-mouse","desk-plant"}<=ids)
            self.assertNotIn("public-commit-monitor",ids)
            for name in scene_order(self.now):
                self.assertIn("ws-scene-"+name,ids)
            self.assertEqual(sum("ws-first" in (el.get("class") or "").split() for el in root.iter()),1)
            self.assertIn("EvS Studio",svg)
            self.assertIn("prefers-reduced-motion",CSS)
            self.assertIn("#"+p["icon"],workstation(p,self.now))
    def test_all_holiday_screens(self):
        for month,day,name in ((9,13,"programmer"),(10,1,"coffee"),(10,31,"halloween"),(11,3,"birthday"),(12,25,"christmas"),(1,1,"new-year")):
            for season in PALETTES:
                svg=render_studio(season,datetime(2027,month,day,15,tzinfo=timezone.utc))["header-living.svg"]
                root=audit_svg(svg)
                ids={e.get("id") for e in root.iter()}
                self.assertIn("holiday-"+name,ids)
                self.assertEqual({i for i in ids if i and i.startswith("ws-scene-")},{"ws-scene-"+name})
                self.assertIn(HOLIDAYS[name][1],svg)
    def test_daily_selection_and_rotation(self):
        rare=0
        for i in range(1000):
            now=self.now+timedelta(days=i)
            order=scene_order(now)
            self.assertEqual(len(set(order)),10)
            self.assertTrue(set(PROJECTS)|{"lofi-radio","quote-a","quote-b"}<=set(order))
            self.assertEqual(set(order),set(scene_order(now+timedelta(minutes=15))))
            self.assertNotEqual(order,scene_order(now+timedelta(minutes=15)))
            rare+=bool(set(order)&set(RARE))
        self.assertTrue(65<=rare<=135)
    def test_all_scenes_xml(self):
        for name in (*PROJECTS,"lofi-radio","terminal","quote-a","quote-b",*RARE,*HOLIDAYS):
            body=scene_art(name,self.now,"#A8C69F","#FFF4E6")
            audit_svg('<svg xmlns="http://www.w3.org/2000/svg">'+body+'</svg>')
        for _,_,_,lines in PROJECTS.values():
            self.assertTrue(all(len(line)<=29 for line in lines))
