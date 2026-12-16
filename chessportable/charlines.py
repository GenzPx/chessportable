"""Per-character dialogue lines, translated to all supported languages.

Data lives in ``chessportable/data/charlines/<lang>.json``.  Structure::

    {"<bot_id>": {"intro": ["...", "..."], "win": ["...", ...], ...}}

Every character carries 28 lines (14 categories x 2) per language.  Lookup
falls back: requested language -> "en" -> legacy bot dialogues.
"""

from __future__ import annotations

import json
import os
import random
from typing import Dict, List, Optional

_DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "charlines")
_cache: Dict[str, Dict[str, Dict[str, List[str]]]] = {}

ALIASES: Dict[str, str] = {
    "captured": "capture",
    "in_check": "check",
    "blunder": "blunder_player",
    "good": "good_player",
    "greeting": "intro",
    "taunt_player": "taunt",
    "victory": "win",
    "defeat": "lose",
    "remis": "draw",
}


def _load(lang: str) -> Dict[str, Dict[str, List[str]]]:
    if lang in _cache:
        return _cache[lang]
    data: Dict[str, Dict[str, List[str]]] = {}
    path = os.path.join(_DATA_DIR, f"{lang}.json")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
        if isinstance(loaded, dict):
            data = loaded
    except (OSError, ValueError):
        data = {}
    _cache[lang] = data
    return data


def _candidate_ids(bot_id: str) -> List[str]:
    ids = [bot_id]
    if bot_id.startswith("adaptive_"):
        ids.append(bot_id[len("adaptive_"):])
    return ids


def pick_line(bot_id: str, event: str, lang: Optional[str] = None) -> Optional[str]:
    """Return a random dialogue line for ``bot_id``/``event`` or None."""
    if not bot_id:
        return None
    event = ALIASES.get(event, event)
    if lang is None:
        from .i18n import get_language
        lang = get_language()
    for bid in _candidate_ids(bot_id):
        for lng in (lang, "en"):
            pool = _load(lng).get(bid, {}).get(event)
            if pool:
                return random.choice(pool)
    return None


def has_lines(bot_id: str, lang: Optional[str] = None) -> bool:
    if lang is None:
        from .i18n import get_language
        lang = get_language()
    return any(_load(lng).get(bid) for bid in _candidate_ids(bot_id) for lng in (lang, "en"))


def available_languages() -> List[str]:
    try:
        return sorted(f[:-5] for f in os.listdir(_DATA_DIR) if f.endswith(".json"))
    except OSError:
        return []
