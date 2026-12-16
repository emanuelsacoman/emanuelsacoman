import sys
import unittest
import tempfile
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from living_studio import render_studio, update_studio, period_for, season_window, header_values, calendar_values, holiday_for, ZONE, PALETTES
from detect_season import transitions
from solar_conditions import solar_day, solar_state
from lunar_conditions import lunar_sky

class LivingStudioTest(unittest.TestCase):
    def test_all_sixteen_scenes(self):
        for season in PALETTES:
            day = solar_day(datetime(2026,8,15).date())
            for now, period in ((day.dawn-timedelta(hours=1),"night"),(day.sunrise+timedelta(hours=1),"morning"),(day.noon+timedelta(hours=1),"afternoon"),(day.sunset-timedelta(minutes=20),"evening")):
                with self.subTest(season=season,period=period):
                    self.assertEqual(period_for(now.astimezone(ZONE)),period)
                    assets = render_studio(season,now)
                    self.assertEqual(len(assets),3)
                    header = assets["header-living.svg"]
                    self.assertEqual('id="moon"' in header,lunar_sky(now).above_horizon)
                    self.assertEqual('id="sun"' in header,period!="night")
                    self.assertIn('id="living-ornaments"',header)
                    self.assertIn('class="clock-hour"',header)
                    self.assertIn('class="clock-minute"',header)
                    self.assertIn('class="clock-second"',header)
                    self.assertNotIn("Sync ",header)
                    self.assertNotIn('id="sky-status"',header)
                    self.assertIn("43200s",header)
                    self.assertIn("3600s",header)
                    self.assertIn("60s",header)
                    self.assertIn("Software Engineer",header)
                    self.assertNotIn("LOFI EDITION",header)
                    self.assertNotIn("{{",header)
                    for svg in assets.values():
                        ET.fromstring(svg)
                    root = ET.fromstring(header)
                    ns = "{http://www.w3.org/2000/svg}"
                    outdoor = next(el for el in root.iter(ns+"g") if el.get("clip-path")=="url(#outside)")
                    for el in root.iter():
                        if el.get("class") in ("fall","firefly"):
                            self.assertIn(el,list(outdoor.iter()))

    def test_calendar_transitions(self):
        for season, t in transitions(2027):
            _, _, progress, days = season_window(t)
            self.assertEqual(progress,0)
            self.assertGreater(days,80)
            values = calendar_values(season,t)
            self.assertNotIn("preview",values["SEASON_LABEL"])
            self.assertEqual(values["BAR_WIDTH"],"0.0")
        now=datetime(2026,12,16,15,tzinfo=timezone.utc)
        self.assertIn("summer",calendar_values("spring",now)["COUNTDOWN"])
        self.assertIn("preview",calendar_values("winter",now)["SEASON_LABEL"])

    def test_clock_and_holidays(self):
        now=datetime(2026,12,25,15,17,tzinfo=timezone.utc)
        values=header_values("summer",now)
        self.assertEqual(values["CLOCK_LABEL"],"12:17")
        self.assertEqual(values["MINUTE_ANGLE"],"102")
        with_seconds = header_values("summer", now.replace(second=30))
        self.assertEqual(with_seconds["SECOND_ANGLE"],"180")
        self.assertEqual(with_seconds["MINUTE_ANGLE"],"105")
        self.assertAlmostEqual(float(with_seconds["HOUR_ANGLE"]),8.75)
        self.assertIn("holiday-christmas",values["HOLIDAY"])
        for month,day,kind in ((10,31,"halloween"),(12,31,"new-year"),(1,1,"new-year"),(2,1,"none")):
            local=datetime(2027,month,day,12,tzinfo=ZONE)
            self.assertEqual(holiday_for(local),kind)
            if kind!="none":
                self.assertIn("holiday-"+kind,header_values("summer",local)["HOLIDAY"])

    def test_birthday_annual_local_boundary(self):
        for year in (2027, 2028, 2030):
            start = datetime(year, 11, 3, 0, tzinfo=ZONE)
            end = start + timedelta(days=1)
            for instant, expected in ((start-timedelta(seconds=1), False), (start, True),
                                      (end-timedelta(seconds=1), True), (end, False)):
                for season in PALETTES:
                    with self.subTest(year=year, instant=instant, season=season):
                        header = render_studio(season, instant.astimezone(timezone.utc))["header-living.svg"]
                        self.assertEqual('id="holiday-birthday"' in header, expected)
                        self.assertEqual("Happy Birthday!" in header, expected)
                        self.assertIn("Software Engineer", header)
                        ET.fromstring(header)

    def test_festive_weeks(self):
        for year in (2026, 2027, 2028):
            start = datetime(year, 12, 19, tzinfo=ZONE)
            for i in range(-1, 15):
                local = start + timedelta(days=i)
                expected = "christmas" if 0 <= i < 7 else "new-year" if 7 <= i < 14 else "none"
                for hour in (0, 12, 18, 23):
                    now = local.replace(hour=hour)
                    for season in PALETTES:
                        with self.subTest(now=now, season=season):
                            self.assertEqual(holiday_for(now), expected)
                            header = render_studio(season, now)["header-living.svg"]
                            root = ET.fromstring(header)
                            ids = {el.get("id") for el in root.iter()}
                            self.assertEqual("holiday-christmas" in ids, expected == "christmas")
                            self.assertEqual("holiday-new-year" in ids, expected == "new-year")
                            self.assertEqual("holiday-fireworks" in ids, expected == "new-year" and solar_state(now) in ("Civil dusk","Night"))
                            if "holiday-fireworks" in ids:
                                outdoor = next(el for el in root.iter() if el.get("clip-path") == "url(#outside)")
                                self.assertTrue(any(el.get("id") == "holiday-fireworks" for el in outdoor.iter()))
                            self.assertIn("Software Engineer", header)
            self.assertEqual(holiday_for(start-timedelta(seconds=1)), "none")
            self.assertEqual(holiday_for(start+timedelta(days=14, seconds=-1)), "new-year")
            self.assertEqual(holiday_for(start+timedelta(days=14)), "none")

    def test_programmer_and_coffee_dates(self):
        for year, september_day in ((2026,13), (2027,13), (2028,12), (2100,13)):
            start = datetime(year,9,september_day,tzinfo=ZONE)
            coffee = datetime(year,10,1,tzinfo=ZONE)
            for instant, expected in (
                (start-timedelta(seconds=1),"none"), (start,"programmer"),
                (start+timedelta(days=1,seconds=-1),"programmer"),
                (start+timedelta(days=1),"none"),
                (coffee-timedelta(seconds=1),"none"), (coffee,"coffee"),
                (coffee+timedelta(days=1),"coffee"), (coffee+timedelta(days=2),"coffee"),
                (coffee+timedelta(days=3,seconds=-1),"coffee"),
                (coffee+timedelta(days=3),"none"),
            ):
                self.assertEqual(holiday_for(instant),expected)
                for season in PALETTES:
                    with self.subTest(year=year,instant=instant,season=season):
                        svg = render_studio(season,instant.astimezone(timezone.utc))["header-living.svg"]
                        root = ET.fromstring(svg)
                        ids = {el.get("id") for el in root.iter()}
                        self.assertEqual("holiday-programmer" in ids,expected=="programmer")
                        self.assertEqual("holiday-coffee" in ids,expected=="coffee")
                        self.assertIn("Software Engineer",svg)

    def test_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            shutil.copytree(ROOT/"templates",root/"templates")
            shutil.copytree(ROOT/"assets",root/"assets")
            now=datetime(2027,1,1,3,17,tzinfo=timezone.utc)
            # Force an initial regeneration independent of checked-in snapshots.
            for season in PALETTES:
                for name in ("header-living.svg","calendar-living.svg","developer-living.svg"):
                    (root/"assets"/"seasons"/season/name).unlink()
            self.assertEqual(update_studio(now,"summer",root),12)
            self.assertEqual(update_studio(now,"summer",root),0)
            self.assertEqual(update_studio(now+timedelta(hours=6),"summer",root),8)
