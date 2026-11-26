from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from .board import BLACK, WHITE


@dataclass(frozen=True)
class PracticeScenario:
    key: str
    title: str
    category: str
    recommended_color: int
    fen: str
    desc: str


SCENARIOS: Tuple[PracticeScenario, ...] = (
    PracticeScenario(
        key="1",
        title="Italian Game — Giuoco Piano",
        category="Pembukaan",
        recommended_color=WHITE,
        fen="r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
        desc="Posisi klasik terbuka, ideal untuk melatih serangan sayap raja dan pusat c3-d4.",
    ),
    PracticeScenario(
        key="2",
        title="Sicilian Defense — Najdorf",
        category="Pembukaan",
        recommended_color=BLACK,
        fen="rnbqkb1r/1p2pppp/p2p1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R w KQkq - 0 6",
        desc="Pembukaan tajam favorit para Grandmaster — penuh peluang serangan balik!",
    ),
    PracticeScenario(
        key="3",
        title="Queen's Gambit Declined",
        category="Pembukaan",
        recommended_color=WHITE,
        fen="rnbqkbnr/ppp2ppp/4p3/3p4/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
        desc="Pertarungan posisional klasik untuk menguasai petak tengah.",
    ),
    PracticeScenario(
        key="4",
        title="Ruy Lopez — Morphy Defense",
        category="Pembukaan",
        recommended_color=WHITE,
        fen="r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
        desc="Tekanan jangka panjang pada Kuda c6 dan pion pusat e5.",
    ),
    PracticeScenario(
        key="5",
        title="Fried Liver Attack",
        category="Pembukaan",
        recommended_color=WHITE,
        fen="r1bqkb1r/ppp2ppp/2n2n2/3pp1N1/2B1P3/8/PPPP1PPP/RNBQK2R w KQkq - 0 5",
        desc="Posisi penuh api! Uji taktik serangan langsung ke petak f7.",
    ),
    PracticeScenario(
        key="6",
        title="King's Indian Defense",
        category="Pembukaan",
        recommended_color=BLACK,
        fen="rnbq1rk1/ppp1ppbp/3p1np1/8/2PPP3/2N2N2/PP2BPPP/R1BQK2R w KQ - 4 7",
        desc="Hitam siap meledakkan pusat dengan e5 atau c5 lalu menyerbu sayap raja.",
    ),
    PracticeScenario(
        key="7",
        title="French Defense — Advance",
        category="Pembukaan",
        recommended_color=BLACK,
        fen="rnbqkbnr/ppp2ppp/4p3/3pP3/3P4/8/PPP2PPP/RNBQKBNR b KQkq - 0 3",
        desc="Rantai pion rapat — latih serangan c5 untuk meruntuhkan pondasi d4.",
    ),
    PracticeScenario(
        key="8",
        title="Endgame: Raja + Benteng vs Raja",
        category="Akhir Permainan",
        recommended_color=WHITE,
        fen="4k3/8/8/8/8/8/8/R3K3 w Q - 0 1",
        desc="Latihan teknik dasar paling wajib: dorong Raja lawan ke tepi papan hingga skakmat.",
    ),
    PracticeScenario(
        key="9",
        title="Endgame: Balapan Pion Promosi",
        category="Akhir Permainan",
        recommended_color=WHITE,
        fen="8/1p4k1/8/P7/8/8/5P2/4K3 w - - 0 1",
        desc="Siapa duluan promosi? Hitung langkah Raja dan pion dengan akurat!",
    ),
    PracticeScenario(
        key="10",
        title="Endgame: Menteri vs Benteng",
        category="Akhir Permainan",
        recommended_color=WHITE,
        fen="4k3/4r3/8/8/8/8/4Q3/4K3 w - - 0 1",
        desc="Tantangan teknik akhir: pisahkan Benteng dari Rajanya dan raih kemenangan.",
    ),
)

SCENARIO_BY_KEY = {s.key: s for s in SCENARIOS}
