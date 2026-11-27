from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from .board import (
    BLACK,
    BISHOP,
    Board,
    EMPTY,
    IllegalMoveError,
    KING,
    KNIGHT,
    PAWN,
    QUEEN,
    ROOK,
    START_FEN,
    WHITE,
    name_to_sq,
)

HILL_SQUARES: Set[int] = {
    name_to_sq("d4"),
    name_to_sq("e4"),
    name_to_sq("d5"),
    name_to_sq("e5"),
}

_KNIGHT_TABLE: Tuple[Tuple[int, int], ...] = (
    (0, 1), (0, 2), (0, 3), (0, 4),
    (1, 2), (1, 3), (1, 4),
    (2, 3), (2, 4),
    (3, 4),
)

@dataclass(frozen=True)
class OddsPreset:
    key: str
    title: str
    desc: str
    fen: str
    recommended_color: int

ODDS_PRESETS: Tuple[OddsPreset, ...] = (
    OddsPreset(
        key="1",
        title="Bot Tanpa Menteri (Queen Odds)",
        desc="Hitam memulai tanpa Menteri — cocok untuk latihan menyerang bot kuat!",
        fen="rnb1kbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        recommended_color=WHITE,
    ),
    OddsPreset(
        key="2",
        title="Kamu Tanpa Menteri (Tantangan Ekstrem)",
        desc="Kamu memulai tanpa Menteri melawan bot — buktikan keunggulan taktikmu!",
        fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNB1KBNR w KQkq - 0 1",
        recommended_color=WHITE,
    ),
    OddsPreset(
        key="3",
        title="Bot Tanpa Benteng a8 (Rook Odds)",
        desc="Keunggulan satu Benteng untuk melatih konversi kemenangan rapi.",
        fen="1nbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQk - 0 1",
        recommended_color=WHITE,
    ),
    OddsPreset(
        key="4",
        title="Badai Pion (12 Pion Menyerbu!)",
        desc="Pasukan 12 pion putih tanpa Benteng melawan formasi lengkap Hitam!",
        fen="rnbqkbnr/pppppppp/8/8/8/2PPPP2/PPPPPPPP/1NBQKBN1 w kq - 0 1",
        recommended_color=WHITE,
    ),
)

ODDS_BY_KEY: Dict[str, OddsPreset] = {p.key: p for p in ODDS_PRESETS}


def chess960_backrank(sp_id: int) -> str:
    n = sp_id % 960
    pieces: List[Optional[str]] = [None] * 8
    b1 = n % 4
    n //= 4
    pieces[b1 * 2 + 1] = "B"
    b2 = n % 4
    n //= 4
    pieces[b2 * 2] = "B"
    q = n % 6
    n //= 6
    empties = [i for i, p in enumerate(pieces) if p is None]
    pieces[empties[q]] = "Q"
    empties = [i for i, p in enumerate(pieces) if p is None]
    k1, k2 = _KNIGHT_TABLE[n % 10]
    pieces[empties[k1]] = "N"
    pieces[empties[k2]] = "N"
    empties = [i for i, p in enumerate(pieces) if p is None]
    pieces[empties[0]] = "R"
    pieces[empties[1]] = "K"
    pieces[empties[2]] = "R"
    return "".join(p or "" for p in pieces)


def generate_chess960_fen(sp_id: Optional[int] = None) -> Tuple[int, str]:
    if sp_id is None:
        sp_id = random.randint(0, 959)
    else:
        sp_id = int(sp_id) % 960
    white_rank = chess960_backrank(sp_id)
    black_rank = white_rank.lower()
    castle = "KQkq" if white_rank == "RNBQKBNR" else "-"
    fen = f"{black_rank}/pppppppp/8/8/8/8/PPPPPPPP/{white_rank} w {castle} - 0 1"
    return sp_id, fen


def chess960_fen(sp_id: Optional[int] = None) -> str:
    _, fen = generate_chess960_fen(sp_id)
    return fen


def check_variant_outcome(
    board: Board,
    variant: str,
    white_checks: int = 0,
    black_checks: int = 0,
) -> Optional[Tuple[str, str]]:
    if variant == "koth":
        wk = board.king_sq[WHITE]
        bk = board.king_sq[BLACK]
        if wk in HILL_SQUARES:
            return ("1-0", "King of the Hill! Raja Putih menguasai puncak bukit!")
        if bk in HILL_SQUARES:
            return ("0-1", "King of the Hill! Raja Hitam menguasai puncak bukit!")
    elif variant == "three_check":
        if white_checks >= 3:
            return ("1-0", "Three-Check! Putih mencapai 3 kali skak!")
        if black_checks >= 3:
            return ("0-1", "Three-Check! Hitam mencapai 3 kali skak!")
    return None


