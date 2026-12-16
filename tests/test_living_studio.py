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

class LivingStudioTest(unittest.TestCase):
    def test_all_sixteen_scenes(self):
        for season in PALETTES:
            for utc_hour, period in ((3,"night"),(9,"morning"),(15,"afternoon"),(21,"evening")):
                with self.subTest(season=season,period=period):
                    now = datetime(2026,8,15,utc_hour,17,tzinfo=timezone.utc)
                    self.assertEqual(period_for(now.astimezone(ZONE)),period)
                    assets = render_studio(season,now)
                    self.assertEqual(len(assets),2)
                    header = assets["header-living.svg"]
                    self.assertIn('id="moon"' if period=="night" else 'id="sun"',header)
                    self.assertIn('id="living-ornaments"',header)
                    self.assertIn('class="clock-hour"',header)
                    self.assertIn('class="clock-minute"',header)
                    self.assertIn('class="clock-second"',header)
                    self.assertIn("Sync ",header)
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

    def test_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            shutil.copytree(ROOT/"templates",root/"templates")
            shutil.copytree(ROOT/"assets",root/"assets")
            now=datetime(2027,1,1,3,17,tzinfo=timezone.utc)
            self.assertEqual(update_studio(now,"summer",root),8)
            self.assertEqual(update_studio(now,"summer",root),0)
            self.assertEqual(update_studio(now+timedelta(hours=6),"summer",root),8)
