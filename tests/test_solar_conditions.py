import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from solar_conditions import solar_day, solar_period, solar_state, solar_lighting, sun_window_position, ZONE
from living_studio import render_studio, PALETTES, SKY
from lunar_conditions import lunar_sky

class SolarConditionsTest(unittest.TestCase):
    def test_seasonal_day_lengths_and_events(self):
        summer=solar_day(datetime(2026,12,21).date())
        winter=solar_day(datetime(2027,6,21).date())
        self.assertGreater(summer.sunset-summer.sunrise,winter.sunset-winter.sunrise)
        for day in (summer,winter):
            self.assertTrue(day.dawn<day.sunrise<day.noon<day.sunset<day.dusk)
            self.assertTrue(4<=day.sunrise.hour<=7)
            self.assertTrue(17<=day.sunset.hour<=20)
            self.assertTrue(11<=day.noon.hour<=13)
            self.assertEqual(solar_state(day.dawn-timedelta(seconds=1)),"Night")
            self.assertEqual(solar_state(day.dawn),"Civil dawn")
            self.assertEqual(solar_state(day.sunrise),"Daylight")
            self.assertEqual(solar_state(day.sunset),"Civil dusk")
            self.assertEqual(solar_state(day.dusk),"Night")
            self.assertEqual(solar_period(day.dawn),"morning")
            self.assertEqual(solar_period(day.noon),"afternoon")
            self.assertEqual(solar_period(day.sunset-timedelta(minutes=45)),"evening")
            self.assertEqual(solar_period(day.dusk),"night")
            self.assertEqual(solar_state(day.sunrise.astimezone(timezone.utc)),"Daylight")

    def test_all_seasons_render_solar_transitions(self):
        day=solar_day(datetime(2026,12,16).date())
        for season in PALETTES:
            for now,state in ((day.dawn-timedelta(minutes=1),"Night"),(day.dawn,"Civil dawn"),
                              (day.sunrise+timedelta(minutes=5),"Daylight"),(day.noon,"Daylight"),
                              (day.sunset,"Civil dusk"),(day.dusk,"Night")):
                with self.subTest(season=season,state=state):
                    assets=render_studio(season,now)
                    header=ET.fromstring(assets["header-living.svg"])
                    ids={el.get("id") for el in header.iter()}
                    self.assertEqual("sun" in ids,state=="Daylight")
                    self.assertEqual("moon" in ids,lunar_sky(now).above_horizon)
                    self.assertIn(state,assets["calendar-living.svg"])
                    self.assertIn(f"Rise {day.sunrise:%H:%M}",assets["calendar-living.svg"])
                    self.assertIn(f"Set {day.sunset:%H:%M}",assets["calendar-living.svg"])
            self.assertGreater(float(solar_lighting(day.dawn-timedelta(minutes=1),SKY[season])[4]),
                               float(solar_lighting(day.noon,SKY[season])[4]))
        self.assertGreater(sun_window_position(day.sunrise)[0],sun_window_position(day.sunset)[0])
        self.assertLess(sun_window_position(day.noon)[1],sun_window_position(day.sunrise)[1])
