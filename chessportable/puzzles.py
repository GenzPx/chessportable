from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

@dataclass(frozen=True)
class Puzzle:
    puzzle_id: str
    title: str
    rating: int
    theme: str
    fen: str

    solution: Tuple[str, ...]
    hint: str
    must_mate: bool = True


PUZZLES: Tuple[Puzzle, ...] = (
    Puzzle(
        puzzle_id="p01",
        title="Scholar's Strike",
        rating=600,
        theme="Skakmat 1 Langkah",
        fen="r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4",
        solution=("h5f7",),
        hint="Serang petak lemah f7 dengan Menteri yang dijaga Gajah!",
    ),
    Puzzle(
        puzzle_id="p02",
        title="Back-Rank Knockout",
        rating=650,
        theme="Skakmat Baris Belakang",
        fen="6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1",
        solution=("d1d8",),
        hint="Raja Hitam terjebak oleh pion-pionnya sendiri di baris ke-8.",
    ),
    Puzzle(
        puzzle_id="p03",
        title="Kiss of Death",
        rating=700,
        theme="Skakmat 1 Langkah",
        fen="6k1/5p1p/8/6Q1/8/2B5/6PP/6K1 w - - 0 1",
        solution=("g5g7",),
        hint="Menteri dan Gajah di diagonal panjang bisa menutup seluruh ruang Raja.",
    ),
    Puzzle(
        puzzle_id="p04",
        title="Black Back-Rank",
        rating=750,
        theme="Skakmat 1 Langkah (Hitam)",
        fen="3r2k1/5ppp/8/8/8/8/5PPP/6K1 b - - 0 1",
        solution=("d8d1",),
        hint="Kamu main Hitam! Turunkan Benteng ke baris pertama.",
    ),
    Puzzle(
        puzzle_id="p05",
        title="Mini Smothered Mate",
        rating=850,
        theme="Skakmat Kuda Terkurung",
        fen="6rk/6pp/8/4N3/8/8/6PP/6K1 w - - 0 1",
        solution=("e5f7",),
        hint="Raja di sudut h8 terkunci total oleh Benteng dan pionnya sendiri!",
    ),
    Puzzle(
        puzzle_id="p06",
        title="Arabian Mate",
        rating=950,
        theme="Skakmat Arab",
        fen="7k/7p/5N2/8/8/8/6R1/6K1 w - - 0 1",
        solution=("g2g8",),
        hint="Kuda di f6 menjaga petak g8 sekaligus menutup pelarian h7.",
    ),
    Puzzle(
        puzzle_id="p07",
        title="Royal Promotion",
        rating=1000,
        theme="Promosi Skakmat",
        fen="6k1/4Pppp/8/8/8/8/8/6K1 w - - 0 1",
        solution=("e7e8q",),
        hint="Promosikan pionmu di baris 8 untuk langsung skakmat!",
    ),
    Puzzle(
        puzzle_id="p08",
        title="Royal Knight Fork",
        rating=1100,
        theme="Garpu Kuda (Menang Menteri)",
        fen="2q1k3/8/8/8/4N3/8/8/4K3 w - - 0 1",
        solution=("e4d6",),
        hint="Cari satu petak di mana Kuda menyerang Raja dan Menteri bersamaan!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p09",
        title="Sneaky Underpromotion",
        rating=1250,
        theme="Promosi Kuda (Garpu!)",
        fen="8/5P1k/4q3/8/8/8/8/6K1 w - - 0 1",
        solution=("f7f8n",),
        hint="Jangan promosi jadi Menteri! Promosi jadi Kuda untuk garpu Raja & Menteri!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p10",
        title="Damiano's Finish",
        rating=1300,
        theme="Skakmat 2 Langkah",
        fen="6k1/5p1p/6P1/8/8/8/5Q2/6K1 w - - 0 1",
        solution=("f2f7", "g8h8", "f7h7"),
        hint="Pion di g6 menjaga f7 dan h7. Mulai dengan skak di f7!",
    ),
    Puzzle(
        puzzle_id="p11",
        title="Battery Back-Rank",
        rating=1350,
        theme="Pengorbanan Menteri (M2)",
        fen="3r2k1/5ppp/1q6/8/8/8/4QPPP/4R1K1 w - - 0 1",
        solution=("e2e8", "d8e8", "e1e8"),
        hint="Korbankan Menterimu di baris belakang agar Benteng menyelesaikan tugas!",
    ),
    Puzzle(
        puzzle_id="p12",
        title="Bishop-Queen Crush",
        rating=1450,
        theme="Skakmat 2 Langkah",
        fen="2r3k1/4pppp/8/8/8/3B3Q/5PPP/6K1 w - - 0 1",
        solution=("h3h7", "g8f8", "h7h8"),
        hint="Pecahkan benteng raja di h7 dengan dukungan Gajah d3!",
    ),
    Puzzle(
        puzzle_id="p13",
        title="Legal's Mate Trap",
        rating=1550,
        theme="Skakmat 2 Langkah (Klasik)",
        fen="r2qkb1r/pp2nppp/3p4/2pNN1B1/2BnP3/3P4/PPP2PPP/R2bK2R w KQkq - 1 0",
        solution=("d5f6", "g7f6", "c4f7"),
        hint="Lompatkan Kuda ke f6 dengan skak, lalu Gajah c4 menyelesaikannya!",
    ),
    Puzzle(
        puzzle_id="p14",
        title="Anastasia's Mate",
        rating=1650,
        theme="Pengorbanan Menteri (M2)",
        fen="5r1k/1b2Nppp/8/7Q/8/4R3/5PPP/6K1 w - - 0 1",
        solution=("h5h7", "h8h7", "e3h3"),
        hint="Korbankan Menteri di h7 untuk membuka lajur h bagi Benteng!",
    ),
    Puzzle(
        puzzle_id="p15",
        title="Philidor's Legacy",
        rating=1750,
        theme="Smothered Mate (M2)",
        fen="5r1k/6pp/7N/8/8/1Q6/5PPP/6K1 w - - 0 1",
        solution=("b3g8", "f8g8", "h6f7"),
        hint="Korbankan Menteri tepat di samping Raja Hitam (g8) agar Benteng mengurungnya!",
    ),
    Puzzle(
        puzzle_id="p16",
        title="Dark Philidor (Hitam)",
        rating=1800,
        theme="Smothered Mate (Hitam, M2)",
        fen="6k1/5ppp/1q6/8/8/7n/6PP/5R1K b - - 0 1",
        solution=("b6g1", "f1g1", "h3f2"),
        hint="Kamu main Hitam! Korbankan Menteri di g1 lalu akhiri dengan Kuda!",
    ),
    Puzzle(
        puzzle_id="p17",
        title="Morphy's Opera Game",
        rating=1900,
        theme="Immortal M2 (Paul Morphy 1858)",
        fen="4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 1 16",
        solution=("b3b8", "d7b8", "d1d8"),
        hint="Pengorbanan Menteri paling legendaris sepanjang sejarah di b8!",
    ),
    Puzzle(
        puzzle_id="p18",
        title="Boden's Mate",
        rating=2000,
        theme="Pengorbanan Menteri + 2 Gajah (M2)",
        fen="2kr4/pp1b1ppp/2n5/8/5B2/2Q5/PPP2PPP/3R1BK1 w - - 0 1",
        solution=("c3c6", "b7c6", "f1a6"),
        hint="Hancurkan pelindung c6 dengan Menteri, lalu dua Gajah menyilang mematikan!",
    ),
    Puzzle(
        puzzle_id="p19",
        title="Réti's Double Check",
        rating=2150,
        theme="Skak Ganda Legendaris (M3)",
        fen="rnb1kb1r/pp3ppp/2p5/8/4n3/3Q4/PPPB1PPP/2KR1BNR w kq - 0 9",
        solution=("d3d8", "e8d8", "d2g5", "d8e8", "d1d8"),
        hint="Korbankan Menteri di d8! Setelah Kxd8, temukan Skak Ganda (Double Check)!",
    ),
    Puzzle(
        puzzle_id="p20",
        title="Queen Sacrifice Corridor",
        rating=2200,
        theme="Pengorbanan Taktis",
        fen="r4rk1/ppp2ppp/8/4N3/8/8/PPP2QPP/4R2K w - - 0 1",
        solution=("f2f7", "f8f7", "e5f7"),
        hint="Bongkar petak f7 untuk memenangkan kualitas besar (Benteng + pion)!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p21",
        title="Queen Kiss Mate",
        rating=550,
        theme="Skakmat 1 Langkah",
        fen="7k/5Q2/6K1/8/8/8/8/8 w - - 0 1",
        solution=("f7g7",),
        hint="Raja Putih di g6 melindungi Menteri — tinggal tutup sudut h8!",
    ),
    Puzzle(
        puzzle_id="p22",
        title="Rook Roller Mate",
        rating=620,
        theme="Skakmat Tangga",
        fen="3k4/R7/8/8/8/8/1R6/6K1 w - - 0 1",
        solution=("b2b8",),
        hint="Benteng a7 sudah mengunci baris ke-7, turunkan Benteng kedua ke baris 8!",
    ),
    Puzzle(
        puzzle_id="p23",
        title="Corner Sniper",
        rating=720,
        theme="Skakmat 1 Langkah",
        fen="7k/5Kpp/8/8/8/2B5/8/8 w - - 0 1",
        solution=("c3g7",),
        hint="Raja Putih sudah mengurung g8 dan g7 — Gajah tinggal menembak diagonal panjang!",
    ),
    Puzzle(
        puzzle_id="p24",
        title="Black Queen Finish",
        rating=780,
        theme="Skakmat 1 Langkah (Hitam)",
        fen="6k1/5ppp/8/8/8/2q5/5PPP/6K1 b - - 0 1",
        solution=("c3e1",),
        hint="Kamu main Hitam! Baris pertama Putih terbuka lebar tanpa penjaga!",
    ),
    Puzzle(
        puzzle_id="p25",
        title="Royal Pin",
        rating=900,
        theme="Paku Menteri (Pin)",
        fen="4k3/8/8/8/4q3/8/8/R5K1 w - - 0 1",
        solution=("a1e1",),
        hint="Pindahkan Benteng ke lajur e untuk memaku Menteri tepat di depan Rajanya!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p26",
        title="Pawn Fork Trap",
        rating=980,
        theme="Garpu Pion",
        fen="4k3/8/2n1b3/8/3P4/8/8/4K3 w - - 0 1",
        solution=("d4d5",),
        hint="Majukan pion pusat untuk menyerang Kuda dan Gajah sekaligus!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p27",
        title="Epaulette Mate",
        rating=1080,
        theme="Skakmat Epaulette",
        fen="3rkr2/8/8/8/4Q3/8/6PP/6K1 w - - 0 1",
        solution=("e4e6",),
        hint="Dua Benteng Hitam menutup sisi Rajanya sendiri — serang lurus dari e6!",
    ),
    Puzzle(
        puzzle_id="p28",
        title="Hook Mate",
        rating=1150,
        theme="Skakmat Kait (Rook+Knight)",
        fen="7k/6p1/5N2/4R3/8/8/6PP/6K1 w - - 0 1",
        solution=("e5h5",),
        hint="Kuda f6 menutup g8 dan h7, pion g7 menghalangi Rajanya sendiri — geser Benteng ke lajur h!",
    ),
    Puzzle(
        puzzle_id="p29",
        title="Black Royal Fork",
        rating=1220,
        theme="Garpu Raja & Menteri (Hitam)",
        fen="6k1/8/8/8/3n4/8/8/2Q1K3 b - - 0 1",
        solution=("d4c2",),
        hint="Kamu main Hitam! Lompatkan Kuda ke c2 untuk menyerang Raja dan Menteri sekaligus!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p30",
        title="Back-Rank Deflection",
        rating=1380,
        theme="Pengorbanan Menteri (M2)",
        fen="2r3k1/5ppp/8/8/8/8/3Q1PPP/3R2K1 w - - 0 1",
        solution=("d2d8", "c8d8", "d1d8"),
        hint="Korbankan Menteri di d8 supaya Benteng d1 menutup rapat baris belakang!",
    ),
    Puzzle(
        puzzle_id="p31",
        title="Greek Gift Attack",
        rating=1500,
        theme="Pengorbanan Gajah Klasik",
        fen="r1bq1rk1/ppp2ppp/2n5/3p4/3P4/3B1N2/PPP2PPP/R2Q1RK1 w - - 0 1",
        solution=("d3h7", "g8h7", "f3g5"),
        hint="Klasik Greek Gift! Korbankan Gajah di h7 lalu lompatkan Kuda ke g5 dengan skak!",
        must_mate=False,
    ),
    Puzzle(
        puzzle_id="p32",
        title="Arabian Queen Mate",
        rating=1580,
        theme="Skakmat Sudut (M1)",
        fen="5r1k/6pp/5N2/8/8/7Q/6PP/6K1 w - - 0 1",
        solution=("h3h7",),
        hint="Kuda f6 melindungi h7 — Menteri tinggal masuk dan mengunci Raja di h8!",
    ),
    Puzzle(
        puzzle_id="p33",
        title="Lolli's Mate",
        rating=1660,
        theme="Skakmat 1 Langkah (Pion f6)",
        fen="5rk1/5p1p/5PpQ/8/8/8/6PP/6K1 w - - 0 1",
        solution=("h6g7",),
        hint="Pion f6 menjaga g7 sekaligus mengurung Raja — Menteri tinggal masuk g7!",
    ),
    Puzzle(
        puzzle_id="p34",
        title="Black Corridor M2",
        rating=1740,
        theme="Pengorbanan Menteri (Hitam, M2)",
        fen="4r1k1/4qppp/8/8/8/8/5PPP/3R2K1 b - - 0 1",
        solution=("e7e1", "d1e1", "e8e1"),
        hint="Kamu main Hitam! Korbankan Menteri di e1 untuk membuka jalan bagi Benteng e8!",
    ),
    Puzzle(
        puzzle_id="p35",
        title="Rook Sacrifice Fork",
        rating=1880,
        theme="Pengorbanan Benteng + Garpu",
        fen="5r1k/5ppp/7N/8/8/7Q/5PPP/4R1K1 w - - 0 1",
        solution=("e1e8", "f8e8", "h6f7"),
        hint="Tarik Benteng Hitam ke e8, lalu lompatkan Kuda ke f7 untuk garpu mematikan!",
        must_mate=False,
    ),
)

def puzzles_near_rating(rating: int, solved_ids: List[str]) -> List[Puzzle]:
    solved = set(solved_ids)
    unsolved = [p for p in PUZZLES if p.puzzle_id not in solved]
    pool = unsolved if unsolved else list(PUZZLES)
    return sorted(pool, key=lambda p: abs(p.rating - rating))


def daily_puzzle(date_str: str) -> Puzzle:
    h = 0
    for ch in date_str:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return PUZZLES[h % len(PUZZLES)]


def puzzles_for_rush() -> List[Puzzle]:
    return sorted(list(PUZZLES), key=lambda p: p.rating)
