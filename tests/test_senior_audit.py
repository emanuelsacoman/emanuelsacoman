import sys
import unittest
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from dataclasses import replace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from sky_conditions import Weather, parse_weather, fetch_weather, enrich_air
from wind_conditions import optional_number
from living_studio import PALETTES, render_studio
from sky_observatory import observatory_svg
from solar_conditions import solar_day
from audit_assets import audit_svg

class SeniorAuditTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,16,4,tzinfo=timezone.utc)
        self.payload={"current":{"time":"2026-12-16T04:00","interval":900,"temperature_2m":23.4,"weather_code":61,"cloud_cover":85}}
    def test_optional_bounds_and_shape(self):
        self.assertIsNone(optional_number(10**400,500))
        for malformed in (None, [], {"current":[]}, {"current":None}):
            with self.assertRaises(ValueError): parse_weather(malformed,self.now)
        for key,value in (("surface_pressure",0),("visibility",float("nan")),("soil_moisture_0_to_1cm",10**400)):
            w=parse_weather({"current":dict(self.payload["current"],**{key:value})},self.now)
            self.assertIsNone({"surface_pressure":w.pressure,"visibility":w.visibility,"soil_moisture_0_to_1cm":w.soil}[key])
        self.assertEqual(parse_weather(self.payload,self.now).interval_seconds,900)
    def test_rich_request_fallback(self):
        from unittest.mock import MagicMock
        response=MagicMock()
        response.__enter__.return_value.read.return_value=json.dumps(self.payload).encode()
        with patch("sky_conditions.urlopen",side_effect=[TimeoutError(),response]) as request:
            self.assertIsNotNone(fetch_weather(self.now))
            self.assertEqual(request.call_count,2)
            self.assertIn("apparent_temperature",request.call_args_list[0].args[0].full_url)
            self.assertNotIn("apparent_temperature",request.call_args_list[1].args[0].full_url)
    def test_aerosol_timestamp_and_fallback(self):
        w=parse_weather(self.payload,self.now)
        with patch("sky_conditions.urlopen") as request:
            request.return_value.__enter__.return_value.read.return_value=json.dumps({"current":{"time":"2026-12-16T04:00","aerosol_optical_depth":.4}}).encode()
            enriched=enrich_air(w,self.now)
            self.assertEqual(enriched.aerosol,.4)
            self.assertEqual(enriched.aerosol_time,self.now)
        with patch("sky_conditions.urlopen",side_effect=TimeoutError):
            self.assertEqual(enrich_air(w,self.now),w)
    def test_svg_rejects_active_external_and_oversized(self):
        for fragment in ('<script/>','<image href="https://example.com/x"/>','<g style="fill:url(https://example.com/x)"/>','<g style="fill:url(#missing)"/>','<style>@import "https://example.com/x";</style>','<g onclick="bad()"/>','<use href="https://example.com/x"/>'):
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                audit_svg('<svg xmlns="http://www.w3.org/2000/svg">'+fragment+'</svg>')
        with self.assertRaises(ValueError):
            audit_svg('<!DOCTYPE svg><svg xmlns="http://www.w3.org/2000/svg"/>')
        with self.assertRaises(ValueError):
            audit_svg('<svg xmlns="http://www.w3.org/2000/svg">'+' '*256001+'</svg>')
    def test_observatory_and_header_size_and_content(self):
        for season,palette in PALETTES.items():
            for now in (self.now,solar_day(self.now.date()).noon):
                w=Weather(now,23,0,0,apparent=32,pressure=940,visibility=10000,radiation=800,uv=10,soil=.3,aerosol=.4,aerosol_time=now,interval_seconds=900,precipitation=.5)
                assets=render_studio(season,now,weather=w)
                for svg in assets.values(): audit_svg(svg)
                obs=assets["observatory.svg"]
                self.assertIn("not guaranteed visible",obs)
                self.assertIn("Rain/15 min",obs)
                self.assertIn("Aerosol model:",obs)
                self.assertIn("Solar altitude through the day",obs)
                self.assertIn("room-fan",assets["header-living.svg"])
                self.assertIn("viewBox=\"0 0 900 500\"",obs)
