from __future__ import annotations

import argparse
from datetime import date
import random
import re
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    import readline
except ImportError:
    pass

from . import __author__, __version__
from .ai import ChessAI
from .board import (
    BLACK,
    Board,
    EMPTY,
    FLAG_CASTLE_KING,
    FLAG_CASTLE_QUEEN,
    FLAG_EN_PASSANT,
    IllegalMoveError,
    KNIGHT,
    PAWN,
    PromotionRequiredError,
    QUEEN,
    SAN_CHAR_TO_TYPE,
    WHITE,
    move_flag,
    move_from,
    move_promo,
    move_to,
    move_to_uci,
    name_to_sq,
)
from .bots import (
    BOT_BY_KEY,
    BOTS,
    CORE_BOTS,
    EXTRA_BOTS,
    BotProfile,
    build_custom_bot,
    nearest_bot_for_elo,
)
from .dialogue import react_bot_vs_bot, react_to_bot_move, react_to_player_move
from .evolving import (
    DEFAULT_BRAIN,
    DEFAULT_DNA,
    EvolvingAdaptiveController,
    EvolvingBrain,
    MatchTracker,
    PlayerDNA,
    format_move_callout,
)
from .i18n import (
    LANG_INFO,
    LANG_NATIVE_NAME,
    SUPPORTED_LANGS,
    get_language,
    set_language,
    t,
)
from .lan import get_local_ip, host_lan_game, join_lan_game
from .openings import detect_opening
from .puzzles import PUZZLES, Puzzle, daily_puzzle, puzzles_for_rush, puzzles_near_rating
from .scenarios import SCENARIO_BY_KEY, SCENARIOS
from .storage import (
    TIME_CONTROLS,
    check_match_achievements,
    export_pgn_file,
    get_bot_adaptive_state,
    get_bot_brain,
    get_brain,
    get_dna,
    is_bot_defeated,
    list_saves,
    load_game,
    load_profile,
    record_adaptive_result,
    record_bot_result,
    record_daily_completion,
    record_drill_mastered,
    record_imported_pgn,
    record_knockout_win,
    record_match_history,
    record_per_bot_adaptive_result,
    record_puzzle_blitz_score,
    record_puzzle_rush_score,
    record_variant_win,
    record_vision_score,
    reset_bot_adaptive,
    save_custom_bot,
    save_game,
    save_profile,
    set_bot_brain,
    set_brain,
    set_dna,
    unlock_achievement,
)
from .themes import THEMES, THEME_BY_ID
from .trainer import DRILL_BY_KEY, OPENING_DRILLS
from .uci import run_uci_loop
from .variants import (
    HORDE_FEN,
    ODDS_BY_KEY,
    ODDS_PRESETS,
    apply_atomic_blast,
    atomic_is_capture,
    atomic_legal_moves,
    check_variant_outcome,
    chess960_fen,
    compute_control_map,
    parse_pgn_import,
)
from .vision import (
    ENDGAME_BY_KEY,
    ENDGAME_DRILLS,
    EVAL_QUIZZES,
    random_coord_question,
)
from .ui import (
    BOLD,
    CYAN,
    DIM,
    GRAY,
    GREEN,
    MAGENTA,
    RED,
    RESET,
    WHITE_FG,
    YELLOW,
    clear_screen,
    render_adaptive_roster,
    render_board,
    render_dna_lab,
    render_eval_bar,
    render_extra_bots_menu,
    render_help,
    render_knockout_bracket,
    render_lan_menu,
    render_language_menu,
    render_main_menu,
    render_match_analysis,
    render_match_history,
    render_move_review,
    render_records,
    render_replay_frame,
    render_scenarios_menu,
    render_settings_menu,
    render_trainer_menu,
    render_variants_menu,
    render_vision_menu,
    ring_bell,
)

STYLE_CYCLE = ("unicode", "ascii", "ascii_plain")
STYLE_LABELS = {
    "unicode": "Unicode Berwarna (♔♕♖♗♘♙)",
    "ascii": "ASCII Berwarna (K Q R B N P)",
    "ascii_plain": "ASCII Klasik (Tanpa Background)",
}
TC_KEYS = tuple(TIME_CONTROLS.keys())

def _suggest_similar_moves(board: Board, raw: str) -> List[str]:
    cleaned = re.sub(r"[^a-zA-Z0-9=]", "", raw).lower()
    if not cleaned:
        return []
    legal = board.legal_moves()
    sans = [board.move_to_san(m) for m in legal]
    hits: List[str] = []
    for s in sans:
        sl = s.rstrip("+#").lower()
        if sl.startswith(cleaned[:2]) or (len(cleaned) >= 2 and cleaned[-2:] in sl):
            hits.append(s)
    if not hits and cleaned[0] in "abcdefghnbrqk":
        for s in sans:
            if s.lower().startswith(cleaned[0]):
                hits.append(s)
    return hits[:4]

def _safe_input(prompt: str) -> Optional[str]:
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return None

def _sanitize_net_text(raw: object) -> str:
    s = str(raw)
    s = "".join(ch for ch in s if ch >= " " and ch != "\x7f")
    return s.strip()[:120]

def _norm_name(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())

def _parse_menu_selection(
    raw: str, profile: Dict[str, Any]
) -> Tuple[str, Optional[Any]]:
    cleaned = raw.strip().strip("'\"")
    if not cleaned:
        return ("invalid", "Pilih 0-40, B (Bot Ekstra), A (Adaptif), V (Varian), O (Akademi), K (Gym Visi), M (WiFi LAN), G (Turnamen), P (Puzzle), 2P, D, T, L, R, atau Q.")

    low = cleaned.lower()
    if low in ("q", "quit", "exit"):
        return ("quit", None)
    if low in ("b", "bots", "ekstra", "extra", "more", "lain"):
        return ("extra_bots", None)
    if low in ("r", "rekor", "stats", "record", "records", "achievements"):
        return ("records", None)
    if low in ("l", "load", "saves", "lanjut"):
        return ("load", None)
    if low in ("d", "dna", "gaya", "profil", "lab", "evolving"):
        return ("dna", None)
    if low in ("t", "theme", "themes", "settings", "clock", "jam", "tema"):
        return ("settings", None)
    if low in ("g", "gauntlet", "rush", "boss", "turnamen"):
        return ("gauntlet", None)
    if low in ("p", "puzzle", "puzzles", "tactic", "tactics"):
        return ("puzzles", None)
    if low in ("2p", "pvp", "2player", "local", "vs", "berdua"):
        return ("pvp", None)
    if low in ("c", "daily", "harian"):
        return ("daily", None)
    if low in ("h", "history", "riwayat", "replay"):
        return ("history", None)
    if low in ("f", "fen", "skenario"):
        return ("scenarios", None)
    if low in ("v", "varian", "variant", "variants", "960", "chess960", "koth", "atomic", "horde"):
        return ("variants", None)
    if low in ("o", "akademi", "academy", "trainer", "opening", "latihan", "gambit", "drill"):
        return ("trainer", None)
    if low in ("k", "gym", "visi", "vision", "coord", "endgame"):
        return ("vision", None)
    if low in ("m", "lan", "wifi", "multiplayer", "hotspot"):
        return ("lan", None)
    if low in ("w", "watch", "bvb", "spectate", "tonton"):
        return ("watch", None)
    if low == "lang" or low in ("language", "bahasa") or low.startswith("lang "):
        parts_l = low.split(None, 1)
        return ("lang", parts_l[1].strip() if len(parts_l) > 1 else "")
    if low in ("style", "ascii", "unicode"):
        return ("style", low)
    if low in ("help", "?"):
        return ("help", None)

    if cleaned in BOT_BY_KEY:
        return ("bot", BOT_BY_KEY[cleaned])

    if re.fullmatch(r"(?:a|adaptive|adaptif)\s+(?:list|roster|all|bots|daftar)", low):
        return ("adaptive_roster", None)

    ad_bot_m = re.fullmatch(r"(?:a|adaptive|adaptif)\s*([0-9]{1,2})(?:\s+(fresh|reset))?", low)
    if ad_bot_m and ad_bot_m.group(1) in BOT_BY_KEY:
        key = ad_bot_m.group(1)
        fresh = ad_bot_m.group(2) is not None
        return ("adaptive_bot", (BOT_BY_KEY[key], fresh))

    ad_glob_m = re.fullmatch(r"(?:a|adaptive|adaptif)(?:\s+([0-9]+))?", low)
    if ad_glob_m:
        arg = ad_glob_m.group(1)
        if arg is None:
            return ("adaptive_global", int(profile.get("adaptive_elo", 1000)))
        elo_num = int(arg)
        if 100 <= elo_num <= 9999:
            return ("adaptive_global", elo_num)
        return ("invalid", f"Elo '{arg}' di luar jangkauan. Gunakan A, A 0-40, A list, atau Elo 100-9999.")

    for bot in BOTS:
        if low == bot.bot_id or low == bot.name.lower() or _norm_name(low) == _norm_name(bot.name):
            return ("bot", bot)

    return ("invalid", f"Pilihan '{cleaned}' tidak dikenal. Ketik 0-40, B, A, A 0-40, V, O, K, M, G, P, 2P, D, T, L, atau R.")

def _choose_player_color() -> Optional[int]:
    print(f"\n{BOLD}{t('choose_side')}{RESET}")
    print(f"  ({BOLD}1{RESET}) {WHITE_FG}♔ {t('side_white')}{RESET}")
    print(f"  ({BOLD}2{RESET}) {CYAN}♚ {t('side_black')}{RESET}")
    print(f"  ({BOLD}3{RESET}) {YELLOW}⚄ {t('side_random')}{RESET}")
    ans = _safe_input(f"{BOLD}{t('side_prompt')}{RESET} {DIM}(Enter={t('white')}){RESET}: ")
    if ans is None:
        return None
    low = ans.strip().lower()
    if low in ("", "1", "w", "white", "putih", "p"):
        return WHITE
    if low in ("2", "b", "black", "hitam", "h"):
        return BLACK
    if low in ("3", "r", "random", "acak", "a"):
        chosen = random.choice((WHITE, BLACK))
        label = f"{t('white')} (♔)" if chosen == WHITE else f"{t('black')} (♚)"
        print(f"{CYAN}Pilihan acak: Kamu main {BOLD}{label}{RESET}{CYAN}!{RESET}")
        return chosen
    print(f"{YELLOW}Pilihan tidak dikenali, kamu main Putih duluan ya.{RESET}")
    return WHITE

def _pick_saved_game() -> Optional[Tuple[Board, Dict[str, Any]]]:
    saves = list_saves()
    if not saves:
        print(f"{YELLOW}Belum ada permainan yang disimpan.{RESET}")
        return None
    print(f"\n{BOLD}{CYAN}═══ PERMAINAN TERSIMPAN ═══{RESET}")
    for idx, sv in enumerate(saves, 1):
        mode_tag = (
            f"Adaptif Elo {sv.get('adaptive_elo', '?')}"
            if sv.get("is_adaptive")
            else f"{sv.get('bot_name', '?')} (Elo {sv.get('bot_elo', '?')})"
        )
        turns = (int(sv.get("moves", 0)) + 1) // 2
        print(
            f"  ({BOLD}{idx}{RESET}) {GREEN}{sv['name']}{RESET}  ·  vs {mode_tag}  ·  "
            f"{turns} langkah  ·  {DIM}{sv.get('saved_at', '')}{RESET}"
        )
    ans = _safe_input(f"Pilih nomor atau nama save {DIM}(Enter=batal){RESET}: ")
    if ans is None or not ans.strip():
        return None
    choice = ans.strip()
    slot_name = choice
    if choice.isdigit():
        i = int(choice)
        if 1 <= i <= len(saves):
            slot_name = saves[i - 1]["name"]
        else:
            print(f"{RED}Nomor save tidak valid.{RESET}")
            return None
    try:
        return load_game(slot_name)
    except FileNotFoundError as exc:
        print(f"{RED}{exc}{RESET}")
        return None

def _prompt_promotion(board: Board, matches: List[int]) -> Optional[int]:
    ans = _safe_input(f"{YELLOW}Promosi pion!{RESET} Pilih bidak [Q/R/B/N] {DIM}(Enter=Q){RESET}: ")
    if ans is None:
        return None
    ch = ans.strip().upper() or "Q"
    if ch not in SAN_CHAR_TO_TYPE or ch == "K":
        print(f"{YELLOW}Pilihan tidak valid, promosi ke Menteri (Q).{RESET}")
        ch = "Q"
    wanted = SAN_CHAR_TO_TYPE[ch]
    for mv in matches:
        if move_promo(mv) == wanted:
            return mv
    return matches[0]

def _tokenize_arc_args(arg: str) -> List[str]:
    return [t for t in re.split(r"[\s,;]+", arg.strip()) if t]

def _parse_arc_move(board: Board, tok: str) -> int:
    try:
        return board.parse_move(tok)
    except PromotionRequiredError as prom:
        for mv in prom.moves:
            if move_promo(mv) == QUEEN:
                return mv
        return prom.moves[0]
    except IllegalMoveError:
        if len(tok) >= 3 and tok[0] in ("k", "K"):
            alt = "N" + tok[1:]
            try:
                return board.parse_move(alt)
            except PromotionRequiredError as prom:
                return prom.moves[0]
        if len(tok) >= 3 and tok[0] in ("m", "M"):
            alt = "Q" + tok[1:]
            try:
                return board.parse_move(alt)
            except PromotionRequiredError as prom:
                return prom.moves[0]
        raise

def _filter_legal_moves(board: Board, filter_arg: str) -> Tuple[List[int], int, Set[int]]:

    legal = board.legal_moves()
    filt = filter_arg.strip()
    if not filt:
        return legal, -1, set()

    sq = name_to_sq(filt)
    if sq >= 0:
        matched = [m for m in legal if move_from(m) == sq]
        return matched, sq, {move_to(m) for m in matched}
    if len(filt) == 1 and filt.upper() in SAN_CHAR_TO_TYPE:
        pt = SAN_CHAR_TO_TYPE[filt.upper()]
        matched = [m for m in legal if abs(board.squares[move_from(m)]) == pt]
        return matched, -1, {move_to(m) for m in matched}
    if len(filt) == 1 and filt.lower() == "p":
        matched = [m for m in legal if abs(board.squares[move_from(m)]) == PAWN]
        return matched, -1, {move_to(m) for m in matched}
    matched = [m for m in legal if filt.lower() in board.move_to_san(m).lower()]
    return matched, -1, {move_to(m) for m in matched}

def _format_moves_list(board: Board, moves: List[int], filter_arg: str = "") -> str:
    if not moves:
        return f"{YELLOW}Tidak ada langkah legal yang cocok dengan '{filter_arg}'.{RESET}"
    sans = sorted(board.move_to_san(m) for m in moves)
    lines: List[str] = []
    cur = "  "
    for s in sans:
        if len(cur) + len(s) + 2 > 48:
            lines.append(cur.rstrip())
            cur = "  "
        cur += f"{s:<7}"
    if cur.strip():
        lines.append(cur.rstrip())
    return f"{BOLD}{CYAN}Langkah legal ({len(sans)}):{RESET}\n" + "\n".join(lines)

