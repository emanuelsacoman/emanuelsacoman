import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from collections import Counter
import math
import ephem

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from audit_assets import audit_svg
from living_studio import render_studio, PALETTES
from solar_conditions import solar_day, observer_at, solar_state, sun_window_position, project_sky
from lunar_conditions import lunar_sky, moon_window_position
from sky_conditions import Weather, parse_weather, ZONE, RAIN, SNOW, FOG
from room_environment import condensation_strength, shadow_parameters
from easter_eggs import CHANCES
from wind_conditions import wind_motion

class IntegrationAuditTest(unittest.TestCase):
    def test_weather_offset_and_future(self):
        now=datetime(2026,12,16,21,tzinfo=timezone.utc)
        c={"time":"2026-12-16T18:00-03:00","temperature_2m":24,"weather_code":0,"cloud_cover":10}
        self.assertEqual(parse_weather({"current":c},now).time,now)
        with self.assertRaises(ValueError):
            parse_weather({"current":dict(c,time="2026-12-16T22:00Z")},now)

    def test_shared_projection_and_shadows(self):
        day=solar_day(datetime(2026,12,16).date())
        for now in (day.sunrise+timedelta(hours=1),day.noon,day.sunset-timedelta(hours=1)):
            sun=ephem.Sun(observer_at(now))
            self.assertEqual(sun_window_position(now),project_sky(math.degrees(float(sun.alt)),math.degrees(float(sun.az))))
            x,_=sun_window_position(now)
            dx,_,_=shadow_parameters(now,None)
            self.assertLessEqual((x-160)*dx,0)
            moon=lunar_sky(now)
            self.assertEqual(moon_window_position(moon),project_sky(moon.altitude,moon.azimuth))
        self.assertEqual(wind_motion(Weather(day.noon,24,0,0,20,180)).drift,0)

    def test_condensation_does_not_form_above_dewpoint(self):
        now=datetime(2026,12,16,21,tzinfo=timezone.utc)
        w=Weather(now,24,0,0,humidity=95,dew_point=22.8)
        self.assertEqual(condensation_strength(w,"Daylight"),0)

    def test_full_scene_matrix(self):
        # Force all events to exercise otherwise rare rendering paths.
        for date in (datetime(2027,1,1),datetime(2027,6,21),datetime(2027,9,13),
                     datetime(2027,10,1),datetime(2027,10,31),datetime(2027,11,3),datetime(2027,12,25)):
            d=solar_day(date.date())
            for now in (d.dawn-timedelta(minutes=10),d.sunrise+timedelta(hours=1),d.noon,d.sunset+timedelta(minutes=5)):
                for season in PALETTES:
                    for weather in (None, Weather(now,10,45,100,10,90,15,99,9.8),
                                    Weather(now,30,95,100,40,270,70,99,29.8),
                                    Weather(now,23,0,0,0,0,0,40,9)):
                        with self.subTest(date=date,now=now,season=season,weather=weather):
                            with patch("easter_eggs.daily_eggs",return_value=frozenset(CHANCES)):
                                assets=render_studio(season,now,weather=weather)
                            for svg in assets.values():
                                audit_svg(svg)
                            root=audit_svg(assets["header-living.svg"])
                            ids={el.get("id") for el in root.iter()}
                            self.assertEqual("moon" in ids,lunar_sky(now).above_horizon)
                            self.assertEqual("sun" in ids,solar_state(now)=="Daylight")
                            self.assertFalse({"easter-cat","easter-rainbow"} & ids)
                            self.assertEqual("holiday-fireworks" in ids,date.month==1 and date.day==1 and solar_state(now) in ("Night","Civil dusk"))
                            self.assertEqual("room-heater" in ids,weather is not None and weather.temperature<=15)
                            self.assertEqual("room-fan" in ids,weather is not None and weather.temperature>=28)
