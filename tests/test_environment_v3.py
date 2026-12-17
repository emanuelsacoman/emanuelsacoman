import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from sky_conditions import Weather, parse_weather, recent_wetness, weather_overlay
from sky_observatory import sky_objects, night_sky_art, meteor_season, eclipse_geometry, upcoming_phases
from environment_art import exterior_art, light_art, barometer_art
from room_environment import thermal_mode
from solar_conditions import solar_day
from living_studio import render_studio, PALETTES
from audit_assets import audit_svg

class EnvironmentV3Test(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,16,4,tzinfo=timezone.utc)
    def test_history_excludes_future_and_decays(self):
        h={"hourly":{"time":["2026-12-16T02:00","2026-12-16T05:00"],"precipitation":[4,100]}}
        a=recent_wetness(h,self.now)
        self.assertGreater(a,0)
        self.assertLess(a,1)
        self.assertLess(recent_wetness({"hourly":{"time":["2026-12-16T02:00"],"precipitation":[4]}},self.now+timedelta(hours=3)),a)
        self.assertIsNone(recent_wetness({},self.now))
    def test_extended_optional_and_invalid(self):
        c={"time":"2026-12-16T04:00","temperature_2m":23,"weather_code":0,"cloud_cover":0,"apparent_temperature":31,"precipitation":-1,"uv_index":99,"visibility":9000}
        w=parse_weather({"current":c},self.now)
        self.assertEqual(thermal_mode(w),"hot")
        self.assertIsNone(w.precipitation)
        self.assertIsNone(w.uv)
        self.assertEqual(w.visibility,9000)
    def test_real_sky_and_meteor_gating(self):
        stars,planets=sky_objects(self.now)
        self.assertGreater(len(stars),0)
        self.assertTrue(all(alt>5 and 0<=az<360 for _,alt,az,_ in stars))
        self.assertTrue(all(alt>5 and 0<=az<360 for _,alt,az in planets))
        w=Weather(self.now,23,0,0)
        self.assertIn("astronomical-stars",night_sky_art(self.now,w))
        self.assertIn("seasonal-meteors",night_sky_art(self.now,w))
        self.assertNotIn("seasonal-meteors",night_sky_art(self.now,replace(w,code=61,cloud=100)))
        self.assertEqual(meteor_season(self.now),"Geminids")
        self.assertEqual(night_sky_art(solar_day(self.now.date()).noon,w),"")
    def test_known_lunar_eclipse_and_normal_night(self):
        # NASA catalog: 2025 March 14 total lunar eclipse, near 06:59 UTC.
        _,lunar=eclipse_geometry(datetime(2025,3,14,6,59,tzinfo=timezone.utc))
        self.assertGreater(lunar,.5)
        self.assertEqual(eclipse_geometry(self.now)[1],0)
    def test_local_solar_eclipse_and_lunar_calendar(self):
        solar,_=eclipse_geometry(datetime(2023,10,14,19,47,tzinfo=timezone.utc))
        self.assertIsNotNone(solar)
        self.assertIsNone(eclipse_geometry(self.now)[0])
        phases=upcoming_phases(self.now)
        self.assertEqual(len(phases),4)
        self.assertTrue(all(t>self.now for _,t in phases))
        self.assertEqual(phases,sorted(phases,key=lambda item:item[1]))
    def test_barometer_and_nature(self):
        w=Weather(self.now,24,0,0,humidity=85,pressure=940)
        self.assertIn("940 hPa",barometer_art(w))
        self.assertNotIn("shelf-barometer",barometer_art(replace(w,pressure=None)))
        self.assertIn("nature-cricket",exterior_art(self.now,w))
        self.assertNotIn("nature-cricket",exterior_art(self.now,replace(w,code=61)))
    def test_rain_density_light_and_wetness(self):
        w=Weather(self.now,23,61,80,precipitation=.1)
        self.assertLess(weather_overlay(w).count('class="weather-rain"'),weather_overlay(replace(w,precipitation=3)).count('class="weather-rain"'))
        self.assertIn("residual-puddles",exterior_art(self.now,replace(w,code=0,wetness=.7)))
        noon=solar_day(self.now.date()).noon
        self.assertIn("sunlight-volumetric",light_art(noon,Weather(noon,23,0,5,radiation=700)))
        self.assertEqual(light_art(noon,Weather(noon,23,61,100)), "")
        self.assertEqual(exterior_art(noon,None),"")
    def test_all_seasons_and_missing_data(self):
        for season in PALETTES:
            for now in (self.now,solar_day(self.now.date()).noon):
                for w in (None,Weather(now,23,0,5,humidity=90,dew_point=22,apparent=31,precipitation=0,pressure=950,visibility=4000,radiation=650,uv=7,soil=.3,wetness=.5,aerosol=.5)):
                    assets=render_studio(season,now,weather=w)
                    self.assertEqual(len(assets),3)
                    for svg in assets.values(): audit_svg(svg)
                    self.assertIn("Sky Observatory",assets["observatory.svg"])
                    self.assertNotIn("sky-status",assets["header-living.svg"])