def _format_pgn_history(board: Board) -> str:
    if not board.san_history:
        return f"{DIM}Belum ada langkah dimainkan.{RESET}"
    parts: List[str] = []
    sh = board.san_history
    for i in range(0, len(sh), 2):
        num = (i // 2) + 1
        w = sh[i]
        b = sh[i + 1] if i + 1 < len(sh) else ""
        parts.append(f"{num}. {w}" + (f" {b}" if b else ""))
    lines: List[str] = []
    cur = ""
    for p in parts:
        if len(cur) + len(p) + 2 > 52:
            lines.append(cur.rstrip())
            cur = ""
        cur += p + "  "
    if cur.strip():
        lines.append(cur.rstrip())
    return f"{BOLD}{CYAN}Riwayat Langkah:{RESET}\n" + "\n".join(lines)

def run_language_picker(profile: Dict[str, Any], direct_arg: str = "") -> None:
    if direct_arg:
        arg_l = direct_arg.strip().lower()
        if arg_l == "auto":
            profile["language"] = "auto"
            resolved = set_language("auto")
            save_profile(profile)
            print(f"{GREEN}{t('lang_changed', name=t('auto_lang_lbl', native=LANG_NATIVE_NAME.get(resolved, resolved)))}{RESET}")
            return
        if arg_l in SUPPORTED_LANGS:
            profile["language"] = arg_l
            set_language(arg_l)
            save_profile(profile)
            print(f"{GREEN}{t('lang_changed', name=LANG_NATIVE_NAME.get(arg_l, arg_l))}{RESET}")
            return
        if arg_l.isdigit() and 1 <= int(arg_l) <= len(LANG_INFO):
            code = LANG_INFO[int(arg_l) - 1][0]
            profile["language"] = code
            set_language(code)
            save_profile(profile)
            print(f"{GREEN}{t('lang_changed', name=LANG_NATIVE_NAME.get(code, code))}{RESET}")
            return

    while True:
        clear_screen()
        print(render_language_menu(profile))
        print()
        ans = _safe_input(f"{BOLD}{CYAN}{t('set_lang').strip()} > {RESET}")
        if ans is None:
            return
        low = ans.strip().lower()
        if low in ("", "q", "back", "menu"):
            return
        if low in ("0", "auto"):
            profile["language"] = "auto"
            resolved = set_language("auto")
            save_profile(profile)
            print(f"{GREEN}{t('lang_changed', name=t('auto_lang_lbl', native=LANG_NATIVE_NAME.get(resolved, resolved)))}{RESET}")
            time.sleep(0.35)
            return
        if low.isdigit() and 1 <= int(low) <= len(LANG_INFO):
            code = LANG_INFO[int(low) - 1][0]
            profile["language"] = code
            set_language(code)
            save_profile(profile)
            print(f"{GREEN}{t('lang_changed', name=LANG_NATIVE_NAME.get(code, code))}{RESET}")
            time.sleep(0.35)
            return
        if low in SUPPORTED_LANGS:
            profile["language"] = low
            set_language(low)
            save_profile(profile)
            print(f"{GREEN}{t('lang_changed', name=LANG_NATIVE_NAME.get(low, low))}{RESET}")
            time.sleep(0.35)
            return


def run_settings_loop(profile: Dict[str, Any]) -> None:
    while True:
        clear_screen()
        print(render_settings_menu(profile))
        print()
        ans = _safe_input(f"{BOLD}{CYAN}> {RESET}")
        if ans is None:
            return
        low = ans.strip().lower()
        if low in ("0", "", "q", "back", "menu"):
            return
        if low in ("l", "lang", "language", "bahasa"):
            run_language_picker(profile)
            continue
        if low.isdigit() and 1 <= int(low) <= len(THEMES):
            chosen = THEMES[int(low) - 1]
            profile["theme"] = chosen.theme_id
            save_profile(profile)
            print(f"{GREEN}Tema diubah ke {chosen.name}!{RESET}")
            continue
        if low == "s":
            cur = profile.get("board_style", "unicode")
            nxt = STYLE_CYCLE[(STYLE_CYCLE.index(cur) + 1) % len(STYLE_CYCLE)] if cur in STYLE_CYCLE else "unicode"
            profile["board_style"] = nxt
            save_profile(profile)
            continue
        if low == "c":
            cur = profile.get("time_control", "unlimited")
            idx = TC_KEYS.index(cur) if cur in TC_KEYS else 0
            profile["time_control"] = TC_KEYS[(idx + 1) % len(TC_KEYS)]
            save_profile(profile)
            continue
        if low == "e":
            profile["show_eval"] = not bool(profile.get("show_eval", True))
            save_profile(profile)
            continue
        if low == "m":
            profile["show_grades"] = not bool(profile.get("show_grades", True))
            save_profile(profile)
            continue
        if low in ("g", "guard", "aman"):
            profile["blunder_guard"] = not bool(profile.get("blunder_guard", False))
            save_profile(profile)
            continue
        if low == "b":
            profile["sound_bell"] = not bool(profile.get("sound_bell", False))
            save_profile(profile)
            continue


def run_dna_lab(profile: Dict[str, Any]) -> None:
    while True:
        clear_screen()
        print(render_dna_lab(profile))
        print()
        ans = _safe_input(
            f"{DIM}[Enter] Kembali  |  'daftar' Adaptif 0-29  |  'reset-memori'  |  'reset-gaya':{RESET} "
        )
        if ans is None:
            return
        low = ans.strip().lower()
        if low in ("roster", "list", "bots", "a", "daftar"):
            clear_screen()
            print(render_adaptive_roster(profile))
            print()
            _safe_input(f"{DIM}Tekan Enter untuk kembali...{RESET}")
            continue
        if low in ("reset-brain", "reset-memori"):
            set_brain(profile, EvolvingBrain(DEFAULT_BRAIN))
            save_profile(profile)
            print(f"{YELLOW}Ingatan lawan adaptif sudah direset seperti baru kenalan.{RESET}")
            time.sleep(0.6)
            continue
        if low in ("reset-dna", "reset-gaya"):
            set_dna(profile, PlayerDNA(DEFAULT_DNA))
            save_profile(profile)
            print(f"{YELLOW}Catatan gaya mainmu sudah dibersihkan.{RESET}")
            time.sleep(0.6)
            continue
        return

def run_coach_session(
    profile: Dict[str, Any],
    tracker: MatchTracker,
    dna: PlayerDNA,
    outcome: str,
) -> None:
    print()
    print(f"{BOLD}{CYAN}═════════ SESI PELATIH ═════════{RESET}")
    rank, rank_lbl, rank_color = tracker.match_rank()
    acc = tracker.accuracy_percent()
    print(f"  Performa tadi : {rank_color}{BOLD}[ {rank} ] {rank_lbl}{RESET} · Akurasi {acc}%")
    counts = tracker.grade_counts()
    print(
        f"  Rincian       : {GREEN}! {counts['!']}{RESET}  {CYAN}!! {counts['!!']}{RESET}  "
        f"{YELLOW}?! {counts['?!']}{RESET}  {RED}? {counts['?']}  ?? {counts['??']}{RESET}  "
        f"{MAGENTA}✕ {counts['✕']}{RESET}"
    )
    weak = dna.weakest_phase()
    strong = dna.strongest_phase()
    print(f"\n  {BOLD}{YELLOW}📊 Profil gaya mainmu:{RESET} {dna.archetype()[0]} {DIM}({dna.archetype()[1]}){RESET}")
    print(f"  Fase terkuat  : {GREEN}{strong}{RESET}  ·  Fase perlu latihan : {RED}{weak}{RESET}")

    plan: List[str] = []
    if weak == "Pembukaan":
        plan.append("Buka menu {O} Akademi Pembukaan — kuasai 3-5 jalur favoritmu sampai lancar.")
        plan.append("Hafalkan 1 rencana per pembukaan (misal: serangan sayap raja / mayoritas pion).")
    if weak == "Tengah":
        plan.append("Rutin {P} Puzzle Taktik (minimal 5 soal/hari) untuk tajam membaca kombinasi.")
        plan.append("Sebelum melangkah, cek 3 ancaman lawan: skak, makan gratis, garpu (fork).")
    if weak == "Akhir":
        plan.append("Masuk {K} Gym Visi → Lab Endgame: Raja+Pion, Rook vs Pion, Gajah vs Kuda.")
        plan.append("Latihan kunci: aktivasi raja di endgame & pion yang lolos (passed pawn).")
    if counts["??"] + counts["?"] >= 3:
        plan.append("Aktifkan Pelindung Blunder (ketik 'guard' saat main) supaya langkah berisiko diingatkan.")
        plan.append("Setelah game, pakai {U} Ulangi Blunder untuk menebus kesalahan tadi.")
    if counts["✕"] >= 1:
        plan.append("Kamu sering melewatkan peluang menang — saat posisi unggul, cari langkah paksa (skak/makan).")
    if not plan:
        plan.append("Pertahankan ritme ini! Tantang bot 1 level di atas untuk mengukur progresmu.")
    print(f"\n  {BOLD}{GREEN}🎯 Rencana latihan pelatih:{RESET}")
    for i, item in enumerate(plan, 1):
        print(f"   {i}. {item}")

    top_ops = dna.top_openings(limit=3)
    if top_ops:
        ops_txt = " · ".join(f"{name} ({cnt}x)" for name, cnt in top_ops)
        print(f"\n  {DIM}Pembukaan favoritmu: {ops_txt}{RESET}")
    arch_danger = dna.archetype()[0]
    print(f"  {DIM}Sesi ini tercatat di DNA-mu ({arch_danger}) — lawan adaptif akan mempelajarinya!{RESET}")
    print()
    _safe_input(f"{DIM}Tekan Enter untuk kembali...{RESET}")


def _solve_single_puzzle(
    puzzle: Puzzle,
    profile: Dict[str, Any],
    banner_prefix: str,
    allow_hints: bool = True,
    max_attempts: Optional[int] = None,
) -> Tuple[str, bool]:
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    board = Board(puzzle.fen)
    player_color = board.turn
    step = 0
    failed_once = False
    attempts_left = max_attempts
    status_note: Optional[str] = f"{YELLOW}◎ Tugas: {puzzle.theme} — Temukan langkah terbaik!{RESET}"
    highlight_targets: Set[int] = set()
    highlight_origin = -1

    while step < len(puzzle.solution):
        clear_screen()
        print(
            render_board(
                board,
                bot=None,
                player_color=player_color,
                style=style,
                theme_id=theme_id,
                show_eval=False,
                status_note=status_note,
                highlight_targets=highlight_targets,
                highlight_origin=highlight_origin,
                banner_title=banner_prefix,
            )
        )
        print()
        highlight_targets = set()
        highlight_origin = -1

        side_txt = "Putih" if player_color == WHITE else "Hitam"
        hint_lbl = " / hint / moves" if allow_hints else ""
        raw = _safe_input(f"{BOLD}Puzzle ({side_txt}){RESET} {DIM}[langkah{hint_lbl} / skip / menu]{RESET}: ")
        if raw is None:
            return ("quit", failed_once)
        cmd_raw = raw.strip()
        if not cmd_raw:
            continue
        parts = cmd_raw.split()
        cmd = parts[0].lower()
        arg = " ".join(parts[1:]).strip()

        if cmd in ("q", "quit", "exit"):
            return ("quit", failed_once)
        if cmd in ("m", "menu", "back"):
            return ("menu", failed_once)
        if cmd in ("skip", "next"):
            return ("skip", True)
        if allow_hints and cmd in ("h", "hint"):
            expected_uci = puzzle.solution[step]
            highlight_origin = name_to_sq(expected_uci[:2])
            highlight_targets = {name_to_sq(expected_uci[2:4])}
            status_note = f"{CYAN}★ Petunjuk: {puzzle.hint} (lihat kotak yang disorot!){RESET}"
            continue
        if allow_hints and cmd == "moves":
            matched, origin, targets = _filter_legal_moves(board, arg)
            highlight_origin = origin
            highlight_targets = targets
            status_note = _format_moves_list(board, matched, arg)
            continue
        if cmd in ("style", "unicode", "ascii"):
            idx = STYLE_CYCLE.index(style) if style in STYLE_CYCLE else 0
            style = STYLE_CYCLE[(idx + 1) % len(STYLE_CYCLE)]
            profile["board_style"] = style
            save_profile(profile)
            continue

        try:
            mv = board.parse_move(cmd_raw)
        except PromotionRequiredError as prom:
            picked = _prompt_promotion(board, prom.moves)
            if picked is None:
                continue
            mv = picked
        except IllegalMoveError as exc:
            sugg = _suggest_similar_moves(board, cmd_raw)
            sugg_txt = f" {DIM}(Mungkin: {', '.join(sugg)}?){RESET}" if sugg else ""
            status_note = f"{BOLD}{RED}Illegal!{RESET} {RED}{exc}{RESET}{sugg_txt}"
            continue

        uci = move_to_uci(mv)
        expected_uci = puzzle.solution[step]
        is_alt_mate = False
        if step == len(puzzle.solution) - 1 and puzzle.must_mate:
            b_test = board.copy()
            b_test.make_move(mv, record_san=False)
            if b_test.is_checkmate():
                is_alt_mate = True

        if uci == expected_uci or is_alt_mate:
            san = board.move_to_san(mv)
            board.make_move(mv, record_san=True)
            step += 1
            if step < len(puzzle.solution):
                reply_uci = puzzle.solution[step]
                legal_map = {move_to_uci(m): m for m in board.legal_moves()}
                reply_mv = legal_map[reply_uci]
                reply_san = board.move_to_san(reply_mv)
                board.make_move(reply_mv, record_san=True)
                step += 1
                status_note = f"{GREEN}✔ Tepat ({san})! Lawan membalas: {BOLD}{reply_san}{RESET} — Lanjutkan!"
            else:
                clear_screen()
                print(
                    render_board(
                        board,
                        bot=None,
                        player_color=player_color,
                        style=style,
                        theme_id=theme_id,
                        show_eval=False,
                        status_note=f"{GREEN}✔ Langkah pemenang: {BOLD}{san}{RESET}",
                        banner_title=f"{BOLD}{GREEN}★ PUZZLE SELESAI: {puzzle.title}!{RESET}",
                    )
                )
                return ("solved", failed_once)
        else:
            failed_once = True
            if attempts_left is not None:
                attempts_left -= 1
                if attempts_left <= 0:
                    return ("failed", True)
                status_note = f"{RED}✖ Belum tepat! Sisa percobaan: {attempts_left}.{RESET}"
            else:
                status_note = f"{RED}✖ Bukan langkah terbaik di puzzle ini! Coba lagi atau ketik 'hint'.{RESET}"
    return ("solved", failed_once)


def run_daily_challenge(profile: Dict[str, Any]) -> None:
    today = date.today().isoformat()
    puz = daily_puzzle(today)
    cur_streak = int(profile.get("daily_streak", 0))
    already = str(profile.get("daily_last_date", "")) == today
    tag = f" {GREEN}(Sudah tuntas hari ini!){RESET}" if already else ""
    banner = (
        f"{BOLD}{YELLOW}☀ TANTANGAN HARIAN ({today}) · {puz.title}{RESET}  "
        f"{DIM}(Streak: {cur_streak} hari · Rating {puz.rating}){RESET}{tag}"
    )
    res, _ = _solve_single_puzzle(puz, profile, banner, allow_hints=True)
    if res == "solved":
        new_streak, unlocked = record_daily_completion(profile, today)
        print(f"\n{BOLD}{GREEN}★ Mantap! Tantangan Harian {today} tuntas!{RESET} {CYAN}Streak Harian: {new_streak} hari berturut-turut!{RESET}")
        if unlocked:
            print(f"{BOLD}{YELLOW}🏆 MEDALI BARU: ☀ Rajin Latihan!{RESET}")
        _safe_input(f"\n{DIM}Tekan Enter untuk kembali ke menu...{RESET}")


def run_puzzle_rush(profile: Dict[str, Any]) -> None:
    lives = 3
    score = 0
    best = int(profile.get("puzzle_rush_best", 0))
    queue = puzzles_for_rush()
    for idx, puz in enumerate(queue, 1):
        hearts = f"{RED}{'♥ ' * lives}{GRAY}{'♡ ' * (3 - lives)}{RESET}"
        banner = (
            f"{BOLD}{MAGENTA}⚡ PUZZLE BERTAHAN (3 NYAWA){RESET}  {hearts}  "
            f"{BOLD}{GREEN}Skor: {score}{RESET}  {DIM}(Terbaik: {best} · #{idx} {puz.title}){RESET}"
        )
        res, _ = _solve_single_puzzle(puz, profile, banner, allow_hints=False, max_attempts=1)
        if res in ("quit", "menu"):
            break
        if res == "solved":
            score += 1
            print(f"\n{BOLD}{GREEN}✔ Benar! Skor: {score}{RESET}")
            if sys.stdout.isatty():
                time.sleep(0.55)
        else:
            lives -= 1
            print(f"\n{BOLD}{RED}✖ Kurang tepat! Nyawa berkurang ({lives} tersisa).{RESET}")
            if sys.stdout.isatty():
                time.sleep(0.75)
            if lives <= 0:
                break

    new_best, unlocked = record_puzzle_rush_score(profile, score)
    clear_screen()
    print(f"{BOLD}{MAGENTA}═══ HASIL PUZZLE BERTAHAN ═══{RESET}")
    print(f"  Skor Akhir Kamu : {BOLD}{GREEN}{score}{RESET}")
    print(f"  Rekor Terbaik   : {BOLD}{YELLOW}{new_best}{RESET}")
    if unlocked:
        print(f"  {BOLD}{YELLOW}🏆 MEDALI BARU: ⚡ Taktik Tanpa Henti!{RESET}")
    print()
    _safe_input(f"{DIM}Tekan Enter untuk kembali ke menu...{RESET}")


def run_puzzle_blitz(profile: Dict[str, Any], duration_sec: float = 180.0) -> None:
    score = 0
    misses = 0
    best = int(profile.get("puzzle_blitz_best", 0))
    deadline = time.monotonic() + duration_sec
    queue = puzzles_for_rush()
    for idx, puz in enumerate(queue, 1):
        rem = deadline - time.monotonic()
        if rem <= 0:
            break
        mins = int(rem) // 60
        secs = int(rem) % 60
        banner = (
            f"{BOLD}{CYAN}⏱ PUZZLE BLITZ 3 MENIT{RESET}  "
            f"{BOLD}{YELLOW}{mins:02d}:{secs:02d}{RESET}  "
            f"{BOLD}{GREEN}Skor: {score}{RESET}  {DIM}(Terbaik: {best} · #{idx} {puz.title}){RESET}"
        )
        res, _ = _solve_single_puzzle(puz, profile, banner, allow_hints=False, max_attempts=1)
        if time.monotonic() >= deadline:
            if res == "solved":
                score += 1
            print(f"\n{BOLD}{YELLOW}⏰ WAKTU HABIS!{RESET}")
            break
        if res in ("quit", "menu"):
            break
        if res == "solved":
            score += 1
            print(f"\n{BOLD}{GREEN}✔ Benar! Skor: {score}{RESET}")
            if sys.stdout.isatty():
                time.sleep(0.35)
        else:
            misses += 1
            print(f"\n{BOLD}{RED}✖ Kurang tepat! Lanjut soal berikutnya...{RESET}")
            if sys.stdout.isatty():
                time.sleep(0.45)

    new_best, unlocked = record_puzzle_blitz_score(profile, score)
    clear_screen()
    print(f"{BOLD}{CYAN}═══ HASIL PUZZLE BLITZ 3 MENIT ═══{RESET}")
    print(f"  Skor Akhir Kamu : {BOLD}{GREEN}{score}{RESET} {DIM}(Salah: {misses}){RESET}")
    print(f"  Rekor Terbaik   : {BOLD}{YELLOW}{new_best}{RESET}")
    if unlocked:
        print(f"  {BOLD}{YELLOW}🏆 MEDALI BARU: ⏱ Kilat Taktik!{RESET}")
    print()
    _safe_input(f"{DIM}Tekan Enter untuk kembali ke menu...{RESET}")


def run_mistake_retake(
    ai: ChessAI, entry: Dict[str, Any], profile: Dict[str, Any]
) -> None:
    uci_hist = list(entry.get("uci_history", []))
    if not uci_hist:
        print(f"{YELLOW}Pertandingan ini belum punya catatan langkah untuk dianalisis.{RESET}")
        _safe_input(f"{DIM}Tekan Enter...{RESET}")
        return
    start_fen = entry.get("start_fen") or None
    p_color = WHITE if entry.get("player_color", "white") == "white" else BLACK
    print(f"\n{CYAN}🔍 Memindai langkah demi langkah untuk mencari kesalahan/blunder...{RESET}")
    findings = ai.analyze_full_game(start_fen, uci_hist, target_color=p_color, think_per_move=0.07)
    if not findings:
        print(f"{GREEN}★ Luar biasa! Tidak ditemukan blunder besar di pertandingan ini!{RESET}")
        _safe_input(f"{DIM}Tekan Enter untuk kembali...{RESET}")
        return

    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    fixed = 0
    for idx, f in enumerate(findings, 1):
        b = Board(f["fen"])
        best_uci = f["best_uci"]
        best_san = f["best_san"]
        status_note: Optional[str] = (
            f"{RED}✖ Di langkah #{f['turn_num']} kamu main {BOLD}{f['played_san']}{RESET}{RED} "
            f"({f['severity']} · -{f['cp_loss'] / 100.0:.1f} pion). Cari langkah lebih tajam!{RESET}"
        )
        highlight_targets: Set[int] = set()
        highlight_origin = -1
        while True:
            clear_screen()
            banner = (
                f"{BOLD}{YELLOW}🔄 LATIHAN ULANG BLUNDER ({idx}/{len(findings)}) · "
                f"Langkah #{f['turn_num']}{RESET}"
            )
            print(
                render_board(
                    b,
                    bot=None,
                    player_color=f["color"],
                    style=style,
                    theme_id=theme_id,
                    show_eval=False,
                    status_note=status_note,
                    highlight_targets=highlight_targets,
                    highlight_origin=highlight_origin,
                    banner_title=banner,
                )
            )
            print()
            highlight_targets = set()
            highlight_origin = -1
            ans = _safe_input(
                f"{BOLD}{GREEN}Langkah perbaikanmu{RESET} {DIM}(hint / skip / quit){RESET}: "
            )
            if ans is None:
                return
            low = ans.strip().lower()
            if low in ("q", "quit", "m", "menu"):
                return
            if low in ("s", "skip", "lewati"):
                print(f"{CYAN}Saran engine di posisi ini: {BOLD}{best_san}{RESET}")
                break
            if low in ("h", "hint", "saran"):
                leg = {move_to_uci(m): m for m in b.legal_moves()}
                if best_uci in leg:
                    bm = leg[best_uci]
                    highlight_origin = move_from(bm)
                    highlight_targets = {move_to(bm)}
                status_note = f"{YELLOW}💡 Petunjuk: Pertimbangkan {BOLD}{best_san}{RESET}!"
                continue
            try:
                mv = b.parse_move(ans.strip())
            except PromotionRequiredError as prom:
                mv = prom.moves[0]
            except IllegalMoveError as exc:
                status_note = f"{RED}✖ {exc}{RESET}"
                continue

            if move_to_uci(mv) == best_uci:
                fixed += 1
                print(f"\n{BOLD}{GREEN}✔ TEBUSAN SEMPURNA! {best_san} jauh lebih tajam dari {f['played_san']}!{RESET}")
                if unlock_achievement(profile, "blunder_redeemed"):
                    save_profile(profile)
                    print(f"{BOLD}{YELLOW}🏆 MEDALI BARU: 🔄 Belajar dari Blunder!{RESET}")
                _safe_input(f"{DIM}Tekan Enter untuk lanjut...{RESET}")
                break
            cp_loss, _, _, _ = ai.evaluate_player_move(b, mv, think_time=0.08)
            if cp_loss <= 65:
                fixed += 1
                san_ok = b.move_to_san(mv)
                print(f"\n{BOLD}{GREEN}✔ Jauh lebih solid! {san_ok} (top engine: {best_san})!{RESET}")
                if unlock_achievement(profile, "blunder_redeemed"):
                    save_profile(profile)
                    print(f"{BOLD}{YELLOW}🏆 MEDALI BARU: 🔄 Belajar dari Blunder!{RESET}")
                _safe_input(f"{DIM}Tekan Enter untuk lanjut...{RESET}")
                break
            status_note = (
                f"{RED}✖ {b.move_to_san(mv)} masih belum optimal (-{cp_loss / 100.0:.1f} pion). "
                f"Coba lagi atau ketik 'hint'!{RESET}"
            )

    print(f"\n{BOLD}{GREEN}★ Latihan Ulang selesai: {fixed}/{len(findings)} kesalahan berhasil kamu perbaiki!{RESET}")
    _safe_input(f"{DIM}Tekan Enter untuk kembali...{RESET}")


def run_replay_viewer(
    entry: Dict[str, Any], profile: Dict[str, Any], ai: Optional[ChessAI] = None
) -> None:
    start_fen = entry.get("start_fen") or None
    uci_hist = list(entry.get("uci_history", []))
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    flipped = False

    boards: List[Board] = [Board(start_fen)]
    cur = Board(start_fen)
    for uci in uci_hist:
        leg = {move_to_uci(m): m for m in cur.legal_moves()}
        if uci not in leg:
            break
        cur.make_move(leg[uci], record_san=True)
        boards.append(cur.copy())

    total = len(boards) - 1
    step = 0
    while True:
        clear_screen()
        print(
            render_replay_frame(
                board=boards[step],
                entry=entry,
                step=step,
                total_steps=total,
                style=style,
                theme_id=theme_id,
                flipped=flipped,
            )
        )
        print()
        print(f"  {DIM}Kontrol: Enter/D=Maju · A=Mundur · 0=Awal · 9=Akhir · F=Putar · U=Ulangi Blunder · Q=Keluar{RESET}")
        raw = _safe_input(f"{BOLD}{CYAN}Replay [{step}/{total}] > {RESET}")
        if raw is None:
            return
        low = raw.strip().lower()
        if low in ("q", "quit", "exit", "m", "menu"):
            return
        if low in ("u", "analisis", "blunder", "retry"):
            run_mistake_retake(ai or ChessAI(), entry, profile)
            continue
        if low in ("", "d", "n", "next", ">", "+"):
            step = min(total, step + 1)
        elif low in ("a", "p", "prev", "back", "<", "-"):
            step = max(0, step - 1)
        elif low in ("0", "start", "awal"):
            step = 0
        elif low in ("9", "end", "akhir"):
            step = total
        elif low in ("f", "flip", "putar"):
            flipped = not flipped
        elif low.isdigit():
            step = max(0, min(total, int(low)))


def run_history_mode(profile: Dict[str, Any]) -> None:
    while True:
        clear_screen()
        print(render_match_history(profile))
        print()
        hist = profile.get("match_history", [])
        prompt = (
            f"{BOLD}{CYAN}Pilih nomor (1-{len(hist)}), 'I' Impor PGN, atau Enter=Kembali: {RESET}"
            if hist
            else f"{BOLD}{CYAN}Ketik 'I' untuk Impor PGN atau Enter=Kembali: {RESET}"
        )
        raw = _safe_input(prompt)
        if raw is None or not raw.strip():
            return
        low = raw.strip().lower()
        if low in ("i", "import", "impor", "pgn"):
            src = _safe_input(
                f"{BOLD}Tempel teks PGN atau path file .pgn{RESET} {DIM}(Enter=batal){RESET}: "
            )
            if not src or not src.strip():
                continue
            pgn_text = src.strip()
            from pathlib import Path
            maybe_file = Path(pgn_text).expanduser()
            if maybe_file.is_file():
                try:
                    pgn_text = maybe_file.read_text(encoding="utf-8", errors="ignore")
                except OSError as exc:
                    print(f"{RED}Gagal baca file: {exc}{RESET}")
                    _safe_input(f"{DIM}Tekan Enter...{RESET}")
                    continue
            imp_board, imp_headers, imp_err = parse_pgn_import(pgn_text)
            if imp_err or imp_board is None:
                print(f"{RED}Gagal impor PGN: {imp_err}{RESET}")
                _safe_input(f"{DIM}Tekan Enter...{RESET}")
            else:
                entry = record_imported_pgn(profile, imp_board, imp_headers)
                print(
                    f"{GREEN}✔ PGN berhasil diimpor! ({len(imp_board.move_history)} ply · "
                    f"{imp_headers.get('White', 'Putih')} vs {imp_headers.get('Black', 'Hitam')}){RESET}"
                )
                run_replay_viewer(entry, profile)
            continue
        if raw.strip().isdigit():
            idx = int(raw.strip())
            if 1 <= idx <= len(hist):
                run_replay_viewer(hist[idx - 1], profile)
                continue
        print(f"{YELLOW}Nomor riwayat tidak ditemukan.{RESET}")


def _pick_bot_prompt(label: str, default_key: str) -> Optional[BotProfile]:
    default_bot = BOT_BY_KEY[default_key]
    raw = _safe_input(
        f"{BOLD}{label}{RESET} [0-29 atau nama, Enter={default_bot.name} ({default_bot.elo})]: "
    )
    if raw is None:
        return None
    s = raw.strip()
    if not s:
        return default_bot
    if s in BOT_BY_KEY:
        return BOT_BY_KEY[s]
    low = s.lower()
    for b in BOTS:
        if low == b.bot_id or low == b.name.lower() or _norm_name(low) == _norm_name(b.name):
            return b
    print(f"{YELLOW}Bot tidak dikenal, memakai {default_bot.name}.{RESET}")
    return default_bot


def run_watch_bvb_mode(ai: ChessAI, profile: Dict[str, Any]) -> None:
    clear_screen()
    print(f"{BOLD}{MAGENTA}╔══════════════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{MAGENTA}║{RESET}         {BOLD}{WHITE_FG}♟  MEJA PENONTON: BOT VS BOT{RESET}             {BOLD}{MAGENTA}║{RESET}")
    print(f"{BOLD}{MAGENTA}╚══════════════════════════════════════════════════╝{RESET}")
    print()
    print(f"{DIM}Pilih 2 bot mana saja dari 41 bot (0-40 atau nama, mis: 4, 21, 39, 40, fangs, unc george).{RESET}")
    w_bot = _pick_bot_prompt("Bot Putih (♔)", "4")
    if w_bot is None:
        return
    b_bot = _pick_bot_prompt("Bot Hitam (♚)", "13")
    if b_bot is None:
        return

    print(f"\n{BOLD}Pilih kecepatan tonton:{RESET}")
    print(f"  ({BOLD}1{RESET}) Langkah per Enter {DIM}(kendali penuh){RESET}")
    print(f"  ({BOLD}2{RESET}) Otomatis Cepat    {DIM}(0.35 detik/langkah){RESET}")
    print(f"  ({BOLD}3{RESET}) Otomatis Santai   {DIM}(0.90 detik/langkah){RESET}")
    spd = _safe_input(f"Pilihan [1/2/3] {DIM}(Enter=1){RESET}: ")
    if spd is None:
        return
    auto_delay: Optional[float] = None
    if spd.strip() == "2":
        auto_delay = 0.35
    elif spd.strip() == "3":
        auto_delay = 0.90

    board = Board()
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    opening_eco, opening_name = "", ""
    last_eval_cp = 0
    last_eval_side = WHITE
    bot_msg: Optional[str] = f"Duel seru dimulai! {w_bot.name} (♔) menghadapi {b_bot.name} (♚)!"
    speaker_bot = w_bot
    max_plies = 120

    w_lbl = f"{w_bot.color_code}[✦]{RESET} {BOLD}{w_bot.name}{RESET} {DIM}Elo {w_bot.elo}{RESET} (Putih)"
    b_lbl = f"{b_bot.color_code}[✦]{RESET} {BOLD}{b_bot.name}{RESET} {DIM}Elo {b_bot.elo}{RESET} (Hitam)"

    while len(board.move_history) < max_plies:
        res = board.game_result()
        if res is not None:
            res_code, reason = res
            clear_screen()
            banner = f"{BOLD}{MAGENTA}★ DUEL SELESAI: {w_bot.name} ({w_bot.elo}) vs {b_bot.name} ({b_bot.elo}){RESET}"
            op_lbl = f"{opening_eco} · {opening_name}" if opening_name else None
            print(
                render_board(
                    board, speaker_bot, WHITE, style=style, theme_id=theme_id,
                    eval_cp=last_eval_cp, eval_side=last_eval_side, show_eval=True,
                    banner_title=banner, opening_label=op_lbl,
                    status_note=f"{BOLD}{YELLOW}Hasil Akhir: {res_code} ({reason}){RESET}",
                    bot_message=bot_msg,
                    white_label=w_lbl, black_label=b_lbl,
                )
            )
            if unlock_achievement(profile, "spectator"):
                print(f"\n{BOLD}{YELLOW}🏆 MEDALI BARU: ♟ Penonton Setia!{RESET}")
            _safe_input(f"\n{DIM}Tekan Enter untuk kembali ke menu...{RESET}")
            return

        mover = w_bot if board.turn == WHITE else b_bot
        opp = b_bot if board.turn == WHITE else w_bot
        ai_side = board.turn
        prev_op = opening_name

        sr = ai.choose_move(board, mover, time_override=0.22)
        if sr.move == 0:
            break
        cap = board.squares[move_to(sr.move)]
        san = board.move_to_san(sr.move)
        board.make_move(sr.move, record_san=True)
        if len(board.move_history) <= 24:
            hit = detect_opening(board)
            if hit:
                opening_eco, opening_name = hit
        last_eval_cp = sr.score_cp
        last_eval_side = ai_side

        line = react_bot_vs_bot(
            mover=mover, opponent=opp, san=san, ply=len(board.move_history),
            captured_piece=cap, gave_check=board.in_check(),
            opening_name=opening_name, opening_just_changed=(opening_name != prev_op),
        )
        if line is not None:
            bot_msg = line
            speaker_bot = mover

        clear_screen()
        banner = f"{BOLD}{MAGENTA}♟ DUEL: {w_bot.name} ({w_bot.elo}) ♔  vs  ♚ {b_bot.name} ({b_bot.elo}){RESET}"
        op_lbl = f"{opening_eco} · {opening_name}" if opening_name else None
        note = f"{CYAN}➜ {mover.name} ({'Putih' if ai_side == WHITE else 'Hitam'}) melangkah: {BOLD}{san}{RESET}"
        print(
            render_board(
                board, speaker_bot, WHITE, style=style, theme_id=theme_id,
                eval_cp=last_eval_cp, eval_side=last_eval_side, show_eval=True,
                banner_title=banner, opening_label=op_lbl,
                status_note=note, bot_message=bot_msg,
                white_label=w_lbl, black_label=b_lbl,
            )
        )
        print()

        if auto_delay is not None:
            try:
                if sys.stdout.isatty():
                    time.sleep(auto_delay)
            except KeyboardInterrupt:
                print(f"{YELLOW}Tontonan dihentikan.{RESET}")
                return
        else:
            ctl = _safe_input(f"{DIM}[Enter] Langkah berikutnya · [Q] Berhenti:{RESET} ")
            if ctl is None or ctl.strip().lower() in ("q", "quit", "m", "menu"):
                return

    if unlock_achievement(profile, "spectator"):
        print(f"\n{BOLD}{YELLOW}🏆 MEDALI BARU: ♟ Penonton Setia!{RESET}")
    _safe_input(f"\n{DIM}Batas langkah tontonan tercapai. Tekan Enter untuk kembali...{RESET}")


def run_scenarios_mode(ai: ChessAI, profile: Dict[str, Any]) -> str:
    clear_screen()
    print(render_scenarios_menu())
    print()
    raw = _safe_input(f"{BOLD}{GREEN}Pilih Skenario (1-10 / F=FEN Custom / Enter=Kembali): {RESET}")
    if raw is None or not raw.strip():
        return "menu"
    choice = raw.strip()
    low = choice.lower()

    custom_board: Optional[Board] = None
    rec_color = WHITE
    if low == "f":
        fen_in = _safe_input(f"{BOLD}Tempel FEN posisi:{RESET} ")
        if fen_in is None or not fen_in.strip():
            return "menu"
        try:
            custom_board = Board(fen_in.strip())
            rec_color = custom_board.turn
        except Exception as exc:
            print(f"{RED}FEN tidak valid: {exc}{RESET}")
            _safe_input(f"{DIM}Tekan Enter untuk kembali...{RESET}")
            return "menu"
    elif choice in SCENARIO_BY_KEY:
        sc = SCENARIO_BY_KEY[choice]
        custom_board = Board(sc.fen)
        rec_color = sc.recommended_color
        print(f"\n{GREEN}✔ Posisi dimuat: {BOLD}{sc.title}{RESET}")
    else:
        print(f"{YELLOW}Pilihan skenario tidak ditemukan.{RESET}")
        return "menu"

    opp = _pick_bot_prompt("Pilih bot lawan", "4")
    if opp is None:
        return "quit"

    def_lbl = "Putih" if rec_color == WHITE else "Hitam"
    c_raw = _safe_input(f"{BOLD}Pilih warna{RESET} [1=Putih / 2=Hitam] {DIM}(Enter={def_lbl}){RESET}: ")
    if c_raw is None:
        return "quit"
    c_low = c_raw.strip().lower()
    if c_low in ("1", "w", "white", "putih"):
        p_color = WHITE
    elif c_low in ("2", "b", "black", "hitam"):
        p_color = BLACK
    else:
        p_color = rec_color

    nav, _ = play_match(
        ai=ai,
        profile=profile,
        player_color=p_color,
        bot=opp,
        is_adaptive=False,
        board=custom_board,
    )
    return nav


def run_variants_mode(ai: ChessAI, profile: Dict[str, Any]) -> str:
    while True:
        clear_screen()
        print(render_variants_menu(profile))
        print()
        raw = _safe_input(f"{BOLD}{MAGENTA}Pilih Varian [1-4] atau Enter=Kembali: {RESET}")
        if raw is None or not raw.strip():
            return "menu"
        pick = raw.strip().lower()
        if pick in ("0", "m", "menu", "q"):
            return "menu"

        variant = "standard"
        variant_label = ""
        start_board: Optional[Board] = None

        if pick in ("1", "960", "chess960", "fischer"):
            sp_raw = _safe_input(
                f"{BOLD}Nomor posisi Chess960 [0-959]{RESET} {DIM}(Enter=Acak){RESET}: "
            )
            if sp_raw is None:
                return "menu"
            if sp_raw.strip().isdigit() and 0 <= int(sp_raw.strip()) <= 959:
                sp = int(sp_raw.strip())
            else:
                sp = random.randint(0, 959)
            fen = chess960_fen(sp)
            start_board = Board(fen)
            variant = "chess960"
            variant_label = f"Chess960 #{sp}"
        elif pick in ("2", "koth", "hill", "bukit"):
            start_board = Board()
            variant = "koth"
            variant_label = "King of the Hill (d4/e4/d5/e5)"
        elif pick in ("3", "3", "3x", "three", "three_check", "skak"):
            start_board = Board()
            variant = "three_check"
            variant_label = "Three-Check (3x Skak)"
        elif pick in ("4", "odds", "timpang"):
            clear_screen()
            print(f"{BOLD}{GREEN}═══ ARENA TIMPANG / ODDS ═══{RESET}")
            print()
            for op in ODDS_PRESETS:
                print(f"  ({BOLD}{op.key}{RESET}) {BOLD}{op.title}{RESET}")
                print(f"      {DIM}{op.desc}{RESET}")
            print()
            op_pick = _safe_input(f"{BOLD}Pilih skenario Odds [1-{len(ODDS_PRESETS)}]{RESET}: ")
            if op_pick is None or not op_pick.strip():
                continue
            preset = ODDS_BY_KEY.get(op_pick.strip())
            if preset is None:
                continue
            start_board = Board(preset.fen)
            variant = "odds"
            variant_label = f"Odds · {preset.title}"
        elif pick in ("5", "atomic", "atom", "bom"):
            start_board = Board()
            variant = "atomic"
            variant_label = "Atomic Chess (Ledakan 3x3!)"
        elif pick in ("6", "horde", "gerombolan", "36"):
            start_board = Board(HORDE_FEN)
            variant = "horde"
            variant_label = "Horde Chess (36 Pion vs Pasukan)"
        else:
            continue

        opp = _pick_bot_prompt("Pilih lawan bot", "4")
        if opp is None:
            return "menu"
        if variant == "odds":
            p_color = WHITE
        else:
            p_color = _choose_player_color()
            if p_color is None:
                return "menu"

        nav, _ = play_match(
            ai=ai,
            profile=profile,
            player_color=p_color,
            bot=opp,
            is_adaptive=False,
            board=start_board,
            variant=variant,
            variant_label=variant_label,
        )
        if nav == "quit":
            return "quit"
        return "menu"


def run_vision_mode(ai: ChessAI, profile: Dict[str, Any]) -> str:
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    while True:
        clear_screen()
        print(render_vision_menu(profile))
        print()
        raw = _safe_input(f"{BOLD}{YELLOW}Pilih Latihan [1-3] atau Enter=Kembali: {RESET}")
        if raw is None or not raw.strip():
            return "menu"
        p = raw.strip().lower()
        if p in ("0", "m", "menu", "q"):
            return "menu"

        if p in ("1", "coord", "koordinat"):
            score = 0
            wrong = 0
            deadline = time.monotonic() + 60.0
            clear_screen()
            print(f"{BOLD}{CYAN}═══ SPEED COORDINATES (60 DETIK) ═══{RESET}")
            print(f"{DIM}Ketik T (Terang/Putih) atau G (Gelap/Hitam) secepat mungkin! Ketik Q untuk berhenti.{RESET}\n")
            while True:
                rem = deadline - time.monotonic()
                if rem <= 0:
                    break
                sq_name, ans_key = random_coord_question()
                resp = _safe_input(
                    f"  [{int(rem):>2}d] Petak {BOLD}{YELLOW}{sq_name.upper()}{RESET} warna apa? [T=Terang / G=Gelap]: "
                )
                if resp is None or resp.strip().lower() in ("q", "quit", "m", "menu"):
                    break
                r_low = resp.strip().lower()
                picked = "T" if r_low in ("t", "terang", "l", "light", "w", "putih") else ("G" if r_low in ("g", "gelap", "d", "dark", "b", "hitam") else "")
                if picked == ans_key:
                    score += 1
                    print(f"    {GREEN}✔ Benar! (Skor: {score}){RESET}")
                else:
                    wrong += 1
                    lbl = "Terang" if ans_key == "T" else "Gelap"
                    print(f"    {RED}✖ Salah! {sq_name.upper()} adalah petak {lbl}.{RESET}")
            best = record_vision_score(profile, score)
            print(f"\n{BOLD}{CYAN}★ Selesai! Skor: {GREEN}{score}{RESET} {DIM}(Salah: {wrong} · Rekor Terbaik: {best}){RESET}")
            _safe_input(f"{DIM}Tekan Enter...{RESET}")
            continue

        if p in ("2", "eval", "tebak"):
            correct = 0
            for idx, q in enumerate(EVAL_QUIZZES, 1):
                clear_screen()
                b = Board(q.fen)
                print(
                    render_board(
                        b,
                        bot=None,
                        player_color=WHITE,
                        style=style,
                        theme_id=theme_id,
                        show_eval=False,
                        banner_title=f"{BOLD}{GREEN}🎯 TEBAK EVALUASI ({idx}/{len(EVAL_QUIZZES)}): {q.title}{RESET}",
                    )
                )
                print()
                ans = _safe_input(f"Siapa yang unggul? [{BOLD}W{RESET}=Putih / {BOLD}E{RESET}=Seimbang / {BOLD}B{RESET}=Hitam / Q=Keluar]: ")
                if ans is None or ans.strip().lower() in ("q", "quit", "m", "menu"):
                    break
                al = ans.strip().lower()
                code = "W" if al in ("w", "p", "putih", "white", "1") else ("E" if al in ("e", "s", "imbang", "seimbang", "draw", "=") else ("B" if al in ("b", "h", "hitam", "black", "2") else ""))
                if code == q.answer:
                    correct += 1
                    print(f"{BOLD}{GREEN}✔ TEPAT!{RESET} {q.explanation}")
                else:
                    lbl = {"W": "Putih Unggul", "E": "Seimbang", "B": "Hitam Unggul"}[q.answer]
                    print(f"{RED}✖ Jawaban tepat: {BOLD}{lbl}{RESET}. {q.explanation}")
                _safe_input(f"{DIM}Tekan Enter...{RESET}")
            print(f"\n{BOLD}{GREEN}★ Skor Tebak Evaluasi: {correct}/{len(EVAL_QUIZZES)}!{RESET}")
            _safe_input(f"{DIM}Tekan Enter...{RESET}")
            continue

        if p in ("3", "endgame", "lab"):
            clear_screen()
            print(f"{BOLD}{MAGENTA}═══ LAB ENDGAME WAJIB KUASAI (6 LATIHAN) ═══{RESET}\n")
            for ed in ENDGAME_DRILLS:
                print(f"  ({BOLD}{ed.key}{RESET}) {BOLD}{ed.title}{RESET} {DIM}[{ed.difficulty}]{RESET}")
                print(f"      {DIM}{ed.goal}{RESET}")
            print()
            ep = _safe_input(f"{BOLD}Pilih Endgame [1-{len(ENDGAME_DRILLS)}]{RESET} {DIM}(Enter=batal){RESET}: ")
            if not ep or not ep.strip():
                continue
            drill = ENDGAME_BY_KEY.get(ep.strip())
            if drill is None:
                continue
            nav, _ = play_match(
                ai=ai,
                profile=profile,
                player_color=drill.player_color,
                bot=BOT_BY_KEY["22"],
                is_adaptive=False,
                board=Board(drill.fen),
                custom_banner=f"{BOLD}{MAGENTA}🎓 ENDGAME LAB: {drill.title}{RESET}",
            )
            if nav == "quit":
                return "quit"
    return "menu"


def run_custom_bot_builder(profile: Dict[str, Any]) -> Optional[BotProfile]:
    clear_screen()
    print(f"{BOLD}{GREEN}═══ ARSITEK BOT — BUAT BOT CUSTOM SENDIRI ═══{RESET}\n")
    name = _safe_input(f"  Nama Bot {DIM}(mis: Garuda / Bro Andi){RESET}: ")
    if not name or not name.strip():
        return None
    elo_raw = _safe_input(f"  Rating Elo [150-9999] {DIM}(Enter=1500){RESET}: ")
    elo = 1500
    if elo_raw and elo_raw.strip().isdigit():
        elo = max(150, min(9999, int(elo_raw.strip())))
    style_raw = _safe_input(
        f"  Gaya Main [{BOLD}1{RESET}=Agresif / {BOLD}2{RESET}=Seimbang / {BOLD}3{RESET}=Posisional] {DIM}(Enter=2){RESET}: "
    )
    sl = (style_raw or "").strip()
    if sl == "1":
        agg, pos, title = 1.45, 0.90, "Penyerang Buatanmu"
    elif sl == "3":
        agg, pos, title = 0.90, 1.45, "Ahli Posisi Buatanmu"
    else:
        agg, pos, title = 1.12, 1.12, "Bot Custom Buatanmu"
    phrase = _safe_input(f"  Slogan Pembuka Bot {DIM}(Enter=default){RESET}: ") or f"Halo! {name.strip()} siap duel!"
    spec = {
        "name": name.strip(),
        "elo": elo,
        "aggression": agg,
        "positional": pos,
        "title": title,
        "catchphrase": phrase.strip(),
    }
    _, unlocked = save_custom_bot(profile, spec)
    bot = build_custom_bot(spec)
    print(f"\n{GREEN}✔ Bot '{bot.name}' (Elo {bot.elo}) berhasil disimpan!{RESET}")
    if unlocked:
        print(f"{BOLD}{YELLOW}🏆 MEDALI BARU: 🛠 Arsitek Bot!{RESET}")
    return bot


def run_lan_mode(profile: Dict[str, Any]) -> None:
    local_ip = get_local_ip()
    clear_screen()
    print(render_lan_menu(local_ip))
    print()
    pick = _safe_input(f"{BOLD}{CYAN}Pilih [1=Host / 2=Gabung / Enter=Kembali]: {RESET}")
    if not pick or not pick.strip():
        return
    pl = pick.strip().lower()
    if pl not in ("1", "2", "host", "join"):
        return

    my_name = (_safe_input(f"Nama pemainmu {DIM}(Enter=Kamu){RESET}: ") or "Kamu").strip() or "Kamu"
    port_raw = _safe_input(f"Port TCP {DIM}(Enter=5050){RESET}: ") or "5050"
    port = int(port_raw.strip()) if port_raw.strip().isdigit() else 5050
    pin = (_safe_input(f"PIN Ruangan opsional {DIM}(Enter=tanpa PIN){RESET}: ") or "").strip()

    sess = None
    opp_name = "Lawan"
    my_color = WHITE
    try:
        if pl in ("1", "host"):
            print(f"\n{CYAN}📡 Menunggu lawan bergabung ke {BOLD}{local_ip}:{port}{RESET}" + (f" (PIN: {pin})" if pin else "") + "...")
            sess, opp_name = host_lan_game(port=port, host_name=my_name, pin=pin)
            opp_name = _sanitize_net_text(opp_name) or "Lawan"
            my_color = WHITE
            print(f"{GREEN}✔ {opp_name} berhasil bergabung! Kamu bermain PUTIH.{RESET}")
        else:
            host_ip = (_safe_input(f"Masukkan IP Host {DIM}(mis: 192.168.43.1){RESET}: ") or "").strip()
            if not host_ip:
                return
            print(f"{CYAN}🔗 Menyambung ke {host_ip}:{port}...{RESET}")
            sess, opp_name = join_lan_game(host_ip=host_ip, port=port, guest_name=my_name, pin=pin)
            opp_name = _sanitize_net_text(opp_name) or "Lawan"
            my_color = BLACK
            print(f"{GREEN}✔ Tersambung ke meja {opp_name}! Kamu bermain HITAM.{RESET}")
    except Exception as exc:
        print(f"{RED}✖ Koneksi LAN gagal: {exc}{RESET}")
        _safe_input(f"{DIM}Tekan Enter untuk kembali...{RESET}")
        return

    unlock_achievement(profile, "lan_duel")
    save_profile(profile)

    board = Board()
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    status_note: Optional[str] = f"{GREEN}🌐 Duel WiFi LAN aktif melawan {opp_name}! Ketik 'chat <pesan>' untuk ngobrol.{RESET}"
    w_lbl = f"{my_name} (Putih)" if my_color == WHITE else f"{opp_name} (Putih)"
    b_lbl = f"{opp_name} (Hitam)" if my_color == WHITE else f"{my_name} (Hitam)"

    try:
        while True:
            res = board.game_result()
            if res is not None:
                res_code, reason = res
                clear_screen()
                print(
                    render_board(
                        board, None, my_color, style=style, theme_id=theme_id,
                        pvp_mode=True, show_eval=False,
                        white_label=w_lbl, black_label=b_lbl,
                        status_note=f"{BOLD}{YELLOW}🏆 HASIL LAN: {res_code} — {reason}{RESET}",
                        banner_title=f"{BOLD}{CYAN}🌐 DUEL WIFI LAN — {my_name} vs {opp_name}{RESET}",
                    )
                )
                _safe_input(f"\n{DIM}Tekan Enter untuk kembali ke menu...{RESET}")
                return

            clear_screen()
            print(
                render_board(
                    board, None, my_color, style=style, theme_id=theme_id,
                    pvp_mode=True, show_eval=False,
                    white_label=w_lbl, black_label=b_lbl,
                    status_note=status_note,
                    banner_title=f"{BOLD}{CYAN}🌐 DUEL WIFI LAN — {my_name} vs {opp_name}{RESET}",
                )
            )
            print()

            if board.turn == my_color:
                raw = _safe_input(f"{BOLD}{GREEN}Langkahmu{RESET} {DIM}(atau chat <teks> / resign / quit){RESET}: ")
                if raw is None:
                    sess.send({"type": "resign"})
                    return
                txt = raw.strip()
                if not txt:
                    continue
                low = txt.lower()
                if low.startswith("chat "):
                    msg_txt = _sanitize_net_text(txt[5:])
                    if msg_txt:
                        sess.send({"type": "chat", "text": msg_txt})
                        status_note = f"{CYAN}💬 Kamu: {msg_txt}{RESET}"
                    continue
                if low in ("resign", "quit", "q", "menu"):
                    sess.send({"type": "resign"})
                    print(f"{YELLOW}Kamu keluar / menyerah dari duel LAN.{RESET}")
                    _safe_input(f"{DIM}Tekan Enter...{RESET}")
                    return
                try:
                    mv = board.parse_move(txt)
                except PromotionRequiredError as prom:
                    picked = _prompt_promotion(board, prom.moves)
                    if picked is None:
                        continue
                    mv = picked
                except IllegalMoveError as exc:
                    status_note = f"{RED}✖ {exc}{RESET}"
                    continue
                san = board.move_to_san(mv)
                uci = move_to_uci(mv)
                board.make_move(mv, record_san=True)
                sess.send({"type": "move", "uci": uci, "san": san})
                status_note = f"{GREEN}✔ Langkahmu terkirim: {BOLD}{san}{RESET}"
            else:
                print(f"{DIM}⏳ Menunggu langkah {opp_name}...{RESET}")
                while True:
                    pkt = sess.recv(timeout=300.0)
                    if not pkt or pkt.get("type") == "disconnect":
                        print(f"{RED}✖ Koneksi terputus dari {opp_name}.{RESET}")
                        _safe_input(f"{DIM}Tekan Enter...{RESET}")
                        return
                    ptype = pkt.get("type")
                    if ptype == "chat":
                        status_note = f"{YELLOW}💬 {opp_name}: {_sanitize_net_text(pkt.get('text', ''))}{RESET}"
                        print(status_note)
                        continue
                    if ptype == "resign":
                        print(f"{BOLD}{GREEN}🏆 {opp_name} menyerah! Kamu MENANG duel LAN!{RESET}")
                        _safe_input(f"{DIM}Tekan Enter...{RESET}")
                        return
                    if ptype == "move":
                        uci = str(pkt.get("uci", ""))
                        leg = {move_to_uci(m): m for m in board.legal_moves()}
                        if uci in leg:
                            mv = leg[uci]
                            san = board.move_to_san(mv)
                            board.make_move(mv, record_san=True)
                            status_note = f"{CYAN}➜ {opp_name} melangkah: {BOLD}{san}{RESET}"
                        break
    finally:
        sess.close()


def run_opening_trainer_mode(ai: ChessAI, profile: Dict[str, Any]) -> str:
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    while True:
        clear_screen()
        print(render_trainer_menu(profile))
        print()
        raw = _safe_input(
            f"{BOLD}{GREEN}Pilih Pembukaan [1-{len(OPENING_DRILLS)}] atau Enter=Kembali: {RESET}"
        )
        if raw is None or not raw.strip():
            return "menu"
        drill = DRILL_BY_KEY.get(raw.strip())
        if drill is None:
            continue

        board = Board()
        idx = 0
        mistakes = 0
        status_note: Optional[str] = f"{CYAN}📖 {drill.title} ({drill.eco}) — Ikuti panduan pelatih!{RESET}"
        highlight_targets: Set[int] = set()
        highlight_origin = -1
        aborted = False

        while idx < len(drill.steps):
            step_obj = drill.steps[idx]
            exp_mv = board.parse_move(step_obj.san)
            expected_uci = move_to_uci(exp_mv)
            coach_tip = step_obj.note
            if board.turn != drill.player_color:
                opp_san = board.move_to_san(exp_mv)
                board.make_move(exp_mv, record_san=True)
                status_note = f"{CYAN}➜ Lawan membalas: {BOLD}{opp_san}{RESET} — {DIM}{coach_tip}{RESET}"
                idx += 1
                continue

            clear_screen()
            banner = (
                f"{BOLD}{GREEN}🎓 AKADEMI: {drill.title} ({drill.eco}){RESET}  "
                f"{DIM}Langkah {idx + 1}/{len(drill.steps)} · Kesalahan: {mistakes}{RESET}"
            )
            print(
                render_board(
                    board,
                    bot=None,
                    player_color=drill.player_color,
                    style=style,
                    theme_id=theme_id,
                    show_eval=False,
                    status_note=status_note,
                    highlight_targets=highlight_targets,
                    highlight_origin=highlight_origin,
                    banner_title=banner,
                    opening_label=f"{drill.eco} · {drill.title}",
                )
            )
            print(f"\n  {BOLD}{YELLOW}💡 Pelatih:{RESET} {coach_tip}")
            print()
            highlight_targets = set()
            highlight_origin = -1

            ans = _safe_input(f"{BOLD}{GREEN}Langkahmu{RESET} {DIM}(hint / menu){RESET}: ")
            if ans is None:
                aborted = True
                break
            low = ans.strip().lower()
            if low in ("m", "menu", "q", "quit", "back"):
                aborted = True
                break
            if low in ("h", "hint", "saran"):
                exp_san = board.move_to_san(exp_mv)
                highlight_origin = move_from(exp_mv)
                highlight_targets = {move_to(exp_mv)}
                status_note = f"{YELLOW}💡 Saran Pelatih: Mainkan {BOLD}{exp_san}{RESET} ({expected_uci})!"
                continue

            try:
                mv = board.parse_move(ans.strip())
            except PromotionRequiredError as prom:
                mv = prom.moves[0]
            except IllegalMoveError as exc:
                status_note = f"{RED}✖ {exc}{RESET}"
                continue

            if move_to_uci(mv) == expected_uci:
                san = board.move_to_san(mv)
                board.make_move(mv, record_san=True)
                status_note = f"{GREEN}✔ Tepat sekali! {BOLD}{san}{RESET}"
                idx += 1
            else:
                mistakes += 1
                exp_san = board.move_to_san(exp_mv)
                highlight_origin = move_from(exp_mv)
                status_note = (
                    f"{RED}✖ Kurang sesuai pola {drill.title}!{RESET} "
                    f"{DIM}Coba lagi (ketik 'hint' untuk melihat kotak tujuan {exp_san[0]}...).{RESET}"
                )

        if aborted:
            continue

        total_mastered, unlocked = record_drill_mastered(profile, drill.drill_id)
        clear_screen()
        print(
            render_board(
                board,
                bot=None,
                player_color=drill.player_color,
                style=style,
                theme_id=theme_id,
                show_eval=False,
                status_note=f"{BOLD}{GREEN}★ SELESAI! Kamu menguasai {drill.title} ({mistakes} salah)!{RESET}",
                banner_title=f"{BOLD}{GREEN}🎓 AKADEMI TUNTAS ({total_mastered}/{len(OPENING_DRILLS)}){RESET}",
                opening_label=f"{drill.eco} · {drill.title}",
            )
        )
        print()
        if unlocked:
            print(f"  {BOLD}{YELLOW}🏆 MEDALI BARU: 🎓 Sarjana Pembukaan!{RESET}")
        post = _safe_input(
            f"[{BOLD}L{RESET}] Lanjutkan posisi ini lawan Bot  [{BOLD}Enter{RESET}] Kembali ke Akademi: "
        )
        if post and post.strip().lower() in ("l", "lanjut", "play", "bot"):
            opp = _pick_bot_prompt("Pilih bot untuk meneruskan posisi", "21" if drill.drill_id == "alien_gambit" else "4")
            if opp is None:
                return "menu"
            nav, _ = play_match(
                ai=ai,
                profile=profile,
                player_color=drill.player_color,
                bot=opp,
                is_adaptive=False,
                board=board,
            )
            if nav == "quit":
                return "quit"


def run_puzzles_mode(profile: Dict[str, Any]) -> None:
    clear_screen()
    rating = int(profile.get("puzzle_rating", 1000))
    solved_cnt = len(profile.get("solved_puzzles", []))
    rush_best = int(profile.get("puzzle_rush_best", 0))
    blitz_best = int(profile.get("puzzle_blitz_best", 0))
    daily_st = int(profile.get("daily_streak", 0))
    print(f"{BOLD}{YELLOW}═══ MODE PUZZLE TAKTIK ({len(PUZZLES)} SOAL) ═══{RESET}")
    print(f"  ({BOLD}1{RESET}) {GREEN}Latihan Rating Santai{RESET}     {DIM}(Rating: {rating} · Selesai: {solved_cnt}/{len(PUZZLES)}){RESET}")
    print(f"  ({BOLD}2{RESET}) {MAGENTA}Mode Bertahan 3 Nyawa{RESET}     {DIM}(♥♥♥ · Rekor Terbaik: {rush_best}){RESET}")
    print(f"  ({BOLD}3{RESET}) {CYAN}Tantangan Harian{RESET}          {DIM}(Streak: {daily_st} hari){RESET}")
    print(f"  ({BOLD}4{RESET}) {YELLOW}Balapan Waktu 3 Menit{RESET}     {DIM}(⏱ 180 detik · Rekor Terbaik: {blitz_best}){RESET}")
    print(f"  ({BOLD}0{RESET}) Kembali ke Menu")
    print()
    pick = _safe_input(f"{BOLD}Pilih mode [1/2/3/4/0]{RESET} {DIM}(Enter=1){RESET}: ")
    if pick is None:
        return
    p_low = pick.strip().lower()
    if p_low in ("0", "m", "menu", "q"):
        return
    if p_low in ("2", "rush", "bertahan"):
        run_puzzle_rush(profile)
        return
    if p_low in ("3", "daily", "harian"):
        run_daily_challenge(profile)
        return
    if p_low in ("4", "blitz", "waktu", "3m"):
        run_puzzle_blitz(profile)
        return

    while True:
        rating = int(profile.get("puzzle_rating", 1000))
        solved_ids: List[str] = list(profile.get("solved_puzzles", []))
        candidates = puzzles_near_rating(rating, solved_ids)
        puzzle: Puzzle = candidates[0]

        banner = (
            f"{BOLD}{YELLOW}❖ PUZZLE #{puzzle.puzzle_id.upper()}: {puzzle.title}{RESET}  "
            f"{DIM}(Rating Puzzle: {puzzle.rating} | Rating Kamu: {rating} | Selesai: {len(solved_ids)}/{len(PUZZLES)}){RESET}"
        )
        res, failed_once = _solve_single_puzzle(puzzle, profile, banner, allow_hints=True)
        if res in ("quit", "menu"):
            return
        if res == "skip":
            rating = max(400, rating - 15)
            profile["puzzle_rating"] = rating
            save_profile(profile)
            continue
        if res == "solved":
            gain = 25 if not failed_once else 10
            if puzzle.rating > rating:
                gain += 10
            new_rating = min(2800, rating + gain)
            profile["puzzle_rating"] = new_rating
            if puzzle.puzzle_id not in solved_ids:
                solved_ids.append(puzzle.puzzle_id)
                profile["solved_puzzles"] = solved_ids
            save_profile(profile)
            print(f"\n{BOLD}{GREEN}🏆 PUZZLE SELESAI: {puzzle.title}!{RESET}  {CYAN}Rating: {rating} → {new_rating} (+{gain}▲){RESET}")
            if len(solved_ids) >= 10 and unlock_achievement(profile, "puzzle_10"):
                print(f"{BOLD}{YELLOW}🏆 MEDALI BARU: 🧩 Ahli Taktik!{RESET}")
            ans = _safe_input(f"\n[{BOLD}Enter{RESET}] Puzzle berikutnya  [{BOLD}M{RESET}] Kembali ke Menu: ")
            if ans is None or ans.strip().lower() in ("m", "menu", "q", "quit"):
                return

def play_pvp_match(profile: Dict[str, Any]) -> str:

    board = Board()
    style = profile.get("board_style", "unicode")
    theme_id = profile.get("theme", "sage")
    tc_key = profile.get("time_control", "unlimited")
    _, base_sec, inc_sec = TIME_CONTROLS.get(tc_key, TIME_CONTROLS["unlimited"])
    white_clock: Optional[float] = float(base_sec) if base_sec > 0 else None
    black_clock: Optional[float] = float(base_sec) if base_sec > 0 else None

    ans_flip = _safe_input(f"Auto-putar papan tiap giliran? [y/N]: ")
    auto_flip = bool(ans_flip and ans_flip.strip().lower() in ("y", "yes", "ya"))
    flipped = False
    status_note: Optional[str] = f"{GREEN}Mode 2-Player Lokal dimulai! Putih jalan duluan.{RESET}"
    highlight_targets: Set[int] = set()
    highlight_origin = -1
    pvp_arc_queues: Dict[int, List[str]] = {WHITE: [], BLACK: []}

    while True:
        res = board.game_result()
        if res is not None:
            res_code, reason = res
            clear_screen()
            banner = f"{BOLD}{YELLOW}🏆 HASIL 2P: {res_code} — {reason}{RESET}"
            print(
                render_board(
                    board, None, WHITE, style=style, theme_id=theme_id,
                    flipped=flipped, pvp_mode=True, show_eval=False,
                    white_clock=white_clock, black_clock=black_clock,
                    status_note=banner,
                )
            )
            ans = _safe_input(f"\n[{BOLD}1{RESET}] Main lagi  [{BOLD}2{RESET}] Menu utama: ")
            if ans and ans.strip() == "1":
                return "rematch"
            return "menu"

        perspective = board.turn if auto_flip else WHITE
        clear_screen()
        print(
            render_board(
                board, None, perspective, style=style, theme_id=theme_id,
                flipped=flipped, pvp_mode=True, show_eval=False,
                white_clock=white_clock, black_clock=black_clock,
                status_note=status_note,
                highlight_targets=highlight_targets,
                highlight_origin=highlight_origin,
            )
        )
        print()
        highlight_targets = set()
        highlight_origin = -1

        turn_name = "Putih" if board.turn == WHITE else "Hitam"
        side_q = pvp_arc_queues[board.turn]
        if side_q:
            tok = side_q.pop(0)
            if sys.stdout.isatty():
                time.sleep(0.22)
            try:
                mv = _parse_arc_move(board, tok)
            except IllegalMoveError:
                side_q.clear()
                status_note = f"{BOLD}{RED}⚡ ARC berhenti!{RESET} {RED}Langkah '{tok}' Illegal di posisi ini.{RESET}"
                continue
            san = board.move_to_san(mv)
            board.make_move(mv, record_san=True)
            rem = f"sisa {len(side_q)}" if side_q else "selesai"
            status_note = f"{MAGENTA}⚡ [ARC · {rem}]{RESET} {GREEN}{turn_name} otomatis: {BOLD}{san}{RESET}"
            continue

        t_start = time.monotonic()
        raw = _safe_input(f"{BOLD}2P · Giliran {turn_name}{RESET} {DIM}[langkah / ARC ... / undo / moves / menu]{RESET}: ")
        elapsed = time.monotonic() - t_start
        if raw is None:
            return "quit"

        cmd_raw = raw.strip()
        if not cmd_raw:
            continue
        parts = cmd_raw.split()
        cmd = parts[0].lower()
        arg = " ".join(parts[1:]).strip()

        if cmd == "arc":
            toks = _tokenize_arc_args(arg)
            if not toks or arg.lower() in ("stop", "clear", "off"):
                side_q.clear()
                status_note = f"{MAGENTA}⚡ ARC format: ARC <langkah1> <langkah2> ... (contoh: ARC e4 kh3 Bc4){RESET}"
                continue
            pvp_arc_queues[board.turn] = toks
            status_note = f"{MAGENTA}⚡ ARC aktif ({len(toks)} langkah): {' → '.join(toks)}{RESET}"
            continue

        if cmd in ("menu", "new"):
            return "menu"
        if cmd in ("q", "quit", "exit"):
            return "quit"
        if cmd == "flip":
            flipped = not flipped
            continue
        if cmd in ("style", "unicode", "ascii"):
            idx = STYLE_CYCLE.index(style) if style in STYLE_CYCLE else 0
            style = STYLE_CYCLE[(idx + 1) % len(STYLE_CYCLE)]
            profile["board_style"] = style
            save_profile(profile)
            continue
        if cmd in ("u", "undo"):
            if board.move_history:
                board.unmake_move(pop_history=True)
                status_note = f"{YELLOW}↶ 1 langkah dibatalkan.{RESET}"
            continue
        if cmd in ("m", "moves"):
            matched, origin, targets = _filter_legal_moves(board, arg)
            highlight_origin = origin
            highlight_targets = targets
            status_note = _format_moves_list(board, matched, arg)
            continue
        if cmd == "export":
            out = export_pgn_file(board, arg, "Player Putih", "Player Hitam", "?", "?", "ChessPortable 2P Match")
            status_note = f"{GREEN}✔ PGN diekspor ke: {out}{RESET}"
            continue

        if cmd in ("draw", "remis", "seri"):
            other_lbl = "Hitam" if board.turn == WHITE else "Putih"
            conf = _safe_input(f"{YELLOW}{turn_name} menawarkan remis. {other_lbl} setuju? [y/N]: {RESET}")
            if conf and conf.strip().lower() in ("y", "yes", "ya"):
                clear_screen()
                print(
                    render_board(
                        board, None, WHITE, style=style, theme_id=theme_id,
                        flipped=flipped, pvp_mode=True, show_eval=False,
                        white_clock=white_clock, black_clock=black_clock,
                        status_note=f"{BOLD}{YELLOW}🤝 HASIL 2P: 1/2-1/2 — Remis berdasarkan kesepakatan{RESET}",
                    )
                )
                ans = _safe_input(f"\n[{BOLD}1{RESET}] Main lagi  [{BOLD}2{RESET}] Menu utama: ")
                if ans and ans.strip() == "1":
                    return "rematch"
                return "menu"
            status_note = f"{CYAN}Tawaran remis ditolak. Permainan berlanjut!{RESET}"
            continue

        if cmd in ("resign", "menyerah"):
            res_code = "0-1" if board.turn == WHITE else "1-0"
            winner = "Hitam" if board.turn == WHITE else "Putih"
            clear_screen()
            print(
                render_board(
                    board, None, WHITE, style=style, theme_id=theme_id,
                    flipped=flipped, pvp_mode=True, show_eval=False,
                    white_clock=white_clock, black_clock=black_clock,
                    status_note=f"{BOLD}{YELLOW}🏆 HASIL 2P: {res_code} — {turn_name} menyerah, {winner} menang!{RESET}",
                )
            )
            ans = _safe_input(f"\n[{BOLD}1{RESET}] Main lagi  [{BOLD}2{RESET}] Menu utama: ")
            if ans and ans.strip() == "1":
                return "rematch"
            return "menu"


        if white_clock is not None and black_clock is not None:
            if board.turn == WHITE:
                white_clock -= elapsed
                if white_clock <= 0:
                    print(f"{BOLD}{RED}⏰ WAKTU PUTIH HABIS! Hitam menang!{RESET}")
                    _safe_input("Tekan Enter untuk kembali ke menu...")
                    return "menu"
            else:
                black_clock -= elapsed
                if black_clock <= 0:
                    print(f"{BOLD}{RED}⏰ WAKTU HITAM HABIS! Putih menang!{RESET}")
                    _safe_input("Tekan Enter untuk kembali ke menu...")
                    return "menu"

        try:
            mv = board.parse_move(cmd_raw)
        except PromotionRequiredError as prom:
            picked = _prompt_promotion(board, prom.moves)
            if picked is None:
                continue
            mv = picked
        except IllegalMoveError as exc:
            status_note = f"{BOLD}{RED}Illegal!{RESET} {RED}{exc}{RESET}"
            continue

        san = board.move_to_san(mv)
        mover = board.turn
        board.make_move(mv, record_san=True)
        if white_clock is not None and black_clock is not None and inc_sec > 0:
            if mover == WHITE:
                white_clock += inc_sec
            else:
                black_clock += inc_sec
        status_note = f"{GREEN}✔ {turn_name} melangkah: {BOLD}{san}{RESET}"


def play_match(
    ai: ChessAI,
    profile: Dict[str, Any],
    player_color: int,
    bot: BotProfile,
    is_adaptive: bool = False,
    adaptive: Optional[EvolvingAdaptiveController] = None,
    board: Optional[Board] = None,
    gauntlet_stage: Optional[int] = None,
    variant: str = "standard",
    variant_label: Optional[str] = None,
    custom_banner: Optional[str] = None,
) -> Tuple[str, Optional[str]]:

    if board is None:
        board = Board()

    style: str = profile.get("board_style", "unicode")
    if style not in STYLE_CYCLE:
        style = "unicode"
    theme_id: str = profile.get("theme", "sage")
    show_eval: bool = bool(profile.get("show_eval", True))
    show_grades: bool = bool(profile.get("show_grades", True))
    sound_bell: bool = bool(profile.get("sound_bell", False))
    blunder_guard_on: bool = bool(profile.get("blunder_guard", False))
    think_override: Optional[float] = profile.get("think_override")

    tc_key = profile.get("time_control", "unlimited")
    _, base_sec, inc_sec = TIME_CONTROLS.get(tc_key, TIME_CONTROLS["unlimited"])
    white_clock: Optional[float] = float(base_sec) if base_sec > 0 else None
    black_clock: Optional[float] = float(base_sec) if base_sec > 0 else None

    flipped = False
    heatmap_on = False
    blindfold_on = False
    used_blindfold = False
    peek_once = False
    checks_given: Dict[int, int] = {WHITE: 0, BLACK: 0}
    tracker = MatchTracker()
    dna = get_dna(profile)

    brain = adaptive.brain if (is_adaptive and adaptive is not None) else None

    active_bot = adaptive.profile() if (is_adaptive and adaptive) else bot
    bot_message: Optional[str] = active_bot.say("intro")
    status_note: Optional[str] = None
    adaptive_delta = 0
    last_eval_cp: Optional[int] = 0
    last_eval_side: int = WHITE
    highlight_targets: Set[int] = set()
    highlight_origin: int = -1
    opening_eco: str = ""
    opening_name: str = ""
    hot_streak: int = 0
    arc_queue: List[str] = []
    bot_draw_offer: bool = False
    needs_render = True

    if board.move_history:
        op_hit = detect_opening(board)
        if op_hit:
            opening_eco, opening_name = op_hit
            tracker.opening_eco, tracker.opening_name = opening_eco, opening_name

    def _update_opening() -> None:
        nonlocal opening_eco, opening_name
        if len(board.move_history) <= 24:
            op_hit = detect_opening(board)
            if op_hit:
                opening_eco, opening_name = op_hit
                tracker.opening_eco = opening_eco
                tracker.opening_name = opening_name

    def _opening_label() -> Optional[str]:
        if opening_name:
            return f"{opening_eco} · {opening_name}" if opening_eco else opening_name
        return None

    def _finish_game(outcome: str, reason: str, res_code: str) -> Tuple[str, str]:
        nonlocal bot_message
        if outcome == "win":
            banner = f"{BOLD}{GREEN}{t('win_banner', reason=reason)}{RESET}"
            bot_message = active_bot.say("lose")
        elif outcome == "loss":
            banner = f"{BOLD}{RED}{t('lose_banner', reason=reason)}{RESET}"
            bot_message = active_bot.say("win")
        else:
            banner = f"{BOLD}{YELLOW}{t('draw_banner', reason=reason)}{RESET}"
            bot_message = active_bot.say("draw")


        dna.ingest_match(tracker)
        set_dna(profile, dna)

        learned_lessons = 0
        gen_num: Optional[int] = None

        if is_adaptive and adaptive is not None and brain is not None:
            old_elo = adaptive.elo
            learned_lessons = brain.learn_from_match(tracker, outcome)
            gen_num = brain.generation
            delta = adaptive.update_after_game(outcome, tracker.accuracy_percent())
            if adaptive.anchor_bot is not None:
                anchor = adaptive.anchor_bot
                set_bot_brain(profile, anchor.bot_id, anchor.elo, brain)
                record_per_bot_adaptive_result(
                    profile, anchor.bot_id, anchor.elo, outcome, adaptive.elo
                )
                label_prefix = f"★ Adaptif·{anchor.name} Elo"
            else:
                set_brain(profile, brain)
                tier_bot = nearest_bot_for_elo(old_elo)
                record_adaptive_result(
                    profile,
                    outcome,
                    adaptive.elo,
                    tier_bot_id=tier_bot.bot_id if outcome == "win" else None,
                )
                label_prefix = "★ Adaptif Utama Elo"
            elo_banner = (
                f"{CYAN}{label_prefix}: {old_elo} → {BOLD}{adaptive.elo}{RESET} "
                f"({GREEN}+{delta}▲{RESET})" if delta >= 0 else
                f"{CYAN}{label_prefix}: {old_elo} → {BOLD}{adaptive.elo}{RESET} ({RED}{delta}▼{RESET})"
            )
        else:
            was_defeated = is_bot_defeated(profile, bot.bot_id)
            record_bot_result(profile, bot.bot_id, outcome)
            elo_banner = ""
            if outcome == "win" and not was_defeated:
                elo_banner = f"{BOLD}{YELLOW}★ LENCANA TERBUKA! Kamu berhasil mengalahkan {bot.name} (Elo {bot.elo})! ★{RESET}"

        new_achs = check_match_achievements(
            profile=profile,
            outcome=outcome,
            bot_id=active_bot.bot_id,
            bot_elo=active_bot.elo,
            is_adaptive=is_adaptive,
            generation=brain.generation if brain else 1,
            tracker=tracker,
            total_plies=len(board.move_history),
        )
        if outcome == "win" and variant != "standard":
            _, var_unl = record_variant_win(profile, variant)
            if var_unl:
                new_achs.append("variant_hero")
        if outcome == "win" and used_blindfold and len(board.move_history) >= 6:
            if unlock_achievement(profile, "blindfold_ace"):
                new_achs.append("blindfold_ace")
        save_profile(profile)

        saved_entry = record_match_history(
            profile=profile,
            board=board,
            player_color=player_color,
            bot_name=active_bot.name,
            bot_elo=active_bot.elo,
            outcome=outcome,
            reason=reason,
            tracker=tracker,
        )

        clear_screen()
        evo_tag = f"★ {active_bot.title}" if is_adaptive else None
        if custom_banner:
            banner_title = custom_banner
        elif gauntlet_stage is not None:
            banner_title = f"{BOLD}{MAGENTA}🔥 TURNAMEN BABAK {gauntlet_stage + 1}/10 — vs {bot.name}{RESET}"
        elif variant != "standard":
            banner_title = f"{BOLD}{MAGENTA}✦ VARIAN: {variant_label or variant.upper()}{RESET}"
        else:
            banner_title = None
        print(
            render_board(
                board,
                active_bot,
                player_color,
                style=style,
                theme_id=theme_id,
                flipped=flipped,
                is_adaptive=is_adaptive,
                adaptive_delta=adaptive_delta,
                evo_tag=evo_tag,
                bot_message=bot_message,
                status_note=banner,
                eval_cp=last_eval_cp,
                eval_side=last_eval_side,
                show_eval=show_eval,
                white_clock=white_clock,
                black_clock=black_clock,
                banner_title=banner_title,
                opening_label=_opening_label(),
                hot_streak=hot_streak,
            )
        )
        print()
        bot_message = None
        if elo_banner:
            print(elo_banner)
        print(
            render_match_analysis(
                tracker=tracker,
                opponent_elo=active_bot.elo,
                outcome=outcome,
                learned_lessons=learned_lessons,
                generation=gen_num,
                new_achievements=new_achs,
            )
        )
        print()
        if gauntlet_stage is not None:
            _safe_input(f"{DIM}Tekan Enter untuk lanjut Turnamen...{RESET}")
            return ("gauntlet_next", outcome)

        while True:
            ans = _safe_input(
                f"[{BOLD}1{RESET}] Rematch  [{BOLD}2{RESET}] Menu  [{BOLD}C{RESET}] Pelatih  [{BOLD}P{RESET}] Replay  [{BOLD}U{RESET}] Ulangi Blunder  [{BOLD}V{RESET}] Catatan  [{BOLD}E{RESET}] PGN  [{BOLD}3{RESET}] Keluar: "
            )
            if ans is None:
                return ("quit", outcome)
            low = ans.strip().lower()
            if low in ("c", "coach", "pelatih"):
                run_coach_session(profile, tracker, dna, outcome)
                continue
            if low in ("p", "replay", "putar"):
                run_replay_viewer(saved_entry, profile, ai=ai)
                continue
            if low in ("u", "retry", "ulangi", "blunder"):
                run_mistake_retake(ai, saved_entry, profile)
                continue
            if low in ("v", "review", "rvw"):
                print()
                print(render_move_review(tracker))
                print()
                continue
            if low in ("e", "export", "pgn"):
                w_name = "Kamu" if player_color == WHITE else active_bot.name
                b_name = active_bot.name if player_color == WHITE else "Kamu"
                w_elo = str(profile.get("adaptive_elo", "?")) if player_color == WHITE else str(active_bot.elo)
                b_elo = str(active_bot.elo) if player_color == WHITE else str(profile.get("adaptive_elo", "?"))
                out_p = export_pgn_file(
                    board, "", w_name, b_name, w_elo, b_elo,
                    result=res_code, eco=opening_eco or None, opening=opening_name or None,
                )
                print(f"{GREEN}✔ PGN tersimpan di: {out_p}{RESET}")
                continue
            if low in ("1", "r", "rematch", "y", "yes", ""):
                return ("rematch", outcome)
            if low in ("3", "q", "quit", "exit"):
                return ("quit", outcome)
            return ("menu", outcome)

    while True:
        var_res = check_variant_outcome(board, variant, checks_given[WHITE], checks_given[BLACK])
        if var_res is not None:
            res_code, reason = var_res
            won = (res_code == "1-0" and player_color == WHITE) or (
                res_code == "0-1" and player_color == BLACK
            )
            return _finish_game("win" if won else "loss", reason, res_code)

        result = board.game_result()
        if result is not None:
            res_code, reason = result
            if res_code == "1/2-1/2":
                return _finish_game("draw", reason, res_code)
            won = (res_code == "1-0" and player_color == WHITE) or (
                res_code == "0-1" and player_color == BLACK
            )
            return _finish_game("win" if won else "loss", reason, res_code)

        if needs_render:
            clear_screen()
            evo_tag = f"★ {active_bot.title}" if is_adaptive else None
            if custom_banner:
                banner_title = custom_banner
            elif gauntlet_stage is not None:
                banner_title = f"{BOLD}{MAGENTA}🔥 TURNAMEN BABAK {gauntlet_stage + 1}/10 — vs {bot.name}{RESET}"
            elif variant != "standard":
                extra_v = ""
                if variant == "three_check":
                    extra_v = f" · Skak Putih {checks_given[WHITE]}/3 | Hitam {checks_given[BLACK]}/3"
                banner_title = f"{BOLD}{MAGENTA}✦ VARIAN: {variant_label or variant.upper()}{extra_v}{RESET}"
            else:
                banner_title = None

            hm_map = None
            hm_counts = (0, 0, 0)
            if heatmap_on:
                hm_map, hm_counts = compute_control_map(board, player_color)
            blind_active = blindfold_on and not peek_once
            peek_once = False
            print(
                render_board(
                    board,
                    active_bot,
                    player_color,
                    style=style,
                    theme_id=theme_id,
                    flipped=flipped,
                    is_adaptive=is_adaptive,
                    adaptive_delta=adaptive_delta,
                    evo_tag=evo_tag,
                    bot_message=bot_message,
                    status_note=status_note,
                    eval_cp=last_eval_cp,
                    eval_side=last_eval_side,
                    show_eval=show_eval,
                    highlight_targets=highlight_targets,
                    highlight_origin=highlight_origin,
                    white_clock=white_clock,
                    black_clock=black_clock,
                    banner_title=banner_title,
                    opening_label=_opening_label(),
                    hot_streak=hot_streak,
                    heatmap_map=hm_map,
                    blindfold=blind_active,
                    hill_highlight=(variant == "koth"),
                )
            )
            if heatmap_on:
                print(
                    f"  {DIM}Peta Kendali: {GREEN}■ Milikmu ({hm_counts[0]}){RESET}{DIM} · "
                    f"{RED}■ Lawan ({hm_counts[1]}){RESET}{DIM} · "
                    f"{YELLOW}■ Sengit ({hm_counts[2]}){RESET}"
                )
            if blindfold_on:
                print(f"  {MAGENTA}🕶 Mode Mata Tertutup AKTIF{RESET} {DIM}(ketik 'peek' untuk intip 1x, 'blind' untuk matikan){RESET}")
            print()
            highlight_targets = set()
            highlight_origin = -1
            needs_render = False
            bot_message = None

        if board.turn != player_color:
            sys.stdout.write(f"{DIM}{t('thinking', name=active_bot.name)}{RESET}")
            sys.stdout.flush()

            zhex_before = f"{board.zobrist:016x}"
            t_ai0 = time.monotonic()
            res = ai.choose_move(
                board,
                active_bot,
                time_override=think_override,
                brain=brain,
                variant=variant,
            )
            ai_elapsed = time.monotonic() - t_ai0

            if sys.stdout.isatty():
                sys.stdout.write("\r\033[K")
                sys.stdout.flush()
            else:
                print()

            if res.move == 0:
                continue


            if white_clock is not None and black_clock is not None:
                if board.turn == WHITE:
                    white_clock -= ai_elapsed
                    if white_clock <= 0:
                        return _finish_game("win", "Waktu AI habis (Flag)", "0-1")
                    white_clock += inc_sec
                else:
                    black_clock -= ai_elapsed
                    if black_clock <= 0:
                        return _finish_game("win", "Waktu AI habis (Flag)", "1-0")
                    black_clock += inc_sec

            to_sq = move_to(res.move)
            captured_p = board.squares[to_sq]
            bot_flag = move_flag(res.move)
            is_ep = bot_flag == FLAG_EN_PASSANT
            is_bot_castle = bot_flag in (FLAG_CASTLE_KING, FLAG_CASTLE_QUEEN)
            is_bot_promo = move_promo(res.move) != 0
            bot_san = board.move_to_san(res.move)
            bot_uci = move_to_uci(res.move)
            ai_side = board.turn
            prev_op_name = opening_name

            tracker.record_ai_decision(zhex_before, bot_uci, len(board.move_history) + 1, res.score_cp)
            bot_was_cap = (variant == "atomic") and atomic_is_capture(board, res.move)
            board.make_move(res.move, record_san=True)
            bot_blast_note = ""
            if bot_was_cap:
                blasted = apply_atomic_blast(board, to_sq)
                if blasted:
                    bot_blast_note = f" {RED}💥 LEDAKAN ATOM! Musnah: {', '.join(blasted)}{RESET}"
            _update_opening()
            if board.in_check():
                checks_given[ai_side] = checks_given.get(ai_side, 0) + 1
            last_eval_cp = res.score_cp
            last_eval_side = ai_side
            white_ev_ai = res.score_cp if ai_side == WHITE else -res.score_cp
            tracker.record_eval(white_ev_ai)

            if board.in_check() or (captured_p != EMPTY and abs(captured_p) >= KNIGHT):
                ring_bell(sound_bell)

            if res.memory_note in ("avoided", "trap"):
                tracker.memory_hits += 1

            pieces_left_ai = sum(1 for sq in board.squares if sq != EMPTY)
            swing_cp = res.score_cp + (last_eval_cp if last_eval_side == player_color else -last_eval_cp)
            comeback_flag = (last_eval_side == player_color and last_eval_cp >= 250 and -res.score_cp >= 50)
            ai_line = react_to_bot_move(
                bot=active_bot,
                san=bot_san,
                ply=len(board.move_history),
                captured_piece=PAWN if is_ep else captured_p,
                is_ep=is_ep,
                gave_check=board.in_check(),
                memory_note=res.memory_note,
                opening_name=opening_name,
                opening_just_changed=(opening_name != prev_op_name),
                pieces_left=pieces_left_ai,
                swing_cp=swing_cp,
                comeback=comeback_flag,
                adv_cp=res.score_cp,
            )
            if ai_line is not None:
                bot_message = ai_line

            extra_tag = ""
            if res.memory_note == "avoided":
                extra_tag = f" {MAGENTA}· ingat pertemuan dulu{RESET}"
            elif res.memory_note == "trap":
                extra_tag = f" {MAGENTA}· siap menguji kamu{RESET}"
            elif res.from_book:
                extra_tag = f" {DIM}· langkah buku{RESET}"
            status_note = f"{CYAN}{t('bot_moved', name=active_bot.name, san=f'{BOLD}{bot_san}{RESET}')}{extra_tag}{bot_blast_note}"

            if res.candidates and active_bot.elo >= 5000 and not res.from_book and len(res.candidates) > 1:
                sim_parts = []
                for u_c, s_c in res.candidates:
                    sim_txt = "MATE" if abs(s_c) >= 29000 else f"{s_c / 100.0:+.2f}"
                    sim_parts.append(f"{u_c} {sim_txt}")
                status_note += f"\n  {DIM}🔬 Simulasi jalur terdalam: {' · '.join(sim_parts)}{RESET}"

            if (
                variant == "standard"
                and not bot_draw_offer
                and len(board.move_history) >= 30
                and random.random() < 0.10
            ):
                ev_offer = ai.evaluate(board)
                if abs(ev_offer) <= 35 and abs(board.material_balance()) <= 2:
                    bot_draw_offer = True
                    bot_message = (
                        f"Posisi ini seimbang. {active_bot.name} menawarkan remis — "
                        f"ketik 'ya' untuk setuju, 'tidak' untuk lanjut!"
                    )
                    status_note += f"\n  {YELLOW}🤝 Tawaran remis dari {active_bot.name}! (ya / tidak){RESET}"
            needs_render = True
            continue

        turn_label = t("white") if player_color == WHITE else t("black")
        from_arc = False
        pl_elapsed = 0.0
        mv = 0

        if arc_queue:
            arc_tok = arc_queue.pop(0)
            from_arc = True
            if sys.stdout.isatty():
                time.sleep(0.24)
            try:
                mv = _parse_arc_move(board, arc_tok)
            except IllegalMoveError as exc:
                arc_queue.clear()
                status_note = f"{BOLD}{RED}⚡ ARC!{RESET} {RED}'{arc_tok}' ({exc}){RESET}"
                needs_render = True
                continue

        if not from_arc:
            t_pl0 = time.monotonic()
            raw = _safe_input(f"{BOLD}{t('your_turn', side=turn_label)}{RESET} {DIM}[e4 / ARC ... / help]{RESET}: ")
            pl_elapsed = time.monotonic() - t_pl0
            if raw is None:
                return ("quit", None)

            cmd_raw = raw.strip()
            if not cmd_raw:
                continue

            parts = cmd_raw.split()
            cmd = parts[0].lower()
            arg = " ".join(parts[1:]).strip()

            if bot_draw_offer:
                if cmd in ("ya", "yes", "y", "ok", "oke", "terima", "setuju", "agree", "draw", "remis", "seri"):
                    return _finish_game("draw", f"{active_bot.name} menawarkan remis — kesepakatan bersama", "1/2-1/2")
                if cmd in ("tidak", "no", "n", "tolak", "decline", "lanjut"):
                    bot_draw_offer = False
                    status_note = f"{CYAN}Tawaran remis dari {active_bot.name} ditolak. Ayo lanjut bertarung!{RESET}"
                    needs_render = True
                    continue
                bot_draw_offer = False

            if cmd in ("lang", "language", "bahasa"):
                run_language_picker(profile, direct_arg=arg)
                needs_render = True
                continue

            if cmd == "arc":
                toks = _tokenize_arc_args(arg)
                if not toks or arg.lower() in ("stop", "clear", "off"):
                    arc_queue.clear()
                    print(f"{MAGENTA}⚡ Format ARC: ARC <langkah1> <langkah2> ... (contoh: ARC e4 kh3 Bc4){RESET}")
                    continue
                arc_queue = toks
                print(f"{MAGENTA}⚡ ARC aktif ({len(toks)} langkah otomatis): {' → '.join(toks)}{RESET}")
                continue
        else:
            cmd_raw = ""
            cmd = ""
            arg = ""

        if cmd in ("help", "?", "bantuan"):
            print()
            print(render_help())
            print()
            continue

        if cmd in ("q", "quit", "exit", "keluar"):
            return ("quit", None)

        if cmd in ("menu", "new"):
            return ("menu", None)

        if cmd in ("style", "unicode", "ascii", "plain"):
            if cmd == "unicode":
                style = "unicode"
            elif cmd == "ascii":
                style = "ascii"
            elif cmd == "plain":
                style = "ascii_plain"
            else:
                style = STYLE_CYCLE[(STYLE_CYCLE.index(style) + 1) % len(STYLE_CYCLE)]
            profile["board_style"] = style
            save_profile(profile)
            status_note = f"{GREEN}Tampilan diubah ke: {STYLE_LABELS[style]}{RESET}"
            needs_render = True
            continue

        if cmd == "theme":
            if arg.lower() in THEME_BY_ID:
                theme_id = arg.lower()
            else:
                ids = [t.theme_id for t in THEMES]
                theme_id = ids[(ids.index(theme_id) + 1) % len(ids)] if theme_id in ids else "sage"
            profile["theme"] = theme_id
            save_profile(profile)
            status_note = f"{GREEN}Tema warna diubah ke: {THEME_BY_ID[theme_id].name}{RESET}"
            needs_render = True
            continue

        if cmd == "flip":
            flipped = not flipped
            status_note = f"{CYAN}Papan diputar.{RESET}"
            needs_render = True
            continue

        if cmd in ("u", "undo"):
            plies_needed = 2 if len(board.move_history) >= 2 else 0
            if len(board.move_history) == 1 and board.turn != player_color:
                plies_needed = 1
            if plies_needed == 0:
                print(f"{YELLOW}Belum ada langkah kamu yang bisa di-undo.{RESET}")
                continue
            for _ in range(plies_needed):
                board.unmake_move(pop_history=True)
            tracker.pop_last_turn()
            status_note = f"{YELLOW}↶ Langkah terakhir dibatalkan (Undo).{RESET}"
            bot_message = None
            needs_render = True
            continue

        if cmd in ("h", "hint"):
            sys.stdout.write(f"{DIM}Mencari saran langkah terbaik...{RESET}")
            sys.stdout.flush()
            hint_res = ai.get_hint(board)
            if sys.stdout.isatty():
                sys.stdout.write("\r\033[K")
            else:
                print()
            if hint_res.move:
                h_san = board.move_to_san(hint_res.move)
                pv_sans = ai.extract_pv(board, hint_res.move, max_len=5)
                pv_str = f"\n  {DIM}Rencana lanjutan: {' → '.join(pv_sans)}{RESET}" if len(pv_sans) > 1 else ""
                ev_bar = render_eval_bar(hint_res.score_cp, board.turn)
                src = "langkah buku" if hint_res.from_book else "rekomendasi"
                highlight_origin = move_from(hint_res.move)
                highlight_targets = {move_to(hint_res.move)}
                status_note = f"{BOLD}{GREEN}💡 Saran terbaik: {h_san}{RESET} {DIM}({src}){RESET}  {ev_bar}{pv_str}"
                needs_render = True
            continue

        if cmd in ("coach", "saran", "analyze", "analisa", "tips"):
            sys.stdout.write(f"{DIM}Pelatih sedang memperhatikan papan...{RESET}")
            sys.stdout.flush()
            adv = ai.coach_advice(board)
            if sys.stdout.isatty():
                sys.stdout.write("\r\033[K")
            else:
                print()
            best_mv = int(adv["best_move"])
            if best_mv:
                highlight_origin = move_from(best_mv)
                highlight_targets = {move_to(best_mv)}
            pv_list = list(adv["pv"])
            tips_list = list(adv["tips"])
            ev_bar = render_eval_bar(int(adv["score_cp"]), board.turn)
            note_lines = [
                f"{BOLD}{CYAN}♟ SARAN PELATIH{RESET}  {ev_bar}",
                f"  Coba langkah: {BOLD}{GREEN}{adv['best_san']}{RESET}"
                + (f"  {DIM}Lanjutan: {' → '.join(pv_list)}{RESET}" if len(pv_list) > 1 else ""),
            ]
            for tip in tips_list:
                note_lines.append(f"  {YELLOW}• {tip}{RESET}")
            if not tips_list:
                note_lines.append(f"  {DIM}• Posisi cukup rapi — jaga pusat dan kembangkan perwira.{RESET}")
            status_note = "\n".join(note_lines)
            needs_render = True
            continue

        if cmd in ("ancaman", "threat", "bahaya"):
            sys.stdout.write(f"{DIM}Mengecek ancaman lawan saat ini...{RESET}")
            sys.stdout.flush()
            thr = ai.detect_opponent_threat(board)
            if sys.stdout.isatty():
                sys.stdout.write("\r\033[K")
            else:
                print()
            t_mv = int(thr["threat_move"])
            if t_mv:
                highlight_origin = move_from(t_mv)
                highlight_targets = {move_to(t_mv)}
            t_pv = list(thr["pv"])
            pv_txt = f"\n  {DIM}Kalau dibiarkan: {' → '.join(t_pv)}{RESET}" if len(t_pv) > 1 else ""
            status_note = f"{BOLD}{RED}⚠ CEK ANCAMAN LAWAN{RESET}\n  {YELLOW}{thr['note']}{RESET}{pv_txt}"
            needs_render = True
            continue

        if cmd in ("m", "moves"):
            matched, origin, targets = _filter_legal_moves(board, arg)
            if targets:
                highlight_origin = origin
                highlight_targets = targets
                status_note = _format_moves_list(board, matched, arg)
                needs_render = True
            else:
                print(_format_moves_list(board, matched, arg))
            continue

        if cmd == "eval":
            if arg.lower() in ("on", "off"):
                show_eval = arg.lower() == "on"
                profile["show_eval"] = show_eval
                save_profile(profile)
                status_note = f"{CYAN}Bar Posisi: {'NYALA' if show_eval else 'MATI'}{RESET}"
                needs_render = True
            else:
                ev_res = ai.get_hint(board, think_time=0.50)
                last_eval_cp = ev_res.score_cp
                last_eval_side = board.turn
                pv_sans = ai.extract_pv(board, ev_res.move, max_len=5) if ev_res.move else []
                pv_txt = f"  {DIM}Lanjutan: {' → '.join(pv_sans)}{RESET}" if pv_sans else ""
                print(f"Keunggulan posisi: {render_eval_bar(ev_res.score_cp, board.turn)}{pv_txt}")
            continue

        if cmd in ("dna", "gaya", "profil"):
            print()
            print(render_dna_lab(profile))
            print()
            continue

        if cmd in ("heatmap", "kendali", "map", "peta"):
            heatmap_on = not heatmap_on
            status_note = (
                f"{GREEN}🗺 Peta Kendali Petak NYALA (Hijau=milikmu · Merah=lawan · Kuning=sengit).{RESET}"
                if heatmap_on
                else f"{DIM}🗺 Peta Kendali Petak MATI.{RESET}"
            )
            needs_render = True
            continue

        if cmd in ("aman", "guard", "blunder"):
            blunder_guard_on = not blunder_guard_on
            profile["blunder_guard"] = blunder_guard_on
            save_profile(profile)
            status_note = (
                f"{GREEN}🛡 Pelindung Blunder NYALA (peringatan otomatis jika langkah berisiko blunder!).{RESET}"
                if blunder_guard_on
                else f"{DIM}🛡 Pelindung Blunder MATI.{RESET}"
            )
            needs_render = True
            continue

        if cmd in ("blind", "buta", "blindfold"):
            blindfold_on = not blindfold_on
            if blindfold_on:
                used_blindfold = True
            status_note = (
                f"{MAGENTA}🕶 Mode Mata Tertutup NYALA! Mainkan dari ingatan (ketik 'peek' untuk intip).{RESET}"
                if blindfold_on
                else f"{GREEN}👁 Mode Mata Tertutup MATI — bidak terlihat kembali.{RESET}"
            )
            needs_render = True
            continue

        if cmd in ("peek", "intip"):
            if not blindfold_on:
                print(f"{DIM}Papan sudah terlihat normal (Mode Mata Tertutup sedang mati).{RESET}")
            else:
                peek_once = True
                status_note = f"{YELLOW}👀 Intip sesaat! Di langkah berikutnya papan kembali tertutup.{RESET}"
                needs_render = True
            continue

        if cmd in ("history", "pgn"):
            print(_format_pgn_history(board))
            continue

        if cmd == "fen":
            print(f"{CYAN}FEN:{RESET} {board.fen()}")
            continue

        if cmd == "export":
            w_name = "Kamu" if player_color == WHITE else active_bot.name
            b_name = active_bot.name if player_color == WHITE else "Kamu"
            w_elo = str(profile.get("adaptive_elo", "?")) if player_color == WHITE else str(active_bot.elo)
            b_elo = str(active_bot.elo) if player_color == WHITE else str(profile.get("adaptive_elo", "?"))
            out_p = export_pgn_file(
                board, arg, w_name, b_name, w_elo, b_elo,
                eco=opening_eco or None, opening=opening_name or None,
            )
            print(f"{GREEN}✔ PGN berhasil diekspor ke: {out_p}{RESET}")
            continue

        if cmd == "think":
            if arg.lower() in ("default", "reset", "off", "0"):
                think_override = None
                profile["think_override"] = None
                save_profile(profile)
                print(f"{GREEN}Waktu berpikir AI kembali ke default tiap bot.{RESET}")
            else:
                try:
                    sec = float(arg)
                    if not (0.05 <= sec <= 15.0):
                        raise ValueError
                    think_override = sec
                    profile["think_override"] = sec
                    save_profile(profile)
                    print(f"{GREEN}Batas waktu berpikir AI diset ke {sec:.2f} detik.{RESET}")
                except ValueError:
                    print(f"{RED}Format: think <detik 0.05 - 15> atau 'think default'{RESET}")
            continue

        if cmd == "save":
            slot = arg or "autosave"
            anchor_k = (
                adaptive.anchor_bot.key
                if (is_adaptive and adaptive is not None and adaptive.anchor_bot is not None)
                else None
            )
            p = save_game(
                name=slot,
                board=board,
                player_color=player_color,
                bot_key=bot.key,
                bot_name=active_bot.name,
                bot_elo=active_bot.elo,
                is_adaptive=is_adaptive,
                adaptive_elo=adaptive.elo if adaptive else active_bot.elo,
                adaptive_start_elo=adaptive.start_elo if adaptive else active_bot.elo,
                adaptive_anchor_key=anchor_k,
            )
            print(f"{GREEN}✔ Permainan disimpan sebagai '{p.stem}' ({len(board.move_history)} ply).{RESET}")
            continue

        if cmd == "saves":
            saves = list_saves()
            if not saves:
                print(f"{YELLOW}Belum ada save game.{RESET}")
            else:
                print(f"{BOLD}{CYAN}Daftar Save Game:{RESET}")
                for sv in saves:
                    print(
                        f"  • {GREEN}{sv['name']}{RESET} — vs {sv.get('bot_name')} ({sv.get('moves', 0)} ply, {sv.get('saved_at', '')})"
                    )
            continue

        if cmd == "load":
            loaded = None
            if arg:
                try:
                    loaded = load_game(arg)
                except FileNotFoundError as exc:
                    print(f"{RED}{exc}{RESET}")
                    continue
            else:
                loaded = _pick_saved_game()
            if loaded is not None:
                board, meta = loaded
                player_color = WHITE if meta.get("player_color", "white") == "white" else BLACK
                is_adaptive = bool(meta.get("is_adaptive", False))
                if is_adaptive:
                    anchor_k = meta.get("adaptive_anchor_key")
                    anchor_b = BOT_BY_KEY.get(str(anchor_k)) if anchor_k is not None else None
                    if anchor_b is not None:
                        brain = get_bot_brain(profile, anchor_b.bot_id, anchor_b.elo)
                        adaptive = EvolvingAdaptiveController(
                            int(meta.get("adaptive_elo", anchor_b.elo)), dna, brain, anchor_bot=anchor_b
                        )
                    else:
                        brain = get_brain(profile)
                        adaptive = EvolvingAdaptiveController(int(meta.get("adaptive_elo", 1000)), dna, brain)
                    adaptive.start_elo = int(meta.get("adaptive_start_elo", adaptive.elo))
                    active_bot = adaptive.profile()
                else:
                    bot = BOT_BY_KEY.get(str(meta.get("bot_key", "4")), bot)
                    active_bot = bot
                    brain = None
                _update_opening()
                status_note = f"{GREEN}✔ Save '{meta.get('name')}' berhasil dimuat!{RESET}"
                bot_message = active_bot.say("intro")
                needs_render = True
            continue

        if cmd in ("draw", "remis", "seri"):
            if bot_draw_offer:
                return _finish_game("draw", f"{active_bot.name} menawarkan remis — kesepakatan bersama", "1/2-1/2")
            ev = ai.evaluate(board)
            ai_score = -ev
            if ai_score <= -50 or (len(board.move_history) >= 30 and ai_score <= 30):
                return _finish_game("draw", f"{active_bot.name} menerima tawaran remis", "1/2-1/2")
            print(f'{active_bot.color_code}{active_bot.name}:{RESET} "Belum saatnya remis! Ayo lanjut tanding!"')
            continue

        if cmd in ("klaim", "claim"):
            reason = board.claimable_draw()
            if reason:
                return _finish_game("draw", f"Klaim remis diterima — {reason}", "1/2-1/2")
            print(f"{YELLOW}Belum bisa klaim remis: butuh pengulangan posisi 3x atau aturan 50 langkah.{RESET}")
            continue

        if cmd in ("resign", "menyerah", "serah", "nyerah"):
            confirm = _safe_input(f"{RED}Yakin mau menyerah?{RESET} [y/N]: ")
            if confirm and confirm.strip().lower() in ("y", "yes", "ya"):
                res_code = "0-1" if player_color == WHITE else "1-0"
                return _finish_game("loss", "Kamu menyerah", res_code)
            continue

        if not from_arc:
            try:
                mv = board.parse_move(cmd_raw)
            except PromotionRequiredError as prom:
                picked = _prompt_promotion(board, prom.moves)
                if picked is None:
                    continue
                mv = picked
            except IllegalMoveError as exc:
                sugg = _suggest_similar_moves(board, cmd_raw)
                sugg_txt = f" {DIM}(Mungkin maksudmu: {', '.join(sugg)}?){RESET}" if sugg else ""
                print(f"{BOLD}{RED}Illegal!{RESET} {RED}{exc}{RESET}{sugg_txt}")
                continue

            if variant == "atomic":
                a_leg = atomic_legal_moves(board)
                if mv not in a_leg:
                    print(f"{BOLD}{RED}Illegal (Atomic)!{RESET} {RED}Raja tidak boleh menangkap atau meledakkan dirinya sendiri!{RESET}")
                    continue

            if blunder_guard_on and variant == "standard":
                is_bl, safe_san, loss_cp = ai.blunder_guard_check(board, mv)
                if is_bl:
                    cand_san = board.move_to_san(mv)
                    print(
                        f"{BOLD}{RED}🛡 PERINGATAN BLUNDER!{RESET} Langkah {BOLD}{cand_san}{RESET} "
                        f"berisiko rugi sekitar {RED}{loss_cp / 100.0:.1f} pion{RESET}! "
                        f"{DIM}(Saran lebih aman: {GREEN}{safe_san or '?'}{DIM}){RESET}"
                    )
                    confirm_bl = _safe_input(f"Tetap jalankan {cand_san}? [y/N]: ")
                    if not (confirm_bl and confirm_bl.strip().lower() in ("y", "yes", "ya")):
                        continue

        if white_clock is not None and black_clock is not None:
            if player_color == WHITE:
                white_clock -= pl_elapsed
                if white_clock <= 0:
                    return _finish_game("loss", "Waktu kamu habis (Flag)", "0-1")
                white_clock += inc_sec
            else:
                black_clock -= pl_elapsed
                if black_clock <= 0:
                    return _finish_game("loss", "Waktu kamu habis (Flag)", "1-0")
                black_clock += inc_sec


        cp_loss, player_eval_after, best_mv, book_hit = ai.evaluate_player_move(board, mv)
        best_san = board.move_to_san(best_mv) if best_mv else ""

        captured_by_player = board.squares[move_to(mv)]
        mv_flag = move_flag(mv)
        is_ep_player = mv_flag == FLAG_EN_PASSANT
        is_cap = captured_by_player != EMPTY or is_ep_player
        is_castle = mv_flag in (FLAG_CASTLE_KING, FLAG_CASTLE_QUEEN)
        is_promo = move_promo(mv) != 0
        prev_op_name = opening_name

        player_san = board.move_to_san(mv)
        pl_was_cap = (variant == "atomic") and atomic_is_capture(board, mv)
        board.make_move(mv, record_san=True)
        pl_blast_note = ""
        if pl_was_cap:
            blasted_p = apply_atomic_blast(board, move_to(mv))
            if blasted_p:
                pl_blast_note = f" {RED}💥 LEDAKAN ATOM! Musnah: {', '.join(blasted_p)}{RESET}"
        _update_opening()
        gave_check = board.in_check()
        if gave_check:
            checks_given[player_color] = checks_given.get(player_color, 0) + 1

        last_eval_cp = player_eval_after
        last_eval_side = player_color
        eval_white_cp = player_eval_after if player_color == WHITE else -player_eval_after

        grade = tracker.record_player_move(
            ply=len(board.move_history),
            san=player_san,
            cp_loss=cp_loss,
            best_san=best_san,
            is_book=book_hit,
            is_capture=is_cap,
            is_check=gave_check,
            is_castle=is_castle,
            is_promo=is_promo,
            eval_white_cp=eval_white_cp,
            player_eval_after=player_eval_after,
        )

        if cp_loss <= 35:
            hot_streak += 1
        else:
            hot_streak = 0

        if gave_check:
            ring_bell(sound_bell)

        tier_notice = ""
        if is_adaptive and adaptive is not None:
            adaptive_delta, new_tier = adaptive.update_after_player_move(cp_loss, len(board.move_history))
            active_bot = adaptive.profile()
            if new_tier is not None:
                direction = "naik" if adaptive_delta >= 0 else "turun"
                tier_notice = f"\n  {MAGENTA}★ Level adaptif {direction} setara {new_tier.name} (Elo {adaptive.elo})!{RESET}"

        pieces_left_pl = sum(1 for sq in board.squares if sq != EMPTY)
        p_line = react_to_player_move(
            bot=active_bot,
            san=player_san,
            ply=len(board.move_history),
            captured_piece=PAWN if is_ep_player else captured_by_player,
            is_ep=is_ep_player,
            is_castle_k=(mv_flag == FLAG_CASTLE_KING),
            is_castle_q=(mv_flag == FLAG_CASTLE_QUEEN),
            promo_piece=move_promo(mv),
            gave_check=gave_check,
            grade_code=grade.code,
            opening_name=opening_name,
            opening_just_changed=(opening_name != prev_op_name),
            from_arc=from_arc,
            pieces_left=pieces_left_pl,
            best_san=best_san,
        )
        if p_line is not None:
            bot_message = p_line

        if from_arc:
            rem_txt = f"sisa {len(arc_queue)}" if arc_queue else "selesai"
            arc_tag = f"{MAGENTA}⚡ [ARC · {rem_txt}]{RESET} "
        else:
            arc_tag = ""

        if show_grades:
            callout = format_move_callout(grade, player_san, best_san)
            status_note = f"{arc_tag}{callout}{tier_notice}{pl_blast_note}"
        else:
            status_note = f"{arc_tag}{GREEN}✔ Langkahmu: {BOLD}{player_san}{RESET}{tier_notice}{pl_blast_note}"
        needs_render = True


def _sim_bot_duel(b1: BotProfile, b2: BotProfile) -> BotProfile:
    diff = b1.elo - b2.elo
    p1 = 1.0 / (1.0 + 10.0 ** (-diff / 400.0))
    return b1 if random.random() < p1 else b2


def run_knockout_cup(ai: ChessAI, profile: Dict[str, Any]) -> str:
    clear_screen()
    print(f"{BOLD}{YELLOW}═══ PILIH DIVISI PIALA ELIMINASI 8 PESERTA ═══{RESET}")
    print(f"  ({BOLD}1{RESET}) {GREEN}Piala Klub{RESET}        {DIM}(Lawan Elo 300 - 1400){RESET}")
    print(f"  ({BOLD}2{RESET}) {CYAN}Piala Master{RESET}      {DIM}(Lawan Elo 1200 - 2500){RESET}")
    print(f"  ({BOLD}3{RESET}) {RED}Piala Grandmaster{RESET} {DIM}(Lawan Elo 2200 - 3850){RESET}")
    print(f"  ({BOLD}0{RESET}) Kembali")
    print()
    tier = _safe_input(f"{BOLD}Pilih divisi [1/2/3/0]{RESET} {DIM}(Enter=1){RESET}: ")
    if tier is None:
        return "quit"
    tl = tier.strip().lower()
    if tl in ("0", "m", "menu", "q"):
        return "menu"
    if tl == "2":
        pool = [b for b in BOTS if 1100 <= b.elo <= 2600]
        cup_name = "Piala Master"
    elif tl == "3":
        pool = [b for b in BOTS if b.elo >= 2200]
        cup_name = "Piala Grandmaster"
    else:
        pool = [b for b in BOTS if b.elo <= 1500]
        cup_name = "Piala Klub"

    opps = random.sample(pool, min(7, len(pool)))
    while len(opps) < 7:
        opps.append(random.choice(BOTS))
    opps.sort(key=lambda b: b.elo)

    qf_bots = [
        (None, opps[0]),
        (opps[1], opps[4]),
        (opps[2], opps[5]),
        (opps[3], opps[6]),
    ]
    qf_pairs = [
        ("Kamu", f"{opps[0].name} ({opps[0].elo})"),
        (f"{opps[1].name} ({opps[1].elo})", f"{opps[4].name} ({opps[4].elo})"),
        (f"{opps[2].name} ({opps[2].elo})", f"{opps[5].name} ({opps[5].elo})"),
        (f"{opps[3].name} ({opps[3].elo})", f"{opps[6].name} ({opps[6].elo})"),
    ]
    qf_winners: List[Optional[str]] = [None, None, None, None]
    sf_winners: List[Optional[str]] = [None, None]
    sf_bots: List[Optional[BotProfile]] = [None, None, None]
    champion: Optional[str] = None

    rounds = ["PEREMPAT FINAL", "SEMIFINAL", "GRAND FINAL"]
    for rnd_idx, rnd_name in enumerate(rounds):
        clear_screen()
        print(render_knockout_bracket(qf_pairs, qf_winners, sf_winners, champion))
        print()
        if rnd_idx == 0:
            cur_opp = opps[0]
        elif rnd_idx == 1:
            cur_opp = sf_bots[0]
        else:
            cur_opp = sf_bots[2]
        assert cur_opp is not None
        print(f"  {BOLD}{CYAN}Babak {rnd_name}:{RESET} Kamu vs {BOLD}{cur_opp.name}{RESET} (Elo {cur_opp.elo})")
        go = _safe_input(f"  [{BOLD}Enter{RESET}] Mulai tanding  [{BOLD}M{RESET}] Mundur ke Menu: ")
        if go is None:
            return "quit"
        if go.strip().lower() in ("m", "menu", "q"):
            return "menu"

        color = _choose_player_color()
        if color is None:
            return "quit"

        nav, outcome = play_match(
            ai=ai,
            profile=profile,
            player_color=color,
            bot=cur_opp,
            is_adaptive=False,
            gauntlet_stage=0,
            custom_banner=f"{BOLD}{YELLOW}🏆 {cup_name.upper()} · {rnd_name} vs {cur_opp.name} ({cur_opp.elo}){RESET}",
        )
        if nav == "quit":
            return "quit"
        if nav == "menu":
            return "menu"

        if outcome != "win":
            clear_screen()
            print(render_knockout_bracket(qf_pairs, qf_winners, sf_winners, f"{cur_opp.name} ({cur_opp.elo})"))
            print(f"\n  {RED}✖ Kamu gugur di {rnd_name} melawan {cur_opp.name}!{RESET}")
            _safe_input(f"\n{DIM}Tekan Enter untuk kembali ke menu...{RESET}")
            return "menu"

        if rnd_idx == 0:
            qf_winners[0] = "Kamu"
            w1 = _sim_bot_duel(qf_bots[1][0], qf_bots[1][1])
            w2 = _sim_bot_duel(qf_bots[2][0], qf_bots[2][1])
            w3 = _sim_bot_duel(qf_bots[3][0], qf_bots[3][1])
            sf_bots[0] = w1
            sf_bots[1] = _sim_bot_duel(w2, w3)
            qf_winners[1] = f"{w1.name} ({w1.elo})"
            qf_winners[2] = f"{w2.name} ({w2.elo})"
            qf_winners[3] = f"{w3.name} ({w3.elo})"
        elif rnd_idx == 1:
            sf_winners[0] = "Kamu"
            fin_opp = sf_bots[1]
            assert fin_opp is not None
            sf_bots[2] = fin_opp
            sf_winners[1] = f"{fin_opp.name} ({fin_opp.elo})"
        else:
            champion = "KAMU (JUARA!)"
            wins_tot = record_knockout_win(profile)
            clear_screen()
            print(render_knockout_bracket(qf_pairs, qf_winners, sf_winners, champion))
            print(f"\n  {BOLD}{YELLOW}🏆🔥 SELAMAT! KAMU JUARA {cup_name.upper()}! (Total Piala: {wins_tot}x) 🔥🏆{RESET}")
            _safe_input(f"\n{DIM}Tekan Enter untuk kembali ke menu...{RESET}")
            return "menu"

    return "menu"


def run_gauntlet_mode(ai: ChessAI, profile: Dict[str, Any]) -> str:
    clear_screen()
    stage = int(profile.get("gauntlet_stage", 0))
    ko_wins = int(profile.get("knockout_wins", 0))
    print(f"{BOLD}{MAGENTA}═══ MODE TURNAMEN CHESSPORTABLE ═══{RESET}")
    print(f"  ({BOLD}1{RESET}) {MAGENTA}Turnamen Beruntun 10 Bot{RESET}   {DIM}(Babak saat ini: {stage}/10 · Juara: {profile.get('gauntlet_clears', 0)}x){RESET}")
    print(f"  ({BOLD}2{RESET}) {YELLOW}Piala Eliminasi 8 Peserta{RESET}  {DIM}(Bagan KO: Perempat Final → Semifinal → Final · Piala: {ko_wins}x){RESET}")
    print(f"  ({BOLD}0{RESET}) Kembali ke Menu")
    print()
    pick = _safe_input(f"{BOLD}Pilih turnamen [1/2/0]{RESET} {DIM}(Enter=1){RESET}: ")
    if pick is None:
        return "quit"
    pl = pick.strip().lower()
    if pl in ("0", "m", "menu", "q"):
        return "menu"
    if pl in ("2", "ko", "knockout", "piala", "eliminasi"):
        return run_knockout_cup(ai, profile)

    while True:
        stage = int(profile.get("gauntlet_stage", 0))
        if stage >= len(CORE_BOTS):
            stage = 0
            profile["gauntlet_stage"] = 0
            save_profile(profile)

        clear_screen()
        print(f"{BOLD}{MAGENTA}╔══════════════════════════════════════════════╗{RESET}")
        print(f"{BOLD}{MAGENTA}║{RESET}        {BOLD}{WHITE_FG}♟  TURNAMEN BERUNTUN (10 BOT){RESET}         {BOLD}{MAGENTA}║{RESET}")
        print(f"{BOLD}{MAGENTA}╚══════════════════════════════════════════════╝{RESET}")
        print()
        for idx, b in enumerate(CORE_BOTS):
            if idx < stage:
                mark = f"{GREEN}✔ MENANG{RESET}"
            elif idx == stage:
                mark = f"{BOLD}{YELLOW}◀ LAWAN BERIKUTNYA{RESET}"
            else:
                mark = f"{GRAY}🔒 Terkunci{RESET}"
            print(f"  Babak {idx + 1:>2}/10 · {b.name:<10} (Elo {b.elo:>4})  {mark}")
        print()
        ans = _safe_input(
            f"[{BOLD}Enter{RESET}] Lawan {BOLD}{CORE_BOTS[stage].name}{RESET}  [{BOLD}R{RESET}] Ulang  [{BOLD}M{RESET}] Menu: "
        )
        if ans is None:
            return "quit"
        low = ans.strip().lower()
        if low in ("m", "menu", "q", "quit"):
            return "menu"
        if low == "r":
            profile["gauntlet_stage"] = 0
            save_profile(profile)
            continue

        color = _choose_player_color()
        if color is None:
            return "quit"

        nav, outcome = play_match(
            ai=ai,
            profile=profile,
            player_color=color,
            bot=CORE_BOTS[stage],
            is_adaptive=False,
            gauntlet_stage=stage,
        )
        if nav == "quit":
            return "quit"
        if nav == "menu":
            return "menu"

        if outcome == "win":
            stage += 1
            if stage >= len(CORE_BOTS):
                profile["gauntlet_stage"] = 0
                profile["gauntlet_clears"] = int(profile.get("gauntlet_clears", 0)) + 1
                unlock_achievement(profile, "gauntlet_clear")
                save_profile(profile)
                print(f"\n{BOLD}{YELLOW}🏆🔥 SELAMAT!! KAMU JUARA TURNAMEN 10 BOT (10/10)!! 🔥🏆{RESET}")
                _safe_input("Tekan Enter untuk kembali ke menu...")
                return "menu"
            else:
                profile["gauntlet_stage"] = stage
                save_profile(profile)
        elif outcome == "loss":
            print(f"{RED}Kamu gugur di Babak {stage + 1} ({CORE_BOTS[stage].name}). Coba lagi kapan saja!{RESET}")

def _build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="chessportable",
        description=f"ChessPortable v{__version__} by {__author__} - Full CLI Pure-Python Chess for Termux.",
    )
    p.add_argument("-v", "--version", action="version", version=f"chessportable {__version__} by {__author__}")
    p.add_argument("--ascii", action="store_true", help="Gunakan tampilan papan ASCII berwarna.")
    p.add_argument("--plain", action="store_true", help="Gunakan tampilan papan ASCII klasik.")
    p.add_argument("--theme", choices=tuple(THEME_BY_ID.keys()), default=None, help="Pilih tema warna papan.")
    p.add_argument("--bot", type=str, default=None, help="Langsung lawan bot nomor 0-40 (misal: --bot 4 atau --bot 40).")
    p.add_argument("--adaptive", nargs="?", const="default", default=None, help="Langsung main Adaptif (utama atau per-bot 0-29, mis: --adaptive 4).")
    p.add_argument("--puzzles", action="store_true", help="Langsung masuk mode Tactical Puzzles.")
    p.add_argument("--gauntlet", action="store_true", help="Langsung masuk mode Turnamen / Piala Eliminasi.")
    p.add_argument("--variants", action="store_true", help="Langsung masuk Arena Varian (Chess960/KOTH/3x/Odds/Atomic/Horde).")
    p.add_argument("--trainer", action="store_true", help="Langsung masuk Akademi Pembukaan & Lab Jebakan.")
    p.add_argument("--vision", action="store_true", help="Langsung masuk Gym Visi Papan & Lab Endgame.")
    p.add_argument("--lan", action="store_true", help="Langsung masuk Multiplayer WiFi / Hotspot LAN.")
    p.add_argument("--uci", action="store_true", help="Jalankan engine dalam mode standar protokol UCI (untuk DroidFish/GUI).")
    p.add_argument(
        "--lang",
        choices=("auto",) + SUPPORTED_LANGS,
        default=None,
        help="Set display language (auto detects phone/OS language; 12 languages supported).",
    )
    p.add_argument("--color", choices=("white", "black", "random"), default=None, help="Choose piece color directly.")
    return p

