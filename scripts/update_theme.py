"""Select the active season and update README.md atomically."""
import argparse
from datetime import datetime, timezone
from detect_season import detect_season
from generate_readme import PALETTES, write_readme
from footer_message import update_footers
from living_studio import update_studio
from sky_conditions import fetch_weather
from developer_activity import refresh_activity

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", default="auto", choices=["auto", *PALETTES])
    parser.add_argument("--at", help="Optional offset-aware ISO-8601 instant for local testing")
    args = parser.parse_args()
    now = datetime.fromisoformat(args.at.replace("Z", "+00:00")) if args.at else datetime.now(timezone.utc)
    if now.tzinfo is None or now.utcoffset() is None:
        parser.error("--at requires an explicit UTC offset or Z")
    selected = detect_season(now) if args.season == "auto" else args.season
    weather = fetch_weather(now) if not args.at else None
    developer = refresh_activity(now) if not args.at else None
    studio_changed = update_studio(now, selected, weather=weather, developer=developer)
    footer_changed = update_footers(now)
    changed = write_readme(selected)
    print(f"Season: {selected}; README changed: {changed}; footers changed: {footer_changed}; studio files changed: {studio_changed}")

if __name__ == "__main__":
    main()
