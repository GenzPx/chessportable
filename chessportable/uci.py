from __future__ import annotations

import sys
from typing import Optional

from . import __author__, __version__
from .ai import ChessAI, MATE_SCORE, MATE_THRESHOLD
from .board import Board, WHITE, move_to_uci
from .bots import BOT_BY_KEY, BOTS, BotProfile


def _resolve_uci_bot(value: str) -> BotProfile:
    import re as _re

    v = value.strip()
    if v in BOT_BY_KEY:
        return BOT_BY_KEY[v]
    low = v.lower()
    norm = _re.sub(r"[^a-z0-9]", "", low)
    for b in BOTS:
        if low == b.bot_id or low == b.name.lower() or norm == _re.sub(r"[^a-z0-9]", "", b.name.lower()):
            return b
    return BOT_BY_KEY["0"]


def run_uci_loop(default_bot_key: str = "0") -> int:
    ai = ChessAI()
    board = Board()
    active_bot = _resolve_uci_bot(default_bot_key)
    out = sys.stdout

    def send(line: str) -> None:
        out.write(line + "\n")
        out.flush()

    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0].lower()

        if cmd == "uci":
            send(f"id name ChessPortable {__version__} ({active_bot.name})")
            send(f"id author {__author__}")
            send("option name Bot type string default Jim")
            send("uciok")
        elif cmd == "isready":
            send("readyok")
        elif cmd == "ucinewgame":
            board = Board()
            ai.tt.clear()
        elif cmd == "setoption":
            low_parts = [p.lower() for p in parts]
            if "name" in low_parts and "value" in low_parts:
                ni = low_parts.index("name") + 1
                vi = low_parts.index("value")
                opt_name = " ".join(low_parts[ni:vi])
                opt_val = " ".join(parts[vi + 1 :])
                if opt_name == "bot":
                    active_bot = _resolve_uci_bot(opt_val)
        elif cmd == "position":
            idx = 1
            if idx < len(parts) and parts[idx] == "startpos":
                board = Board()
                idx += 1
            elif idx < len(parts) and parts[idx] == "fen":
                idx += 1
                fen_parts = []
                while idx < len(parts) and parts[idx] != "moves":
                    fen_parts.append(parts[idx])
                    idx += 1
                try:
                    board = Board(" ".join(fen_parts))
                except Exception:
                    board = Board()
            if idx < len(parts) and parts[idx] == "moves":
                for uci_mv in parts[idx + 1 :]:
                    leg = {move_to_uci(m): m for m in board.legal_moves()}
                    if uci_mv in leg:
                        board.make_move(leg[uci_mv], record_san=False)
        elif cmd == "go":
            movetime_sec: Optional[float] = None
            wtime_ms: Optional[int] = None
            btime_ms: Optional[int] = None
            i = 1
            while i < len(parts):
                tok = parts[i].lower()
                if tok == "movetime" and i + 1 < len(parts) and parts[i + 1].isdigit():
                    movetime_sec = max(0.05, int(parts[i + 1]) / 1000.0)
                    i += 2
                elif tok == "wtime" and i + 1 < len(parts) and parts[i + 1].isdigit():
                    wtime_ms = int(parts[i + 1])
                    i += 2
                elif tok == "btime" and i + 1 < len(parts) and parts[i + 1].isdigit():
                    btime_ms = int(parts[i + 1])
                    i += 2
                elif tok == "depth" and i + 1 < len(parts) and parts[i + 1].isdigit():
                    d = int(parts[i + 1])
                    movetime_sec = max(0.08, min(5.0, d * 0.25))
                    i += 2
                else:
                    i += 1
            if movetime_sec is None:
                rem = wtime_ms if board.turn == WHITE else btime_ms
                if rem is not None:
                    movetime_sec = max(0.08, min(3.5, (rem / 1000.0) / 28.0))
            res = ai.choose_move(board, active_bot, time_override=movetime_sec)
            if res.move:
                best_uci = move_to_uci(res.move)
                if abs(res.score_cp) >= MATE_THRESHOLD:
                    plies = max(1, MATE_SCORE - abs(res.score_cp))
                    m_in = (plies + 1) // 2
                    sc_txt = f"mate {m_in if res.score_cp > 0 else -m_in}"
                else:
                    sc_txt = f"cp {res.score_cp}"
                send(f"info depth {res.depth} score {sc_txt} nodes {res.nodes} pv {best_uci}")
                send(f"bestmove {best_uci}")
            else:
                send("bestmove 0000")
        elif cmd == "stop":
            pass
        elif cmd == "quit":
            break
    return 0
