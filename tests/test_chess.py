from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from chessportable.ai import ChessAI
from chessportable.board import (
    BLACK,
    Board,
    IllegalMoveError,
    PromotionRequiredError,
    START_FEN,
    WHITE,
    move_to_uci,
)
from chessportable.bots import BOT_BY_KEY, BOTS, CORE_BOTS, EXTRA_BOTS
from chessportable.cli import _parse_menu_selection
from chessportable.dialogue import react_bot_vs_bot, react_to_bot_move, react_to_player_move
from chessportable.evolving import (
    EvolvingAdaptiveController,
    EvolvingBrain,
    MatchTracker,
    PlayerDNA,
    classify_move,
    format_move_callout,
)
from chessportable.openings import OPENING_INDEX, detect_opening
from chessportable.puzzles import PUZZLES, daily_puzzle, puzzles_for_rush
from chessportable.scenarios import SCENARIOS
from chessportable.storage import (
    ACHIEVEMENTS,
    check_match_achievements,
    export_pgn_file,
    get_bot_adaptive_state,
    get_bot_brain,
    is_bot_defeated,
    list_saves,
    load_game,
    load_profile,
    record_bot_result,
    record_daily_completion,
    record_match_history,
    record_per_bot_adaptive_result,
    record_puzzle_rush_score,
    reset_bot_adaptive,
    save_game,
    set_bot_brain,
)
from chessportable.themes import THEMES, get_theme
from chessportable.ui import (
    render_adaptive_roster,
    render_eval_graph,
    render_extra_bots_menu,
    render_main_menu,
    render_match_analysis,
    render_match_history,
    render_move_review,
    render_replay_frame,
    render_scenarios_menu,
)

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


class TestBoardRules(unittest.TestCase):
    def test_perft_and_zobrist_consistency(self) -> None:
        cases = [
            (START_FEN, 3, 8902),
            ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", 3, 97862),
            ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", 4, 43238),
            ("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", 3, 62379),
        ]
        for fen, depth, expected in cases:
            b = Board(fen)
            self.assertEqual(b.perft(depth), expected, f"Perft failed for {fen}")
            self.assertEqual(b.fen(), fen)
            self.assertEqual(b.zobrist, b._compute_zobrist())

        kb = Board("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1")
        for mv in kb.legal_moves():
            self.assertTrue(kb.make_move(mv, record_san=True))
            self.assertEqual(kb.zobrist, kb._compute_zobrist())
            kb.unmake_move(pop_history=True)
            self.assertEqual(kb.zobrist, kb._compute_zobrist())

    def test_san_coordinate_and_pgn_with_eco(self) -> None:
        b = Board()
        for txt, expected_uci in [
            ("E4", "e2e4"),
            ("e7e5", "e7e5"),
            ("nf3", "g1f3"),
            ("b8 c6", "b8c6"),
            ("Bb5", "f1b5"),
            ("a6", "a7a6"),
            ("Ba4", "b5a4"),
            ("Nf6", "g8f6"),
            ("O-O", "e1g1"),
        ]:
            mv = b.parse_move(txt)
            self.assertEqual(move_to_uci(mv), expected_uci)
            self.assertTrue(b.make_move(mv, record_san=True))

        pgn = b.to_pgn("Kamu", "Jim", "1500", "4000", result="*", eco="C78", opening="Ruy Lopez: Morphy Defense")
        self.assertIn('[White "Kamu"]', pgn)
        self.assertIn('[ECO "C78"]', pgn)
        self.assertIn('[Opening "Ruy Lopez: Morphy Defense"]', pgn)
        self.assertIn("1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O *", pgn)

    def test_illegal_moves_rejected(self) -> None:
        b = Board()
        with self.assertRaises(IllegalMoveError):
            b.parse_move("e5")
        with self.assertRaises(IllegalMoveError):
            b.parse_move("Z99")
        with self.assertRaises(IllegalMoveError):
            b.parse_move("O-O")

        pinned = Board("4r2k/8/8/8/8/8/4N3/4K3 w - - 0 1")
        with self.assertRaises(IllegalMoveError) as ctx:
            pinned.parse_move("Nf4")
        self.assertIn("skak", str(ctx.exception).lower())

        ambig = Board("4k3/8/8/8/8/8/8/1N3NK1 w - - 0 1")
        with self.assertRaises(IllegalMoveError) as ctx2:
            ambig.parse_move("Nd2")
        self.assertIn("ambigu", str(ctx2.exception).lower())
        self.assertEqual(move_to_uci(ambig.parse_move("Nbd2")), "b1d2")

    def test_promotion_and_endings(self) -> None:
        b = Board("8/4P2k/8/8/8/8/8/4K3 w - - 0 1")
        with self.assertRaises(PromotionRequiredError) as ctx:
            b.parse_move("e8")
        self.assertEqual(len(ctx.exception.moves), 4)
        self.assertEqual(move_to_uci(b.parse_move("e8=Q")), "e7e8q")

        fm = Board()
        for m in ("f3", "e5", "g4", "Qh4"):
            fm.make_move(fm.parse_move(m), record_san=True)
        self.assertEqual(fm.game_result()[0], "0-1")

        st = Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
        self.assertEqual(st.game_result()[0], "1/2-1/2")

