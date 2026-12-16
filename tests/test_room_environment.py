import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from sky_conditions import Weather, parse_weather, fetch_weather, ZONE
from solar_conditions import solar_day
from living_studio import render_studio, PALETTES
from room_environment import thermal_mode, condensation_strength, shadow_parameters
from easter_eggs import CHANCES

class RoomEnvironmentTest(unittest.TestCase):
    def setUp(self):
        self.day=solar_day(datetime(2026,12,16).date())
        self.now=self.day.noon

    def weather(self,temp=23,cloud=0,humidity=95,dew=22,code=0):
        return Weather(self.now,temp,code,cloud,humidity=humidity,dew_point=dew)

    def test_thermal_boundaries(self):
        for temp,mode in ((15,"cold"),(15.1,"neutral"),(27.9,"neutral"),(28,"hot")):
            self.assertEqual(thermal_mode(self.weather(temp)),mode)
        self.assertEqual(thermal_mode(None),"neutral")

    def test_condensation_and_parse(self):
        self.assertGreater(condensation_strength(self.weather(),"Night"),0)
        self.assertEqual(condensation_strength(self.weather(humidity=60),"Night"),0)
        self.assertEqual(condensation_strength(self.weather(dew=10),"Night"),0)
        self.assertEqual(condensation_strength(None,"Night"),0)
        data={"current":{"time":self.now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M"),
                         "temperature_2m":23,"weather_code":0,"cloud_cover":10,
                         "relative_humidity_2m":95,"dew_point_2m":22}}
        w=parse_weather(data,self.now)
        self.assertEqual((w.humidity,w.dew_point),(95,22))
        data["current"]["relative_humidity_2m"]=101
        data["current"]["dew_point_2m"]=99
        w=parse_weather(data,self.now)
        self.assertIsNone(w.humidity)
        self.assertIsNone(w.dew_point)

    def test_shadow_solar_direction_and_cloud(self):
        morning=self.day.sunrise+timedelta(hours=1)
        afternoon=self.day.sunset-timedelta(hours=1)
        self.assertLess(shadow_parameters(morning,self.weather())[0],0)
        self.assertGreater(shadow_parameters(afternoon,self.weather())[0],0)
        self.assertGreater(shadow_parameters(morning,self.weather())[1],shadow_parameters(self.now,self.weather())[1])
        self.assertLess(shadow_parameters(self.now,self.weather(cloud=100))[2],shadow_parameters(self.now,self.weather())[2])
        self.assertEqual(shadow_parameters(self.day.dusk+timedelta(hours=1),None),(0,0,0))

    def test_all_seasons_layers_and_fallback(self):
        for season in PALETTES:
            for temp,expected in ((10,{"room-heater","room-hot-coffee"}),(23,set()),(30,{"room-fan","room-iced-drink"})):
                now=self.day.sunrise+timedelta(hours=1)
                w=self.weather(temp=temp,dew=temp-.2,humidity=99)
                svg=render_studio(season,now,weather=w)["header-living.svg"]
                root=ET.fromstring(svg)
                ids={el.get("id") for el in root.iter()}
                self.assertEqual(ids & {"room-heater","room-hot-coffee","room-fan","room-iced-drink"},expected)
                self.assertIn("solar-shadows",ids)
                glass=next(el for el in root.iter() if el.get("id")=="glass-condensation")
                self.assertEqual(glass.get("clip-path"),"url(#outside)")
                outdoor=next(el for el in root.iter() if el.get("id")=="outdoor-scene")
                self.assertNotIn(glass,list(outdoor.iter()))
                self.assertNotIn("{{",svg)
            fallback=render_studio(season,self.now)["header-living.svg"]
            self.assertNotIn('id="room-fan"',fallback)
            self.assertNotIn('id="room-heater"',fallback)
            self.assertNotIn('id="glass-condensation"',fallback)
