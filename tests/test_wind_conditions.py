import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from sky_conditions import Weather, parse_weather, fetch_weather
from wind_conditions import wind_motion, wind_label, rain_slant, wind_css
from living_studio import PALETTES, render_studio

class WindConditionsTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,16,4,tzinfo=timezone.utc)
        self.payload={"current":{"time":"2026-12-16T04:00","temperature_2m":23.4,
                      "weather_code":61,"cloud_cover":85,"wind_speed_10m":20,
                      "wind_direction_10m":90,"wind_gusts_10m":40}}

    def test_parse_and_missing_fields(self):
        w=parse_weather(self.payload,self.now)
        self.assertEqual((w.wind_speed,w.wind_direction,w.wind_gust),(20,90,40))
        self.assertEqual(wind_label(w),"Wind 20 km/h E · Gust 40 km/h")
        self.payload["current"]["wind_direction_10m"]=361
        self.payload["current"]["wind_gusts_10m"]=float("nan")
        w=parse_weather(self.payload,self.now)
        self.assertIsNone(w.wind_direction)
        self.assertIsNone(w.wind_gust)
        self.assertEqual(wind_motion(w).drift,0)
        del self.payload["current"]["wind_speed_10m"]
        w=parse_weather(self.payload,self.now)
        self.assertEqual(w.label,"Rain")
        self.assertEqual(wind_label(w),"Wind unavailable")
        self.assertEqual(wind_motion(w).drift,0)

    def test_query_uses_wind_and_kmh(self):
        import json
        with patch("sky_conditions.urlopen") as request:
            request.return_value.__enter__.return_value.read.return_value=json.dumps(self.payload).encode()
            self.assertEqual(fetch_weather(self.now).wind_speed,20)
            url=request.call_args.args[0].full_url
            for field in ("wind_speed_10m","wind_direction_10m","wind_gusts_10m","wind_speed_unit=kmh"):
                self.assertIn(field,url)

    def test_projection_and_gusts(self):
        east=Weather(self.now,23,61,85,20,90,40)
        west=Weather(self.now,23,61,85,20,270,40)
        north=Weather(self.now,23,61,85,20,0,40)
        calm=Weather(self.now,23,61,85,0,90,0)
        steady=Weather(self.now,23,61,85,20,90,20)
        extreme=Weather(self.now,23,61,85,400,90,500)
        self.assertLess(wind_motion(east).drift,0)
        self.assertGreater(wind_motion(west).drift,0)
        self.assertEqual(wind_motion(north).drift,0)
        self.assertEqual(wind_motion(calm).swing,0)
        self.assertGreater(wind_motion(east).swing,wind_motion(steady).swing)
        self.assertLessEqual(abs(wind_motion(extreme).drift),125)
        self.assertLess(rain_slant(east),0)
        self.assertGreater(rain_slant(west),0)
        self.assertIn("prefers-reduced-motion",wind_css(east))

    def test_all_seasons_render_with_wind(self):
        w=Weather(self.now,23,61,85,20,90,40)
        for season in PALETTES:
            svg=render_studio(season,self.now,weather=w)["header-living.svg"]
            root=ET.fromstring(svg)
            exterior=next(el for el in root.iter() if el.get("id")=="outdoor-scene")
            self.assertEqual(exterior.get("clip-path"),"url(#outside)")
            self.assertEqual(sum(el.get("class")=="sway" for el in exterior.iter()),4)
            self.assertNotIn("Wind 20 km/h E · Gust 40 km/h",svg)
            self.assertIn("#outdoor-scene .fall",svg)
            self.assertIn("translate(-40.00px,205px)",svg)
            self.assertIn('d="M0 0l-2.54 13"',svg)
            self.assertNotIn("{{",svg)
            offline=render_studio(season,self.now)["header-living.svg"]
            self.assertNotIn("Wind unavailable",offline)
            self.assertNotIn("Wind 20",offline)
