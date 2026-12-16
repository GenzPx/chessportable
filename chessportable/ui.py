from __future__ import annotations

import os
import shutil
import sys
from typing import Any, Dict, List, Optional, Set

from . import __author__, __version__
from .ai import MATE_SCORE, MATE_THRESHOLD
from .board import (
    BISHOP,
    BLACK,
    Board,
    EMPTY,
    FILES,
    KING,
    KNIGHT,
    PAWN,
    PIECE_TO_CHAR,
    QUEEN,
    ROOK,
    WHITE,
    move_from,
    move_to,
)
from .bots import BOTS, CORE_BOTS, CREATOR_BOTS, EXTRA_BOTS, ULTRA_BOTS, BotProfile
from .evolving import EvolvingBrain, MatchTracker, PlayerDNA
from .i18n import (
    LANG_INFO,
    LANG_NATIVE_NAME,
    get_language,
    make_box_header,
    t,
)
from .puzzles import PUZZLES
from .scenarios import SCENARIOS
from .trainer import OPENING_DRILLS
from .variants import HILL_SQUARES, ODDS_PRESETS
from .storage import (
    ACHIEVEMENTS,
    TIME_CONTROLS,
    get_bot_adaptive_state,
    get_bot_record_str,
    get_brain,
    get_dna,
    is_bot_defeated,
)
from .themes import THEMES, get_theme


RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE_FG = "\033[97m"
GRAY = "\033[90m"

UNICODE_SOLID = {
    PAWN: "♟",
    KNIGHT: "♞",
    BISHOP: "♝",
    ROOK: "♜",
    QUEEN: "♛",
    KING: "♚",
}

UNICODE_OUTLINE = {
    PAWN: "♙",
    KNIGHT: "♘",
    BISHOP: "♗",
    ROOK: "♖",
    QUEEN: "♕",
    KING: "♔",
}

def clear_screen() -> None:
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="")


def terminal_width() -> int:
    try:
        return shutil.get_terminal_size((56, 24)).columns
    except OSError:
        return 56


def ring_bell(enabled: bool) -> None:
    if enabled and sys.stdout.isatty():
        sys.stdout.write("\a")
        sys.stdout.flush()

def format_clock(seconds: Optional[float]) -> str:
    if seconds is None:
        return ""
    s = max(0, int(seconds))
    mins, secs = divmod(s, 60)
    txt = f"{mins:02d}:{secs:02d}"
    if s <= 10:
        return f"{BOLD}{RED}⏱ {txt}{RESET}"
    if s <= 30:
        return f"{BOLD}{YELLOW}⏱ {txt}{RESET}"
    return f"{CYAN}⏱ {txt}{RESET}"


def format_eval_score(score_cp: int, side_to_move: int) -> str:
    white_score = score_cp if side_to_move == WHITE else -score_cp
    if abs(white_score) >= MATE_THRESHOLD:
        plies = max(1, MATE_SCORE - abs(white_score))
        moves_to_mate = (plies + 1) // 2
        sign = "+" if white_score > 0 else "-"
        return f"{sign}M{moves_to_mate}"
    return f"{white_score / 100.0:+.2f}"


def render_eval_bar(score_cp: int, side_to_move: int, width: int = 20) -> str:
    white_score = score_cp if side_to_move == WHITE else -score_cp
    if abs(white_score) >= MATE_THRESHOLD:
        ratio = 1.0 if white_score > 0 else 0.0
    else:
        clamped = max(-800, min(800, white_score))
        ratio = 0.5 + (clamped / 1600.0)
    w_cells = max(0, min(width, round(ratio * width)))
    b_cells = width - w_cells
    bar = f"{WHITE_FG}{'█' * w_cells}{GRAY}{'░' * b_cells}{RESET}"
    label = format_eval_score(score_cp, side_to_move)
    return f"[{bar}] {BOLD}{label}{RESET}"


def render_stat_bar(value: float, max_val: float = 100.0, width: int = 16, color: str = CYAN) -> str:
    ratio = max(0.0, min(1.0, value / max(1.0, max_val)))
    filled = round(ratio * width)
    return f"{color}{'█' * filled}{GRAY}{'░' * (width - filled)}{RESET}"

def _format_captured(pieces: List[int], style: str) -> str:
    if not pieces:
        return f"{GRAY}-{RESET}"
    if style == "unicode":
        return "".join(
            UNICODE_OUTLINE[abs(p)] if p > 0 else UNICODE_SOLID[abs(p)] for p in pieces
        )
    return "".join(PIECE_TO_CHAR[p] for p in pieces)


def render_main_menu(profile: Dict[str, Any]) -> str:
    theme = get_theme(profile.get("theme", "sage"))
    brain = get_brain(profile)
    stage, _ = brain.stage_info()
    adaptive_elo = int(profile.get("adaptive_elo", 1000))
    tc_key = profile.get("time_control", "unlimited")
    tc_label = TIME_CONTROLS.get(tc_key, TIME_CONTROLS["unlimited"])[0]
    gauntlet_stage = int(profile.get("gauntlet_stage", 0))
    puzzle_elo = int(profile.get("puzzle_rating", 1000))
    bot_adaptive_map = profile.get("bot_adaptive", {})

    lines: List[str] = []
    lines.extend(
        make_box_header(
            f"{BOLD}{WHITE_FG}♟  C H E S S P O R T A B L E  v{__version__}{RESET} {DIM}by {__author__}{RESET}",
            theme.accent,
        )
    )
    lines.append("")
    lines.append(f"{BOLD}{WHITE_FG}{t('choose_ai')}{RESET}")

    for bot in CORE_BOTS:
        defeated = is_bot_defeated(profile, bot.bot_id)
        badge = f"{BOLD}{YELLOW}[★]{RESET}" if defeated else f"{bot.color_code}[✦]{RESET}"
        rec = get_bot_record_str(profile, bot.bot_id)
        rec_part = f" {DIM}{rec}{RESET}" if rec else ""
        evo_part = ""
        ba = bot_adaptive_map.get(bot.bot_id)
        if isinstance(ba, dict):
            bgen = int(ba.get("brain", {}).get("generation", 1))
            belo = int(ba.get("elo", bot.elo))
            if bgen > 1 or belo != bot.elo:
                evo_part = f" {MAGENTA}· Adaptif {belo}{RESET}"
        lines.append(
            f"({BOLD}{bot.key}{RESET}) {badge} {BOLD}{bot.name}{RESET} - Elo {bot.elo}{rec_part}{evo_part}"
        )

    lines.append(f"{CYAN}{t('type_a_adaptive')}{RESET}")
    lines.append(
        f"{DIM}{t('more_bots_lbl')}: {RESET}{BOLD}{YELLOW}B{RESET}{DIM} ({t('more_bots_desc', total=len(BOTS))}){RESET}"
    )
    lines.append(
        f"{DIM}{t('adaptive_lbl')}: {RESET}{BOLD}{CYAN}A{RESET}{DIM} (Elo {adaptive_elo} · {stage})  |  "
        f"{RESET}{BOLD}{CYAN}A 0-40{RESET}{DIM} ({t('adaptive_per_bot')})  |  {RESET}{BOLD}A list{RESET}"
    )
    lang_code = get_language().upper()
    lines.append(
        f"{DIM}{t('menu_lbl')}: {RESET}{BOLD}{MAGENTA}G{RESET}{DIM}={t('m_tourney')}({gauntlet_stage}/10)  "
        f"{RESET}{BOLD}{YELLOW}P{RESET}{DIM}={t('m_puzzle')}({puzzle_elo})  "
        f"{RESET}{BOLD}{GREEN}2P{RESET}{DIM}={t('m_pvp')}  "
        f"{RESET}{BOLD}{CYAN}M{RESET}{DIM}={t('m_lan')}  "
        f"{RESET}{BOLD}D{RESET}{DIM}={t('m_dna')}  "
        f"{RESET}{BOLD}T{RESET}{DIM}={t('m_theme')}({lang_code})  "
        f"{RESET}{BOLD}L{RESET}{DIM}={t('m_load')}  "
        f"{RESET}{BOLD}R{RESET}{DIM}={t('m_records')}  "
        f"{RESET}{BOLD}Q{RESET}{DIM}={t('m_quit')}{RESET}"
    )
    daily_st = int(profile.get("daily_streak", 0))
    hist_cnt = len(profile.get("match_history", []))
    drills_cnt = len(profile.get("mastered_drills", []))
    d_tag = f"({daily_st}d)" if daily_st > 0 else ""
    h_tag = f"({hist_cnt})" if hist_cnt > 0 else ""
    o_tag = f"({drills_cnt}/{len(OPENING_DRILLS)})" if drills_cnt > 0 else ""
    lines.append(
        f"{DIM}{t('arena_lbl')}: {RESET}{BOLD}{MAGENTA}V{RESET}{DIM}={t('m_variants')}  "
        f"{RESET}{BOLD}{GREEN}O{RESET}{DIM}={t('m_academy')}{o_tag}  "
        f"{RESET}{BOLD}{YELLOW}K{RESET}{DIM}={t('m_vision')}  "
        f"{RESET}{BOLD}{YELLOW}C{RESET}{DIM}={t('m_daily')}{d_tag}  "
        f"{RESET}{BOLD}{CYAN}H{RESET}{DIM}={t('m_replay')}{h_tag}  "
        f"{RESET}{BOLD}F{RESET}{DIM}={t('m_fen')}  "
        f"{RESET}{BOLD}W{RESET}{DIM}={t('m_watch')}{RESET}"
    )
    return "\n".join(lines)


