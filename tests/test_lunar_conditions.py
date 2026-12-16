import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
import math
import xml.etree.ElementTree as ET
import ephem

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from lunar_conditions import lunar_sky, LunarSky, moon_window_position, lunar_events_label
from solar_conditions import observer_at, solar_state
from living_studio import render_studio, PALETTES
from sky_conditions import ZONE, moon_phase, moon_svg, Weather

class LunarConditionsTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,16,4,tzinfo=timezone.utc)

    def test_position_matches_ephem_and_timezone(self):
        for hour in range(0,48,3):
            now=self.now+timedelta(hours=hour)
            sky=lunar_sky(now)
            moon=ephem.Moon(observer_at(now))
            self.assertAlmostEqual(sky.altitude,math.degrees(float(moon.alt)),places=6)
            self.assertAlmostEqual(sky.azimuth,math.degrees(float(moon.az))%360,places=6)
            self.assertEqual(sky,lunar_sky(now.astimezone(ZONE)))
            self.assertGreater(sky.next_rise,now)
            self.assertGreater(sky.next_set,now)
        with self.assertRaises(ValueError):
            lunar_sky(self.now.replace(tzinfo=None))

    def test_horizon_crossings(self):
        sky=lunar_sky(self.now)
        delta=timedelta(minutes=5)
        self.assertFalse(lunar_sky(sky.next_rise-delta).above_horizon)
        self.assertTrue(lunar_sky(sky.next_rise+delta).above_horizon)
        self.assertTrue(lunar_sky(sky.next_set-delta).above_horizon)
        self.assertFalse(lunar_sky(sky.next_set+delta).above_horizon)
        self.assertIn(sky.next_rise.strftime("%d %b %H:%M"),lunar_events_label(sky))
        self.assertIn(sky.next_set.strftime("%d %b %H:%M"),lunar_events_label(sky))

    def test_projection(self):
        def pos(alt,az):
            return moon_window_position(LunarSky(alt,az,self.now,self.now))
        self.assertGreater(pos(10,90)[0],pos(10,270)[0])
        self.assertLess(pos(80,90)[1],pos(10,90)[1])
        self.assertEqual(pos(90,0),pos(90,180))
        for alt in (0,30,60,90):
            for az in range(0,360,15):
                x,y=pos(alt,az)
                self.assertTrue(32<=x<=288 and 24<=y<=87)

    def test_all_seasons_and_daylight_moon(self):
        examples={}
        for h in range(24*8):
            now=self.now+timedelta(hours=h)
            sky=lunar_sky(now)
            key=(solar_state(now)=="Daylight",sky.above_horizon)
            examples.setdefault(key,now)
            if len(examples)==4:
                break
        self.assertEqual(len(examples),4)
        for season in PALETTES:
            for (daylight,visible),now in examples.items():
                sky=lunar_sky(now)
                assets=render_studio(season,now,weather=Weather(now,23,61,85,20,90,30))
                root=ET.fromstring(assets["header-living.svg"])
                exterior=next(el for el in root.iter() if el.get("id")=="outdoor-scene")
                moons=[el for el in exterior.iter() if el.get("id")=="moon"]
                self.assertEqual(len(moons),int(visible))
                if visible:
                    x,y=moon_window_position(sky)
                    self.assertEqual(moons[0].get("transform"),f"translate({x:g} {y:g}) scale(.82)")
                    self.assertEqual(float(moons[0].get("opacity")),.55 if daylight else 1)
                calendar=assets["calendar-living.svg"]
                self.assertIn(f"Alt {sky.altitude:.0f}°",calendar)
                self.assertIn(f"Az {sky.azimuth:.0f}°",calendar)
                self.assertIn(lunar_events_label(sky),calendar)
                self.assertIn('id="weather-rain"',assets["header-living.svg"])
                self.assertNotIn("Wind 20",assets["header-living.svg"])
                self.assertNotIn("Moon ·",assets["header-living.svg"])
                ET.fromstring(calendar)
