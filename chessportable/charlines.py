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


def piece_name(piece_type: int, lang: Optional[str] = None) -> str:
    """Nama buah catur terlokalisasi (untuk placeholder {piece})."""
    if lang is None:
        from .i18n import get_language
        lang = get_language()
    names = {
        "id": {1: "pion", 2: "kuda", 3: "gajah", 4: "benteng", 5: "menteri"},
        "en": {1: "pawn", 2: "knight", 3: "bishop", 4: "rook", 5: "queen"},
    }
    table = names.get(lang) or names["en"]
    return table.get(abs(piece_type), "bidak" if lang == "id" else "piece")


def pick_line(bot_id: str, event: str, lang: Optional[str] = None, ctx: Optional[dict] = None,
              local: bool = False) -> Optional[str]:
    """Return a random dialogue line for ``bot_id``/``event`` or None.

    local=True: hanya pakai bahasa aktif (tanpa fallback en) -> generic pool
    bahasa lokal tetap jadi cadangan di pemanggil.
    ctx: placeholder seperti {piece} / {best} dalam baris dialog.
    """
    if not bot_id:
        return None
    event = ALIASES.get(event, event)
    if lang is None:
        from .i18n import get_language
        lang = get_language()
    langs = (lang,) if local else (lang, "en")
    for bid in _candidate_ids(bot_id):
        for lng in langs:
            pool = _load(lng).get(bid, {}).get(event)
            if pool:
                line = random.choice(pool)
                if ctx:
                    try:
                        line = line.format(**ctx)
                    except (KeyError, IndexError):
                        pass
                return line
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