def render_extra_bots_menu(profile: Dict[str, Any]) -> str:
    theme = get_theme(profile.get("theme", "sage"))
    bot_adaptive_map = profile.get("bot_adaptive", {})
    lines: List[str] = make_box_header(f"{BOLD}{WHITE_FG}{t('extra_bots_hdr')}{RESET}", theme.accent) + [""]
    for bot in EXTRA_BOTS:
        defeated = is_bot_defeated(profile, bot.bot_id)
        badge = f"{BOLD}{YELLOW}[★]{RESET}" if defeated else f"{bot.color_code}[✦]{RESET}"
        rec = get_bot_record_str(profile, bot.bot_id)
        rec_part = f" {DIM}{rec}{RESET}" if rec else ""
        evo_part = ""
        ba = bot_adaptive_map.get(bot.bot_id)
        if isinstance(ba, dict):
            bgen = int(ba.get("brain", {}).get("generation", 1))
            belo = int(ba.get("elo", bot.elo))
            if bgen > 1 or belo != bot.elo:
                evo_part = f" {MAGENTA}· Adaptif {belo}{RESET}"
        lines.append(
            f"({BOLD}{bot.key}{RESET}) {badge} {BOLD}{bot.name:<11}{RESET} - Elo {bot.elo:<4} {DIM}({bot.title}){RESET}{rec_part}{evo_part}"
        )
    lines.append("")
    lines.append(f"{BOLD}{RED}═══ BOT ULTRA (30-39) — MELAMPAUI BATAS MANUSIA ═══{RESET}")
    for bot in ULTRA_BOTS:
        defeated = is_bot_defeated(profile, bot.bot_id)
        badge = f"{BOLD}{YELLOW}[★]{RESET}" if defeated else f"{bot.color_code}[✦]{RESET}"
        rec = get_bot_record_str(profile, bot.bot_id)
        rec_part = f" {DIM}{rec}{RESET}" if rec else ""
        lines.append(
            f"({BOLD}{bot.key}{RESET}) {badge} {BOLD}{bot.name:<11}{RESET} - Elo {bot.elo:<4} {DIM}({bot.title}){RESET}{rec_part}"
        )
    lines.append("")
    lines.append(f"{BOLD}{MAGENTA}═══ THE CREATOR ═══{RESET}")
    for bot in CREATOR_BOTS:
        defeated = is_bot_defeated(profile, bot.bot_id)
        badge = f"{BOLD}{YELLOW}[★]{RESET}" if defeated else f"{bot.color_code}[✦]{RESET}"
        rec = get_bot_record_str(profile, bot.bot_id)
        rec_part = f" {DIM}{rec}{RESET}" if rec else ""
        lines.append(
            f"({BOLD}{bot.key}{RESET}) {badge} {BOLD}{bot.name:<11}{RESET} - Elo {bot.elo:<4} {DIM}({bot.title}){RESET}{rec_part}"
        )
    custom_bots = profile.get("custom_bots", [])
    if custom_bots:
        lines.append("")
        lines.append(f"{BOLD}{YELLOW}{t('custom_bots_hdr')}{RESET}")
        for idx, cb in enumerate(custom_bots, 1):
            lines.append(
                f"  ({BOLD}C{idx}{RESET}) {YELLOW}[★]{RESET} {BOLD}{cb.get('name', 'Custom'):<12}{RESET} - Elo {cb.get('elo', 1500):>4}  {DIM}({cb.get('title', 'Custom')}){RESET}"
            )
    lines.append("")
    lines.append(f"  ({BOLD}+{RESET})  {GREEN}{t('create_custom_bot')}{RESET} {DIM}{t('create_custom_desc')}{RESET}")
    lines.append("")
    lines.append(f"{DIM}{t('extra_bots_hint')}{RESET}")
    return "\n".join(lines)


def render_adaptive_roster(profile: Dict[str, Any]) -> str:
    brain = get_brain(profile)
    stage, _ = brain.stage_info()
    g_elo = int(profile.get("adaptive_elo", 1000))
    g_peak = int(profile.get("adaptive_peak", 1000))

    lines: List[str] = [
        f"{BOLD}{CYAN}═══ DAFTAR LAWAN ADAPTIF (A & A 0-40) ═══{RESET}",
        f"  {BOLD}{CYAN}A{RESET}      Adaptif Utama · Elo {BOLD}{g_elo}{RESET} (Tertinggi {g_peak}) · {stage}",
        "",
    ]
    for bot in BOTS:
        st = get_bot_adaptive_state(profile, bot.bot_id, bot.elo)
        b_brain = EvolvingBrain(st.get("brain"))
        b_stage, _ = b_brain.stage_info()
        w, d, l = st.get("wins", 0), st.get("draws", 0), st.get("losses", 0)
        elo_now = int(st.get("elo", bot.elo))
        delta = elo_now - bot.elo
        d_str = f"{GREEN}+{delta}{RESET}" if delta > 0 else (f"{RED}{delta}{RESET}" if delta < 0 else f"{DIM}±0{RESET}")
        rec = f"{GREEN}{w}M{RESET}-{YELLOW}{d}S{RESET}-{RED}{l}K{RESET}" if (w + d + l) else f"{GRAY}Baru{RESET}"
        lines.append(
            f"  {BOLD}{CYAN}A {bot.key:<2}{RESET}   {bot.color_code}[✦]{RESET} {BOLD}{bot.name:<11}{RESET} "
            f"Elo {BOLD}{elo_now:>4}{RESET} ({d_str}) · {b_stage:<12} {rec}"
        )
    lines.append("")
    lines.append(f"{DIM}Ketik 'A <0-40>' untuk tanding (mis: A 4, A 27, A 40) atau 'A <no> fresh' untuk reset.{RESET}")
    return "\n".join(lines)