class TestOpeningsCoachAndPV(unittest.TestCase):
    def test_eco_opening_detector(self) -> None:
        self.assertGreaterEqual(len(OPENING_INDEX), 125)

        b1 = Board()
        for m in ("e4", "e5", "Nf3", "Nc6", "Bc4"):
            b1.make_move(b1.parse_move(m), record_san=True)
        hit1 = detect_opening(b1)
        self.assertIsNotNone(hit1)
        self.assertEqual(hit1[0], "C50")
        self.assertIn("Italian", hit1[1])

        b2 = Board()
        for m in ("e4", "c5", "Nf3", "d6", "d4", "cxd4", "Nxd4", "Nf6", "Nc3", "a6"):
            b2.make_move(b2.parse_move(m), record_san=True)
        hit2 = detect_opening(b2)
        self.assertIsNotNone(hit2)
        self.assertEqual(hit2[0], "B90")
        self.assertIn("Najdorf", hit2[1])

        b3 = Board()
        for m in ("d4", "d5", "c4", "e6"):
            b3.make_move(b3.parse_move(m), record_san=True)
        hit3 = detect_opening(b3)
        self.assertIsNotNone(hit3)
        self.assertIn("Queen's Gambit", hit3[1])

        b4 = Board()
        for m in ("e4", "e5", "Ke2"):
            b4.make_move(b4.parse_move(m), record_san=True)
        hit4 = detect_opening(b4)
        self.assertIsNotNone(hit4)
        self.assertIn("Bongcloud", hit4[1])

        b5 = Board()
        for m in ("e4", "d5", "exd5", "Qxd5"):
            b5.make_move(b5.parse_move(m), record_san=True)
        hit5 = detect_opening(b5)
        self.assertIsNotNone(hit5)
        self.assertIn("Scandinavian", hit5[1])

    def test_pv_tactical_coach_and_connected_rooks(self) -> None:
        ai = ChessAI()


        b = Board("4k3/8/8/7r/1b6/2N5/8/3Q2K1 w - - 0 1")
        adv = ai.coach_advice(b)
        self.assertTrue(adv["best_move"])
        self.assertGreaterEqual(len(adv["pv"]), 1)
        tips_joined = " ".join(adv["tips"]).lower()
        self.assertIn("tidak terjaga", tips_joined)
        self.assertIn("menggantung", tips_joined)


        b_conn = Board("4k3/8/8/8/8/8/8/R2R2K1 w - - 0 1")
        b_blocked = Board("4k3/8/8/8/8/8/8/R1NR2K1 w - - 0 1")
        self.assertIsInstance(ai.evaluate(b_conn), int)
        self.assertIsInstance(ai.evaluate(b_blocked), int)

class TestAIAndEvolving(unittest.TestCase):
    def test_all_30_bots_and_tactics(self) -> None:
        self.assertEqual(len(CORE_BOTS), 10)
        self.assertEqual(len(EXTRA_BOTS), 20)
        self.assertEqual(len(BOTS), 41)
        self.assertEqual(len(BOT_BY_KEY), 41)
        ai = ChessAI()

        m1 = Board("r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4")
        res = ai.choose_move(m1, BOT_BY_KEY["4"])
        self.assertEqual(m1.move_to_san(res.move), "Qxf7#")

        m2 = Board("r2qkb1r/pp2nppp/3p4/2pNN1B1/2BnP3/3P4/PPP2PPP/R2bK2R w KQkq - 1 0")
        res2 = ai.choose_move(m2, BOT_BY_KEY["0"])
        self.assertEqual(m2.move_to_san(res2.move), "Nf6+")

        mid = Board("r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3")
        fen0 = mid.fen()
        for bot in BOTS:
            r = ai.choose_move(mid, bot, time_override=0.10)
            self.assertIn(r.move, mid.legal_moves())
            self.assertEqual(mid.fen(), fen0)

    def test_living_dialogues_and_eval_graph(self) -> None:
        bot = BOT_BY_KEY["4"]
        line = react_to_player_move(
            bot=bot, san="e4", ply=1, captured_piece=0, is_ep=False,
            is_castle_k=False, is_castle_q=False, promo_piece=0, gave_check=False,
            grade_code="book", opening_name="", opening_just_changed=False,
            from_arc=False, pieces_left=32,
        )
        self.assertIsNotNone(line)
        self.assertIn("e4", line.lower())

        line_it = react_to_player_move(
            bot=BOT_BY_KEY["13"], san="Bc4", ply=5, captured_piece=0, is_ep=False,
            is_castle_k=False, is_castle_q=False, promo_piece=0, gave_check=False,
            grade_code="book", opening_name="Italian Game", opening_just_changed=True,
            from_arc=False, pieces_left=32,
        )
        self.assertIsNotNone(line_it)

        line_bot = react_to_bot_move(
            bot=BOT_BY_KEY["19"], san="Qxd4", ply=12, captured_piece=5, is_ep=False,
            gave_check=False, memory_note=None, opening_name="",
            opening_just_changed=False, pieces_left=26,
        )
        self.assertIsNotNone(line_bot)

        miss_g = classify_move(175, is_book=False, missed_win=True)
        self.assertEqual(miss_g.code, "miss")
        self.assertEqual(miss_g.symbol, "✕")

        from chessportable.i18n import set_language
        set_language("id")
        callout = strip_ansi(format_move_callout(classify_move(4, is_tactical_best=True), "Qxf7+", "Qxf7+"))
        self.assertIn("BRILIAN", callout)
        set_language("en")
        self.assertIn("BRILLIANT", strip_ansi(format_move_callout(classify_move(4, is_tactical_best=True), "Qxf7+", "Qxf7+")))

        g_lines = render_eval_graph([20, 40, 120, 310, 80, -90, -290])
        self.assertGreaterEqual(len(g_lines), 6)

    def test_per_bot_adaptive_all_20_bots_and_brain(self) -> None:
        prof = {"adaptive_elo": 1000}

        for key, bot in BOT_BY_KEY.items():
            self.assertEqual(_parse_menu_selection(f"A {key}", prof), ("adaptive_bot", (bot, False)))
            self.assertEqual(_parse_menu_selection(f"a{key}", prof), ("adaptive_bot", (bot, False)))
            self.assertEqual(_parse_menu_selection(f"A {key} fresh", prof), ("adaptive_bot", (bot, True)))

        self.assertEqual(_parse_menu_selection("B", prof), ("extra_bots", None))
        self.assertEqual(_parse_menu_selection("13", prof), ("bot", BOT_BY_KEY["13"]))
        self.assertEqual(_parse_menu_selection("leila", prof), ("bot", BOT_BY_KEY["19"]))
        self.assertEqual(_parse_menu_selection("A", prof), ("adaptive_global", 1000))
        self.assertEqual(_parse_menu_selection("A 1750", prof), ("adaptive_global", 1750))
        self.assertEqual(_parse_menu_selection("A list", prof), ("adaptive_roster", None))
        self.assertEqual(_parse_menu_selection("G", prof), ("gauntlet", None))
        self.assertEqual(_parse_menu_selection("P", prof), ("puzzles", None))
        self.assertEqual(_parse_menu_selection("2P", prof), ("pvp", None))
        self.assertEqual(_parse_menu_selection("D", prof), ("dna", None))

        dna = PlayerDNA()
        brain_mittens = EvolvingBrain()
        mittens = BOT_BY_KEY["4"]
        ctrl = EvolvingAdaptiveController(mittens.elo, dna, brain_mittens, anchor_bot=mittens)
        self.assertTrue(ctrl.is_per_bot)
        self.assertEqual(ctrl.profile().name, "Adaptif · Mittens")
        d_up, tier_chg = ctrl.update_after_player_move(cp_loss=5, ply=6)
        self.assertGreater(d_up, 0)
        self.assertIsNone(tier_chg)
        self.assertEqual(ctrl.profile().name, "Adaptif · Mittens")

        ai = ChessAI()
        brain = EvolvingBrain()
        tracker = MatchTracker()
        tracker.opening_eco = "C50"
        tracker.opening_name = "Italian Game"
        b = Board("r1bq1rk1/ppp2ppp/2np1n2/2b1p3/2B1P3/2NP1N2/PPP2PPP/R1BQ1RK1 w - - 0 7")
        zhex = f"{b.zobrist:016x}"
        bot = BOT_BY_KEY["6"]
        natural_res = ai.choose_move(b, bot, time_override=0.25)
        natural_uci = move_to_uci(natural_res.move)

        tracker.record_ai_decision(zhex, natural_uci, ply=6, eval_ai=30)
        tracker.record_ai_decision("0000000000000001", "a7a6", ply=8, eval_ai=-210)
        for i in range(6):
            tracker.record_player_move(
                ply=2 * i + 1, san="Nf3", cp_loss=10, best_san="Nf3",
                is_capture=(i % 2 == 0), is_check=(i == 4), is_castle=(i == 2),
                eval_white_cp=40 + i * 35, player_eval_after=40 + i * 35,
            )
        dna.ingest_match(tracker)
        self.assertIn("C50 Italian Game", dna.favorite_openings)
        lessons = brain.learn_from_match(tracker, outcome_from_player="win")
        self.assertGreater(lessons, 0)
        self.assertEqual(brain.generation, 2)
        self.assertIn(natural_uci, brain.avoided_moves(zhex))

        evolved_res = ai.choose_move(b, bot, time_override=0.25, brain=brain)
        self.assertIn(evolved_res.move, b.legal_moves())
        if move_to_uci(evolved_res.move) != natural_uci:
            self.assertEqual(evolved_res.memory_note, "avoided")

        rev = strip_ansi(render_move_review(tracker))
        self.assertIn("CATATAN LANGKAH PER LANGKAH", rev)
        self.assertIn("Nf3", rev)
        anl = strip_ansi(render_match_analysis(tracker, 2400, "win", lessons, brain.generation))
        self.assertIn("Peringkat", anl)
        self.assertIn("Grafik Momentum", anl)

    def test_move_grading_and_all_60_puzzles_and_scenarios(self) -> None:
        self.assertEqual(classify_move(0, is_book=True).symbol, "📖")
        self.assertEqual(classify_move(4, is_tactical_best=True).symbol, "!!")
        self.assertEqual(classify_move(10).symbol, "!")
        self.assertEqual(classify_move(300).symbol, "??")

        self.assertEqual(len(PUZZLES), 60)
        for p in PUZZLES:
            b = Board(p.fen)
            for uci in p.solution:
                legal = {move_to_uci(m): m for m in b.legal_moves()}
                self.assertIn(uci, legal, f"Puzzle {p.puzzle_id} illegal move {uci}")
                b.make_move(legal[uci], record_san=True)
            if p.must_mate:
                self.assertTrue(b.is_checkmate(), f"Puzzle {p.puzzle_id} did not checkmate")

        dp = daily_puzzle("2026-11-26")
        self.assertIn(dp, PUZZLES)
        self.assertEqual(len(puzzles_for_rush()), 60)

        self.assertEqual(len(SCENARIOS), 10)
        for sc in SCENARIOS:
            sb = Board(sc.fen)
            self.assertGreater(len(sb.legal_moves()), 0, f"Scenario {sc.key} has no moves")

        ai = ChessAI()
        b_thr = Board("r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3")
        thr = ai.detect_opponent_threat(b_thr, think_time=0.25)
        self.assertEqual(thr["threat_san"], "Qxf7#")

        bvb_line = react_bot_vs_bot(
            BOT_BY_KEY["4"], BOT_BY_KEY["13"], "e4", 1, 0, False, "", False
        )
        self.assertIsNotNone(bvb_line)

