"""Deterministic, local-time-aware messages for the four seasonal footers."""
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from html import escape
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ZONE = ZoneInfo("America/Sao_Paulo")
SEASONS = ("spring", "summer", "autumn", "winter")
MESSAGE = re.compile(r'(<text id="season-message"[^>]*>)[^<]*(</text>)')
SPECIAL = {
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

def message_for(now: datetime) -> str:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An offset-aware datetime is required")
    local = now.astimezone(ZONE)
    special = SPECIAL.get((local.month, local.day))
    if special is not None:
        return special
    hour = local.hour
    period = "night" if hour < 6 else "morning" if hour < 12 else "afternoon" if hour < 18 else "evening"
    return PHRASES[period][local.date().toordinal() % len(PHRASES[period])]

def update_footers(now=None, root: Path = ROOT) -> int:
    message = escape(message_for(now if now is not None else datetime.now(timezone.utc)), quote=False)
    pending = []
    for season in SEASONS:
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