def render_eval_graph(eval_history: List[int], width: int = 32) -> List[str]:
    if len(eval_history) < 2:
        return []
    target_w = max(20, min(width, len(eval_history) * 2)) if len(eval_history) < width else width
    step = (len(eval_history) - 1) / float(target_w - 1)
    samples = [eval_history[round(i * step)] for i in range(target_w)]

    def bucket(cp: int) -> int:
        if cp >= 250:
            return 2
        if cp >= 65:
            return 1
        if cp <= -250:
            return -2
        if cp <= -65:
            return -1
        return 0

    cols = [bucket(v) for v in samples]
    labels = {2: "+3", 1: "+1", 0: " 0", -1: "-1", -2: "-3"}
    rows: List[str] = [f"  {DIM}Grafik Momentum (Putih ▲ / Hitam ▼):{RESET}"]
    for lv in (2, 1, 0, -1, -2):
        chars: List[str] = []
        for b in cols:
            if lv == 0:
                if b > 0:
                    chars.append(f"{WHITE_FG}▀{RESET}")
                elif b < 0:
                    chars.append(f"{CYAN}▄{RESET}")
                else:
                    chars.append(f"{GRAY}─{RESET}")
            elif lv > 0:
                if b >= lv:
                    chars.append(f"{WHITE_FG}█{RESET}")
                else:
                    chars.append(" ")
            else:
                if b <= lv:
                    chars.append(f"{CYAN}█{RESET}")
                else:
                    chars.append(" ")
        rows.append(f"  {DIM}{labels[lv]} │{RESET}{''.join(chars)}")
    pad = max(1, len(cols) - 9)
    rows.append(f"  {DIM}    Awal{' ' * pad}Akhir{RESET}")
    return rows


def render_move_review(tracker: MatchTracker) -> str:
    if not tracker.player_moves:
        return f"{DIM}Belum ada langkah untuk dilihat.{RESET}"
    lines: List[str] = [
        f"{BOLD}{CYAN}═══ CATATAN LANGKAH PER LANGKAH ═══{RESET}",
        f"  {DIM}{'No':>3}  {'Langkah':<8} {'Penilaian':<15} {'Posisi':>6}  Saran Lebih Baik{RESET}",
    ]
    for m in tracker.player_moves:
        mnum = (m.ply + 1) // 2
        vis_g = f"{m.grade.symbol} {m.grade.label}"
        pad_g = " " * max(1, 15 - len(vis_g))
        g_txt = f"{m.grade.color}{vis_g}{RESET}{pad_g}"
        ev_str = f"{m.eval_white_cp / 100.0:+.1f}"
        best_note = ""
        if m.cp_loss >= 45 and m.best_san and m.best_san != m.san:
            best_note = f"{GREEN}→ coba {m.best_san}{RESET}"
        elif m.cp_loss <= 18:
            best_note = f"{DIM}✓ pas banget{RESET}"
        lines.append(
            f"  {mnum:>3}. {BOLD}{m.san:<8}{RESET} {g_txt}{ev_str:>6}  {best_note}"
        )
    return "\n".join(lines)


def render_dna_lab(profile: Dict[str, Any]) -> str:
    dna = get_dna(profile)
    brain = get_brain(profile)
    arch_name, arch_desc = dna.archetype()
    stage_name, stage_desc = brain.stage_info()
    trait, _, _, _ = brain.compute_counter_strategy(dna)

    lines: List[str] = [
        f"{BOLD}{MAGENTA}╔══════════════════════════════════════════════╗{RESET}",
        f"{BOLD}{MAGENTA}║{RESET}          {BOLD}{WHITE_FG}♟  CATATAN GAYA MAINMU{RESET}              {BOLD}{MAGENTA}║{RESET}",
        f"{BOLD}{MAGENTA}╚══════════════════════════════════════════════╝{RESET}",
        "",
        f"{BOLD}{WHITE_FG}Karakter Mainmu:{RESET} {BOLD}{CYAN}{arch_name}{RESET}",
        f"  {DIM}{arch_desc}{RESET}",
        f"  Total Pertandingan : {BOLD}{dna.games_analyzed}{RESET}  ·  Akurasi Rata-rata: {BOLD}{GREEN}{dna.avg_accuracy:.1f}%{RESET}",
        "",
        f"  Serangan   {render_stat_bar(dna.aggression, 100, 18, RED)} {dna.aggression:5.1f}",
        f"  Pertahanan {render_stat_bar(dna.positional, 100, 18, BLUE)} {dna.positional:5.1f}",
        f"  Ketajaman  {render_stat_bar(dna.tactical, 100, 18, YELLOW)} {dna.tactical:5.1f}",
        f"  Rokade     {render_stat_bar(dna.castle_rate, 100, 18, GREEN)} {dna.castle_rate:5.1f}%",
        "",
        f"  Bagian Terkuat : {GREEN}{dna.strongest_phase()}{RESET}   ·   "
        f"Perlu Diasah : {RED}{dna.weakest_phase()}{RESET}",
    ]

    top_op = dna.top_openings(4)
    if top_op:
        lines.append("")
        lines.append(f"{BOLD}Pembukaan Andalanmu:{RESET}")
        for sig, cnt in top_op:
            lines.append(f"  • {CYAN}{sig}{RESET} {DIM}({cnt}x dimainkan){RESET}")

    avoid_cnt = sum(len(v) for v in brain.avoid_memory.values())
    trap_cnt = sum(len(v) for v in brain.trap_memory.values())
    lines.extend([
        "",
        f"{BOLD}{CYAN}═══ CATATAN LAWAN ADAPTIF ═══{RESET}",
        f"  Kedekatan     : {BOLD}{MAGENTA}{stage_name}{RESET} {DIM}({stage_desc}){RESET}",
        f"  Gaya Balasan  : {BOLD}{YELLOW}{trait}{RESET}",
        f"  Ingatan Lawan : {GREEN}{avoid_cnt}{RESET} jebakanmu sudah dihafal · {RED}{trap_cnt}{RESET} posisi sulit dicatat",
    ])
    return "\n".join(lines)