class TestStorageThemesAndCLI(unittest.TestCase):
    def test_themes_storage_per_bot_adaptive_and_pgn(self) -> None:
        self.assertEqual(len(THEMES), 10)
        self.assertEqual(get_theme("neon").theme_id, "neon")
        self.assertEqual(get_theme("emerald").theme_id, "emerald")
        self.assertEqual(get_theme("cyber").theme_id, "cyber")
        self.assertEqual(get_theme("sakura").theme_id, "sakura")
        self.assertEqual(get_theme("gold").theme_id, "gold")

        with tempfile.TemporaryDirectory() as tmp:
            old_env = os.environ.get("CHESSPORTABLE_HOME")
            os.environ["CHESSPORTABLE_HOME"] = tmp
            try:
                prof = load_profile()

                b_m = get_bot_brain(prof, "mittens", 1300)
                b_m.generation = 4
                set_bot_brain(prof, "mittens", 1300, b_m)
                record_per_bot_adaptive_result(prof, "mittens", 1300, "win", 1420)

                prof2 = load_profile()
                self.assertEqual(get_bot_adaptive_state(prof2, "mittens", 1300)["elo"], 1420)
                self.assertEqual(get_bot_brain(prof2, "mittens", 1300).generation, 4)

                self.assertEqual(get_bot_adaptive_state(prof2, "jim", 4000)["elo"], 4000)
                self.assertEqual(get_bot_brain(prof2, "jim", 4000).generation, 1)

                menu_txt = strip_ansi(render_main_menu(prof2))
                self.assertIn("A 0-40", menu_txt)
                self.assertIn("Adaptif 1420", menu_txt)
                extra_txt = strip_ansi(render_extra_bots_menu(prof2))
                self.assertIn("Elvin", extra_txt)
                self.assertIn("Andrei", extra_txt)
                roster_txt = strip_ansi(render_adaptive_roster(prof2))
                self.assertIn("A 0", roster_txt)
                self.assertIn("A 29", roster_txt)


                reset_bot_adaptive(prof2, "mittens", 1300)
                self.assertEqual(get_bot_adaptive_state(load_profile(), "mittens", 1300)["elo"], 1300)

                record_bot_result(prof2, "mittens", "win")
                self.assertTrue(is_bot_defeated(load_profile(), "mittens"))

                tr = MatchTracker()
                for i in range(8):
                    tr.record_player_move(i + 1, "e4", 5, "e4", is_castle=(i == 4))
                new_achs = check_match_achievements(
                    prof2, "win", "mittens", 1300, False, 1, tr, total_plies=16
                )
                self.assertIn("first_blood", new_achs)
                self.assertIn("cat_tamer", new_achs)
                self.assertEqual(len(ACHIEVEMENTS), 25)

                st1, u1 = record_daily_completion(prof2, "2026-11-24")
                st2, u2 = record_daily_completion(prof2, "2026-11-25")
                st3, u3 = record_daily_completion(prof2, "2026-11-26")
                self.assertEqual((st1, st2, st3), (1, 2, 3))
                self.assertTrue(u3)
                rb, ur = record_puzzle_rush_score(prof2, 11)
                self.assertEqual(rb, 11)
                self.assertTrue(ur)

                b = Board()
                for m in ("e4", "e5", "Nf3", "Nc6", "Bc4"):
                    b.make_move(b.parse_move(m), record_san=True)
                from chessportable.i18n import set_language
                set_language("id")
                entry = record_match_history(prof2, b, WHITE, "Mittens", 1300, "win", "Skakmat", tr)
                hist_txt = strip_ansi(render_match_history(prof2))
                self.assertIn("RIWAYAT PERTANDINGAN", hist_txt)
                self.assertIn("Mittens", hist_txt)
                rep_txt = strip_ansi(render_replay_frame(b, entry, 2, 5))
                self.assertIn("PUTAR ULANG", rep_txt)
                sc_txt = strip_ansi(render_scenarios_menu())
                self.assertIn("LATIHAN PEMBUKAAN", sc_txt)
                save_game(
                    "slot_a4", b, WHITE, "4", "Adaptive·Mittens", 1420,
                    True, 1420, 1300, adaptive_anchor_key="4"
                )
                self.assertEqual(len(list_saves()), 1)
                loaded_b, meta = load_game("slot_a4")
                self.assertEqual(loaded_b.fen(), b.fen())
                self.assertEqual(meta["adaptive_anchor_key"], "4")

                pgn_path = export_pgn_file(
                    b, "test_export", "Kamu", "Mittens", "1200", "1300",
                    eco="C50", opening="Italian Game"
                )
                pgn_txt = pgn_path.read_text(encoding="utf-8")
                self.assertIn('[ECO "C50"]', pgn_txt)
                self.assertIn('[Opening "Italian Game"]', pgn_txt)
            finally:
                if old_env is None:
                    os.environ.pop("CHESSPORTABLE_HOME", None)
                else:
                    os.environ["CHESSPORTABLE_HOME"] = old_env

    def test_cli_v30_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["CHESSPORTABLE_HOME"] = tmp
            env["CHESSPORTABLE_LANG"] = "id"
            root = str(Path(__file__).resolve().parent.parent)
            env["PYTHONPATH"] = root

            script = "\n".join([
                "A list",
                "",
                "A 4",
                "1",
                "e5",
                "E4",
                "coach",
                "ancaman",
                "moves g1",
                "theme neon",
                "style",
                "hint",
                "gaya",
                "export myg",
                "save demo",
                "resign",
                "y",
                "p",
                "d",
                "q",
                "v",
                "2",
                "H",
                "1",
                "q",
                "",
                "W",
                "4",
                "13",
                "1",
                "",
                "q",
                "F",
                "1",
                "4",
                "1",
                "quit",
            ]) + "\n"

            proc = subprocess.run(
                [sys.executable, "-m", "chessportable"],
                input=script,
                text=True,
                capture_output=True,
                env=env,
                timeout=60,
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
            out = strip_ansi(proc.stdout)
            self.assertIn("Hi! Choose your ai!", out)
            self.assertIn("(1) [✦] Scurry - Elo 150", out)
            self.assertIn("(0) [✦] Victoria - Elo 4000", out)
            self.assertIn("Please Type A for adaptive version", out)
            self.assertIn("DAFTAR LAWAN ADAPTIF", out)
            self.assertIn("Lawan Adaptif:", out)
            self.assertIn("Adaptif · Mittens", out)
            self.assertIn("Pilih sisi mainmu:", out)
            self.assertIn("Illegal!", out)
            self.assertIn("SARAN PELATIH", out)
            self.assertIn("CEK ANCAMAN LAWAN", out)
            self.assertIn("Midnight Cyber", out)
            self.assertIn("ASCII Berwarna", out)
            self.assertIn("Saran terbaik:", out)
            self.assertIn("CATATAN GAYA MAINMU", out)
            self.assertIn("PGN berhasil diekspor", out)
            self.assertIn("disimpan sebagai 'demo'", out)
            self.assertIn("EVALUASI AKHIR PERTANDINGAN", out)
            self.assertIn("PUTAR ULANG", out)
            self.assertIn("CATATAN LANGKAH PER LANGKAH", out)
            self.assertIn("RIWAYAT PERTANDINGAN", out)
            self.assertIn("MEJA PENONTON: BOT VS BOT", out)
            self.assertIn("LATIHAN PEMBUKAAN", out)

            arc_script = "\n".join([
                "1",
                "1",
                "ARC e4 kh3 z99",
                "quit",
            ]) + "\n"
            proc_arc = subprocess.run(
                [sys.executable, "-m", "chessportable"],
                input=arc_script,
                text=True,
                capture_output=True,
                env=env,
                timeout=25,
            )
            self.assertEqual(proc_arc.returncode, 0, f"stderr: {proc_arc.stderr}")
            out_arc = strip_ansi(proc_arc.stdout)
            self.assertIn("ARC aktif (3 langkah otomatis)", out_arc)
            self.assertIn("(e4)", out_arc)
            self.assertIn("(Nh3)", out_arc)
            self.assertIn("⚡ ARC", out_arc)


            puz_script = "\n".join([
                "P",
                "1",
                "hint",
                "e8=Q",
                "m",
                "Q",
            ]) + "\n"
            proc_p = subprocess.run(
                [sys.executable, "-m", "chessportable"],
                input=puz_script,
                text=True,
                capture_output=True,
                env=env,
                timeout=20,
            )
            self.assertEqual(proc_p.returncode, 0, f"stderr: {proc_p.stderr}")
            out_p = strip_ansi(proc_p.stdout)
            self.assertIn("PUZZLE #P07", out_p)
            self.assertIn("PUZZLE SELESAI", out_p)


class TestV32GrandmasterArena(unittest.TestCase):
    def test_variants_960_koth_threecheck_odds_and_heatmap(self) -> None:
        from chessportable.variants import (
            ODDS_PRESETS,
            check_variant_outcome,
            chess960_backrank,
            chess960_fen,
            compute_control_map,
            parse_pgn_import,
        )
        from chessportable.board import BLACK, WHITE

        self.assertEqual(chess960_backrank(518), "RNBQKBNR")
        ranks = {chess960_backrank(sp) for sp in range(960)}
        self.assertEqual(len(ranks), 960)
        b960 = Board(chess960_fen(42))
        self.assertGreater(len(b960.legal_moves()), 15)

        b_koth = Board("4k3/8/8/8/4K3/8/8/8 b - - 0 1")
        self.assertEqual(check_variant_outcome(b_koth, "koth", 0, 0)[0], "1-0")

        b_3c = Board()
        self.assertEqual(check_variant_outcome(b_3c, "three_check", 3, 1)[0], "1-0")
        self.assertEqual(check_variant_outcome(b_3c, "three_check", 0, 3)[0], "0-1")

        self.assertEqual(len(ODDS_PRESETS), 4)
        for op in ODDS_PRESETS:
            bo = Board(op.fen)
            self.assertGreater(len(bo.legal_moves()), 0)

        ai = ChessAI()
        for var_name in ("chess960", "koth", "three_check"):
            res = ai.choose_move(Board(chess960_fen(100)) if var_name == "chess960" else Board(), BOT_BY_KEY["4"], time_override=0.12, variant=var_name)
            self.assertNotEqual(res.move, 0)

        cm, counts = compute_control_map(Board(), WHITE)
        self.assertEqual(len(cm), 64)
        self.assertEqual(cm[16], 1)
        self.assertGreater(counts[0], 0)

        pgn = '[White "GenzPX"]\n[Black "Jim"]\n\n1. e4 c6 2. d4 d5 3. Nc3 dxe4 4. Nxe4 Nf6 5. Ng5 h6 6. Nxf7 Kxf7 *'
        imp_b, imp_h, imp_e = parse_pgn_import(pgn)
        self.assertIsNone(imp_e)
        self.assertIsNotNone(imp_b)
        self.assertEqual(len(imp_b.move_history), 12)
        self.assertEqual(imp_h["White"], "GenzPX")

    def test_trainer_alien_gambit_blunder_guard_and_ui_v32(self) -> None:
        from chessportable.trainer import OPENING_DRILLS
        from chessportable.storage import (
            DEFAULT_PROFILE,
            record_drill_mastered,
            record_imported_pgn,
            record_knockout_win,
            record_puzzle_blitz_score,
            record_variant_win,
        )
        from chessportable.ui import (
            render_board,
            render_knockout_bracket,
            render_trainer_menu,
            render_variants_menu,
        )
        from chessportable.variants import compute_control_map, parse_pgn_import
        from chessportable.board import WHITE

        self.assertEqual(len(OPENING_DRILLS), 16)
        for d in OPENING_DRILLS:
            b = Board()
            for step in d.steps:
                mv = b.parse_move(step.san)
                self.assertIn(mv, b.legal_moves(), f"Drill {d.drill_id} illegal {step.san}")
                b.make_move(mv, record_san=True)

        b_alien = Board()
        for m in ("e4", "c6", "d4", "d5", "Nc3", "dxe4", "Nxe4", "Nf6", "Ng5", "h6", "Nxf7"):
            b_alien.make_move(b_alien.parse_move(m), record_san=True)
        op_hit = detect_opening(b_alien)
        self.assertIsNotNone(op_hit)
        self.assertIn("Alien Gambit", op_hit[1])

        ai = ChessAI()
        b_bg = Board("rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2")
        bl_mv = b_bg.parse_move("Qh5")
        safe_mv = b_bg.parse_move("exd5")
        b_hang = Board("4k3/8/8/3p4/8/8/4Q3/4K3 w - - 0 1")
        is_bl, safe_hint, loss_cp = ai.blunder_guard_check(b_hang, b_hang.parse_move("Qe6"), think_time=0.18)
        self.assertTrue(is_bl)
        self.assertTrue(bool(safe_hint))
        self.assertGreaterEqual(loss_cp, 220)
        is_safe, _, _ = ai.blunder_guard_check(b_bg, safe_mv, think_time=0.12)
        self.assertFalse(is_safe)

        hm_map, _ = compute_control_map(b_alien, WHITE)
        hm = render_board(b_alien, BOT_BY_KEY["21"], WHITE, heatmap_map=hm_map, hill_highlight=True)
        self.assertIn("Fangs", strip_ansi(hm))
        bl = render_board(b_alien, BOT_BY_KEY["21"], WHITE, blindfold=True)
        self.assertNotIn("♛", strip_ansi(bl))

        with tempfile.TemporaryDirectory() as tmp:
            old_env = os.environ.get("CHESSPORTABLE_HOME")
            os.environ["CHESSPORTABLE_HOME"] = tmp
            try:
                from chessportable.i18n import set_language
                set_language("id")
                prof = load_profile()
                self.assertIn("AKADEMI PEMBUKAAN", strip_ansi(render_trainer_menu(prof)))
                self.assertIn("ARENA VARIAN CATUR", strip_ansi(render_variants_menu(prof)))
                self.assertIn("PIALA ELIMINASI", strip_ansi(render_knockout_bracket([("Kamu","Elvin"),("Arman","Mittens"),("Dmitri","Aisha"),("Mei","Victoria")], ["Kamu",None,None,None], [None,None])))
                vw_tot, vw_unl = record_variant_win(prof, "chess960")
                self.assertEqual(vw_tot, 1)
                self.assertTrue(vw_unl)
                for d in OPENING_DRILLS[:3]:
                    tot, unl = record_drill_mastered(prof, d.drill_id)
                self.assertEqual(tot, 3)
                self.assertTrue(unl)
                nb, bu = record_puzzle_blitz_score(prof, 10)
                self.assertEqual(nb, 10)
                self.assertTrue(bu)
                self.assertEqual(record_knockout_win(prof), 1)
                ib, ih, ie = parse_pgn_import("1. e4 e5 2. Nf3 Nc6")
                self.assertIsNone(ie)
                imp = record_imported_pgn(prof, ib, ih)
                self.assertEqual(len(imp["uci_history"]), 4)
            finally:
                if old_env is None:
                    os.environ.pop("CHESSPORTABLE_HOME", None)
                else:
                    os.environ["CHESSPORTABLE_HOME"] = old_env

    def test_e2e_cli_v32_variants_trainer_pgn_and_tools(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["CHESSPORTABLE_HOME"] = tmp
            env["CHESSPORTABLE_LANG"] = "id"
            script = "\n".join([
                "V",
                "2",
                "1",
                "1",
                "heatmap",
                "aman",
                "blind",
                "peek",
                "blind",
                "menu",
                "O",
                "1",
                "hint",
                "e4",
                "menu",
                "",
                "H",
                "I",
                "1. e4 c6 2. d4 d5 3. Nc3 dxe4 4. Nxe4 Nf6 5. Ng5 h6 6. Nxf7 Kxf7",
                "d",
                "q",
                "",
                "Q",
            ]) + "\n"
            proc = subprocess.run(
                [sys.executable, "-m", "chessportable"],
                input=script,
                text=True,
                capture_output=True,
                env=env,
                timeout=45,
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
            out = strip_ansi(proc.stdout)
            self.assertIn("ARENA VARIAN CATUR", out)
            self.assertIn("VARIAN: King of the Hill", out)
            self.assertIn("Peta Kendali Petak NYALA", out)
            self.assertIn("Pelindung Blunder NYALA", out)
            self.assertIn("Mode Mata Tertutup NYALA", out)
            self.assertIn("Intip sesaat!", out)
            self.assertIn("AKADEMI PEMBUKAAN", out)
            self.assertIn("Alien Gambit", out)
            self.assertIn("PGN berhasil diimpor!", out)
            self.assertIn("PUTAR ULANG", out)


class TestV35GrandmasterUniverse(unittest.TestCase):
    def test_atomic_horde_deep_analyzer_custom_bot_and_vision(self) -> None:
        from chessportable.bots import build_custom_bot
        from chessportable.storage import record_vision_score, save_custom_bot
        from chessportable.variants import (
            HORDE_FEN,
            apply_atomic_blast,
            atomic_legal_moves,
            check_variant_outcome,
        )
        from chessportable.vision import ENDGAME_DRILLS, EVAL_QUIZZES, square_color_label

        ai = ChessAI()
        ba = Board("4k3/3p1p2/8/6N1/8/8/8/4K3 w - - 0 1")
        ra = ai.choose_move(ba, BOT_BY_KEY["4"], variant="atomic")
        self.assertEqual(ba.move_to_san(ra.move), "Nxf7")
        ba.make_move(ra.move, record_san=True)
        apply_atomic_blast(ba, (ra.move >> 6) & 63)
        self.assertEqual(check_variant_outcome(ba, "atomic")[0], "1-0")

        bh = Board(HORDE_FEN)
        self.assertEqual(sum(1 for p in bh.squares if p == 1), 36)
        rh = ai.choose_move(bh, BOT_BY_KEY["4"], time_override=0.12, variant="horde")
        self.assertIn(rh.move, bh.legal_moves())

        findings = ai.analyze_full_game(
            None,
            ["e2e4", "e7e5", "d1h5", "b8c6", "f1c4", "a7a6", "h5f7"],
            target_color=None,
            think_per_move=0.06,
        )
        self.assertTrue(any(f["played_uci"] == "a7a6" for f in findings))

        self.assertEqual(square_color_label("a1"), "G")
        self.assertEqual(square_color_label("h1"), "T")
        self.assertEqual(len(EVAL_QUIZZES), 8)
        self.assertEqual(len(ENDGAME_DRILLS), 6)

        with tempfile.TemporaryDirectory() as tmp:
            old_env = os.environ.get("CHESSPORTABLE_HOME")
            os.environ["CHESSPORTABLE_HOME"] = tmp
            try:
                prof = load_profile()
                self.assertEqual(record_vision_score(prof, 18), 18)
                bots_l, unl = save_custom_bot(
                    prof,
                    {"name": "Garuda", "elo": 2100, "aggression": 1.4, "positional": 1.1, "catchphrase": "Terbang!"},
                )
                self.assertEqual(len(bots_l), 1)
                self.assertTrue(unl)
                cb = build_custom_bot(bots_l[0])
                self.assertEqual(cb.name, "Garuda")
                self.assertEqual(cb.elo, 2100)
            finally:
                if old_env is None:
                    os.environ.pop("CHESSPORTABLE_HOME", None)
                else:
                    os.environ["CHESSPORTABLE_HOME"] = old_env

    def test_uci_protocol_and_lan_socket_loopback(self) -> None:
        import threading
        import time
        from chessportable.lan import host_lan_game, join_lan_game

        uci_in = "\n".join([
            "uci",
            "isready",
            "setoption name Bot value Talha",
            "ucinewgame",
            "position startpos moves e2e4 e7e5 g1f3 b8c6",
            "go movetime 120",
            "quit",
        ]) + "\n"
        proc = subprocess.run(
            [sys.executable, "-m", "chessportable", "--uci"],
            input=uci_in,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("uciok", proc.stdout)
        self.assertIn("readyok", proc.stdout)
        self.assertIn("bestmove ", proc.stdout)

        box = {}
        def _host() -> None:
            box["h"] = host_lan_game(port=15593, host_name="HostA", pin="7777", accept_timeout=5.0)
        t = threading.Thread(target=_host, daemon=True)
        t.start()
        time.sleep(0.12)
        gs, hname = join_lan_game("127.0.0.1", port=15593, guest_name="GuestB", pin="7777", connect_timeout=5.0)
        t.join(timeout=3.0)
        hs, gname = box["h"]
        self.assertEqual(hname, "HostA")
        self.assertEqual(gname, "GuestB")
        hs.send({"type": "move", "uci": "e2e4"})
        self.assertEqual(gs.recv(timeout=2.0)["uci"], "e2e4")
        gs.send({"type": "chat", "text": "GG!"})
        self.assertEqual(hs.recv(timeout=2.0)["text"], "GG!")
        hs.close()
        gs.close()

    def test_e2e_cli_v35_horde_vision_and_custom_bot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["CHESSPORTABLE_HOME"] = tmp
            env["CHESSPORTABLE_LANG"] = "id"
            script = "\n".join([
                "V",
                "6",
                "1",
                "1",
                "e5",
                "menu",
                "K",
                "1",
                "q",
                "",
                "",
                "B",
                "+",
                "Garuda",
                "1800",
                "1",
                "Serang!",
                "1",
                "menu",
                "Q",
            ]) + "\n"
            proc = subprocess.run(
                [sys.executable, "-m", "chessportable"],
                input=script,
                text=True,
                capture_output=True,
                env=env,
                timeout=45,
            )
            self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
            out = strip_ansi(proc.stdout)
            self.assertIn("Horde Chess", out)
            self.assertIn("GYM VISI PAPAN", out)
            self.assertIn("SPEED COORDINATES", out)
            self.assertIn("ARSITEK BOT", out)
            self.assertIn("Garuda", out)


class TestV40MultilingualWorldChampionship(unittest.TestCase):
    def test_all_12_languages_render_and_box_width_exact(self) -> None:
        from chessportable.i18n import (
            SUPPORTED_LANGS,
            TRANSLATIONS,
            display_width,
            intl_bot_line,
            make_box_header,
            set_language,
            t,
        )
        import re as _re
        pkg_dir = Path(__file__).resolve().parent.parent / "chessportable"
        for pyf in pkg_dir.glob("*.py"):
            if pyf.name == "i18n.py":
                continue
            src = pyf.read_text(encoding="utf-8")
            for k in _re.findall(r"\bt\(\s*['\"]([a-z0-9_]+)['\"]", src):
                self.assertIn(k, TRANSLATIONS["en"], f"Missing i18n key {k!r} used in {pyf.name}")
        for lang_c in SUPPORTED_LANGS:
            for core_k in ("choose_ai", "variants_hdr", "vision_hdr", "lan_hdr", "settings_hdr", "win_banner", "goodbye", "grade_brilliant"):
                self.assertIn(core_k, TRANSLATIONS[lang_c], f"Missing core key {core_k!r} in lang={lang_c}")
        from chessportable.storage import DEFAULT_PROFILE
        from chessportable.ui import (
            render_lan_menu,
            render_language_menu,
            render_main_menu,
            render_settings_menu,
            render_variants_menu,
            render_vision_menu,
        )

        self.assertEqual(len(SUPPORTED_LANGS), 12)
        for code in SUPPORTED_LANGS:
            resolved = set_language(code)
            self.assertEqual(resolved, code)
            hdr = make_box_header(t("variants_hdr"), "\033[95m")
            self.assertEqual(len(hdr), 3)
            for ln in hdr:
                self.assertEqual(
                    display_width(strip_ansi(ln)),
                    52,
                    f"Box width mismatch for lang={code}: {strip_ansi(ln)!r}",
                )
            prof = dict(DEFAULT_PROFILE, language=code)
            for rendered in (
                render_main_menu(prof),
                render_settings_menu(prof),
                render_language_menu(prof),
                render_variants_menu(prof),
                render_vision_menu(prof),
                render_lan_menu("192.168.1.5"),
            ):
                self.assertTrue(len(rendered) > 80)

            bot_line = intl_bot_line("intro")
            if code == "id":
                self.assertIsNone(bot_line)
            else:
                self.assertIsInstance(bot_line, str)
                self.assertTrue(len(bot_line) > 3)

        set_language("auto")

    def test_auto_detect_env_and_android_termux_getprop(self) -> None:
        from unittest import mock
        from chessportable.i18n import detect_system_language

        with mock.patch.dict(os.environ, {"CHESSPORTABLE_LANG": "ja"}, clear=True):
            self.assertEqual(detect_system_language(), "ja")

        with mock.patch.dict(os.environ, {"LANG": "es_MX.UTF-8"}, clear=True):
            with mock.patch("chessportable.i18n._detect_android_termux_locale", return_value=None):
                self.assertEqual(detect_system_language(), "es")

        with mock.patch.dict(os.environ, {"LC_ALL": "pt_BR.UTF-8"}, clear=True):
            with mock.patch("chessportable.i18n._detect_android_termux_locale", return_value=None):
                self.assertEqual(detect_system_language(), "pt")

        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch("chessportable.i18n._detect_android_termux_locale", return_value="id"):
                self.assertEqual(detect_system_language(), "id")

        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch("chessportable.i18n._detect_android_termux_locale", return_value="ko"):
                self.assertEqual(detect_system_language(), "ko")

        with mock.patch.dict(os.environ, {"LANG": "C"}, clear=True):
            with mock.patch("chessportable.i18n._detect_android_termux_locale", return_value=None):
                with mock.patch("locale.getlocale", return_value=(None, None)):
                    self.assertEqual(detect_system_language(), "en")

    def test_cli_multilingual_flags_and_live_switching(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["CHESSPORTABLE_HOME"] = tmp
            env.pop("CHESSPORTABLE_LANG", None)
            env["LANG"] = "en_US.UTF-8"

            p_en = subprocess.run(
                [sys.executable, "-m", "chessportable", "--lang", "en"],
                input="T\nL\n8\n0\nQ\n",
                text=True,
                capture_output=True,
                env=env,
                timeout=20,
            )
            self.assertEqual(p_en.returncode, 0, f"stderr: {p_en.stderr}")
            out_en = strip_ansi(p_en.stdout)
            self.assertIn("BOARD THEMES, CLOCK, LANGUAGE & SETTINGS", out_en)
            self.assertIn("SELECT LANGUAGE", out_en)
            self.assertIn("日本語", out_en)

            p_ja = subprocess.run(
                [sys.executable, "-m", "chessportable"],
                input="1\n1\ne4\nmenu\nQ\n",
                text=True,
                capture_output=True,
                env=env,
                timeout=25,
            )
            self.assertEqual(p_ja.returncode, 0, f"stderr: {p_ja.stderr}")
            out_ja = strip_ansi(p_ja.stdout)
            self.assertIn("こんにちは！対戦相手を選んでね！", out_ja)
            self.assertIn("手番を選んでください:", out_ja)
            self.assertIn("あなたの手番 (白番)", out_ja)
            self.assertIn("思考中", out_ja)

            p_es = subprocess.run(
                [sys.executable, "-m", "chessportable", "--lang", "es"],
                input="V\n\nQ\n",
                text=True,
                capture_output=True,
                env=env,
                timeout=20,
            )
            self.assertEqual(p_es.returncode, 0, f"stderr: {p_es.stderr}")
            out_es = strip_ansi(p_es.stdout)
            self.assertIn("ARENA DE VARIANTES", out_es)


class TestV911WorldChampionship(unittest.TestCase):
    def test_version_and_ultra_bots_unc_george(self) -> None:
        from chessportable import __version__
        from chessportable.bots import ULTRA_BOTS

        self.assertEqual(__version__, "9.1.1")
        self.assertEqual(len(ULTRA_BOTS), 10)
        self.assertEqual(len(BOTS), 41)
        ug = BOT_BY_KEY["39"]
        self.assertEqual(ug.name, "UNC. George")
        self.assertEqual(ug.elo, 9999)
        self.assertGreaterEqual(ug.max_depth, 12)
        self.assertEqual(ug.noise_cp, 0)
        self.assertEqual(ug.blunder_rate, 0.0)
        self.assertTrue(ug.use_quiescence and ug.use_pruning)
        elos = [b.elo for b in BOTS]
        self.assertEqual(sorted(elos)[0], 100)
        self.assertEqual(max(elos), 9999)

    def test_adaptive_uncapped_growth_and_depth_scaling(self) -> None:
        from chessportable.bots import AdaptiveController, make_adaptive_profile

        ctrl = AdaptiveController(1000)
        for _ in range(40):
            ctrl.update_after_game("win")
        self.assertGreater(ctrl.elo, 4000, "Elo adaptif harus naik melewati 4000")

        ctrl2 = AdaptiveController(1000)
        for _ in range(30):
            ctrl2.update_after_game("loss")
        self.assertGreater(ctrl2.elo, 1000, "Progresi berbasis game harus tetap naik")

        p_mid = make_adaptive_profile(6000)
        self.assertGreaterEqual(p_mid.max_depth, 8)
        p_top = make_adaptive_profile(9999)
        self.assertGreaterEqual(p_top.max_depth, 12)
        self.assertGreater(p_top.think_time, p_mid.think_time)

        dna = PlayerDNA()
        dna.games_analyzed = 20
        brain = EvolvingBrain()
        evo = EvolvingAdaptiveController(3900, dna, brain)
        for _ in range(15):
            evo.update_after_game("win", match_accuracy=80.0)
        self.assertGreater(evo.elo, 4000, "EvolvingAdaptiveController harus tembus 4000")

    def test_draw_rules_fivefold_seventyfive_claim(self) -> None:
        b = Board()
        self.assertIsNone(b.claimable_draw())
        b.halfmove = 150
        self.assertTrue(b.is_seventyfive_moves())
        self.assertEqual(b.game_result()[0], "1/2-1/2")
        self.assertIn("75", b.game_result()[1])

        b = Board()
        seq = ["g1f3", "g8f6", "f3g1", "f6g8"] * 2
        for uci in seq:
            leg = {move_to_uci(m): m for m in b.legal_moves()}
            b.make_move(leg[uci], record_san=True)
        self.assertTrue(b.is_threefold_repetition())
        self.assertFalse(b.is_fivefold_repetition())
        self.assertIsNotNone(b.claimable_draw())
        self.assertEqual(b.game_result()[0], "1/2-1/2")

    def test_bugfix_evaluate_player_move_think_time(self) -> None:
        ai = ChessAI()
        b = Board()
        mv = b.legal_moves()[0]
        cp_loss, score, best, book = ai.evaluate_player_move(b, mv, think_time=0.05)
        self.assertIsInstance(cp_loss, int)

    def test_aggressive_book_and_pgn_sanitization(self) -> None:
        from chessportable.ai import lookup_book_move

        b = Board()
        self.assertIsNotNone(lookup_book_move(b, "aggressive"))

        pgn = Board().to_pgn(
            white_name='Bob "\x1b[31mHACK',
            black_name="Ann\\evil",
            white_elo="1500",
            black_elo="1600",
        )
        self.assertNotIn("\x1b", pgn)
        self.assertNotIn('"[31m', pgn)
        self.assertIn("'[31m", pgn)

    def test_engine_strength_endgame_awareness_and_simulations(self) -> None:
        from chessportable.bots import BOT_BY_KEY as BK
        from chessportable.board import move_from, name_to_sq

        ug = BK["39"]
        self.assertGreaterEqual(ug.max_depth, 20)
        self.assertGreaterEqual(ug.think_time, 8.0)

        ai = ChessAI()
        kpk = Board("8/8/8/8/8/8/4P3/k3K3 w - - 0 1")
        self.assertGreater(ai.evaluate(kpk), 300, "Rule of the square: pion tak terbendung harus dinilai menang")
        hint = ai.get_hint(kpk, think_time=0.3)
        self.assertEqual(move_from(hint.move), name_to_sq("e2"), "Langkah terbaik harus mendorong pion")

        start = Board()
        res = ai._search_root(start, max_depth=3, think_time=0.25, noise_cp=0)
        self.assertTrue(res.candidates and len(res.candidates) >= 2, "Harus ada laporan simulasi kandidat")
        self.assertIn(move_to_uci(res.move), [c[0] for c in res.candidates])

    def test_engine_endgame_gradation_fixes(self) -> None:
        from chessportable.board import Board, name_to_sq
        from chessportable.ai import ChessAI

        ai = ChessAI()

        base = Board("8/8/8/8/8/2k5/2P2R2/2K5 w - - 0 1")
        e0 = ai.evaluate(base)
        base.halfmove = 85
        e85 = ai.evaluate(base)
        self.assertLess(abs(e85), abs(e0), "Decay 50-move: skor besar harus mengecil saat halfmove mendekati 100")

        behind = Board("8/2k5/P7/8/1K6/8/8/r3R3 w - - 0 1")
        far = Board("8/2k5/P7/8/1K6/8/8/4R2r w - - 0 1")
        self.assertGreater(
            ai.evaluate(far) - ai.evaluate(behind), 150,
            "Benteng lawan di belakang pion bebas (remis klasik) harus dinilai jauh lebih kecil",
        )

        krkp = Board("8/8/8/8/8/2k5/2P5/2KR4 w - - 0 1")
        self.assertLess(ai._non_pawn_material(krkp), 1500, "KRKP: null-move harus mati (zugzwang)")

        b = Board()
        mv_pawn = [m for m in b.legal_moves() if (m & 63) == name_to_sq("e2")]
        self.assertGreater(ai._progress_bonus(b, mv_pawn[0]), 0, "Pion maju harus dapat bonus progres anti-shuffle")

    def test_cli_range_and_klaim_parse(self) -> None:
        prof = {"adaptive_elo": 1000}
        self.assertEqual(_parse_menu_selection("A 5000", prof), ("adaptive_global", 5000))
        self.assertEqual(_parse_menu_selection("A 39", prof), ("adaptive_bot", (BOT_BY_KEY["39"], False)))
        self.assertEqual(_parse_menu_selection("a30", prof), ("adaptive_bot", (BOT_BY_KEY["30"], False)))
        act, _ = _parse_menu_selection("A 20000", prof)
        self.assertEqual(act, "invalid")
        self.assertEqual(_parse_menu_selection("unc george", prof), ("bot", BOT_BY_KEY["39"]))


if __name__ == "__main__":
    unittest.main()
