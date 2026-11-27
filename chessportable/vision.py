from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Tuple

from .board import FILES, WHITE, BLACK


@dataclass(frozen=True)
class EvalQuizItem:
    title: str
    fen: str
    answer: str
    explanation: str


@dataclass(frozen=True)
class EndgameDrill:
    key: str
    title: str
    difficulty: str
    goal: str
    fen: str
    player_color: int


EVAL_QUIZZES: Tuple[EvalQuizItem, ...] = (
    EvalQuizItem(
        title="Skakmat Paksa di Depan Mata",
        fen="r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4",
        answer="W",
        explanation="Putih langsung menang telak lewat 4. Qxf7# (Scholar's Mate)!",
    ),
    EvalQuizItem(
        title="Posisi Awal Simetris Italia",
        fen="r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2NP1N2/PPP2PPP/R1BQ1RK1 b kq - 0 5",
        answer="E",
        explanation="Kedua sisi berkembang rapi & seimbang total (~0.0 pion)!",
    ),
    EvalQuizItem(
        title="Jebakan Blackburne Shilling",
        fen="r1b1k1nr/pppp1Npp/8/8/2B1q3/8/PPPP1PqP/RNB1KR2 w Qkq - 0 7",
        answer="B",
        explanation="Hitam menang telak! Setelah Be2, 7... Nf3# langsung skakmat tercekik!",
    ),
    EvalQuizItem(
        title="Oposisi Pion Endgame Klasik",
        fen="8/8/4k3/8/4P3/4K3/8/8 w - - 0 1",
        answer="W",
        explanation="Putih menang jika menguasai petak kunci di depan pion (Kf4/Kd4)!",
    ),
    EvalQuizItem(
        title="Kualitas & Pion Lebih Hitam",
        fen="r4rk1/ppp2ppp/2n5/3q4/8/2P2N2/PP3PPP/R2Q1RK1 b - - 0 12",
        answer="E",
        explanation="Materi seimbang sempurna dan kedua raja aman (~0.0)!",
    ),
    EvalQuizItem(
        title="Serangan Alien Gambit 6. Nxf7!!",
        fen="rnbq1b1r/pp2pkp1/2p2n1p/8/3P4/8/PPP2PPP/R1BQKBNR w KQ - 0 7",
        answer="W",
        explanation="Raja Hitam terseret keluar ke f7 tanpa rokade — serangan Putih (Bc4+/Nf3) sangat mematikan!",
    ),
    EvalQuizItem(
        title="Baterai Benteng Baris Belakang Hitam",
        fen="6k1/5ppp/8/8/8/8/r4PPP/2r3K1 b - - 0 1",
        answer="B",
        explanation="Hitam memiliki 2 Benteng aktif melawan 0 — langsung menang skakmat!",
    ),
    EvalQuizItem(
        title="Pion Bebas Tak Terkejar",
        fen="8/P7/8/8/8/5k2/8/4K3 w - - 0 1",
        answer="W",
        explanation="Pion a7 berada di luar kotak tangkapan Raja Hitam — langsung promosi a8=Q!",
    ),
)


ENDGAME_DRILLS: Tuple[EndgameDrill, ...] = (
    EndgameDrill(
        key="1",
        title="Dasar: Menteri + Raja vs Raja",
        difficulty="Pemula",
        goal="Dorong Raja Hitam ke tepi papan dan selesaikan Skakmat tanpa Stalemate!",
        fen="4k3/8/8/8/8/8/3Q4/4K3 w - - 0 1",
        player_color=WHITE,
    ),
    EndgameDrill(
        key="2",
        title="Wajib Kuasai: Benteng + Raja vs Raja",
        difficulty="Pemula",
        goal="Potong baris Raja lawan dengan Benteng lalu gunakan Oposisi Raja untuk Skakmat!",
        fen="4k3/8/8/8/8/8/8/R3K3 w - - 0 1",
        player_color=WHITE,
    ),
    EndgameDrill(
        key="3",
        title="Jembatan Lucena (Menang Pion + Benteng)",
        difficulty="Menengah",
        goal="Promosikan pion e7 menggunakan teknik jembatan Benteng di baris 4!",
        fen="3K4/3P1k2/8/8/8/8/1r6/4R3 w - - 0 1",
        player_color=WHITE,
    ),
    EndgameDrill(
        key="4",
        title="Teknik Oposisi Raja & 1 Pion",
        difficulty="Menengah",
        goal="Antar pion e4 promosi menjadi Menteri dengan merebut Oposisi Raja!",
        fen="4k3/8/8/8/4P3/4K3/8/8 w - - 0 1",
        player_color=WHITE,
    ),
    EndgameDrill(
        key="5",
        title="Skakmat Dua Gajah + Raja",
        difficulty="Sulit",
        goal="Giring Raja Hitam ke sudut papan menggunakan tembok diagonal Dua Gajah!",
        fen="4k3/8/8/8/8/8/2BB4/4K3 w - - 0 1",
        player_color=WHITE,
    ),
    EndgameDrill(
        key="6",
        title="Bertahan Philidor (Endgame Benteng)",
        difficulty="Sulit",
        goal="Tahan serangan Putih sebagai Hitam atau rebut kemenangan dari posisi tajam!",
        fen="4k3/R7/4P3/4K3/8/8/8/6r1 b - - 0 1",
        player_color=BLACK,
    ),
)

ENDGAME_BY_KEY = {d.key: d for d in ENDGAME_DRILLS}


def square_color_label(sq_name: str) -> str:
    f = FILES.index(sq_name[0].lower())
    r = int(sq_name[1]) - 1
    return "T" if ((r + f) & 1) == 1 else "G"


def random_coord_question() -> Tuple[str, str]:
    f = random.randint(0, 7)
    r = random.randint(0, 7)
    name = f"{FILES[f]}{r + 1}"
    ans = "T" if ((r + f) & 1) == 1 else "G"
    return name, ans
