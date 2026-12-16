"""Select the active season and update README.md atomically."""
import argparse
from datetime import datetime
from detect_season import detect_season
from generate_readme import PALETTES, write_readme

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", default="auto", choices=["auto", *PALETTES])
    parser.add_argument("--at", help="Optional offset-aware ISO-8601 instant for local testing")
    args = parser.parse_args()
    now = datetime.fromisoformat(args.at.replace("Z", "+00:00")) if args.at else None
    selected = detect_season(now) if args.season == "auto" else args.season
    changed = write_readme(selected)
    print(f"Season: {selected}; README changed: {changed}")

if __name__ == "__main__":
    main()
