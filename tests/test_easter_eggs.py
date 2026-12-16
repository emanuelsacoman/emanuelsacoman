import sys
import unittest
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import Counter
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from easter_eggs import CHANCES, daily_eggs, eligible_eggs, egg_art
from living_studio import PALETTES, render_studio
from solar_conditions import solar_day
from sky_conditions import Weather, ZONE

class EasterEggTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2027,1,1,3,tzinfo=timezone.utc)

    def test_stable_local_day_and_frequency(self):
        self.assertEqual(daily_eggs(self.now),daily_eggs(self.now.astimezone(ZONE)))
        counts=Counter()
        for i in range(10000):
            now=self.now+timedelta(days=i)
            a=daily_eggs(now)
            self.assertEqual(a,daily_eggs(now+timedelta(hours=23,minutes=59)))
            self.assertEqual(a,daily_eggs(now))
            self.assertTrue(a<=CHANCES.keys())
            counts.update(a)
        for name,threshold in CHANCES.items():
            self.assertLess(abs(counts[name]-threshold),max(25,threshold*.25))
        with self.assertRaises(ValueError):
            daily_eggs(self.now.replace(tzinfo=None))

    def test_gating(self):
        with patch("easter_eggs.daily_eggs",return_value=frozenset(CHANCES)):
            clear=Weather(self.now,23,0,10)
            rain=Weather(self.now,23,61,85)
            overcast=Weather(self.now,23,3,100)
            self.assertEqual(eligible_eggs(self.now,"Daylight",clear),{"butterfly","robot","ladybug","airplane","balloon","dragon"})
            self.assertEqual(eligible_eggs(self.now,"Night",clear),{"meteor","robot","ufo","ladybug","ghost","owl","portal"})
            self.assertEqual(eligible_eggs(self.now,"Night",rain),{"robot","ladybug","ghost"})
            self.assertEqual(eligible_eggs(self.now,"Night",overcast),{"robot","ladybug","ghost"})
            self.assertEqual(eligible_eggs(self.now,"Civil dusk",clear),{"robot","ladybug"})
            self.assertEqual(eligible_eggs(self.now,"Night",None),{"meteor","robot","ufo","ladybug","ghost","owl","portal"})

    def test_render_and_clipping_all_seasons(self):
        noon=solar_day(self.now.astimezone(ZONE).date()).noon
        with patch("easter_eggs.daily_eggs",return_value=frozenset(CHANCES)):
            for season in PALETTES:
                for now,expected in ((noon,{"butterfly","robot","ladybug","airplane","balloon","dragon"}),(self.now,{"meteor","robot","ufo","ladybug","ghost","owl","portal"})):
                    with self.subTest(season=season,now=now):
                        svg=render_studio(season,now,weather=Weather(now,23,0,10))["header-living.svg"]
                        root=ET.fromstring(svg)
                        outdoor=next(el for el in root.iter() if el.get("id")=="outdoor-scene")
                        outdoor_ids={el.get("id") for el in outdoor.iter()}
                        all_ids={el.get("id") for el in root.iter()}
                        for name in CHANCES:
                            self.assertEqual("easter-"+name in all_ids,name in expected)
                            self.assertEqual("easter-"+name in outdoor_ids,name in expected and name in ("meteor","ufo","airplane","balloon","dragon","owl","portal"))
                        self.assertNotIn("easter-rainbow",all_ids)
                        self.assertNotIn("easter-cat",all_ids)
                        self.assertIn("prefers-reduced-motion",svg)
                        self.assertIn("Software Engineer",svg)
                        self.assertNotIn("{{",svg)
        with patch("easter_eggs.daily_eggs",return_value=frozenset()):
            self.assertEqual(egg_art(self.now,"Night",None,"FFFFFF"),("",""))
