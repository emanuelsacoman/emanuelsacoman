import sys
import unittest
import tempfile
from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from developer_activity import public_repositories, public_commits, refresh_activity, load_snapshot, plant_growth, anniversaries, developer_card
from living_studio import PALETTES, render_studio
from audit_assets import audit_svg

class DeveloperActivityTest(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,16,15,tzinfo=timezone.utc)
        self.repo={"name":"Lofi-Radio","owner":{"login":"emanuelsacoman"},"private":False,"fork":False,
                   "created_at":"2024-12-16T00:00:00Z","language":"TypeScript","stargazers_count":120}
        self.data={"fetched_at":self.now.isoformat(),"year":2026,"commits":500,
                   "repos":[{"name":"Lofi-Radio","created":"2024-12-16","language":"TypeScript","stars":120}],
                   "latest":{"repo":"emanuelsacoman/Lofi-Radio","sha":"1234567","date":self.now.isoformat()}}

    def test_public_repo_filter(self):
        rows=[self.repo,dict(self.repo,name="hidden",private=True),dict(self.repo,name="fork",fork=True),
              dict(self.repo,name="emanuelsacoman"),dict(self.repo,name="other",owner={"login":"someone"})]
        with patch("developer_activity.request_json",return_value=rows):
            self.assertEqual([r["name"] for r in public_repositories()],["Lofi-Radio"])

    def test_commit_index_and_private_filter(self):
        entry={"repository":{"full_name":"emanuelsacoman/Lofi-Radio","private":False},
               "author":{"login":"emanuelsacoman"},"sha":"a"*40,"commit":{"author":{"date":self.now.isoformat()}}}
        hidden=dict(entry,repository={"full_name":"emanuelsacoman/private","private":True})
        bot=dict(entry,repository={"full_name":"emanuelsacoman/emanuelsacoman","private":False})
        with patch("developer_activity.request_json",return_value={"total_count":500,"incomplete_results":False,"items":[hidden,bot,entry]}) as req:
            n,latest=public_commits(self.now)
            self.assertEqual(n,500)
            self.assertEqual(latest["repo"],"emanuelsacoman/Lofi-Radio")
            self.assertIn("-repo:emanuelsacoman/emanuelsacoman",req.call_args.args[1]["q"])
        with patch("developer_activity.request_json",return_value={"total_count":500,"incomplete_results":True,"items":[]}):
            with self.assertRaises(ValueError):
                public_commits(self.now)

    def test_cache_and_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"snapshot.json"
            with patch("developer_activity.public_repositories",return_value=self.data["repos"]) as repos, patch("developer_activity.public_commits",return_value=(500,self.data["latest"])):
                a=refresh_activity(self.now,path)
                self.assertEqual(refresh_activity(self.now+timedelta(minutes=15),path),a)
                repos.assert_called_once()
            with patch("developer_activity.public_repositories",side_effect=OSError):
                self.assertEqual(refresh_activity(self.now+timedelta(hours=7),path),a)
                self.assertIsNone(refresh_activity(self.now+timedelta(hours=25),path))
            self.assertIsNone(load_snapshot(self.now.replace(year=2027),path))

    def test_all_seasons_and_missing_data(self):
        for season,palette in PALETTES.items():
            assets=render_studio(season,self.now,developer=self.data)
            for svg in assets.values():
                audit_svg(svg)
            self.assertIn("public-commit-monitor",assets["header-living.svg"])
            self.assertIn("Lofi-Radio",assets["header-living.svg"])
            self.assertIn("Project birthday!",assets["developer-living.svg"])
            self.assertIn("TypeScript",assets["developer-living.svg"])
            self.assertIn("500",assets["developer-living.svg"])
            fallback=render_studio(season,self.now)
            self.assertNotIn('id="public-commit-monitor"',fallback["header-living.svg"])
            self.assertIn("Data unavailable",fallback["developer-living.svg"])
        self.assertGreater(plant_growth(self.data),plant_growth(dict(self.data,commits=0)))
        self.assertEqual(anniversaries(self.data["repos"],self.now)[0][2],2)

    def test_programmer_day_priority_and_escaping(self):
        for season in PALETTES:
            svg=render_studio(season,self.now.replace(month=9,day=13),developer=self.data)["header-living.svg"]
            self.assertIn("holiday-programmer",svg)
            self.assertNotIn('id="public-commit-monitor"',svg)
        data=dict(self.data,repos=[dict(self.data["repos"][0],language='A&B <x>')])
        audit_svg(developer_card(PALETTES["spring"],self.now,data))
