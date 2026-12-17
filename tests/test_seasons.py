import sys
import tempfile
import unittest
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from detect_season import detect_season, transitions
from generate_readme import PALETTES, render, write_readme

class SeasonsTest(unittest.TestCase):
    def test_middle_of_each_season(self):
        for month, expected in [(1, "summer"), (4, "autumn"), (7, "winter"), (10, "spring"), (12, "spring")]:
            with self.subTest(month=month):
                self.assertEqual(detect_season(datetime(2026, month, 10, tzinfo=timezone.utc)), expected)

    def test_boundaries(self):
        previous = ["summer", "autumn", "winter", "spring"]
        for year in (2026, 2027, 2028, 2030):
            for i, (name, instant) in enumerate(transitions(year)):
                with self.subTest(year=year, season=name):
                    self.assertEqual(instant.month, (3, 6, 9, 12)[i])
                    self.assertIn(instant.day, range(19, 24))
                    self.assertEqual(detect_season(instant - timedelta(seconds=1)), previous[i])
                    self.assertEqual(detect_season(instant), name)
                    self.assertEqual(detect_season(instant + timedelta(seconds=1)), name)

    def test_timezone(self):
        t = transitions(2026)[3][1]
        self.assertEqual(detect_season(t.astimezone(timezone(timedelta(hours=-3)))), "summer")
        with self.assertRaises(ValueError):
            detect_season(datetime(2026, 1, 1))

    def test_all_themes(self):
        for season in PALETTES:
            with self.subTest(season=season):
                output = render(season)
                self.assertIn(f"assets/seasons/{season}/header-living.svg", output)
                self.assertNotIn("calendar-living.svg", output)
                self.assertNotIn("observatory.svg", output)
                self.assertNotIn("Sky Observatory", output)
                self.assertNotIn("developer-living.svg", output)
                self.assertNotIn("section-projects.svg", output)
                self.assertNotIn("project-lofi-radio.svg", output)
                self.assertNotIn("Square Waves — gameplay", output)
                self.assertIn("Substation Programmer", output)
                self.assertIn("Spotify", output)
                self.assertNotIn("{{", output)

    def test_idempotence_and_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            shutil.copytree(ROOT / "templates", root / "templates")
            shutil.copytree(ROOT / "assets", root / "assets")
            self.assertTrue(write_readme("winter", root))
            original = (root / "README.md").read_bytes()
            self.assertFalse(write_readme("winter", root))
            (root / "assets/seasons/spring/header-living.svg").unlink()
            with self.assertRaises((FileNotFoundError, OSError)):
                write_readme("spring", root)
            self.assertEqual((root / "README.md").read_bytes(), original)

if __name__ == "__main__":
    unittest.main()
