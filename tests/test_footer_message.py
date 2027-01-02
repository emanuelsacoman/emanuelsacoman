import sys
import unittest
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from footer_message import message_for, update_footers, PHRASES, SPECIAL, SEASONS, PROGRAMMER_MESSAGE, COFFEE_MESSAGES

class FooterTest(unittest.TestCase):
    def test_periods_and_timezone(self):
        for utc_hour, expected in ((3, "night"), (9, "morning"), (15, "afternoon"), (21, "evening")):
            self.assertIn(message_for(datetime(2026, 8, 15, utc_hour, tzinfo=timezone.utc)), PHRASES[expected])

    def test_special_dates_and_local_midnight(self):
        self.assertEqual(message_for(datetime(2026, 12, 25, 3, tzinfo=timezone.utc)), SPECIAL[(12, 25)])
        self.assertEqual(message_for(datetime(2026, 12, 25, 2, 59, tzinfo=timezone.utc)), SPECIAL[(12, 24)])
        self.assertEqual(message_for(datetime(2027, 1, 1, 3, tzinfo=timezone.utc)), SPECIAL[(1, 1)])
        self.assertEqual(message_for(datetime(2027, 1, 1, 2, 59, tzinfo=timezone.utc)), SPECIAL[(12, 31)])

    def test_birthday_footer_local_midnight(self):
        for year in (2027, 2028, 2030):
            start = datetime(year, 11, 3, 3, tzinfo=timezone.utc)
            end = start + timedelta(days=1)
            for season in SEASONS:
                self.assertEqual(message_for(start, season), SPECIAL[(11, 3)])
                self.assertEqual(message_for(end-timedelta(seconds=1), season), SPECIAL[(11, 3)])
                self.assertNotEqual(message_for(start-timedelta(seconds=1), season), SPECIAL[(11, 3)])
                self.assertNotEqual(message_for(end, season), SPECIAL[(11, 3)])

    def test_festive_week_messages(self):
        for year in (2026, 2027, 2028):
            start = datetime(year, 12, 19, 3, tzinfo=timezone.utc)
            seen = set()
            for i in range(14):
                now = start + timedelta(days=i)
                expected = SPECIAL[(now.month, now.day)]
                seen.add(expected)
                for season in SEASONS:
                    self.assertEqual(message_for(now, season), expected)
                    self.assertEqual(message_for(now+timedelta(hours=23), season), expected)
            self.assertEqual(len(seen), 14)
            self.assertNotIn(message_for(start-timedelta(seconds=1)), seen)
            self.assertNotIn(message_for(start+timedelta(days=14)), seen)

    def test_programmer_and_coffee_messages(self):
        for year, day in ((2027,13),(2028,12),(2100,13)):
            start = datetime(year,9,day,3,tzinfo=timezone.utc)
            for season in SEASONS:
                self.assertEqual(message_for(start,season),PROGRAMMER_MESSAGE)
                self.assertEqual(message_for(start+timedelta(days=1,seconds=-1),season),PROGRAMMER_MESSAGE)
                self.assertNotEqual(message_for(start-timedelta(seconds=1),season),PROGRAMMER_MESSAGE)
                self.assertNotEqual(message_for(start+timedelta(days=1),season),PROGRAMMER_MESSAGE)
                coffee = datetime(year,10,1,3,tzinfo=timezone.utc)
                for i in range(3):
                    self.assertEqual(message_for(coffee+timedelta(days=i),season),COFFEE_MESSAGES[i+1])
                self.assertNotIn(message_for(coffee-timedelta(seconds=1),season),COFFEE_MESSAGES.values())
                self.assertNotIn(message_for(coffee+timedelta(days=3),season),COFFEE_MESSAGES.values())

    def test_daily_rotation(self):
        now = datetime(2026, 8, 15, 15, tzinfo=timezone.utc)
        self.assertNotEqual(message_for(now), message_for(now + timedelta(days=1)))
        self.assertEqual(message_for(now), message_for(now + timedelta(minutes=5)))
        with self.assertRaises(ValueError):
            message_for(datetime(2026, 8, 15))

    def test_all_svg_messages_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for season in SEASONS:
                rel = Path("assets/seasons") / season / "footer-dynamic.svg"
                (root / rel).parent.mkdir(parents=True)
                # Use a fixed input, independent of the last scheduled render.
                (root / rel).write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg">'
                    '<text id="season-message">Fixture: before update</text>'
                    '</svg>',
                    encoding="utf-8",
                )
            now = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)
            self.assertEqual(update_footers(now, root), 4)
            self.assertEqual(update_footers(now, root), 0)
            for season in SEASONS:
                tree = ET.parse(root / "assets/seasons" / season / "footer-dynamic.svg")
                text = [el.text for el in tree.iter() if el.get("id") == "season-message"]
                self.assertEqual(text, [SPECIAL[(1, 1)]])
