import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
import xml.etree.ElementTree as ET
import ephem

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sky_conditions import Weather, parse_weather, fetch_weather, moon_phase, moon_svg, CODES
from living_studio import render_studio, PALETTES
from lunar_conditions import lunar_sky

class SkyConditionsTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 16, 4, tzinfo=timezone.utc)

    def test_lunar_principal_phases(self):
        d = ephem.Date(self.now)
        for fn, name, fraction in (
            (ephem.next_new_moon, "New moon", 0),
            (ephem.next_first_quarter_moon, "First quarter", .5),
            (ephem.next_full_moon, "Full moon", 1),
            (ephem.next_last_quarter_moon, "Last quarter", .5),
        ):
            now = fn(d).datetime().replace(tzinfo=timezone.utc)
            lit, waxing, actual = moon_phase(now)
            self.assertEqual(actual,name)
            self.assertAlmostEqual(lit,fraction,delta=.025)
            ET.fromstring(moon_svg(lit,waxing))
        self.assertNotEqual(moon_svg(.25,True),moon_svg(.25,False))

    def test_weather_parse_and_unavailable(self):
        data = {"current":{"time":"2026-12-16T04:00","temperature_2m":23.4,"weather_code":61,"cloud_cover":85}}
        w = parse_weather(data,self.now)
        self.assertEqual(w.label,"Rain")
        self.assertEqual(w.temperature,23.4)
        with self.assertRaises(ValueError):
            parse_weather(data,self.now+timedelta(hours=2))
        with self.assertRaises(ValueError):
            parse_weather({"current":dict(data["current"],weather_code=999)},self.now)
        with self.assertRaises(ValueError):
            parse_weather({"current":dict(data["current"],temperature_2m=float("nan"))},self.now)
        with patch("sky_conditions.urlopen",side_effect=TimeoutError):
            self.assertIsNone(fetch_weather(self.now))

    def test_every_weather_code_all_seasons(self):
        for code in CODES:
            for season in PALETTES:
                with self.subTest(code=code,season=season):
                    w = Weather(self.now,23.4,code,90)
                    svg = render_studio(season,self.now,weather=w)["header-living.svg"]
                    root = ET.fromstring(svg)
                    ids = {el.get("id") for el in root.iter()}
                    outdoor = next(el for el in root.iter() if el.get("clip-path")=="url(#outside)")
                    self.assertNotIn("sky-status",ids)
                    self.assertEqual("moon" in ids,lunar_sky(self.now).above_horizon)
                    self.assertNotIn("Open-Meteo",svg)
                    self.assertNotIn("23°C",svg)
                    self.assertNotIn("01:00 BRT",svg)
                    from sky_conditions import RAIN, STORM, FOG, SNOW
                    for group,codes in (("weather-rain",RAIN),("weather-storm",STORM),("weather-fog",FOG),("weather-snow",SNOW)):
                        self.assertEqual(group in ids,code in codes)
                        if group in ids:
                            self.assertTrue(any(el.get("id")==group for el in outdoor.iter()))
                    self.assertIn("Software Engineer",svg)
                    self.assertNotIn("{{",svg)

    def test_offline_fallback_and_snow(self):
        for season in PALETTES:
            svg = render_studio(season,self.now)["header-living.svg"]
            self.assertNotIn("Weather unavailable",svg)
            self.assertNotIn('id="weather-rain"',svg)
            self.assertNotIn('id="weather-snow"',svg)
            self.assertNotIn("Moon ·",svg)
        winter = render_studio("winter",self.now,weather=Weather(self.now,20,0,0))["header-living.svg"]
        self.assertNotIn('id="weather-snow"',winter)
        self.assertNotIn('class="fall"',winter)
        self.assertIn('fill="#556F70"',winter)

    def test_weather_and_holidays_coexist(self):
        now=datetime(2027,1,1,3,tzinfo=timezone.utc)
        w=Weather(now,22,61,85)
        svg=render_studio("summer",now,weather=w)["header-living.svg"]
        self.assertIn('id="holiday-new-year"',svg)
        self.assertIn('id="holiday-fireworks"',svg)
        self.assertIn('id="weather-rain"',svg)
        ET.fromstring(svg)