def render_records(profile: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append(f"{BOLD}{YELLOW}═══ REKOR, TROFI & MEDALI CHESSPORTABLE ═══{RESET}")
    defeated_count = sum(1 for b in BOTS if is_bot_defeated(profile, b.bot_id))
    ad_elo = profile.get("adaptive_elo", 1000)
    ad_peak = profile.get("adaptive_peak", 1000)
    ad_st = profile.get("adaptive_stats", {})
    puz_elo = profile.get("puzzle_rating", 1000)
    puz_cnt = len(profile.get("solved_puzzles", []))
    g_stage = profile.get("gauntlet_stage", 0)
    g_clears = profile.get("gauntlet_clears", 0)

    lines.append(f"  Bot Dikalahkan : {BOLD}{GREEN}{defeated_count}/{len(BOTS)}{RESET}   ·   Turnamen: {MAGENTA}{g_stage}/10{RESET} (Juara: {g_clears}x) · Eliminasi: {YELLOW}{profile.get('knockout_wins', 0)}x{RESET}")
    lines.append(
        f"  Rating Adaptif : {BOLD}{CYAN}{ad_elo}{RESET} (Tertinggi {YELLOW}{ad_peak}{RESET}) · "
        f"{ad_st.get('wins', 0)}M-{ad_st.get('draws', 0)}S-{ad_st.get('losses', 0)}K"
    )
    lines.append(
        f"  Rating Puzzle  : {BOLD}{YELLOW}{puz_elo}{RESET} ({puz_cnt}/{len(PUZZLES)} soal) · "
        f"3 Nyawa: {GREEN}{profile.get('puzzle_rush_best', 0)}{RESET} · Blitz 3m: {CYAN}{profile.get('puzzle_blitz_best', 0)}{RESET}"
    )
    vw = profile.get("variant_wins", {})
    v_tot = sum(int(v) for v in vw.values()) if isinstance(vw, dict) else 0
    lines.append(
        f"  Akademi & Lain : {BOLD}{GREEN}{len(profile.get('mastered_drills', []))}/{len(OPENING_DRILLS)}{RESET} pembukaan · "
        f"Varian Menang: {MAGENTA}{v_tot}{RESET} · Gym Visi: {YELLOW}{profile.get('vision_best_score', 0)}{RESET} · Harian: {CYAN}{profile.get('daily_streak', 0)}d{RESET}"
    )
    lines.append("")
    for bot in BOTS:
        st = profile.get("bot_stats", {}).get(bot.bot_id, {})
        w, d, l = st.get("wins", 0), st.get("draws", 0), st.get("losses", 0)
        mark = f"{BOLD}{YELLOW}[★]{RESET}" if w > 0 else f"{GRAY}[✦]{RESET}"
        status = (
            f"{GREEN}{w}M{RESET}-{YELLOW}{d}S{RESET}-{RED}{l}K{RESET}"
            if (w + d + l)
            else f"{GRAY}Belum tanding{RESET}"
        )
        lines.append(f"  {mark} {bot.name:<11} (Elo {bot.elo:>4})  {status}")

    owned = set(profile.get("achievements", []))
    lines.append("")
    lines.append(f"{BOLD}{CYAN}═══ MEDALI ({len(owned)}/{len(ACHIEVEMENTS)}) ═══{RESET}")
    for ach_id, (emoji, title, desc) in ACHIEVEMENTS.items():
        if ach_id in owned:
            lines.append(f"  {GREEN}✔{RESET} {emoji} {BOLD}{title}{RESET} — {DIM}{desc}{RESET}")
        else:
            lines.append(f"  {GRAY}○ 🔒 {title} — {desc}{RESET}")
    return "\n".join(lines)


def render_match_analysis(
    tracker: MatchTracker,
    opponent_elo: int,
    outcome: str,
    learned_lessons: int = 0,
    generation: Optional[int] = None,
    new_achievements: Optional[List[str]] = None,
) -> str:
    lines: List[str] = []
    lines.append(f"{BOLD}{CYAN}═══ EVALUASI AKHIR PERTANDINGAN ═══{RESET}")
    if tracker.player_moves:
        acc = tracker.accuracy_percent()
        perf = tracker.estimated_perf_elo(opponent_elo, outcome)
        rank_code, rank_desc, rank_col = tracker.match_rank()
        acc_color = GREEN if acc >= 78 else (YELLOW if acc >= 55 else RED)
        counts = tracker.grade_counts()
        phases = tracker.phase_letter_grades()

        lines.append(
            f"  Peringkat    : {rank_col}[ {rank_code} ] {rank_desc}{RESET}"
        )
        lines.append(
            f"  Akurasi      : {BOLD}{acc_color}{acc:.1f}%{RESET}  ·  "
            f"Perkiraan Rating: {BOLD}{YELLOW}~{perf}{RESET}"
        )
        if tracker.opening_name:
            op_lbl = f"{tracker.opening_eco} · {tracker.opening_name}" if tracker.opening_eco else tracker.opening_name
            lines.append(f"  Pembukaan    : {CYAN}{op_lbl}{RESET}")
        lines.append(
            f"  Per Fase     : Pembukaan {BOLD}{phases['opening']}{RESET}  ·  "
            f"Tengah {BOLD}{phases['middlegame']}{RESET}  ·  "
            f"Akhir {BOLD}{phases['endgame']}{RESET}"
        )
        lines.append(
            f"  Rincian      : {CYAN}!! {counts['!!']}{RESET}  {GREEN}! {counts['!']}{RESET}  "
            f"✓ {counts['✓']}  {DIM}📖 {counts['📖']}{RESET}  "
            f"{YELLOW}?! {counts['?!']}{RESET}  {RED}? {counts['?']}  ?? {counts['??']}{RESET}"
            + (f"  {MAGENTA}✕ {counts['✕']}{RESET}" if counts.get("✕", 0) else "")
        )
        graph_lines = render_eval_graph(tracker.eval_history)
        if graph_lines:
            lines.append("")
            lines.extend(graph_lines)
            lines.append("")

        best = tracker.best_moment()
        if best:
            lines.append(
                f"  Momen Terbaik: Langkah #{(best.ply + 1) // 2} {BOLD}{GREEN}{best.san}{RESET} ({best.grade.symbol} {best.grade.label})"
            )
        blunder = tracker.biggest_blunder()
        if blunder:
            tip = f" — lebih enak: {GREEN}{blunder.best_san}{RESET}" if blunder.best_san else ""
            lines.append(
                f"  Momen Krusial: Langkah #{(blunder.ply + 1) // 2} {BOLD}{RED}{blunder.san}{RESET} "
                f"({blunder.grade.symbol} {blunder.grade.label}){tip}"
            )
        lines.append(f"  {ITALIC}{DIM}{tracker.match_story(outcome)}{RESET}")

    if generation is not None:
        note_l = f"{learned_lessons} kebiasaan barumu diingat untuk rematch!" if learned_lessons else "lawan makin akrab dengan gaya mainmu!"
        lines.append(f"  {MAGENTA}★ Catatan Adaptif: Pertemuan #{generation} — {note_l}{RESET}")
    if new_achievements:
        lines.append("")
        for aid in new_achievements:
            if aid in ACHIEVEMENTS:
                em, title, desc = ACHIEVEMENTS[aid]
                lines.append(f"  {BOLD}{YELLOW}🏆 MEDALI BARU: {em} {title}!{RESET} {DIM}({desc}){RESET}")
    return "\n".join(lines)

def render_board(
    board: Board,
    bot: Optional[BotProfile],
    player_color: int,
    style: str = "unicode",
    theme_id: str = "sage",
    flipped: bool = False,
    is_adaptive: bool = False,
    adaptive_delta: int = 0,
    evo_tag: Optional[str] = None,
    bot_message: Optional[str] = None,
    status_note: Optional[str] = None,
    eval_cp: Optional[int] = None,
    eval_side: int = WHITE,
    show_eval: bool = True,
    highlight_targets: Optional[Set[int]] = None,
    highlight_origin: int = -1,
    white_clock: Optional[float] = None,
    black_clock: Optional[float] = None,
    pvp_mode: bool = False,
    banner_title: Optional[str] = None,
    opening_label: Optional[str] = None,
    hot_streak: int = 0,
    white_label: Optional[str] = None,
    black_label: Optional[str] = None,
    heatmap_map: Optional[Dict[int, int]] = None,
    blindfold: bool = False,
    hill_highlight: bool = False,
) -> str:

    theme = get_theme(theme_id)
    perspective = -player_color if flipped else player_color
    ranks = range(7, -1, -1) if perspective == WHITE else range(0, 8)
    files = range(0, 8) if perspective == WHITE else range(7, -1, -1)

    last_from = move_from(board.move_history[-1]) if board.move_history else -1
    last_to = move_to(board.move_history[-1]) if board.move_history else -1
    targets = highlight_targets or set()

    check_sq = board.king_sq[board.turn] if board.in_check() else -1

    cap_by_white, cap_by_black = board.captured_pieces()
    mat = board.material_balance()

    top_color = BLACK if perspective == WHITE else WHITE
    bot_color = perspective

    def _clock_for(side: int) -> str:
        c = white_clock if side == WHITE else black_clock
        return f"  {format_clock(c)}" if c is not None else ""

    def _side_label(side: int) -> str:
        side_name = t("white") if side == WHITE else t("black")
        cap = _format_captured(cap_by_white if side == WHITE else cap_by_black, style)
        adv = mat if side == WHITE else -mat
        clk = _clock_for(side)
        custom_lbl = white_label if side == WHITE else black_label
        if custom_lbl:
            adv_s = f" {GREEN}+{adv}{RESET}" if adv > 0 else ""
            active = f" {YELLOW}◀{RESET}" if board.turn == side else ""
            return f"{custom_lbl}{clk}  {cap}{adv_s}{active}"
        if pvp_mode:
            adv_s = f" {GREEN}+{adv}{RESET}" if adv > 0 else ""
            active = f"{YELLOW}◀{RESET}" if board.turn == side else ""
            return f"{BOLD}{WHITE_FG}Player {side_name}{RESET}{clk}  {cap}{adv_s} {active}"

        if side == player_color or bot is None:
            adv_s = f" {GREEN}+{adv}{RESET}" if adv > 0 else ""
            return f"{BOLD}{WHITE_FG}{t('you')} ({side_name}){RESET}{clk}  {cap}{adv_s}"

        adv_s = f" {RED}+{adv}{RESET}" if adv > 0 else ""
        delta_s = ""
        if is_adaptive and adaptive_delta != 0:
            arrow = f"{GREEN}+{adaptive_delta}▲{RESET}" if adaptive_delta > 0 else f"{RED}{adaptive_delta}▼{RESET}"
            delta_s = f" ({arrow})"
        tag = f"{MAGENTA}[★]{RESET} " if is_adaptive else f"{bot.color_code}[✦]{RESET} "
        return f"{tag}{BOLD}{bot.name}{RESET} {DIM}Elo {bot.elo}{RESET}{delta_s} ({side_name}){clk}  {cap}{adv_s}"

    board_lines: List[str] = []
    if banner_title:
        board_lines.append(banner_title)
    if evo_tag:
        board_lines.append(f"{DIM}{evo_tag}{RESET}")
    board_lines.append(_side_label(top_color))

    file_labels = "  " + " ".join(f" {FILES[f]}" for f in files)

    if style == "ascii_plain":
        border = "  +---+---+---+---+---+---+---+---+"
        board_lines.append(f"{DIM}{border}{RESET}")
        for r in ranks:
            row_cells = []
            for f in files:
                sq = (r << 3) | f
                p = board.squares[sq]
                ch = PIECE_TO_CHAR[p] if p != EMPTY else "."
                if p > 0:
                    cell_txt = f"{BOLD}{YELLOW}{ch}{RESET}"
                elif p < 0:
                    cell_txt = f"{BOLD}{CYAN}{ch}{RESET}"
                else:
                    cell_txt = f"{CYAN}•{RESET}" if sq in targets else f"{DIM}.{RESET}"
                if sq == check_sq:
                    row_cells.append(f"{RED}*{cell_txt}{RED}*{RESET}")
                elif sq in targets:
                    row_cells.append(f"{CYAN}({cell_txt}{CYAN}){RESET}")
                elif sq == last_from or sq == last_to or sq == highlight_origin:
                    row_cells.append(f"{GREEN}[{cell_txt}{GREEN}]{RESET}")
                else:
                    row_cells.append(f" {cell_txt} ")
            board_lines.append(f"{DIM}{r + 1}{RESET} |{'|'.join(row_cells)}|")
            board_lines.append(f"{DIM}{border}{RESET}")
        board_lines.append("    " + "   ".join(FILES[f] for f in files))
    else:
        for r in ranks:
            row_parts = [f"{DIM}{r + 1} {RESET}"]
            for f in files:
                sq = (r << 3) | f
                is_light = ((r + f) & 1) == 1
                hm_val = heatmap_map.get(sq, 0) if heatmap_map is not None else 0
                if sq == check_sq:
                    bg = theme.bg_check
                elif heatmap_map is not None and hm_val != 0:
                    if hm_val == 1:
                        bg = "\033[48;5;28m" if is_light else "\033[48;5;22m"
                    elif hm_val == -1:
                        bg = "\033[48;5;124m" if is_light else "\033[48;5;88m"
                    else:
                        bg = "\033[48;5;178m" if is_light else "\033[48;5;136m"
                elif sq in targets:
                    bg = theme.bg_target_light if is_light else theme.bg_target_dark
                elif sq == last_from or sq == last_to or sq == highlight_origin:
                    bg = theme.bg_last_light if is_light else theme.bg_last_dark
                elif hill_highlight and sq in HILL_SQUARES:
                    bg = "\033[48;5;178m" if is_light else "\033[48;5;136m"
                else:
                    bg = theme.bg_light if is_light else theme.bg_dark

                p = board.squares[sq]
                if blindfold:
                    if sq in targets:
                        cell = f"{bg}{theme.fg_black} · {RESET}"
                    elif hill_highlight and sq in HILL_SQUARES:
                        cell = f"{bg}{theme.fg_black} ▲ {RESET}"
                    else:
                        cell = f"{bg}   {RESET}"
                elif p == EMPTY:
                    if sq in targets:
                        cell = f"{bg}{theme.fg_black} · {RESET}"
                    elif hill_highlight and sq in HILL_SQUARES:
                        cell = f"{bg}{theme.fg_black} ▲ {RESET}"
                    else:
                        cell = f"{bg}   {RESET}"
                else:
                    fg = theme.fg_white if p > 0 else theme.fg_black
                    sym = UNICODE_SOLID[abs(p)] if style == "unicode" else PIECE_TO_CHAR[p]
                    cell = f"{bg}{fg} {sym} {RESET}"
                row_parts.append(cell)
            board_lines.append("".join(row_parts))
        board_lines.append(f"{DIM}{file_labels}{RESET}")

    board_lines.append(_side_label(bot_color))

    if show_eval and eval_cp is not None:
        streak_txt = f"  {BOLD}{YELLOW}🔥 {t('streak_lbl', n=hot_streak)}{RESET}" if hot_streak >= 3 else ""
        board_lines.append(f"{DIM}{t('position_lbl')}:{RESET} {render_eval_bar(eval_cp, eval_side, width=18)}{streak_txt}")
    elif hot_streak >= 3:
        board_lines.append(f"{BOLD}{YELLOW}🔥 {t('streak_lbl', n=hot_streak)}!{RESET}")


    if opening_label:
        board_lines.append(f"{DIM}{t('opening_lbl')}:{RESET} {CYAN}{opening_label}{RESET}")

    if board.san_history:
        pairs: List[str] = []
        sh = board.san_history
        for i in range(0, len(sh), 2):
            mnum = (i // 2) + 1
            w_mv = sh[i]
            b_mv = sh[i + 1] if i + 1 < len(sh) else ""
            pairs.append(f"{mnum}. {w_mv}" + (f" {b_mv}" if b_mv else ""))
        recent = "  ".join(pairs[-4:])
        prefix = "... " if len(pairs) > 4 else ""
        board_lines.append(f"{DIM}{t('moves_lbl')}: {prefix}{recent}{RESET}")

    if board.in_check() and board.has_legal_moves():
        if pvp_mode:
            who = t("white") if board.turn == WHITE else t("black")
        else:
            who = t("you") if board.turn == player_color else (bot.name if bot else "AI")
        chk_lbl = "SKAK!" if get_language() == "id" else "CHECK!"
        board_lines.append(f"{BOLD}{RED}⚠ {chk_lbl} ({who}){RESET}")

    if status_note:
        board_lines.append(status_note)

    if bot_message and bot is not None:
        board_lines.append(f'{bot.color_code}{BOLD}{bot.name}:{RESET} {ITALIC}"{bot_message}"{RESET}')

    return "\n".join(board_lines)


def render_settings_menu(profile: Dict[str, Any]) -> str:
    cur_theme = profile.get("theme", "sage")
    cur_style = profile.get("board_style", "unicode")
    cur_tc = profile.get("time_control", "unlimited")
    cur_lang_pref = str(profile.get("language", "auto"))
    active_lang = get_language()
    active_native = LANG_NATIVE_NAME.get(active_lang, active_lang)
    lang_display = (
        t("auto_lang_lbl", native=active_native)
        if cur_lang_pref == "auto"
        else f"{active_native} [{active_lang}]"
    )
    show_eval = bool(profile.get("show_eval", True))
    show_grades = bool(profile.get("show_grades", True))
    sound_bell = bool(profile.get("sound_bell", False))
    on_s = t("on")
    off_s = t("off")

    lines = [
        f"{BOLD}{CYAN}{t('settings_hdr')}{RESET}",
        "",
        f"{BOLD}{t('board_themes_lbl')}{RESET}",
    ]
    for idx, th in enumerate(THEMES, 1):
        mark = f"{GREEN}{t('active_tag')}{RESET}" if th.theme_id == cur_theme else ""
        swatch = f"{th.bg_light}{th.fg_white} ♞ {RESET}{th.bg_dark}{th.fg_black} ♛ {RESET}"
        lines.append(f"  ({BOLD}{idx}{RESET}) {swatch} {BOLD}{th.name:<17}{RESET} {DIM}{th.desc}{RESET} {mark}")

    lines.append("")
    lines.append(f"{BOLD}{t('other_settings_lbl')}{RESET}")
    lines.append(f"  ({BOLD}L{RESET}) {t('set_lang')}: {BOLD}{MAGENTA}{lang_display}{RESET} {DIM}(12){RESET}")
    lines.append(f"  ({BOLD}S{RESET}) {t('set_style')}: {YELLOW}{cur_style}{RESET} (unicode / ascii / plain)")
    lines.append(f"  ({BOLD}C{RESET}) {t('set_clock')}: {CYAN}{TIME_CONTROLS.get(cur_tc, TIME_CONTROLS['unlimited'])[0]}{RESET}")
    lines.append(f"  ({BOLD}E{RESET}) {t('set_eval')}: {GREEN if show_eval else GRAY}{on_s if show_eval else off_s}{RESET}")
    lines.append(f"  ({BOLD}M{RESET}) {t('set_grades')}: {GREEN if show_grades else GRAY}{(on_s + ' (!!/??)') if show_grades else off_s}{RESET}")
    bg_on = bool(profile.get("blunder_guard", False))
    lines.append(f"  ({BOLD}G{RESET}) {t('set_guard')}: {GREEN if bg_on else GRAY}{on_s if bg_on else off_s}{RESET}")
    lines.append(f"  ({BOLD}B{RESET}) {t('set_bell')}: {GREEN if sound_bell else GRAY}{on_s if sound_bell else off_s}{RESET}")
    lines.append(f"  ({BOLD}0{RESET}) {t('set_back')}")
    return "\n".join(lines)


def render_language_menu(profile: Dict[str, Any]) -> str:
    pref = str(profile.get("language", "auto"))
    active = get_language()
    active_native = LANG_NATIVE_NAME.get(active, active)
    lines: List[str] = [
        f"{BOLD}{CYAN}{t('lang_pick_hdr')}{RESET}",
        "",
    ]
    auto_mark = f" {GREEN}{t('active_tag')}{RESET}" if pref == "auto" else ""
    lines.append(
        f"  ({BOLD} 0{RESET}) {BOLD}{CYAN}{t('auto_lang_lbl', native=active_native)}{RESET} {DIM}[{active}]{RESET}{auto_mark}"
    )
    lines.append("")
    for idx, (code, en_name, native) in enumerate(LANG_INFO, 1):
        mark = f" {GREEN}{t('active_tag')}{RESET}" if (pref == code or (pref == "auto" and active == code)) else ""
        lines.append(
            f"  ({BOLD}{idx:>2}{RESET}) {BOLD}{code.upper()}{RESET}  {WHITE_FG}{native}{RESET} {DIM}({en_name}){RESET}{mark}"
        )
    lines.append("")
    lines.append(f"{DIM}0 = Auto · 1-12 / code (en, id, es, ja, ko, zh, ar, hi...) · Enter = Back{RESET}")
    return "\n".join(lines)

def render_help() -> str:
    if get_language() == "id":
        return "\n".join([
            f"{BOLD}{CYAN}{t('help_hdr', ver=__version__)}{RESET}",
            f"  {BOLD}Cara Melangkah:{RESET}",
            f"    Notasi    : {GREEN}e4{RESET}, {GREEN}E4{RESET}, {GREEN}Nf3{RESET}, {GREEN}Bxc6{RESET}, {GREEN}O-O{RESET}, {GREEN}O-O-O{RESET}, {GREEN}e8=Q{RESET}",
            f"    Koordinat : {GREEN}e2e4{RESET}, {GREEN}e2 e4{RESET}, {GREEN}e7e8q{RESET}",
            f"    ARC Cheat : {MAGENTA}ARC e4 kh3 Bc4 ...{RESET} {DIM}(jalan otomatis beruntun tanpa input!){RESET}",
            "",
            f"  {BOLD}Perintah di Dalam Permainan:{RESET}",
            f"    {YELLOW}undo{RESET} / {YELLOW}u{RESET}          Batalkan langkah terakhir",
            f"    {YELLOW}hint{RESET} / {YELLOW}h{RESET}          Minta saran langkah terbaik",
            f"    {YELLOW}coach{RESET} / {YELLOW}saran{RESET}     Pelatih: cek bidak tak terjaga, peluang & rencana terbaik",
            f"    {YELLOW}ancaman{RESET} / {YELLOW}threat{RESET}  Intip ancaman paling berbahaya dari lawan saat ini",
            f"    {YELLOW}heatmap{RESET} / {YELLOW}kendali{RESET} Peta kendali petak (Hijau=milikmu · Merah=lawan · Kuning=sengit)",
            f"    {YELLOW}aman{RESET} / {YELLOW}guard{RESET}      Nyalakan/matikan Pelindung Blunder (peringatan sebelum salah)",
            f"    {YELLOW}blind{RESET} / {YELLOW}peek{RESET}      Mode Mata Tertutup (Blindfold) & intip papan sesaat",
            f"    {YELLOW}lang{RESET} [kode]       Ganti bahasa (auto/en/id/es/pt/fr/de/ru/ja/ko/zh/ar/hi)",
            f"    {YELLOW}moves{RESET} [kotak]     Lihat langkah sah + sorot kotak tujuan (mis: moves e2)",
            f"    {YELLOW}eval{RESET}              Cek keunggulan posisi saat ini / nyalakan bar posisi",
            f"    {YELLOW}style{RESET}             Ganti bidak Unicode ↔ ASCII ↔ Polos",
            f"    {YELLOW}theme{RESET} [nama]      Ganti tema (sage/wood/ocean/neon/crimson/mono/emerald/cyber/sakura/gold)",
            f"    {YELLOW}flip{RESET}              Putar arah papan",
            f"    {YELLOW}save{RESET} [nama]       Simpan permainan",
            f"    {YELLOW}load{RESET} [nama]       Lanjutkan permainan tersimpan",
            f"    {YELLOW}export{RESET} [nama]     Simpan catatan permainan ke file .PGN",
            f"    {YELLOW}gaya{RESET} / {YELLOW}dna{RESET}        Lihat catatan gaya mainmu",
            f"    {YELLOW}history{RESET} / {YELLOW}pgn{RESET}     Lihat daftar langkah lengkap",
            f"    {YELLOW}draw{RESET}/{YELLOW}remis{RESET}        Tawarkan remis (bot menilai posisi)",
            f"    {YELLOW}klaim{RESET} / {YELLOW}claim{RESET}     Klaim remis (pengulangan 3x / aturan 50 langkah)",
            f"    {YELLOW}resign{RESET}          Menyerah",
            f"    {DIM}Catatan: saat posisi seimbang, bot bisa MENAWARKAN remis — balas 'ya' atau 'tidak'.{RESET}",
            f"    {YELLOW}menu{RESET} / {YELLOW}quit{RESET}       Kembali ke menu utama / Keluar",
        ])
    return "\n".join([
        f"{BOLD}{CYAN}{t('help_hdr', ver=__version__)}{RESET}",
        f"  {BOLD}How to Move:{RESET}",
        f"    SAN       : {GREEN}e4{RESET}, {GREEN}Nf3{RESET}, {GREEN}Bxc6{RESET}, {GREEN}O-O{RESET}, {GREEN}O-O-O{RESET}, {GREEN}e8=Q{RESET}",
        f"    Coords    : {GREEN}e2e4{RESET}, {GREEN}e2 e4{RESET}, {GREEN}e7e8q{RESET}",
        f"    ARC Chain : {MAGENTA}ARC e4 Nf3 Bc4 ...{RESET} {DIM}(auto-play move sequence){RESET}",
        "",
        f"  {BOLD}In-Game Commands:{RESET}",
        f"    {YELLOW}undo{RESET} / {YELLOW}u{RESET}          Take back last move",
        f"    {YELLOW}hint{RESET} / {YELLOW}h{RESET}          Get best-move suggestion",
        f"    {YELLOW}coach{RESET}             Tactical coach: hanging pieces & plan",
        f"    {YELLOW}threat{RESET}            Show opponent's biggest threat",
        f"    {YELLOW}heatmap{RESET}           Toggle square control heatmap",
        f"    {YELLOW}guard{RESET}             Toggle Blunder Guard warning",
        f"    {YELLOW}blind{RESET} / {YELLOW}peek{RESET}      Blindfold Chess mode & quick peek",
        f"    {YELLOW}lang{RESET} [code]       Switch language (auto/en/id/es/pt/fr/de/ru/ja/ko/zh/ar/hi)",
        f"    {YELLOW}moves{RESET} [sq]        Highlight legal moves (e.g. moves e2)",
        f"    {YELLOW}eval{RESET}              Toggle live evaluation bar",
        f"    {YELLOW}style{RESET}             Cycle Unicode ↔ ASCII ↔ Plain pieces",
        f"    {YELLOW}theme{RESET} [name]      Switch board theme (10 themes)",
        f"    {YELLOW}flip{RESET}              Flip board perspective",
        f"    {YELLOW}save{RESET} / {YELLOW}load{RESET}       Save or resume game",
        f"    {YELLOW}export{RESET} [name]     Export PGN file",
        f"    {YELLOW}dna{RESET} / {YELLOW}pgn{RESET}         View Playstyle DNA / move list",
        f"    {YELLOW}draw{RESET} / {YELLOW}remis{RESET}       Offer draw (bot judges the position)",
        f"    {YELLOW}klaim{RESET} / {YELLOW}claim{RESET}     Claim draw (3-fold / 50-move rule)",
        f"    {YELLOW}resign{RESET}          Resign the game",
        f"    {DIM}Note: in balanced positions the bot may OFFER a draw — reply 'ya' or 'tidak'.{RESET}",
        f"    {YELLOW}menu{RESET} / {YELLOW}quit{RESET}       Return to main menu / Quit",
    ])


def render_match_history(profile: Dict[str, Any]) -> str:
    hist = profile.get("match_history", [])
    lines: List[str] = make_box_header(f"{BOLD}{WHITE_FG}{t('history_hdr')}{RESET}", CYAN) + [""]
    if not hist:
        lines.append(f"  {DIM}{t('history_empty')}{RESET}")
        return "\n".join(lines)

    is_id = get_language() == "id"
    for idx, entry in enumerate(hist, 1):
        out = entry.get("outcome", "draw")
        if out == "win":
            res_tag = f"{BOLD}{GREEN}{'MENANG' if is_id else 'WIN   '}{RESET}"
        elif out == "loss":
            res_tag = f"{BOLD}{RED}{'KALAH ' if is_id else 'LOSS  '}{RESET}"
        else:
            res_tag = f"{BOLD}{YELLOW}{'REMIS ' if is_id else 'DRAW  '}{RESET}"
        rank = entry.get("rank", "-")
        acc = float(entry.get("accuracy", 0.0))
        opp = entry.get("opponent", "Bot")
        elo = entry.get("opponent_elo", "?")
        moves = len(entry.get("uci_history", []))
        turns = (moves + 1) // 2
        op = entry.get("opening", "")
        op_s = f" · {CYAN}{op}{RESET}" if op else ""
        lines.append(
            f"  ({BOLD}{idx:>2}{RESET}) {res_tag} [{BOLD}{rank:<2}{RESET}] {acc:5.1f}%  vs {BOLD}{opp}{RESET} ({elo}) "
            f"{DIM}{turns} mv · {entry.get('date', '')}{RESET}{op_s}"
        )
    lines.append("")
    lines.append(f"  ({BOLD}I{RESET}) {MAGENTA}{t('import_pgn_lbl')}{RESET} {DIM}{t('import_pgn_desc')}{RESET}")
    lines.append("")
    lines.append(f"{DIM}{t('history_hint')}{RESET}")
    return "\n".join(lines)


def render_replay_frame(
    board: Board,
    entry: Dict[str, Any],
    step: int,
    total_steps: int,
    style: str = "unicode",
    theme_id: str = "sage",
    flipped: bool = False,
) -> str:
    player_color = WHITE if entry.get("player_color", "white") == "white" else BLACK
    opp_name = str(entry.get("opponent", "Lawan"))
    opp_elo = entry.get("opponent_elo", "?")
    opening = entry.get("opening") or None
    evals = entry.get("eval_history", [])
    grades_map = entry.get("grades_by_ply", {})

    ev_cp: Optional[int] = None
    if step > 0 and step - 1 < len(evals):
        ev_cp = int(evals[step - 1])
    elif step == 0:
        ev_cp = 0

    pct = step / max(1, total_steps)
    bar = render_stat_bar(pct * 100.0, 100.0, width=18, color=CYAN)
    banner = (
        f"{BOLD}{CYAN}▶ PUTAR ULANG: Kamu vs {opp_name} ({opp_elo}){RESET}  "
        f"{DIM}Langkah {step}/{total_steps}{RESET} {bar}"
    )

    note_parts: List[str] = []
    if step == 0:
        note_parts.append(f"{DIM}Posisi awal pertandingan — tekan Enter atau D untuk maju.{RESET}")
    else:
        san_hist = entry.get("san_history", [])
        last_san = san_hist[step - 1] if step - 1 < len(san_hist) else ""
        turn_num = (step + 1) // 2
        who = "Putih" if step % 2 == 1 else "Hitam"
        g_info = grades_map.get(str(step))
        if isinstance(g_info, dict):
            sym = g_info.get("symbol", "")
            lbl = g_info.get("label", "")
            code = g_info.get("code", "")
            best_san = g_info.get("best_san", "")
            col = CYAN if code == "brilliant" else (
                GREEN if code in ("great", "good") else (
                    MAGENTA if code == "miss" else (
                        RED if code in ("blunder", "mistake") else YELLOW
                    )
                )
            )
            tip = f" {DIM}(saran terbaik: {best_san}){RESET}" if best_san and best_san != last_san and int(g_info.get("cp_loss", 0)) >= 45 else ""
            note_parts.append(f"#{turn_num} ({who}): {BOLD}{last_san}{RESET}  {col}[{sym} {lbl}]{RESET}{tip}")
        else:
            note_parts.append(f"#{turn_num} ({who}): {BOLD}{last_san}{RESET}")
        if step == total_steps:
            note_parts.append(f"{BOLD}{YELLOW}Hasil Akhir: {entry.get('reason', '')} ({entry.get('outcome', '').upper()}){RESET}")

    w_lbl = (
        f"{BOLD}{WHITE_FG}Kamu (Putih){RESET}"
        if player_color == WHITE
        else f"{BOLD}{CYAN}{opp_name}{RESET} {DIM}Elo {opp_elo}{RESET} (Putih)"
    )
    b_lbl = (
        f"{BOLD}{WHITE_FG}Kamu (Hitam){RESET}"
        if player_color == BLACK
        else f"{BOLD}{CYAN}{opp_name}{RESET} {DIM}Elo {opp_elo}{RESET} (Hitam)"
    )
    board_txt = render_board(
        board=board,
        bot=None,
        player_color=player_color,
        style=style,
        theme_id=theme_id,
        flipped=flipped,
        eval_cp=ev_cp,
        eval_side=WHITE,
        show_eval=True,
        pvp_mode=True,
        banner_title=banner,
        opening_label=opening,
        status_note="\n".join(note_parts),
        white_label=w_lbl,
        black_label=b_lbl,
    )
    controls = (
        f"\n{DIM}Kontrol: {RESET}{BOLD}Enter/D{RESET}{DIM}=Maju  "
        f"{RESET}{BOLD}A{RESET}{DIM}=Mundur  "
        f"{RESET}{BOLD}0{RESET}{DIM}=Awal  "
        f"{RESET}{BOLD}9{RESET}{DIM}=Akhir  "
        f"{RESET}{BOLD}F{RESET}{DIM}=Putar  "
        f"{RESET}{BOLD}Q{RESET}{DIM}=Keluar{RESET}"
    )
    return board_txt + controls


def render_scenarios_menu() -> str:
    lines: List[str] = [
        f"{BOLD}{GREEN}╔══════════════════════════════════════════════════╗{RESET}",
        f"{BOLD}{GREEN}║{RESET}       {BOLD}{WHITE_FG}♟  LATIHAN PEMBUKAAN & AKHIR PERMAINAN{RESET}     {BOLD}{GREEN}║{RESET}",
        f"{BOLD}{GREEN}╚══════════════════════════════════════════════════╝{RESET}",
        "",
    ]
    for s in SCENARIOS:
        side_lbl = f"{WHITE_FG}Putih{RESET}" if s.recommended_color == WHITE else f"{CYAN}Hitam{RESET}"
        cat_col = CYAN if s.category == "Pembukaan" else YELLOW
        cat_tag = f"[{s.category}]"
        lines.append(
            f"  ({BOLD}{s.key:>2}{RESET}) {cat_col}{cat_tag:<17}{RESET} {BOLD}{s.title}{RESET} {DIM}(Saran: {side_lbl}{DIM}){RESET}"
        )
        lines.append(f"       {DIM}{s.desc}{RESET}")
    lines.append("")
    lines.append(f"  ({BOLD}F{RESET})  {MAGENTA}Masukkan FEN Posisi Custom{RESET} {DIM}(tempel FEN dari mana saja!){RESET}")
    lines.append("")
    lines.append(f"{DIM}Pilih nomor 1-10, ketik F untuk FEN custom, atau Enter untuk kembali.{RESET}")
    return "\n".join(lines)


def render_variants_menu(profile: Dict[str, Any]) -> str:
    vw = profile.get("variant_wins", {})
    lines: List[str] = make_box_header(f"{BOLD}{WHITE_FG}{t('variants_hdr')}{RESET}", MAGENTA) + [
        "",
        f"  ({BOLD}1{RESET}) {BOLD}{CYAN}{t('v1_title')}{RESET}   {DIM}({t('v_wins', n=vw.get('chess960', 0))}){RESET}",
        f"      {DIM}{t('v1_desc')}{RESET}",
        f"  ({BOLD}2{RESET}) {BOLD}{YELLOW}{t('v2_title')}{RESET}     {DIM}({t('v_wins', n=vw.get('koth', 0))}){RESET}",
        f"      {DIM}{t('v2_desc')}{RESET}",
        f"  ({BOLD}3{RESET}) {BOLD}{RED}{t('v3_title')}{RESET}       {DIM}({t('v_wins', n=vw.get('three_check', 0))}){RESET}",
        f"      {DIM}{t('v3_desc')}{RESET}",
        f"  ({BOLD}4{RESET}) {BOLD}{GREEN}{t('v4_title')}{RESET}        {DIM}({t('v_wins', n=vw.get('odds', 0))}){RESET}",
        f"      {DIM}{t('v4_desc')}{RESET}",
        f"  ({BOLD}5{RESET}) {BOLD}{RED}{t('v5_title')}{RESET} {DIM}({t('v_wins', n=vw.get('atomic', 0))}){RESET}",
        f"      {DIM}{t('v5_desc')}{RESET}",
        f"  ({BOLD}6{RESET}) {BOLD}{MAGENTA}{t('v6_title')}{RESET}      {DIM}({t('v_wins', n=vw.get('horde', 0))}){RESET}",
        f"      {DIM}{t('v6_desc')}{RESET}",
        "",
        f"{DIM}{t('variants_hint')}{RESET}",
    ]
    return "\n".join(lines)


def render_trainer_menu(profile: Dict[str, Any]) -> str:
    mastered = set(profile.get("mastered_drills", []))
    lines: List[str] = make_box_header(
        f"{BOLD}{WHITE_FG}{t('trainer_hdr', done=len(mastered), total=len(OPENING_DRILLS))}{RESET}",
        GREEN,
    ) + [""]
    for d in OPENING_DRILLS:
        done = f"{BOLD}{GREEN}[✔]{RESET}" if d.drill_id in mastered else f"{DIM}[ ]{RESET}"
        side = f"{WHITE_FG}{t('white')}{RESET}" if d.player_color == WHITE else f"{CYAN}{t('black')}{RESET}"
        diff_col = GREEN if d.difficulty == "Pemula" else (YELLOW if d.difficulty == "Menengah" else RED)
        lines.append(
            f"  ({BOLD}{d.key:>2}{RESET}) {done} {BOLD}{d.title}{RESET} {DIM}[{d.eco} · {side}{DIM} · {diff_col}{d.difficulty}{DIM}]{RESET}"
        )
        lines.append(f"         {DIM}{d.summary}{RESET}")
    lines.append("")
    lines.append(f"{DIM}{t('trainer_hint', total=len(OPENING_DRILLS))}{RESET}")
    return "\n".join(lines)


def render_knockout_bracket(
    qf_pairs: List[tuple],
    qf_winners: List[Optional[str]],
    sf_winners: List[Optional[str]],
    champion: Optional[str] = None,
) -> str:
    def _nm(val: Optional[str]) -> str:
        return val if val else "???"

    lines: List[str] = make_box_header(f"{BOLD}{WHITE_FG}{t('ko_hdr')}{RESET}", YELLOW) + [
        "",
        f"  {BOLD}{t('ko_rounds_hdr')}{RESET}",
        f"  {CYAN}{qf_pairs[0][0]:<16}{RESET} ─┐",
        f"                    ├─ {BOLD}{_nm(qf_winners[0]):<16}{RESET} ─┐",
        f"  {qf_pairs[0][1]:<16} ─┘                     │",
        f"                                          ├─ {BOLD}{YELLOW}{_nm(sf_winners[0]):<15}{RESET} ─┐",
        f"  {qf_pairs[1][0]:<16} ─┐                     │                     │",
        f"                    ├─ {BOLD}{_nm(qf_winners[1]):<16}{RESET} ─┘                     │",
        f"  {qf_pairs[1][1]:<16} ─┘                                           ├─ {BOLD}{GREEN}★ {_nm(champion)}{RESET}",
        f"  {qf_pairs[2][0]:<16} ─┐                                           │",
        f"                    ├─ {BOLD}{_nm(qf_winners[2]):<16}{RESET} ─┐                     │",
        f"  {qf_pairs[2][1]:<16} ─┘                     │                     │",
        f"                                          ├─ {BOLD}{YELLOW}{_nm(sf_winners[1]):<15}{RESET} ─┘",
        f"  {qf_pairs[3][0]:<16} ─┐                     │",
        f"                    ├─ {BOLD}{_nm(qf_winners[3]):<16}{RESET} ─┘",
        f"  {qf_pairs[3][1]:<16} ─┘",
    ]
    return "\n".join(lines)


def render_vision_menu(profile: Dict[str, Any]) -> str:
    best_v = int(profile.get("vision_best_score", 0))
    lines: List[str] = make_box_header(f"{BOLD}{WHITE_FG}{t('vision_hdr')}{RESET}", YELLOW) + [
        "",
        f"  ({BOLD}1{RESET}) {BOLD}{CYAN}{t('vis1_title')}{RESET}  {DIM}(Best: {best_v}){RESET}",
        f"      {DIM}{t('vis1_desc')}{RESET}",
        f"  ({BOLD}2{RESET}) {BOLD}{GREEN}{t('vis2_title')}{RESET}",
        f"      {DIM}{t('vis2_desc')}{RESET}",
        f"  ({BOLD}3{RESET}) {BOLD}{MAGENTA}{t('vis3_title')}{RESET}",
        f"      {DIM}{t('vis3_desc')}{RESET}",
        "",
        f"{DIM}{t('vision_hint')}{RESET}",
    ]
    return "\n".join(lines)


def render_lan_menu(local_ip: str) -> str:
    lines: List[str] = make_box_header(f"{BOLD}{WHITE_FG}{t('lan_hdr')}{RESET}", CYAN) + [
        "",
        f"  {DIM}{t('lan_local_ip')}{RESET} {BOLD}{GREEN}{local_ip}{RESET}",
        "",
        f"  ({BOLD}1{RESET}) {BOLD}{GREEN}{t('lan_host_title')}{RESET}",
        f"      {DIM}{t('lan_host_desc')}{RESET}",
        f"  ({BOLD}2{RESET}) {BOLD}{CYAN}{t('lan_join_title')}{RESET}",
        f"      {DIM}{t('lan_join_desc')}{RESET}",
        "",
        f"  {DIM}{t('lan_features')}{RESET}",
        f"{DIM}{t('lan_hint')}{RESET}",
    ]
    return "\n".join(lines)