def _spawn_adaptive_bot(
    profile: Dict[str, Any], anchor_bot: BotProfile, fresh: bool = False
) -> Tuple[EvolvingAdaptiveController, BotProfile]:
    if fresh:
        reset_bot_adaptive(profile, anchor_bot.bot_id, anchor_bot.elo)
    st = get_bot_adaptive_state(profile, anchor_bot.bot_id, anchor_bot.elo)
    b_brain = get_bot_brain(profile, anchor_bot.bot_id, anchor_bot.elo)
    ctrl = EvolvingAdaptiveController(
        int(st["elo"]), get_dna(profile), b_brain, anchor_bot=anchor_bot
    )
    return ctrl, ctrl.profile()


def main(argv: Optional[List[str]] = None) -> int:
    args = _build_arg_parser().parse_args(argv)
    if args.uci:
        return run_uci_loop(default_bot_key=args.bot or "0")

    profile = load_profile()
    set_language(args.lang if args.lang is not None else str(profile.get("language", "auto")))
    ai = ChessAI()

    if args.ascii:
        profile["board_style"] = "ascii"
    elif args.plain:
        profile["board_style"] = "ascii_plain"
    if args.theme:
        profile["theme"] = args.theme

    if args.puzzles:
        run_puzzles_mode(profile)
        return 0
    if args.gauntlet:
        run_gauntlet_mode(ai, profile)
        return 0
    if args.variants:
        run_variants_mode(ai, profile)
        return 0
    if args.trainer:
        run_opening_trainer_mode(ai, profile)
        return 0
    if args.vision:
        run_vision_mode(ai, profile)
        return 0
    if args.lan:
        run_lan_mode(profile)
        return 0

    pending_selection: Optional[Tuple[str, Any]] = None
    if args.adaptive is not None:
        if args.adaptive == "default":
            pending_selection = ("adaptive_global", int(profile.get("adaptive_elo", 1000)))
        elif args.adaptive in BOT_BY_KEY:
            pending_selection = ("adaptive_bot", (BOT_BY_KEY[args.adaptive], False))
        elif args.adaptive.isdigit():
            pending_selection = ("adaptive_global", max(100, min(9999, int(args.adaptive))))
    elif args.bot is not None and args.bot in BOT_BY_KEY:
        pending_selection = ("bot", BOT_BY_KEY[args.bot])

    while True:
        loaded_board: Optional[Board] = None
        selected_bot: Optional[BotProfile] = None
        is_adaptive = False
        adaptive_ctrl: Optional[EvolvingAdaptiveController] = None
        player_color: Optional[int] = None

        if pending_selection is not None:
            action, payload = pending_selection
            pending_selection = None
            if action == "bot":
                selected_bot = payload
            elif action == "adaptive_bot":
                anchor_b, fresh = payload
                is_adaptive = True
                adaptive_ctrl, selected_bot = _spawn_adaptive_bot(profile, anchor_b, fresh=fresh)
            elif action == "adaptive_global":
                is_adaptive = True
                adaptive_ctrl = EvolvingAdaptiveController(int(payload), get_dna(profile), get_brain(profile))
                selected_bot = adaptive_ctrl.profile()
            if args.color == "white":
                player_color = WHITE
            elif args.color == "black":
                player_color = BLACK
            elif args.color == "random":
                player_color = random.choice((WHITE, BLACK))
        else:
            clear_screen()
            print(render_main_menu(profile))
            print()
            while True:
                raw = _safe_input(f"{BOLD}{CYAN}> {RESET}")
                if raw is None:
                    print(f"{DIM}Sampai jumpa di papan catur!{RESET}")
                    return 0
                action, payload = _parse_menu_selection(raw, profile)
                if action == "quit":
                    print(f"{DIM}{t('goodbye', ver=__version__)}{RESET}")
                    return 0
                if action == "lang":
                    run_language_picker(profile, direct_arg=str(payload or ""))
                    break
                if action == "extra_bots":
                    clear_screen()
                    print(render_extra_bots_menu(profile))
                    print()
                    sub_raw = _safe_input(f"{BOLD}{YELLOW}Pilih Bot Ekstra/Ultra (10-40 / C1.. / '+' Buat Custom / A 10-40 / Enter=Kembali): {RESET}")
                    if sub_raw is None:
                        print(f"{DIM}Sampai jumpa di papan catur!{RESET}")
                        return 0
                    sub_clean = sub_raw.strip()
                    if not sub_clean:
                        break
                    if sub_clean in ("+", "buat", "new", "custom"):
                        cb = run_custom_bot_builder(profile)
                        if cb is not None:
                            selected_bot = cb
                        break
                    if sub_clean.lower().startswith("c") and sub_clean[1:].isdigit():
                        cidx = int(sub_clean[1:]) - 1
                        cbots = profile.get("custom_bots", [])
                        if 0 <= cidx < len(cbots):
                            selected_bot = build_custom_bot(cbots[cidx], key=sub_clean.upper())
                            print(
                                f"\n{selected_bot.color_code}[★]{RESET} Kamu memilih Bot Custom {BOLD}{selected_bot.name}{RESET} "
                                f"(Elo {selected_bot.elo} · {selected_bot.title})"
                            )
                            break
                    sub_act, sub_pay = _parse_menu_selection(sub_clean, profile)
                    if sub_act == "bot":
                        selected_bot = sub_pay
                        print(
                            f"\n{selected_bot.color_code}[✦]{RESET} Kamu memilih {BOLD}{selected_bot.name}{RESET} "
                            f"(Elo {selected_bot.elo} · {selected_bot.title})"
                        )
                        break
                    if sub_act == "adaptive_bot":
                        anchor_b, fresh = sub_pay
                        is_adaptive = True
                        adaptive_ctrl, selected_bot = _spawn_adaptive_bot(profile, anchor_b, fresh=fresh)
                        stage, _ = adaptive_ctrl.brain.stage_info()
                        reset_note = f" {YELLOW}(Reset ke Elo {anchor_b.elo}){RESET}" if fresh else ""
                        print(
                            f"\n{MAGENTA}★ Lawan Adaptif: {anchor_b.color_code}[✦]{RESET} "
                            f"{BOLD}Adaptif·{anchor_b.name}{RESET}{reset_note}"
                        )
                        print(
                            f"  Elo Saat Ini: {BOLD}{adaptive_ctrl.elo}{RESET} · "
                            f"{CYAN}{stage}{RESET} · Gaya: {YELLOW}{adaptive_ctrl.counter_trait}{RESET}"
                        )
                        break
                    if sub_act == "adaptive_global":
                        is_adaptive = True
                        start_elo = int(sub_pay)
                        adaptive_ctrl = EvolvingAdaptiveController(start_elo, get_dna(profile), get_brain(profile))
                        selected_bot = adaptive_ctrl.profile()
                        break
                    print(f"{YELLOW}Pilihan tidak ditemukan, kembali ke menu utama.{RESET}")
                    break
                if action == "records":
                    clear_screen()
                    print(render_records(profile))
                    print()
                    _safe_input(f"{DIM}Tekan Enter untuk kembali ke menu...{RESET}")
                    break
                if action == "adaptive_roster":
                    clear_screen()
                    print(render_adaptive_roster(profile))
                    print()
                    _safe_input(f"{DIM}Tekan Enter untuk kembali ke menu...{RESET}")
                    break
                if action == "dna":
                    run_dna_lab(profile)
                    break
                if action == "settings":
                    run_settings_loop(profile)
                    break
                if action == "puzzles":
                    run_puzzles_mode(profile)
                    break
                if action == "daily":
                    run_daily_challenge(profile)
                    break
                if action == "history":
                    run_history_mode(profile)
                    break
                if action == "scenarios":
                    nav = run_scenarios_mode(ai, profile)
                    if nav == "quit":
                        return 0
                    break
                if action == "variants":
                    nav = run_variants_mode(ai, profile)
                    if nav == "quit":
                        return 0
                    break
                if action == "trainer":
                    nav = run_opening_trainer_mode(ai, profile)
                    if nav == "quit":
                        return 0
                    break
                if action == "vision":
                    nav = run_vision_mode(ai, profile)
                    if nav == "quit":
                        return 0
                    break
                if action == "lan":
                    run_lan_mode(profile)
                    break
                if action == "watch":
                    run_watch_bvb_mode(ai, profile)
                    break
                if action == "gauntlet":
                    nav = run_gauntlet_mode(ai, profile)
                    if nav == "quit":
                        return 0
                    break
                if action == "pvp":
                    while True:
                        nav = play_pvp_match(profile)
                        if nav == "rematch":
                            continue
                        if nav == "quit":
                            return 0
                        break
                    break
                if action == "help":
                    print()
                    print(render_help())
                    print()
                    continue
                if action == "style":
                    cur = profile.get("board_style", "unicode")
                    if payload in ("unicode", "ascii"):
                        nxt = payload
                    else:
                        nxt = STYLE_CYCLE[(STYLE_CYCLE.index(cur) + 1) % len(STYLE_CYCLE)] if cur in STYLE_CYCLE else "unicode"
                    profile["board_style"] = nxt
                    save_profile(profile)
                    print(f"{GREEN}Tampilan papan diset ke: {STYLE_LABELS[nxt]}{RESET}")
                    continue
                if action == "load":
                    res = _pick_saved_game()
                    if res is None:
                        continue
                    loaded_board, meta = res
                    player_color = WHITE if meta.get("player_color", "white") == "white" else BLACK
                    is_adaptive = bool(meta.get("is_adaptive", False))
                    if is_adaptive:
                        anchor_k = meta.get("adaptive_anchor_key")
                        anchor_b = BOT_BY_KEY.get(str(anchor_k)) if anchor_k is not None else None
                        if anchor_b is not None:
                            b_brain = get_bot_brain(profile, anchor_b.bot_id, anchor_b.elo)
                            adaptive_ctrl = EvolvingAdaptiveController(
                                int(meta.get("adaptive_elo", anchor_b.elo)),
                                get_dna(profile),
                                b_brain,
                                anchor_bot=anchor_b,
                            )
                        else:
                            adaptive_ctrl = EvolvingAdaptiveController(
                                int(meta.get("adaptive_elo", 1000)), get_dna(profile), get_brain(profile)
                            )
                        adaptive_ctrl.start_elo = int(meta.get("adaptive_start_elo", adaptive_ctrl.elo))
                        selected_bot = adaptive_ctrl.profile()
                    else:
                        selected_bot = BOT_BY_KEY.get(str(meta.get("bot_key", "4")), BOTS[3])
                    break
                if action == "bot":
                    selected_bot = payload
                    print(
                        f"\n{selected_bot.color_code}[✦]{RESET} Kamu memilih {BOLD}{selected_bot.name}{RESET} "
                        f"(Elo {selected_bot.elo} · {selected_bot.title})"
                    )
                    break
                if action == "adaptive_bot":
                    anchor_b, fresh = payload
                    is_adaptive = True
                    adaptive_ctrl, selected_bot = _spawn_adaptive_bot(profile, anchor_b, fresh=fresh)
                    stage, _ = adaptive_ctrl.brain.stage_info()
                    reset_note = f" {YELLOW}(Reset ke Elo {anchor_b.elo}){RESET}" if fresh else ""
                    print(
                        f"\n{MAGENTA}★ Lawan Adaptif: {anchor_b.color_code}[✦]{RESET} "
                        f"{BOLD}Adaptif·{anchor_b.name}{RESET}{reset_note}"
                    )
                    print(
                        f"  Elo Saat Ini: {BOLD}{adaptive_ctrl.elo}{RESET} (Dasar {anchor_b.elo}) · "
                        f"{CYAN}{stage}{RESET} · Gaya: {YELLOW}{adaptive_ctrl.counter_trait}{RESET}"
                    )
                    break
                if action == "adaptive_global":
                    is_adaptive = True
                    start_elo = int(payload)
                    dna = get_dna(profile)
                    brain = get_brain(profile)
                    adaptive_ctrl = EvolvingAdaptiveController(start_elo, dna, brain)
                    selected_bot = adaptive_ctrl.profile()
                    base_tier = nearest_bot_for_elo(start_elo)
                    stage, _ = brain.stage_info()
                    print(
                        f"\n{MAGENTA}★ Mode Adaptif Utama aktif!{RESET} "
                        f"Mulai dari Elo {BOLD}{start_elo}{RESET} (setara {base_tier.name}) · "
                        f"{CYAN}{stage}{RESET} · Gaya: {YELLOW}{adaptive_ctrl.counter_trait}{RESET}"
                    )
                    break
                print(f"{RED}{payload}{RESET}")

        if selected_bot is None:
            continue

        if player_color is None:
            player_color = _choose_player_color()
            if player_color is None:
                return 0

        while True:
            outcome_nav, _ = play_match(
                ai=ai,
                profile=profile,
                player_color=player_color,
                bot=selected_bot,
                is_adaptive=is_adaptive,
                adaptive=adaptive_ctrl,
                board=loaded_board,
            )
            loaded_board = None
            if outcome_nav == "rematch":
                if is_adaptive and adaptive_ctrl is not None:

                    if adaptive_ctrl.anchor_bot is not None:
                        adaptive_ctrl, selected_bot = _spawn_adaptive_bot(
                            profile, adaptive_ctrl.anchor_bot, fresh=False
                        )
                    else:
                        adaptive_ctrl = EvolvingAdaptiveController(
                            adaptive_ctrl.elo, get_dna(profile), get_brain(profile)
                        )
                        selected_bot = adaptive_ctrl.profile()
                continue
            if outcome_nav == "quit":
                print(f"{DIM}Terima kasih sudah main ChessPortable v{__version__}!{RESET}")
                return 0
            break