def _attack_count(board: Board, sq: int, by_side: int) -> int:
    cnt = 0
    r0, f0 = sq >> 3, sq & 7
    pr = r0 - 1 if by_side == WHITE else r0 + 1
    if 0 <= pr < 8:
        pawn = PAWN * by_side
        if f0 > 0 and board.squares[(pr << 3) | (f0 - 1)] == pawn:
            cnt += 1
        if f0 < 7 and board.squares[(pr << 3) | (f0 + 1)] == pawn:
            cnt += 1

    kn = KNIGHT * by_side
    for dr, df in ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)):
        rr, ff = r0 + dr, f0 + df
        if 0 <= rr < 8 and 0 <= ff < 8 and board.squares[(rr << 3) | ff] == kn:
            cnt += 1

    kg = KING * by_side
    for dr in (-1, 0, 1):
        for df in (-1, 0, 1):
            if dr == 0 and df == 0:
                continue
            rr, ff = r0 + dr, f0 + df
            if 0 <= rr < 8 and 0 <= ff < 8 and board.squares[(rr << 3) | ff] == kg:
                cnt += 1

    rk, bs, qn = ROOK * by_side, BISHOP * by_side, QUEEN * by_side
    for dr, df in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        rr, ff = r0 + dr, f0 + df
        while 0 <= rr < 8 and 0 <= ff < 8:
            p = board.squares[(rr << 3) | ff]
            if p != EMPTY:
                if p == rk or p == qn:
                    cnt += 1
                break
            rr += dr
            ff += df

    for dr, df in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        rr, ff = r0 + dr, f0 + df
        while 0 <= rr < 8 and 0 <= ff < 8:
            p = board.squares[(rr << 3) | ff]
            if p != EMPTY:
                if p == bs or p == qn:
                    cnt += 1
                break
            rr += dr
            ff += df

    return cnt


def compute_control_map(board: Board, player_color: int) -> Tuple[Dict[int, int], Tuple[int, int, int]]:
    opp_color = -player_color
    cmap: Dict[int, int] = {}
    mine, theirs, contested = 0, 0, 0
    for sq in range(64):
        a_me = _attack_count(board, sq, player_color)
        a_op = _attack_count(board, sq, opp_color)
        if a_me == 0 and a_op == 0:
            cmap[sq] = 0
        elif a_me > a_op:
            cmap[sq] = 1
            mine += 1
        elif a_op > a_me:
            cmap[sq] = -1
            theirs += 1
        else:
            cmap[sq] = 2
            contested += 1
    return cmap, (mine, theirs, contested)


def parse_pgn_import(pgn_text: str) -> Tuple[Optional[Board], Dict[str, str], Optional[str]]:
    headers: Dict[str, str] = {}
    for m in re.finditer(r'\[([A-Za-z0-9_]+)\s+"([^"]*)"\]', pgn_text):
        headers[m.group(1)] = m.group(2)

    body = re.sub(r'\[[^\]]*\]', ' ', pgn_text)
    body = re.sub(r'\{[^}]*\}', ' ', body)
    body = re.sub(r';[^\n]*', ' ', body)
    while "(" in body and ")" in body:
        new_body = re.sub(r'\([^()]*\)', ' ', body)
        if new_body == body:
            break
        body = new_body
    body = re.sub(r'\$\d+', ' ', body)
    body = re.sub(r'\d+\.+', ' ', body)

    tokens = [tok.strip() for tok in body.split() if tok.strip()]
    start_fen = headers.get("FEN", START_FEN)
    try:
        board = Board(start_fen)
    except Exception:
        return None, headers, "Header FEN pada PGN tidak valid."

    result_tokens = {"1-0", "0-1", "1/2-1/2", "*"}
    applied = 0
    for tok in tokens:
        if tok in result_tokens:
            headers.setdefault("Result", tok)
            break
        clean = tok.rstrip("!?")
        if not clean:
            continue
        try:
            mv = board.parse_move(clean)
        except IllegalMoveError:
            return None, headers, f"Langkah tidak dikenali/tidak sah di PGN: '{tok}' (pada langkah ke-{applied + 1})."
        board.make_move(mv, record_san=True)
        applied += 1

    if applied == 0:
        return None, headers, "Tidak ditemukan langkah catur yang valid di teks PGN."
    return board, headers, None
