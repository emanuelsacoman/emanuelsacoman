"""Deterministic, local-time-aware messages for the four seasonal footers."""
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from html import escape
import re
import xml.etree.ElementTree as ET
from special_dates import is_programmer_day, is_coffee_day

ROOT = Path(__file__).resolve().parents[1]
ZONE = ZoneInfo("America/Sao_Paulo")
SEASONS = ("spring", "summer", "autumn", "winter")
MESSAGE = re.compile(r'(<text id="season-message"[^>]*>)[^<]*(</text>)')
PROGRAMMER_MESSAGE = "Happy Programmer's Day! Build something meaningful."
COFFEE_MESSAGES = {
    1: "International Coffee Day - a warm cup and a calm mind.",
    2: "Good coffee, quiet moments and a little progress.",
    3: "One more cup, one more idea. Enjoy the little things.",
}
SPECIAL = {
    (12, 19): "Let the little Christmas lights brighten your day.",
    (12, 20): "A season of kindness, warm lights and quiet moments.",
    (12, 21): "Make room for a little Christmas magic.",
    (12, 22): "A cozy desk, festive lights and a grateful heart.",
    (12, 23): "Christmas is near. Enjoy the simple things.",
    (12, 26): "Carry the warmth of Christmas into a new beginning.",
    (12, 27): "Celebrate the small victories of the year.",
    (12, 28): "A little reflection before a fresh start.",
    (12, 29): "Leave room for new dreams and new ideas.",
    (12, 30): "Almost a new chapter. Take a quiet moment.",
    (11, 3): "Another trip around the sun. Happy birthday, Emanuel!",
    (10, 31): "A cozy Halloween, with a little nighttime magic.",
    (1, 1): "Happy New Year! A fresh page, a new beginning.",
    (12, 24): "A quiet Christmas Eve, filled with warmth.",
    (12, 25): "Merry Christmas! Enjoy the little moments.",
    (12, 31): "One year ends; another story begins.",
}
PHRASES = {
    "night": (
        "The world is quiet. Let your mind rest.",
        "Under the stars, even small dreams matter.",
        "A little rest makes tomorrow brighter.",
    ),
    "morning": (
        "Good morning. Start slowly, build something meaningful.",
        "A fresh morning, a warm cup, a new idea.",
        "Every morning is a chance to begin again.",
    ),
    "afternoon": (
        "Good afternoon. One small step at a time.",
        "Take a moment, breathe, and enjoy the little things.",
        "A quiet afternoon is a good time to create.",
    ),
    "evening": (
        "Good evening. Let the day settle gently.",
        "As the day fades, make room for a little peace.",
        "A warm cup and a quiet evening await.",
    ),
}

SEASONAL = {
    "spring": ("Let new ideas bloom.", "Small beginnings can grow into wonderful things."),
    "summer": ("Make space for sunlight and fresh ideas.", "Take a sunny moment for yourself."),
    "autumn": ("Let go of what no longer serves you.", "Warm colors, quiet moments, steady progress."),
    "winter": ("Find warmth in the little things.", "Even quiet days can move us forward."),
}

def message_for(now: datetime, season=None) -> str:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    local = now.astimezone(ZONE)
    if is_programmer_day(local):
        return PROGRAMMER_MESSAGE
    if is_coffee_day(local):
        return COFFEE_MESSAGES[local.day]
    special = SPECIAL.get((local.month, local.day))
    if special is not None:
        return special
    hour = local.hour
    period = "night" if hour < 6 else "morning" if hour < 12 else "afternoon" if hour < 18 else "evening"
    if season in SEASONAL and local.date().toordinal() % 3 == 0:
        return SEASONAL[season][local.date().toordinal() % 2]
    return PHRASES[period][local.date().toordinal() % len(PHRASES[period])]

def update_footers(now=None, root: Path = ROOT) -> int:
    now = now if now is not None else datetime.now(timezone.utc)
    pending = []
    for season in SEASONS:
        message = escape(message_for(now, season), quote=False)
        path = root / "assets" / "seasons" / season / "footer-dynamic.svg"
        old = path.read_text(encoding="utf-8")
        new, count = MESSAGE.subn(lambda m: m.group(1) + message + m.group(2), old)
        if count != 1:
            raise ValueError(f"Expected exactly one message in {path}")
        ET.fromstring(new)
        if new != old:
            pending.append((path, new))
    for path, new in pending:
        temporary = path.with_suffix(".tmp")
        temporary.write_text(new, encoding="utf-8")
        temporary.replace(path)
    return len(pending)
