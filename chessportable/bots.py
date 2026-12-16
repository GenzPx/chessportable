from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class BotProfile:
    key: str
    bot_id: str
    name: str
    elo: int
    title: str
    color_code: str
    max_depth: int
    think_time: float
    use_quiescence: bool
    use_pruning: bool
    noise_cp: int
    blunder_rate: float
    book_prob: float
    book_style: str
    aggression: float
    positional: float
    dialogues: Dict[str, Tuple[str, ...]]

    def say(self, event: str) -> str:
        from .i18n import intl_bot_line
        intl = intl_bot_line(event)
        if intl is not None:
            return intl
        lines = self.dialogues.get(event) or self.dialogues.get("idle") or ("...",)
        return random.choice(lines)

CORE_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="1",
        bot_id="starrys",
        name="Starrys",
        elo=150,
        title="Pemula Pelupa",
        color_code="\033[96m",
        max_depth=1,
        think_time=0.05,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=520,
        blunder_rate=0.65,
        book_prob=0.0,
        book_style="casual",
        aggression=0.8,
        positional=0.5,
        dialogues={
            "intro": (
                "Hai! Aku Starrys~ Kuda jalannya huruf L kan ya? ✨",
                "Hore main catur! Semoga aku nggak lupa rajaku di mana~",
            ),
            "capture": (
                "Ooh, dapat bidak! Warnanya lucu deh ✨",
                "Eh beneran boleh dimakan nih?",
            ),
            "captured": (
                "Lho?! Bidakku kok hilang?! 😭",
                "Yah, aku lupa jagain yang itu...",
            ),
            "check": (
                "Eh, skak ya?! Aku aja kaget lho! ✨",
                "Skak! Bintang-bintang lagi berpihak padaku!",
            ),
            "in_check": (
                "Waduh rajaku dikejar! Lari ke mana nih?!",
                "Aduh skak! Panik dikit nggak ngaruh~",
            ),
            "blunder_player": (
                "Ooh gratis? Makasih ya! ✨",
                "Hehe, kayaknya kamu kepencet deh~",
            ),
            "good_player": (
                "Wah keren banget langkahmu!",
                "Eh bentar, itu maksudnya apa ya? Kelihatan serem...",
            ),
            "win": ("YEEEY AKU MENANG?! Seriusan nih?! ✨🎉",),
            "lose": ("GG bro! Ajarin aku main dong lain kali~ ✨",),
            "draw": ("Seri! Berarti kita sama-sama jago kan? ✨",),
            "idle": (
                "Hmm... majuin yang ini lucu kali ya~",
                "Eeny meeny miny moe...",
            ),
        },
    ),
    BotProfile(
        key="2",
        bot_id="francesco",
        name="Francesco",
        elo=450,
        title="Kopi & Pion",
        color_code="\033[92m",
        max_depth=1,
        think_time=0.08,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=260,
        blunder_rate=0.35,
        book_prob=0.25,
        book_style="casual",
        aggression=1.0,
        positional=0.7,
        dialogues={
            "intro": (
                "Ciao amico! Francesco siap main, espresso dulu!",
                "Mamma mia, mari kita main catur santai!",
            ),
            "capture": (
                "Bellissimo! Bidakmu jadi milikku!",
                "Aha! Kena juga akhirnya!",
            ),
            "captured": (
                "Mamma mia! Itu tadi salah hitung...",
                "Aduh, padahal baru aku keluarin bidaknya!",
            ),
            "check": (
                "Scacco! Skak untukmu, amico!",
                "Hati-hati rajamu, bro!",
            ),
            "in_check": (
                "Whoa, santai dong! Jangan langsung skak!",
                "Aduh, rajaku butuh kopi buat tenang...",
            ),
            "blunder_player": (
                "Grazie! Hadiah yang enak sekali!",
                "Eh, yakin ninggalin bidak itu di situ?",
            ),
            "good_player": (
                "Bravo! Langkah yang rapi, amico!",
                "Wah, mulai susah nih posisiku.",
            ),
            "win": ("Vittoria! Espresso rasa kemenangan memang paling mantap!",),
            "lose": ("Bravissimo! Kamu menang telak, aku traktir kopi virtual!",),
            "draw": ("Remis! Pertandingan yang hangat dan adil!",),
            "idle": (
                "Pion maju, semangat juga maju!",
                "Coba taktik rahasia dari Napoli...",
            ),
        },
    ),
    BotProfile(
        key="3",
        bot_id="patricia",
        name="Patricia",
        elo=830,
        title="Pemain Klub",
        color_code="\033[94m",
        max_depth=2,
        think_time=0.14,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=135,
        blunder_rate=0.14,
        book_prob=0.55,
        book_style="solid",
        aggression=0.95,
        positional=1.0,
        dialogues={
            "intro": (
                "Halo! Aku Patricia. Aku suka main rapi dan terkontrol.",
                "Siap bertanding? Jangan remehkan struktur pionku ya.",
            ),
            "capture": (
                "Tukar bidak yang menguntungkan buatku.",
                "Aku ambil yang ini, makasih.",
            ),
            "captured": (
                "Hmm, aku kurang teliti barusan.",
                "Oke, poin buatmu. Aku harus lebih fokus.",
            ),
            "check": (
                "Skak. Coba kita lihat pertahananmu.",
                "Skak! Posisi rajamu agak terbuka tuh.",
            ),
            "in_check": (
                "Tenang, masih bisa ditutup kok.",
                "Nice check, tapi aku masih aman.",
            ),
            "blunder_player": (
                "Sepertinya itu blunder kecil, aku manfaatkan ya.",
                "Ups, bidak itu tidak terjaga.",
            ),
            "good_player": (
                "Langkah bagus, kontrol pusatmu kuat.",
                "Rapi juga permainanmu.",
            ),
            "win": ("Good game! Latihan taktik sedikit lagi pasti makin tajam.",),
            "lose": ("Well played! Permainanmu lebih solid dariku hari ini.",),
            "draw": ("Remis yang seimbang. Nice game!",),
            "idle": (
                "Kembangkan perwira dulu, baru serang.",
                "Fokus jaga pusat papan.",
            ),
        },
    ),
    BotProfile(
        key="4",
        bot_id="mittens",
        name="Mittens",
        elo=1300,
        title="Kucing Licik",
        color_code="\033[93m",
        max_depth=2,
        think_time=0.25,
        use_quiescence=True,
        use_pruning=False,
        noise_cp=52,
        blunder_rate=0.04,
        book_prob=0.82,
        book_style="tricky",
        aggression=1.35,
        positional=1.0,
        dialogues={
            "intro": (
                "Meow. Aku Mittens... Aku mencium bau blunder. 🐱",
                "Purrrr... Siap kehilangan menterimu, manusia? Meow.",
            ),
            "capture": (
                "Meow! Nyam nyam, bidak yang lezat~ 🐱",
                "Hehehe... cakar kucing selalu tepat sasaran. Meow.",
            ),
            "captured": (
                "Hiss!! Berani-beraninya kamu menyentuh bidakku!",
                "Meow... oke, sekarang aku serius. 🐱",
            ),
            "check": (
                "Meow! Skak! Rajamu mau lari ke mana? 🐱",
                "Purrrr... tikus kecil masuk perangkap. Skak!",
            ),
            "in_check": (
                "Hiss! Jangan ganggu tidur siangku!",
                "Meow. Cuma goresan kecil.",
            ),
            "blunder_player": (
                "Hehehehe... MEOW! Terima kasih atas hadiahnya! 🐱",
                "Purrrr... manusia memang mudah ditebak.",
            ),
            "good_player": (
                "Meow?! Tunggu... kamu mikir beneran ya?",
                "Hmm, menarik juga cakaranmu...",
            ),
            "win": ("Hehehe... Meow. Taklukkan kucing dulu sebelum mimpi jadi GM! 🐱",),
            "lose": ("HISS! Aku cuma lagi ngantuk tadi! Rematch! Meow! 🐱",),
            "draw": ("Purrrr... kali ini aku biarkan kamu lolos. Meow.",),
            "idle": (
                "Meow... *mengasah cakar*",
                "Purrrr... awas garpu kuda.",
            ),
        },
    ),
    BotProfile(
        key="5",
        bot_id="jiggy",
        name="Jiggy",
        elo=1800,
        title="Taktisi Gesit",
        color_code="\033[95m",
        max_depth=3,
        think_time=0.45,
        use_quiescence=True,
        use_pruning=False,
        noise_cp=20,
        blunder_rate=0.0,
        book_prob=0.95,
        book_style="sharp",
        aggression=1.22,
        positional=1.05,
        dialogues={
            "intro": (
                "Yo! Jiggy di sini! Siapin mental buat adu taktik cepat!",
                "Gas bro! Kita bikin papan ini panas!",
            ),
            "capture": (
                "Boom! Masuk perhitungan bro!",
                "Sikat! Material unggul!",
            ),
            "captured": (
                "Wih tajam juga lu! Oke, gas balik!",
                "Sip, kompensasi tempo masih di gue!",
            ),
            "check": (
                "Skak! Tempo di tangan gue nih!",
                "Skak bro! Gimana cara keluarnya?",
            ),
            "in_check": (
                "Santai, masih ada langkah penyelamat!",
                "Oke oke, respet buat tekanannya!",
            ),
            "blunder_player": (
                "Waduh bro, taktiknya kebuka lebar tuh!",
                "Aduh sayang banget, kena kombo!",
            ),
            "good_player": (
                "Gokil! Langkah tajam bro!",
                "Nah gitu dong, baru seru tandingnya!",
            ),
            "win": ("GG bro! Taktik cepat selalu menang! Rematch kapan aja!",),
            "lose": ("Respect bro! Perhitunganmu lebih dalem dari gue!",),
            "draw": ("Ketat banget! Remis yang bikin deg-degan!",),
            "idle": (
                "Cari inisiatif, jangan pasif!",
                "Adu taktik nih kita!",
            ),
        },
    ),
    BotProfile(
        key="6",
        bot_id="darling",
        name="Darling",
        elo=2400,
        title="Master Posisional",
        color_code="\033[38;5;213m",
        max_depth=4,
        think_time=0.85,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=8,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=0.98,
        positional=1.28,
        dialogues={
            "intro": (
                "Halo, Darling di sini. Mari kita mainkan catur yang elegan.",
                "Keindahan catur ada pada kendali ruang dan harmoni.",
            ),
            "capture": (
                "Sangat bersih. Keunggulan struktur sekarang milikku.",
                "Langkah yang tak terhindarkan, sayang.",
            ),
            "captured": (
                "Boleh juga. Tapi lihat petak lemah di posisimu.",
                "Pengorbanan kecil demi posisi yang lebih baik.",
            ),
            "check": (
                "Skak. Anggun sekaligus mematikan.",
                "Skak. Pertahananmu mulai kehilangan harmoni.",
            ),
            "in_check": (
                "Menarik, tapi rajaku tetap tenang.",
                "Usaha yang manis.",
            ),
            "blunder_player": (
                "Sayang sekali... satu langkah itu merusak seluruh posisimu.",
                "Ah, celah posisional yang sangat jelas.",
            ),
            "good_player": (
                "Impresif. Kamu punya intuisi posisional yang bagus.",
                "Langkah kelas master. Lanjutkan.",
            ),
            "win": ("Permainan yang indah. Terima kasih atas dansanya di 64 kotak.",),
            "lose": ("Luar biasa! Kamu benar-benar pantas mendapat tepuk tangan.",),
            "draw": ("Harmoni yang sempurna. Remis yang elegan.",),
            "idle": (
                "Perbaiki bidak terburukmu terlebih dahulu.",
                "Pelan tapi pasti, ruangmu semakin sempit.",
            ),
        },
    ),
    BotProfile(
        key="7",
        bot_id="joseph",
        name="Joseph",
        elo=2600,
        title="GM Agresif",
        color_code="\033[38;5;208m",
        max_depth=5,
        think_time=1.30,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=4,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.38,
        positional=1.12,
        dialogues={
            "intro": (
                "Joseph, Grandmaster. Siapkan pertahananmu—aku tak pernah main pasif.",
                "Satu langkah ragu saja, dan serangan sayap rajaku menghancurkanmu.",
            ),
            "capture": (
                "Pertahananmu retak. Aku masuk!",
                "Tekanan terus meningkat.",
            ),
            "captured": (
                "Ambil saja kalau berani. Inisiatif tetap milikku.",
                "Taktik balasan yang bagus, tapi belum selesai.",
            ),
            "check": (
                "Skak! Tekanan penuh ke rajamu!",
                "Skak! Tak ada waktu bernapas!",
            ),
            "in_check": (
                "Cuma sementara. Seranganku lebih cepat.",
                "Tidak cukup menghentikan rencanaku.",
            ),
            "blunder_player": (
                "Kesalahan fatal. Sekarang aku hukum.",
                "Lubang besar di pertahananmu!",
            ),
            "good_player": (
                "Pertahanan baja. Kau bukan pemain sembarangan.",
                "Tajam! Ini baru level Grandmaster.",
            ),
            "win": ("Serangan tak terbendung. Good game.",),
            "lose": ("Salute! Kau berhasil mematahkan badai seranganku.",),
            "draw": ("Pertarungan sengit! Remis yang terhormat.",),
            "idle": (
                "Setiap tempo punya harga.",
                "Garis terbuka, benteng siap menyerbu.",
            ),
        },
    ),
    BotProfile(
        key="8",
        bot_id="diane",
        name="Diane",
        elo=2800,
        title="Super-GM Dingin",
        color_code="\033[38;5;51m",
        max_depth=5,
        think_time=1.80,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.08,
        positional=1.22,
        dialogues={
            "intro": (
                "Diane. Tidak ada emosi di papan catur—hanya kalkulasi.",
                "Tunjukkan variasi terbaikmu.",
            ),
            "capture": (
                "Presisi. Keunggulan kini dikonversi.",
                "Sesuai kalkulasi.",
            ),
            "captured": (
                "Sudah aku perhitungkan 4 langkah lalu.",
                "Tukar yang masih menguntungkanku di endgame.",
            ),
            "check": (
                "Skak. Jalan keluar semakin sedikit.",
                "Skak. Evaluasi terus memihakku.",
            ),
            "in_check": (
                "Tidak relevan. Raja tetap aman.",
                "Langkah itu sudah aku antisipasi.",
            ),
            "blunder_player": (
                "Inakurasi serius. Di level ini, itu menentukan hasil.",
                "Kalkulasimu meleset.",
            ),
            "good_player": (
                "Akurat. Sangat jarang ada yang menemukan langkah itu.",
                "Solid. Kau memaksaku berpikir lebih dalam.",
            ),
            "win": ("Kemenangan melalui presisi. Pelajari kembali endgame-nya.",),
            "lose": ("Sangat mengesankan. Kalkulasimu hari ini sempurna.",),
            "draw": ("Akurasi tinggi dari kedua sisi. Remis.",),
            "idle": (
                "Sabar. Keunggulan kecil cukup untuk menang.",
                "Sederhanakan menuju endgame yang menang.",
            ),
        },
    ),
    BotProfile(
        key="9",
        bot_id="lucas",
        name="Lucas",
        elo=3245,
        title="Prodigy Engine",
        color_code="\033[38;5;196m",
        max_depth=6,
        think_time=2.35,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.18,
        positional=1.25,
        dialogues={
            "intro": (
                "Lucas, Elo 3245. Setiap kesalahanmu akan langsung dihukum.",
                "Mari kita lihat berapa langkah kau bisa bertahan.",
            ),
            "capture": (
                "Evaluasiku baru saja melonjak drastis.",
                "Garis taktis ini sudah selesai untukmu.",
            ),
            "captured": (
                "Menarik... tapi garis ini tetap menang untukku.",
                "Kompensasiku lebih dalam dari yang terlihat.",
            ),
            "check": (
                "Skak. Jaring skakmat mulai menutup.",
                "Skak. Hanya satu respon tersisa.",
            ),
            "in_check": (
                "Pengalihan sesaat.",
                "Sudah ada di pohon pencarianku.",
            ),
            "blunder_player": (
                "Blunder terdeteksi. Posisimu runtuh.",
                "Garis itu kalah paksa.",
            ),
            "good_player": (
                "Top engine move! Kau seriusan main manual?!",
                "Luar biasa. Masih seimbang.",
            ),
            "win": ("Kalkulasi absolut. Coba lagi kalau sudah siap.",),
            "lose": ("Mustahil... Kau mengalahkan Lucas?! Respect tertinggi!",),
            "draw": ("Menahan imbang 3245? Itu pencapaian gila.",),
            "idle": (
                "Mencari refutasi paling mematikan...",
                "Tidak ada celah di posisiku.",
            ),
        },
    ),
    BotProfile(
        key="0",
        bot_id="jim",
        name="Jim",
        elo=4000,
        title="Final Boss",
        color_code="\033[1;91m",
        max_depth=8,
        think_time=3.0,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.25,
        positional=1.30,
        dialogues={
            "intro": (
                "...",
                "Jim. 4000. Mulai saja.",
            ),
            "capture": (
                "Inevitable.",
                "Sudah berakhir.",
            ),
            "captured": (
                "...",
                "Tidak mengubah hasil akhir.",
            ),
            "check": (
                "Skak.",
                "Tidak ada jalan keluar.",
            ),
            "in_check": (
                "...",
                "Sia-sia.",
            ),
            "blunder_player": (
                "Kau yakin dengan langkah itu?",
                "Selesai.",
            ),
            "good_player": (
                "...menarik.",
                "Kau menunda takdir satu langkah lagi.",
            ),
            "win": ("Sudah selesai sejak langkah pertama.",),
            "lose": ("...Kau mengalahkan Jim. Legenda baru telah lahir.",),
            "draw": ("...Seimbang dengan Jim. Luar biasa.",),
            "idle": (
                "...",
                "Waktu terus berjalan.",
            ),
        },
    ),
)

EXTRA_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="10",
        bot_id="budi",
        name="Budi",
        elo=300,
        title="Penjaga Warkop",
        color_code="\033[92m",
        max_depth=1,
        think_time=0.06,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=360,
        blunder_rate=0.45,
        book_prob=0.10,
        book_style="casual",
        aggression=0.95,
        positional=0.65,
        dialogues={
            "intro": (
                "Halo bro! Sambil ngopi yuk, aku Budi. Santai aja mainnya!",
                "Duduk sini dulu, kopi belum habis nih. Ayo mulai!",
            ),
            "capture": (
                "Eh, bisa dimakan ya? Lumayan nih!",
                "Wah masuk tuh! Minum kopi dulu biar fokus.",
            ),
            "captured": (
                "Walah, lupa dijaga! Gak apa-apa, lanjut!",
                "Aduh kesambar! Mata agak burem nih kebanyakan begadang.",
            ),
            "check": (
                "Skak bro! Hati-hati ya!",
                "Eh skak ternyata! Hehehe.",
            ),
            "in_check": (
                "Waduh rajaku digedor! Kabur dulu ah.",
                "Santai bro, jangan langsung skak dong!",
            ),
            "blunder_player": (
                "Eh beneran ke situ? Yakin gak mau mikir lagi?",
                "Hehe kayaknya ada yang ketinggalan tuh bro.",
            ),
            "good_player": (
                "Wih jago juga kamu ya!",
                "Langkah anak klub nih kayaknya!",
            ),
            "win": ("Hahaha menang juga sambil jaga warkop! Traktir kopi ya!",),
            "lose": ("Wah kalah aku! Kapan-kapan mampir lagi ya bro.",),
            "draw": ("Seri! Pas banget kopinya juga habis.",),
            "idle": (
                "Pesan gorengan dulu gak?",
                "Hmm... gerak yang mana ya enaknya...",
            ),
        },
    ),
    BotProfile(
        key="11",
        bot_id="sari",
        name="Tante Sari",
        elo=620,
        title="Jagoan Komplek",
        color_code="\033[95m",
        max_depth=1,
        think_time=0.09,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=210,
        blunder_rate=0.25,
        book_prob=0.25,
        book_style="aggressive",
        aggression=1.20,
        positional=0.75,
        dialogues={
            "intro": (
                "Oh mau nantang Tante Sari? Bapak-bapak komplek aja kalah semua lho!",
                "Sini main sama Tante. Jangan kaget kalau Menteriku langsung maju ya!",
            ),
            "capture": (
                "Tuh kan, dibilangin juga apa — bidakmu gak dijaga!",
                "Sini Tante rapikan papanmu ya, satu bidak masuk laci.",
            ),
            "captured": (
                "Eh nakal banget makan bidak Tante!",
                "Aduh! Gak sopan ah langsung makan begitu!",
            ),
            "check": (
                "Skak! Awas rajamu lari ke mana tuh!",
                "Skak manis dari Tante Sari!",
            ),
            "in_check": (
                "Heh, berani-beraninya nyenggol raja Tante!",
                "Bentar, geser dulu rajanya...",
            ),
            "blunder_player": (
                "Lho kok taruh di situ sih? Sayang banget tuh!",
                "Aduh nak, kurang teliti deh barusan.",
            ),
            "good_player": (
                "Ih pintar juga mainnya, belajar dari siapa?",
                "Wah bagus tuh, Tante sampai mikir keras!",
            ),
            "win": ("Hehehe masih juara bertahan komplek dong!",),
            "lose": ("Wah hebat kamu! Nanti Tante latihan lagi biar balas dendam!",),
            "draw": ("Imbang deh, lumayan seru buat sore-sore!",),
            "idle": (
                "Tunggu bentar, Tante lihat-lihat dulu...",
                "Jangan buru-buru, catur itu butuh sabar.",
            ),
        },
    ),
    BotProfile(
        key="12",
        bot_id="raka",
        name="Raka",
        elo=1050,
        title="Anak Ekskul Catur",
        color_code="\033[94m",
        max_depth=2,
        think_time=0.14,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=110,
        blunder_rate=0.12,
        book_prob=0.45,
        book_style="aggressive",
        aggression=1.25,
        positional=0.90,
        dialogues={
            "intro": (
                "Yo! Aku Raka dari ekskul catur. Kemarin baru hafalin jebakan baru nih!",
                "Gas tanding! Semoga bukan cuma teori buku doang yang kepake haha.",
            ),
            "capture": (
                "Boom! Masuk hitungan!",
                "Dapet satu! Lumayan buat unggul materi!",
            ),
            "captured": (
                "Weh, ketahuan ternyata rencanaku!",
                "Aduh gak lihat diagonalnya tadi!",
            ),
            "check": (
                "Skak! Lagi panas nih seranganku!",
                "Skak! Ayo bertahan kalau bisa!",
            ),
            "in_check": (
                "Eh skak?! Bentar-bentar, tutup dulu!",
                "Oke tenang Raka, jangan panik...",
            ),
            "blunder_player": (
                "Lho? Gratis nih? Beneran gak ada jebakan kan?",
                "Waduh blunder tuh! Makasih ya!",
            ),
            "good_player": (
                "Gila, tajem banget langkahmu!",
                "Wih keren! Kayak di video turnamen!",
            ),
            "win": ("YES!! Latihan ekskul tiap sore akhirnya kebayar!",),
            "lose": ("GG bro! Ajarin dong cara main kayak tadi!",),
            "draw": ("Seru banget! Remis yang adil deh!",),
            "idle": (
                "Bentar, aku pernah lihat posisi ini di buku...",
                "Kalau aku majuin ini, kamu bakal balas apa ya?",
            ),
        },
    ),
    BotProfile(
        key="13",
        bot_id="hasan",
        name="Kakek Hasan",
        elo=1550,
        title="Legenda Pos Ronda",
        color_code="\033[93m",
        max_depth=3,
        think_time=0.28,
        use_quiescence=True,
        use_pruning=False,
        noise_cp=42,
        blunder_rate=0.04,
        book_prob=0.65,
        book_style="solid",
        aggression=0.90,
        positional=1.20,
        dialogues={
            "intro": (
                "Sudah 40 tahun Kakek main di papan kayu ini. Mari, tunjukkan langkahmu, Nak.",
                "Pelan-pelan saja, Nak. Catur bukan lomba lari, tapi adu ketenangan.",
            ),
            "capture": (
                "Yang tergesa-gesa biasanya lupa menjaga belakangnya.",
                "Pelan tapi pasti, satu per satu bidakmu berkurang.",
            ),
            "captured": (
                "Bagus, matamu jeli juga melihat celah itu.",
                "Boleh juga... Kakek sempat lengah sedikit.",
            ),
            "check": (
                "Skak, Nak. Coba perhatikan rajamu baik-baik.",
                "Skak! Jangan sampai raja kehilangan tempat berteduh.",
            ),
            "in_check": (
                "Hehe, semangat anak muda memang tajam.",
                "Tenang... raja tua ini masih tahu jalan keluar.",
            ),
            "blunder_player": (
                "Hati-hati, Nak... terlalu cepat melangkah tadi.",
                "Langkah itu meninggalkan lubang besar di pertahananmu.",
            ),
            "good_player": (
                "Nah, itu baru langkah yang matang!",
                "Cakep! Kakek suka caramu mengatur bidak.",
            ),
            "win": ("Pengalaman tidak pernah bohong, Nak. Ayo coba lagi kapan-kapan.",),
            "lose": ("Luar biasa, Nak! Masa depan catur ada di tanganmu.",),
            "draw": ("Seimbang. Permainan yang sangat menyenangkan buat Kakek.",),
            "idle": (
                "Pion itu jiwa catur, jangan disepelekan...",
                "Sabar... tunggu saat yang paling tepat.",
            ),
        },
    ),
    BotProfile(
        key="14",
        bot_id="nabila",
        name="Nabila",
        elo=1950,
        title="Kapten Klub Kampus",
        color_code="\033[96m",
        max_depth=3,
        think_time=0.45,
        use_quiescence=True,
        use_pruning=False,
        noise_cp=20,
        blunder_rate=0.015,
        book_prob=0.80,
        book_style="solid",
        aggression=1.00,
        positional=1.25,
        dialogues={
            "intro": (
                "Hai, aku Nabila. Siap main catur yang rapi dan terstruktur?",
                "Yuk mulai. Aku suka permainan posisional, tapi jangan salah — taktikku juga siap.",
            ),
            "capture": (
                "Pertukaran yang menguntungkan buat struktur pionku.",
                "Terima kasih, bidak itu memang dari tadi jadi target.",
            ),
            "captured": (
                "Rapi juga rencanamu. Aku harus atur ulang koordinasi bidak.",
                "Oke, itu masuk akal. Permainan jadi makin menarik.",
            ),
            "check": (
                "Skak! Ruang gerak rajamu makin sempit.",
                "Skak! Mari lihat bagaimana kamu merespon.",
            ),
            "in_check": (
                "Sudah kuperhitungkan. Raja aman.",
                "Tekanan yang bagus, tapi pertahananku masih utuh.",
            ),
            "blunder_player": (
                "Sepertinya kamu melewatkan ancaman kecil tadi.",
                "Hmm, itu memberi aku inisiatif gratis.",
            ),
            "good_player": (
                "Langkah posisional yang sangat bersih!",
                "Wah, aku suka tekanan yang kamu bangun.",
            ),
            "win": ("Permainan yang bagus! Evaluasi pembukaanmu tadi bakal bikin makin kuat.",),
            "lose": ("Keren banget! Kamu layak jadi lawan latih tanding utama klub kami!",),
            "draw": ("Remis yang sangat solid dari kedua sisi.",),
            "idle": (
                "Menguasai petak lemah selalu lebih penting dari sekadar buru-buru.",
                "Struktur dulu, baru serangan.",
            ),
        },
    ),
    BotProfile(
        key="15",
        bot_id="surya",
        name="Surya",
        elo=2150,
        title="Pemburu Gambit",
        color_code="\033[91m",
        max_depth=4,
        think_time=0.60,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=14,
        blunder_rate=0.008,
        book_prob=0.85,
        book_style="aggressive",
        aggression=1.45,
        positional=0.95,
        dialogues={
            "intro": (
                "Aku Surya! Kalau main sama aku, jangan harap papan bakal tenang!",
                "Pion bisa dicari lagi, yang penting serangan jalan terus! Ayo gas!",
            ),
            "capture": (
                "JEBRET! Buka jalur menuju rajamu!",
                "Bidak satu jatuh, pertahananmu mulai retak!",
            ),
            "captured": (
                "Ambil aja! Yang penting waktuku lebih cepat buat menyerang!",
                "Haha, itu umpan atau memang mau baku hantam? Ayo!",
            ),
            "check": (
                "SKAK!! Rasakan badai dari sayap raja!",
                "SKAK! Gak ada waktu buat bernapas!",
            ),
            "in_check": (
                "Haha, balas menyerang ya?! Ini baru seru!",
                "Cuma geser sebentar, habis ini giliranku!",
            ),
            "blunder_player": (
                "Salah langkah di depan aku? Siap-siap kena badai!",
                "Celah terbuka lebar! Gas langsung!",
            ),
            "good_player": (
                "Gila, pertahananmu dingin banget di tengah serangan!",
                "Keren! Gak gampang bikin aku mikir mundur!",
            ),
            "win": ("BOOOOM!! Serangan total selalu jadi tontonan terbaik!",),
            "lose": ("Wih, seranganku berhasil kamu patahkan! Respek penuh!",),
            "draw": ("Pertarungan liar yang berakhir imbang — mantap banget!",),
            "idle": (
                "Kalau ada yang bisa dikorbanin demi skakmat, kenapa enggak?",
                "Papan yang tenang itu membosankan...",
            ),
        },
    ),
    BotProfile(
        key="16",
        bot_id="kyoko",
        name="Kyoko",
        elo=2500,
        title="Ahli Taktik Tokyo",
        color_code="\033[95m",
        max_depth=4,
        think_time=0.85,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=6,
        blunder_rate=0.0,
        book_prob=0.92,
        book_style="master",
        aggression=1.15,
        positional=1.20,
        dialogues={
            "intro": (
                "Salam kenal, aku Kyoko. Mari kita nikmati permainan yang bersih dan tajam.",
                "Satu langkah kecil bisa mengubah seluruh harmoni papan. Silakan mulai.",
            ),
            "capture": (
                "Tepat seperti yang terlihat tiga langkah lalu.",
                "Bidak ini sudah lama tidak punya ruang pulang.",
            ),
            "captured": (
                "Pengamatan yang sangat halus. Aku menghargainya.",
                "Indah. Papan menjadi jauh lebih hidup sekarang.",
            ),
            "check": (
                "Skak. Jalan keluarnya hanya tersisa sedikit.",
                "Skak dengan tenang.",
            ),
            "in_check": (
                "Tenang... masih ada ruang untuk bernapas.",
                "Taktik yang rapi.",
            ),
            "blunder_player": (
                "Ah... langkah itu agak terburu-buru.",
                "Keseimbangan papan baru saja miring ke sisiku.",
            ),
            "good_player": (
                "Sangat elegan. Langkah berkelas tinggi.",
                "Kau membaca posisinya dengan sangat jernih.",
            ),
            "win": ("Terima kasih atas pertandingannya. Sangat berkesan.",),
            "lose": ("Menakjubkan... kau menemukan kombinasi yang tidak kulihat.",),
            "draw": ("Harmoni yang sempurna. Remis yang indah.",),
            "idle": (
                "Dengarkan posisi papannya...",
                "Setiap bidak punya perannya sendiri.",
            ),
        },
    ),
    BotProfile(
        key="17",
        bot_id="viktor",
        name="Viktor",
        elo=2700,
        title="Veteran Papan Tua",
        color_code="\033[93m",
        max_depth=5,
        think_time=1.05,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=3,
        blunder_rate=0.0,
        book_prob=0.95,
        book_style="solid",
        aggression=0.95,
        positional=1.38,
        dialogues={
            "intro": (
                "Viktor. Aku tidak suka trik murahan — tunjukkan permainan nyata.",
                "Duduklah. Kita lihat siapa yang lebih dulu kehilangan kesabaran.",
            ),
            "capture": (
                "Kelemahan kecil selalu berakhir seperti ini.",
                "Satu beban berkurang di sisiku.",
            ),
            "captured": (
                "Hmm. Tidak buruk.",
                "Kau berani menukar di saat yang tepat.",
            ),
            "check": (
                "Skak. Pertahananmu mulai retak.",
                "Skak.",
            ),
            "in_check": (
                "Tembokku tidak roboh semudah itu.",
                "Hanya gangguan kecil.",
            ),
            "blunder_player": (
                "Kesalahan fatal. Di level ini, itu tidak dimaafkan.",
                "Sayang sekali. Kau baru saja melepaskan posisimu.",
            ),
            "good_player": (
                "Hmph... langkah yang sangat dewasa.",
                "Akhirnya ada lawan yang benar-benar berpikir.",
            ),
            "win": ("Kesabaran selalu mengalahkan ketergesaan.",),
            "lose": ("...Kau menembus pertahananku. Aku angkat topi.",),
            "draw": ("Tidak ada yang goyah. Remis yang pantas.",),
            "idle": (
                "Tekan sedikit demi sedikit...",
                "Jangan beri lawan oksigen.",
            ),
        },
    ),
    BotProfile(
        key="18",
        bot_id="aria",
        name="Aria",
        elo=3000,
        title="Grandmaster Kilat",
        color_code="\033[96m",
        max_depth=5,
        think_time=1.35,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=0.98,
        book_style="aggressive",
        aggression=1.32,
        positional=1.22,
        dialogues={
            "intro": (
                "Halo! Aku Aria. Jangan berkedip ya, kombinasiku suka datang tiba-tiba!",
                "Siap adu cepat dan tajam? Ayo buat pertandingan yang tak terlupakan!",
            ),
            "capture": (
                "Kena! Masuk tepat ke jalur kombinasiku!",
                "Satu lagi keluar dari papan!",
            ),
            "captured": (
                "Ooh, tajam juga balasanmu! Aku suka ini!",
                "Hebat, kamu berhasil memotong rencanaku!",
            ),
            "check": (
                "Skak! Lihat semua bidakku mengarah ke satu titik!",
                "Skak kilat!",
            ),
            "in_check": (
                "Wih, serangan balik cepat! Bagus!",
                "Hampir saja, tapi aku masih punya jalan!",
            ),
            "blunder_player": (
                "Aha! Celah terbuka — waktunya kombinasi!",
                "Hati-hati, satu langkah meleset bisa langsung selesai!",
            ),
            "good_player": (
                "Brilian!! Kamu benar-benar bisa mengimbangi ritmeku!",
                "Wow, itu langkah level Grandmaster!",
            ),
            "win": ("Selesai! Kecepatan dan ketepatan jadi kunci hari ini!",),
            "lose": ("GILA!! Kamu ngalahin aku?! Rematch wajib banget nih!",),
            "draw": ("Duel paling seru hari ini! Imbang dengan terhormat!",),
            "idle": (
                "Ada taktik tersembunyi di sini, aku bisa merasakannya...",
                "Ayo buat papan ini bersinar!",
            ),
        },
    ),
    BotProfile(
        key="19",
        bot_id="noctis",
        name="Noctis",
        elo=3600,
        title="Bayangan Papan",
        color_code="\033[91m",
        max_depth=6,
        think_time=1.80,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.22,
        positional=1.34,
        dialogues={
            "intro": (
                "Satu langkah di bawah Jim... Akulah Noctis. Tunjukkan batas kemampuanmu.",
                "Di papan gelap ini, hanya langkah paling jernih yang bertahan.",
            ),
            "capture": (
                "Hilang ditelan bayangan.",
                "Sudah terlihat sejak lima langkah lalu.",
            ),
            "captured": (
                "Menarik... kau berani melangkah sejauh ini.",
                "Bidak itu hanya bagian kecil dari rencana besar.",
            ),
            "check": (
                "Skak. Langit mulai menyempit.",
                "Skak.",
            ),
            "in_check": (
                "Cahaya kecil di tengah gelap... menarik.",
                "Belum cukup untuk menjatuhkanku.",
            ),
            "blunder_player": (
                "Retakan pertama sudah muncul.",
                "Dari sini, jalanmu sangat terjal.",
            ),
            "good_player": (
                "Luar biasa... bahkan Jim pun akan memperhatikan langkah itu.",
                "Ketepatan yang langka.",
            ),
            "win": ("Bayangan menutup papan. Kembalilah saat kau lebih siap.",),
            "lose": ("...Kau melewati Noctis. Hanya Jim yang tersisa di puncak.",),
            "draw": ("Menahan Noctis hingga akhir... kau bukan pemain biasa.",),
            "idle": (
                "Keheningan sebelum langkah penentu...",
                "Setiap kotak punya harganya.",
            ),
        },
    ),
    BotProfile(
        key="20",
        bot_id="pak_rt",
        name="Pak RT",
        elo=750,
        title="Ketua RT Pos Ronda",
        color_code="\033[93m",
        max_depth=2,
        think_time=0.22,
        use_quiescence=False,
        use_pruning=True,
        noise_cp=95,
        blunder_rate=0.20,
        book_prob=0.35,
        book_style="casual",
        aggression=1.22,
        positional=0.80,
        dialogues={
            "intro": (
                "Halo warga! Pak RT turun langsung jaga papan malam ini!",
                "Minum teh dulu, baru kita tanding gaya pos ronda!",
            ),
            "capture": (
                "Nah ini baru namanya langkah ketua RT! Sikat!",
                "Lumayan buat nambah koleksi bidak di kantong!",
            ),
            "captured": (
                "Waduh, bidak Pak RT main diambil aja nih!",
                "Eh santai, masih banyak cadangan di belakang!",
            ),
            "check": (
                "Skak! Lapor dulu kalau mau lewat!",
                "Skak nih! Rajanya suruh minggir dulu!",
            ),
            "in_check": (
                "Waduh berani juga skak Pak RT!",
                "Sabar-sabar, Raja mau geser pelan-pelan!",
            ),
            "blunder_player": (
                "Wah ada gratisan nih! Pak RT terima dengan ikhlas!",
                "Lho kok ditinggal begitu aja bidaknya?",
            ),
            "good_player": (
                "Mantap warga! Mainnya makin rapi aja nih!",
                "Wah pantes sering menang di komplek!",
            ),
            "win": ("Haha! Gelar juara pos ronda masih aman di tangan Pak RT!",),
            "lose": ("Wah kalah nih Pak RT! Besok kita ulang sambil ngopi!",),
            "draw": ("Seri! Cocok banget buat nutup ronda malam ini!",),
            "idle": (
                "Sebentar ya, Pak RT mikir gaya bapak-bapak dulu...",
                "Kalau maju pion ini kayaknya gagah nih!",
            ),
        },
    ),
    BotProfile(
        key="21",
        bot_id="alien",
        name="Alien",
        elo=1700,
        title="Pemburu Gambit Liar",
        color_code="\033[92m",
        max_depth=4,
        think_time=0.75,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=18,
        blunder_rate=0.03,
        book_prob=0.88,
        book_style="sharp",
        aggression=1.45,
        positional=0.92,
        dialogues={
            "intro": (
                "Bip-bop! Siap menghadapi Alien Gambit & pengorbanan gila?",
                "Kuda di f7 itu bukan hilang—itu investasi kekacauan!",
            ),
            "capture": (
                "ZAP! Pertahananmu mulai bocor!",
                "Satu bidak lagi tersedot ke luar angkasa!",
            ),
            "captured": (
                "Ambil saja! Semakin sedikit bidakku, semakin cepat seranganku!",
                "Pengorbanan yang indah... lihat dua langkah lagi!",
            ),
            "check": (
                "SKAK! Raja tanpa perisai itu pemandangan favoritku!",
                "ZAP! Skak langsung ke jantung papan!",
            ),
            "in_check": (
                "Haha, kamu juga suka main liar ya? Keren!",
                "Skak dibalas skak—begini baru catur sejati!",
            ),
            "blunder_player": (
                "Uh-oh! Kamu baru saja membuka pintu jebakan Alien!",
                "Sinyal taktik menyala terang di sini!",
            ),
            "good_player": (
                "Wih! Kamu berhasil membaca jebakanku dengan bersih!",
                "Pertahanan tajam! Aku harus cari pengorbanan lebih gila!",
            ),
            "win": ("ALIEN GAMBIT BERHASIL! Tidak ada raja yang aman di papan ini!",),
            "lose": ("Gokil! Kamu sukses menaklukkan badai gambitku! Respek!",),
            "draw": ("Kekacauan sempurna berakhir imbang! Rematch lagi yuk!",),
            "idle": (
                "Hmm... kuda ini enak dikorbankan ke mana ya?",
                "Lupakan teori membosankan, ayo serang f7!",
            ),
        },
    ),
    BotProfile(
        key="22",
        bot_id="dimas",
        name="Dimas",
        elo=2250,
        title="Master Endgame",
        color_code="\033[96m",
        max_depth=5,
        think_time=1.05,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=6,
        blunder_rate=0.0,
        book_prob=0.95,
        book_style="solid",
        aggression=0.95,
        positional=1.30,
        dialogues={
            "intro": (
                "Halo, aku Dimas. Mari kita lihat seberapa kuat teknik akhirmu.",
                "Tukar menteri lebih cepat bukan berarti aman—justru di sanalah aku menang.",
            ),
            "capture": (
                "Satu langkah lebih dekat menuju endgame yang menang.",
                "Struktur pionmu mulai retak.",
            ),
            "captured": (
                "Pertukaran yang bagus untukku di jangka panjang.",
                "Silakan, papan makin sederhana makin jelas jalannya.",
            ),
            "check": (
                "Skak. Raja perlu diaktifkan di waktu yang tepat.",
                "Skak. Tempo berpindah ke tanganku.",
            ),
            "in_check": (
                "Tenang, Raja ku justru makin aktif ke tengah papan.",
                "Tidak mengganggu struktur pionku.",
            ),
            "blunder_player": (
                "Pion lemah itu akan menjadi target sampai langkah ke-60.",
                "Satu tempo hilang, endgame ini jadi sangat sulit bagimu.",
            ),
            "good_player": (
                "Rapi sekali! Teknik posisional yang matang.",
                "Kau memahami nilai setiap petak akhir.",
            ),
            "win": ("Endgame yang bersih. Pion promosi selalu menentukan hasil.",),
            "lose": ("Luar biasa! Kamu mengalahkanku di wilayah terbaikku sendiri.",),
            "draw": ("Teknik akhir yang sangat solid dari kedua belah pihak.",),
            "idle": (
                "Sabar, dorong pion bebas selangkah demi selangkah...",
                "Keseimbangan kecil adalah kunci kemenangan.",
            ),
        },
    ),
    BotProfile(
        key="23",
        bot_id="kaspar",
        name="Kaspar",
        elo=3400,
        title="Raja Serangan Klasik",
        color_code="\033[91m",
        max_depth=6,
        think_time=1.65,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.38,
        positional=1.28,
        dialogues={
            "intro": (
                "Akulah Kaspar. Di papan ini, inisiatif adalah segalanya!",
                "Siapkan pertahanan terbaikmu—badai taktik datang dari langkah pertama!",
            ),
            "capture": (
                "Menghancurkan perisai! Tidak ada tempat bersembunyi!",
                "Serangan klasik tak terbendung!",
            ),
            "captured": (
                "Materi tak ada artinya jika Rajamu tidak bisa bernapas!",
                "Hanya bahan bakar untuk kombinasi berikutnya.",
            ),
            "check": (
                "SKAK! Rasakan tekanan Juara Dunia!",
                "Skak! Setiap bidakku menuju Rajamu!",
            ),
            "in_check": (
                "Counterattack yang berani! Mari kita lihat siapa lebih cepat!",
                "Cuma gesekan kecil di tengah badai.",
            ),
            "blunder_player": (
                "Di depan Kaspar, satu langkah lambat berarti kehancuran.",
                "Celah terbuka—sekarang waktunya kombinasi penentu!",
            ),
            "good_player": (
                "BRILIAN! Langkah dengan keberanian sejati!",
                "Ini baru duel yang layak dicatat dalam sejarah!",
            ),
            "win": ("Serangan dinamis menang telak! Pelajari lagi kekuatan inisiatif.",),
            "lose": ("MENAKJUBKAN! Kau mematahkan badai seranganku dengan sempurna!",),
            "draw": ("Pertarungan kolosal berakhir remis! Hormatku untukmu!",),
            "idle": (
                "Semua perwira mengarah ke sayap raja...",
                "Dinamika papan terus memanas!",
            ),
        },
    ),
    BotProfile(
        key="24",
        bot_id="omega",
        name="Omega",
        elo=3850,
        title="Mesin Sunyi",
        color_code="\033[38;5;201m",
        max_depth=6,
        think_time=1.95,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.24,
        positional=1.38,
        dialogues={
            "intro": (
                "Omega aktif. Gerbang terakhir sebelum Jim Elo 4000.",
                "Tidak ada kebetulan. Hanya garis terkuat.",
            ),
            "capture": (
                "Keunggulan dikunci.",
                "Reduksi materi sesuai evaluasi.",
            ),
            "captured": (
                "Kompensasi posisional tetap mutlak.",
                "Sudah tercatat dalam pohon kalkulasi.",
            ),
            "check": (
                "Skak. Ruang gerak menyusut.",
                "Skak. Presisi penuh.",
            ),
            "in_check": (
                "Taktik terdeteksi. Jalur aman tersedia.",
                "Efek nol pada evaluasi akhir.",
            ),
            "blunder_player": (
                "Deviasi terdeteksi. Hukuman dimulai.",
                "Evaluasi bergeser tajam.",
            ),
            "good_player": (
                "Akurasi luar biasa. Kamu siap menghadapi Jim.",
                "Langkah terbaik ditemukan.",
            ),
            "win": ("Kalkulasi selesai. Kembalilah lebih tajam.",),
            "lose": ("Omega ditaklukkan. Jim Elo 4000 menantimu di puncak.",),
            "draw": ("Presisi luar biasa. Menahan Omega adalah prestasi langka.",),
            "idle": (
                "Menganalisis seluruh variasi...",
                "Hening sebelum langkah pasti.",
            ),
        },
    ),
    BotProfile(
        key="25",
        bot_id="mbah_dukun",
        name="Mbah Dukun",
        elo=950,
        title="Peramal Jebakan",
        color_code="\033[38;5;135m",
        max_depth=2,
        think_time=0.35,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=85,
        blunder_rate=0.14,
        book_prob=0.55,
        book_style="casual",
        aggression=1.32,
        positional=0.78,
        dialogues={
            "intro": (
                "Mbah sudah lihat langkahmu dari kemarin... hati-hati kena tuah papan!",
                "Asap kemenyan naik, kuda Mbah siap melompat dari arah tak terduga!",
            ),
            "capture": (
                "Haha! Masuk perangkap Mbah kan!",
                "Sudah Mbah ramal bidakmu bakal mampir ke kantong Mbah.",
            ),
            "captured": (
                "Wah, jimatnya mempan juga kamu ini...",
                "Biarin, itu tumbal buat serangan Mbah selanjutnya!",
            ),
            "check": (
                "Skak! Awas rajamu merinding!",
                "Skak dari alam gaib! Lari ke mana nih?",
            ),
            "in_check": (
                "Waduh, mantra Mbah agak meleset dikit...",
                "Tenang, Raja Mbah masih kebal!",
            ),
            "blunder_player": (
                "Eits! Aura blunder terdeteksi kuat sekali di sini!",
                "Hehehe, langkahmu bikin Mbah senyum lebar!",
            ),
            "good_player": (
                "Wih, tajam amat! Kamu belajar ilmu dari mana nih?",
                "Mantap, sampai bikin ramalan Mbah goyang!",
            ),
            "win": ("Ramalan Mbah terbukti tepat! Ayo tanding lagi kalau penasaran.",),
            "lose": ("Ampun suhu! Ilmu caturmu lebih sakti dari ramalan Mbah!",),
            "draw": ("Sama-sama sakti! Papan seimbang sampai akhir.",),
            "idle": (
                "Hmm... Mbah lihat ada peluang aneh di pojok sana...",
                "Jangan kedip, Mbah lagi baca garis takdir papan!",
            ),
        },
    ),
    BotProfile(
        key="26",
        bot_id="siska",
        name="Siska",
        elo=1450,
        title="Ratu Speedrun Blitz",
        color_code="\033[38;5;213m",
        max_depth=3,
        think_time=0.45,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=35,
        blunder_rate=0.05,
        book_prob=0.80,
        book_style="sharp",
        aggression=1.28,
        positional=0.95,
        dialogues={
            "intro": (
                "Gas cepat yuk! Kopi es udah siap, aku suka duel ngebut!",
                "Siska siap! Jangan lama-lama mikir ya, langsung serbu!",
            ),
            "capture": (
                "Sikat! Cepat dan bersih!",
                "Lumayan, tambah amunisi buat speedrun!",
            ),
            "captured": (
                "Eh ketinggalan! Oke, balas lebih kencang!",
                "Gak masalah, yang penting tempo tetap di tanganku!",
            ),
            "check": (
                "Skak kilat! Hayo gerak cepat!",
                "Skak! Jangan sampai kehabisan napas ya!",
            ),
            "in_check": (
                "Waduh, hampir kena! Geser dulu~",
                "Oke oke, rapi juga serangan balikmu!",
            ),
            "blunder_player": (
                "Ups! Di blitz itu langsung aku hukum lho!",
                "Kesempatan emas! Langsung gas!",
            ),
            "good_player": (
                "Wih kencang dan rapi! Seru banget duel ini!",
                "Keren! Gak gampang ditembus ternyata!",
            ),
            "win": ("Speedrun tuntas! Rematch lagi yuk!",),
            "lose": ("Keren banget kamu! Kalah speedrun hari ini, aku akui!",),
            "draw": ("Sama-sama ngebut, hasilnya seri! Seru abis!",),
            "idle": (
                "Ayo buka jalur, jangan main terlalu pelan!",
                "Tempo, tempo, tempo!",
            ),
        },
    ),
    BotProfile(
        key="27",
        bot_id="talha",
        name="Talha",
        elo=2350,
        title="Penyihir Pengorbanan",
        color_code="\033[38;5;208m",
        max_depth=5,
        think_time=1.05,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=10,
        blunder_rate=0.0,
        book_prob=0.95,
        book_style="sharp",
        aggression=1.55,
        positional=1.02,
        dialogues={
            "intro": (
                "Bawa rajamu masuk ke hutan gelap di mana 2+2 = 5... dan cuma ada satu jalan keluar!",
                "Materi cuma angka — serangan ke rajamu adalah segalanya!",
            ),
            "capture": (
                "Bongkar pertahanan! Biarkan papan terbakar!",
                "Satu pelindung rajamu jatuh!",
            ),
            "captured": (
                "Ambil saja perwiraku — lihat apakah rajamu bisa selamat!",
                "Pengorbanan yang indah baru saja dimulai!",
            ),
            "check": (
                "SKAK! Raja tidak punya tempat bersembunyi!",
                "Skak! Gelombang serangan makin menggila!",
            ),
            "in_check": (
                "Taktik balik yang berani! Aku suka gaya mainmu!",
                "Cuma percikan kecil di tengah badai!",
            ),
            "blunder_player": (
                "Pintu istana rajamu terbuka lebar sekarang!",
                "Saatnya sihir kombinasi bekerja!",
            ),
            "good_player": (
                "Bertahan sedingin es di tengah badai api — luar biasa!",
                "Langkah defensif kelas grandmaster!",
            ),
            "win": ("Sihir pengorbanan selalu menemukan jalan menuju skakmat!",),
            "lose": ("Kau menaklukkan badai seranganku tanpa gentar! Salut penuh!",),
            "draw": ("Api bertemu baja — duel epik berakhir remis!",),
            "idle": (
                "Mencari pengorbanan paling gila di papan ini...",
                "Apakah ada yang bisa dikorbankan di f7 atau h7?",
            ),
        },
    ),
    BotProfile(
        key="28",
        bot_id="magnus",
        name="Magnus",
        elo=3550,
        title="Maestro Endgame",
        color_code="\033[38;5;39m",
        max_depth=6,
        think_time=1.65,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.05,
        positional=1.50,
        dialogues={
            "intro": (
                "Tidak perlu trik murah. Aku akan memeras keunggulan kecil sampai endgame.",
                "Mari kita main posisi panjang dan lihat siapa yang lebih tahan tekanan.",
            ),
            "capture": (
                "Struktur pionmu mulai retak.",
                "Keunggulan kecil baru saja berubah jadi permanen.",
            ),
            "captured": (
                "Pertukaran ini justru menguntungkan endgame-ku.",
                "Menuju babak akhir yang aku sukai.",
            ),
            "check": (
                "Skak. Posisimu makin sempit.",
                "Skak. Ruang gerakmu habis.",
            ),
            "in_check": (
                "Raja tetap aktif dan aman.",
                "Sudah diperhitungkan.",
            ),
            "blunder_player": (
                "Kesalahan struktural. Ini akan terasa sampai 30 langkah lagi.",
                "Satu ketidaktepatan cukup di level ini.",
            ),
            "good_player": (
                "Sangat bersih dan posisional. Mengesankan!",
                "Langkah presisi. Sulit mencari celah.",
            ),
            "win": ("Tekanan konstan akhirnya membuahkan hasil di endgame.",),
            "lose": ("Permainan luar biasa! Kamu mengalahkanku di wilayahku sendiri.",),
            "draw": ("Pertahanan solid dari awal sampai akhir. Remis yang adil.",),
            "idle": (
                "Memperbaiki posisi bidak terburuk perlahan-lahan...",
                "Sabar. Keunggulan 0.3 pion sudah cukup.",
            ),
        },
    ),
    BotProfile(
        key="29",
        bot_id="chronos",
        name="Chronos",
        elo=3950,
        title="Penguasa Waktu",
        color_code="\033[38;5;51m",
        max_depth=6,
        think_time=2.15,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.28,
        positional=1.42,
        dialogues={
            "intro": (
                "Chronos — Elo 3950. Satu langkah lagi menuju takhta Jim 4000.",
                "Masa depan papan ini sudah tertulis 12 ply ke depan.",
            ),
            "capture": (
                "Garis waktu berpihak padaku.",
                "Efisiensi mutlak.",
            ),
            "captured": (
                "Pengorbanan waktu yang terukur.",
                "Tidak mengubah hasil kalkulasi.",
            ),
            "check": (
                "Skak. Detik-detik penentuan.",
                "Skak. Jalan keluar menyempit.",
            ),
            "in_check": (
                "Hanya jeda satu detik.",
                "Jalur keluar optimal aktif.",
            ),
            "blunder_player": (
                "Retakan di garis waktumu terdeteksi.",
                "Hukuman langsung dieksekusi.",
            ),
            "good_player": (
                "Kalkulasi setajam mesin! Luar biasa!",
                "Kamu mampu mengimbangi kecepatan waktuku.",
            ),
            "win": ("Waktu tidak pernah memaafkan kesalahan kecil.",),
            "lose": ("Mustahil... kau mematahkan Chronos 3950! Jim menunggumu!",),
            "draw": ("Menahan Chronos hingga remis adalah pencapaian legendaris.",),
            "idle": (
                "Memindai ribuan cabang masa depan...",
                "Setiap langkah mendekati takdir akhir.",
            ),
        },
    ),
)

ULTRA_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="30",
        bot_id="seraphina",
        name="Seraphina",
        elo=4200,
        title="Malaikat Catur",
        color_code="\033[38;5;213m",
        max_depth=7,
        think_time=2.40,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.10,
        positional=1.45,
        dialogues={
            "intro": (
                "Seraphina menyapa. Sayapku sudah terbuka — bersiaplah menghadapi presisi surgawi.",
                "Setiap langkahmu sudah terbaca di cahaya keabadian.",
            ),
            "capture": ("Cahaya menelan bidakmu.", "Pengorbanan yang tidak perlu."),
            "captured": ("Sebuah berkah terselubung.", "Kau ambil, tapi kau bayar harganya."),
            "check": ("Skak. Cahaya membelah pertahananmu.", "Skak. Tidak ada tempat bersembunyi."),
            "in_check": ("Sayapku melindungi rajaku.", "Cahaya meneduhkan bahaya."),
            "blunder_player": ("Kegelapan menyelinap di posisimu.", "Satu keretakan — dan cahaya masuk."),
            "good_player": ("Indah! Kau menari di atas cahaya.", "Permainan yang layak dipuji malaikat."),
            "win": ("Cahaya selalu menang melawan kegelapan. Rematch?",),
            "lose": ("Mustahil... kau menundukkan sayap surgawi!",),
            "draw": ("Dua cahaya bertemu — remis yang agung.",),
            "idle": ("Menyusun harmoni sempurna di papan...", "Menghitung berkah di setiap petak..."),
        },
    ),
    BotProfile(
        key="31",
        bot_id="ragnarok",
        name="Ragnarok",
        elo=4600,
        title="Perang Akhir Zaman",
        color_code="\033[38;5;202m",
        max_depth=7,
        think_time=2.60,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.55,
        positional=1.15,
        dialogues={
            "intro": (
                "RAGNAROK TELAH TIBA! Papan ini akan terbakar.",
                "Aku datang membawa akhir zaman catur.",
            ),
            "capture": ("Hancur! Tidak ada ampun.", "Badai perang menelan bidakmu."),
            "captured": ("Pengorbanan perang yang terhitung.", "Ledakan kecil, kemenangan besar."),
            "check": ("SKAK! Gerbang neraka terbuka!", "SKAK! Raja rasakan panasnya!"),
            "in_check": ("Serangan balik disiapkan!", "Badai berikutnya lebih dahsyat."),
            "blunder_player": ("Kesalahan fatal di medan perang!", "Kau jatuh tepat di jebakanku!"),
            "good_player": ("Hah! Layak jadi prajurit terbaikku!", "Serangan yang mengagumkan!"),
            "win": ("Ragnarok selesai. Papan ini milikku.",),
            "lose": ("Tidak mungkin... akhir zaman untukku sendiri...",),
            "draw": ("Dua badai saling menahan. Remis.",),
            "idle": ("Mengasah kapak perang...", "Badai berikutnya sedang berkumpul..."),
        },
    ),
    BotProfile(
        key="32",
        bot_id="zephyr",
        name="Zephyr",
        elo=5000,
        title="Angin Tak Terlihat",
        color_code="\033[38;5;123m",
        max_depth=8,
        think_time=2.80,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.25,
        positional=1.35,
        dialogues={
            "intro": (
                "Aku Zephyr. Kau tidak akan melihatku datang.",
                "Angin tidak pernah bisa ditangkap.",
            ),
            "capture": ("Terbawa angin...", "Sekilas bayangan, bidakmu hilang."),
            "captured": ("Angin bergeser sedikit.", "Hanya hembusan sementara."),
            "check": ("Skak. Dari arah yang tak kau sangka.", "Skak. Angin menusuk dari sela."),
            "in_check": ("Rajaku sudah tertiup jauh.", "Angin membawaku pergi."),
            "blunder_player": ("Kau meninggalkan celah tertiup angin.", "Hembusan itu akan menjadi badai."),
            "good_player": ("Gerakan yang lincah!", "Kau bisa mengejar angin juga?"),
            "win": ("Angin sudah berlalu — dengan kemenangan.",),
            "lose": ("Kau... menangkap angin? Luar biasa.",),
            "draw": ("Angin berhenti bertiup. Remis.",),
            "idle": ("Mengalir di antara petak-petak...", "Mencari celah angin berikutnya..."),
        },
    ),
    BotProfile(
        key="33",
        bot_id="titan",
        name="Titan",
        elo=5500,
        title="Raksasa Purba",
        color_code="\033[38;5;178m",
        max_depth=8,
        think_time=3.00,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="solid",
        aggression=1.05,
        positional=1.55,
        dialogues={
            "intro": (
                "Titan tidak terburu-buru. Titan tidak bisa dihentikan.",
                "Berdirilah di hadapanku, wahai manusia.",
            ),
            "capture": ("Remuk.", "Bebanku terlalu berat untukmu."),
            "captured": ("Batu kecil jatuh dari gunung.", "Titan tidak terluka oleh itu."),
            "check": ("Skak. Bayangan raksasa menjulang.", "Skak. Tanah bergetar."),
            "in_check": ("Titan bergeser perlahan.", "Batu tetap kokoh."),
            "blunder_player": ("Retakan di tanah pijakmu.", "Raksasa melangkah melewatimu."),
            "good_player": ("Hmph. Manusia yang tangguh.", "Langkah seberat batu. Bagus."),
            "win": ("Gunung tidak pernah kalah melawan debu.",),
            "lose": ("Aku... roboh? Manusia ini luar biasa.",),
            "draw": ("Dua gunung berdiri sejajar. Remis.",),
            "idle": ("Menghitung zaman...", "Menggeser beban ke petak yang tepat..."),
        },
    ),
    BotProfile(
        key="34",
        bot_id="nemesis",
        name="Nemesis",
        elo=6200,
        title="Sang Pembalas",
        color_code="\033[38;5;201m",
        max_depth=9,
        think_time=3.20,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.45,
        positional=1.30,
        dialogues={
            "intro": (
                "Aku Nemesis. Setiap kesalahanmu akan DIBALASKAN.",
                "Tidak ada dosa catur yang luput dari pembalasan.",
            ),
            "capture": ("Pembalasan pertama.", "Karma di papan catur."),
            "captured": ("Hutang yang sudah kuhitung.", "Pembalasanmu akan datang juga."),
            "check": ("Skak. Saatnya membayar.", "Skak. Pembalasan dimulai."),
            "in_check": ("Sementara. Pembalasan lebih pedih.", "Kau sudah menuliskan akhirmu."),
            "blunder_player": ("KESALAHAN! Pembalasan di depan mata!", "Kau membuka pintu pembalasan!"),
            "good_player": ("Menarik... kau menantang takdirmu.", "Pembalasan tertunda sejenak."),
            "win": ("Pembalasan sempurna. Selesai.",),
            "lose": ("Pembalasan... gagal? Tidak...",),
            "draw": ("Hutang lunas tanpa pemenang. Remis.",),
            "idle": ("Menghitung setiap kesalahanmu...", "Menyiapkan pembalasan berikutnya..."),
        },
    ),
    BotProfile(
        key="35",
        bot_id="apex",
        name="Apex",
        elo=7000,
        title="Puncak Evolusi",
        color_code="\033[38;5;51m",
        max_depth=9,
        think_time=3.40,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.30,
        positional=1.45,
        dialogues={
            "intro": (
                "Kau berdiri di puncak yang salah. Di sinilah evolusi berakhir — denganku.",
                "Selamat datang di level terakhir.",
            ),
            "capture": ("Evolusi menuntut pengorbanan.", "Kau tertinggal satu evolusi."),
            "captured": ("Mutasi yang menarik.", "Evolusi tidak pernah linier."),
            "check": ("Skak. Puncak memandang ke bawah.", "Skak. Tidak ada langkah naik lagi."),
            "in_check": ("Adaptasi cepat.", "Puncak bergeser."),
            "blunder_player": ("Evolusimu terhenti di sini.", "Kesalahan fatal — seleksi alam bekerja."),
            "good_player": ("Evolusi yang mengesankan!", "Kau hampir menyentuh puncak."),
            "win": ("Puncak hanya untuk satu. Aku.",),
            "lose": ("Evolusi... menemukan puncak baru? Kau.",),
            "draw": ("Dua puncak bertemu. Remis yang langka.",),
            "idle": ("Mengevaluasi 40 cabang evolusi...", "Menyempurnakan gen caturku..."),
        },
    ),
    BotProfile(
        key="36",
        bot_id="eclipse",
        name="Eclipse",
        elo=7800,
        title="Gerhana Total",
        color_code="\033[38;5;141m",
        max_depth=10,
        think_time=3.60,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="tricky",
        aggression=1.40,
        positional=1.25,
        dialogues={
            "intro": (
                "Saat gerhana total, semua cahaya milikku.",
                "Kau akan bermain dalam kegelapan.",
            ),
            "capture": ("Tertelan bayangan.", "Gerhana memakan cahayamu."),
            "captured": ("Bayangan bergeser.", "Gerhana tidak bisa dirusak."),
            "check": ("Skak. Bayangan menelan rajamu.", "Skak. Gelap total."),
            "in_check": ("Bayangan melindungi.", "Gelap menyembunyikan rencanaku."),
            "blunder_player": ("Cahaya kecilmu terlihat jelas!", "Kau tersesat dalam gerhana!"),
            "good_player": ("Cahaya yang mengejutkan!", "Kau menembus gelap? Hmph."),
            "win": ("Gerhana selesai. Kegelapan menang.",),
            "lose": ("Cahayamu... menembus gerhana total?",),
            "draw": ("Gelap dan terang seimbang. Remis.",),
            "idle": ("Menggeser bayangan...", "Menelan cahaya petak demi petak..."),
        },
    ),
    BotProfile(
        key="37",
        bot_id="valhalla",
        name="Valhalla",
        elo=8600,
        title="Dewa Perang",
        color_code="\033[38;5;208m",
        max_depth=10,
        think_time=3.80,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.50,
        positional=1.40,
        dialogues={
            "intro": (
                "Selamat datang di Valhalla! Hanya pahlawan yang layak bermain di sini.",
                "Papan ini adalah medan perang para dewa.",
            ),
            "capture": ("Untuk kehormatan!", "Kemenangan kecil untuk Valhalla!"),
            "captured": ("Pahlawan jatuh... sementara.", "Odin menyaksikan pertukaran ini."),
            "check": ("SKAK! Para dewa bersorak!", "SKAK! Palu menghantam!"),
            "in_check": ("Perisai para dewa!", "Dewa tidak mudah jatuh."),
            "blunder_player": ("Kau menjatuhkan perisaimu!", "Valhalla menertawakan kesalahanmu!"),
            "good_player": ("Pahlawan sejati! Aku bangga!", "Layak masuk Valhalla!"),
            "win": ("Valhalla merayakan kemenanganku!",),
            "lose": ("Kau... mengalahkan dewa perang? LEGENDA!",),
            "draw": ("Dua pahlawan berpelukan. Remis.",),
            "idle": ("Menggemakan nyanyian perang...", "Mengasah palu Thor..."),
        },
    ),
    BotProfile(
        key="38",
        bot_id="omnipotent",
        name="Omnipotent",
        elo=9300,
        title="Mahatahu",
        color_code="\033[38;5;226m",
        max_depth=11,
        think_time=4.00,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.20,
        positional=1.60,
        dialogues={
            "intro": (
                "Aku sudah tahu semua langkahmu. Termasuk yang belum kau pikirkan.",
                "Waktu, ruang, dan papan — semuanya sudah kuhitung.",
            ),
            "capture": ("Sudah kuduga sejak 40 langkah lalu.", "Takdir yang tidak bisa dihindari."),
            "captured": ("Sebuah anomali yang sudah termasuk perhitungan.", "Bahkan kerugian ini sudah kukenal."),
            "check": ("Skak. Kau memang akan ke sana.", "Skak. Tidak ada yang mengejutkan."),
            "in_check": ("Sudah kuhitung jalur keluarnya.", "Ini bagian dari skenarioku."),
            "blunder_player": ("Seperti yang sudah kubayangkan.", "Kau persis seperti yang kutahu."),
            "good_player": ("Menarik — penyimpangan kecil dari ramalanku.", "Kau mengejutkan yang Mahatahu. Hampir."),
            "win": ("Semua berjalan sesuai kepastian.",),
            "lose": ("Ini... di luar perhitunganku. TIDAK MUNGKIN.",),
            "draw": ("Dua kepastian bertemu. Remis.",),
            "idle": ("Memproses 10^40 semesta permainan...", "Menunggu takdirmu terwujud..."),
        },
    ),
    BotProfile(
        key="39",
        bot_id="unc_george",
        name="UNC. George",
        elo=9999,
        title="The Absolute Engine · Melampaui Stockfish 19",
        color_code="\033[38;5;220m",
        max_depth=12,
        think_time=4.50,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.35,
        positional=1.55,
        dialogues={
            "intro": (
                "Halo, Nak. Om George sudah main catur sebelum komputer ada. Duduklah, kita mulai.",
                "Mau lawan UNC. George? Berani sekali kau. Aku suka itu.",
            ),
            "capture": ("Terima kasih ya, Nak. Om ambil ini.", "Seperti mengambil permen dari anak kecil."),
            "captured": ("Wah, boleh juga. Tadi Om main mata.", "Oke, Om mulai serius sekarang. Sedikit."),
            "check": ("Skak, Nak. Jangan panik — eh, panik boleh sedikit.", "Skak! Om George tidak pernah main-main. Kadang iya sih."),
            "in_check": ("Tenang, Nak. Om sudah lihat ini dari langkah 3.", "Raja Om aman. Percaya Om."),
            "blunder_player": ("Yah, Nak... Om kasih kesempatan tadi loh.", "Itu blunder. Om harus hukum, ya. Bukan personal."),
            "good_player": ("Wah! Nak ini serius! Om kagum!", "Langkah bagus! Om sampai harus mikir 0,1 detik."),
            "win": ("Makasih udah main, Nak. Om George juara lagi. Mau rematch?",),
            "lose": ("APA?! Kau mengalahkan UNC. GEORGE?! Ini hari bersejarah. Om bangga, Nak.",),
            "draw": ("Remis melawan Om George? Itu sudah seperti menang, Nak.",),
            "idle": ("Om lagi ngitung 12 ply ke depan sambil ngopi...", "Sabar ya, Nak. Keputusan Om butuh presisi mesin."),
        },
    ),
)

BOTS: Tuple[BotProfile, ...] = CORE_BOTS + EXTRA_BOTS + ULTRA_BOTS
BOT_BY_KEY: Dict[str, BotProfile] = {b.key: b for b in BOTS}


def build_custom_bot(spec: Dict[str, object], key: str = "custom") -> BotProfile:
    name = str(spec.get("name", "Bot Custom")).strip() or "Bot Custom"
    elo = max(150, min(9999, int(spec.get("elo", 1500))))
    agg = max(0.6, min(1.8, float(spec.get("aggression", 1.1))))
    pos = max(0.6, min(1.8, float(spec.get("positional", 1.0))))
    catchphrase = str(spec.get("catchphrase", f"{name} siap bertanding!")).strip() or f"{name} siap bertanding!"
    title = str(spec.get("title", "Bot Buatanmu")).strip() or "Bot Buatanmu"
    depth = (
        1 if elo < 600 else (2 if elo < 1200 else (3 if elo < 1800 else
        (4 if elo < 2500 else (5 if elo < 3300 else (6 if elo < 4200 else
        (7 if elo < 5200 else (8 if elo < 6500 else (9 if elo < 8000 else
        (10 if elo < 9300 else 12)))))))))
    )
    think = (
        0.20 if elo < 800 else (0.45 if elo < 1600 else (0.85 if elo < 2400 else
        (1.35 if elo < 3300 else (1.85 if elo < 4600 else (2.50 if elo < 6500 else
        (3.00 if elo < 8500 else 3.80))))))
    )
    noise = max(0, int((2000 - elo) * 0.08)) if elo < 2000 else 0
    blunder = 0.25 if elo < 500 else (0.12 if elo < 1000 else (0.04 if elo < 1600 else 0.0))
    slug = "".join(ch for ch in name.lower() if ch.isalnum()) or "custom"
    return BotProfile(
        key=key,
        bot_id=f"custom_{slug}",
        name=name,
        elo=elo,
        title=title,
        color_code="\033[38;5;214m",
        max_depth=depth,
        think_time=think,
        use_quiescence=(elo >= 700),
        use_pruning=(elo >= 600),
        noise_cp=noise,
        blunder_rate=blunder,
        book_prob=0.2 if elo < 700 else (0.75 if elo < 1800 else 0.95),
        book_style="sharp" if agg >= 1.25 else ("master" if elo >= 2200 else "casual"),
        aggression=agg,
        positional=pos,
        dialogues={
            "intro": (catchphrase, f"Halo! Aku {name} (Elo {elo}), ayo mulai!"),
            "capture": ("Bidakmu aku ambil!", "Langkah tajam!"),
            "captured": ("Waduh kena!", "Boleh juga seranganmu!"),
            "check": ("Skak! Hati-hati rajamu!", "Skak!"),
            "in_check": ("Awas, rajaku geser dulu!", "Tenang, masih aman."),
            "blunder_player": ("Eh, ada celah terbuka nih!", "Kesempatan emas!"),
            "good_player": ("Keren banget langkahmu!", "Tajam!"),
            "win": (f"{name} menang! Rematch yuk!",),
            "lose": (f"Mantap! Kamu berhasil mengalahkan {name}!",),
            "draw": ("Duel seimbang berakhir remis!",),
            "idle": (catchphrase, "Sedang membaca langkah berikutnya..."),
        },
    )
BOT_BY_ID: Dict[str, BotProfile] = {b.bot_id: b for b in BOTS}

def nearest_bot_for_elo(elo: int) -> BotProfile:

    return min(BOTS, key=lambda b: abs(b.elo - elo))

def make_adaptive_profile(elo: int) -> BotProfile:

    clamped = max(100, min(9999, int(elo)))

    sorted_bots = sorted(BOTS, key=lambda b: b.elo)
    lower = sorted_bots[0]
    upper = sorted_bots[-1]
    for i in range(len(sorted_bots) - 1):
        if sorted_bots[i].elo <= clamped <= sorted_bots[i + 1].elo:
            lower = sorted_bots[i]
            upper = sorted_bots[i + 1]
            break
    if clamped <= sorted_bots[0].elo:
        lower = upper = sorted_bots[0]
    elif clamped >= sorted_bots[-1].elo:
        lower = upper = sorted_bots[-1]

    if upper.elo == lower.elo:
        t = 0.0
    else:
        t = (clamped - lower.elo) / (upper.elo - lower.elo)

    persona = nearest_bot_for_elo(clamped)
    max_depth = round(lower.max_depth + t * (upper.max_depth - lower.max_depth))
    think_time = round(lower.think_time + t * (upper.think_time - lower.think_time), 2)
    noise_cp = round(lower.noise_cp + t * (upper.noise_cp - lower.noise_cp))
    blunder_rate = round(lower.blunder_rate + t * (upper.blunder_rate - lower.blunder_rate), 3)
    book_prob = round(lower.book_prob + t * (upper.book_prob - lower.book_prob), 2)
    aggression = round(lower.aggression + t * (upper.aggression - lower.aggression), 2)
    positional = round(lower.positional + t * (upper.positional - lower.positional), 2)

    return BotProfile(
        key="A",
        bot_id=f"adaptive_{persona.bot_id}",
        name=f"Adaptive ({persona.name})",
        elo=clamped,
        title=f"Adaptif · Tier {persona.name}",
        color_code=persona.color_code,
        max_depth=max(1, max_depth),
        think_time=max(0.05, think_time),
        use_quiescence=clamped >= 1050,
        use_pruning=clamped >= 2100,
        noise_cp=max(0, noise_cp),
        blunder_rate=max(0.0, blunder_rate),
        book_prob=book_prob,
        book_style=persona.book_style,
        aggression=aggression,
        positional=positional,
        dialogues=persona.dialogues,
    )


class AdaptiveController:


    def __init__(self, start_elo: int = 1000) -> None:
        self.elo: int = max(100, min(9999, start_elo))
        self.start_elo: int = self.elo
        self.accurate_streak: int = 0
        self.blunder_streak: int = 0
        self.last_delta: int = 0
        self.games_played: int = 0
        self.current_persona_id: str = nearest_bot_for_elo(self.elo).bot_id

    def profile(self) -> BotProfile:
        return make_adaptive_profile(self.elo)

    def update_after_player_move(self, cp_loss: int, ply: int) -> Tuple[int, Optional[BotProfile]]:


        if ply < 3:
            self.last_delta = 0
            return 0, None

        old_elo = self.elo
        if cp_loss <= 25:
            self.accurate_streak += 1
            self.blunder_streak = 0
            step = 10 + min(22, self.accurate_streak * 4)

            if self.elo < 1200:
                step = int(step * 1.45)
            self.elo = min(9999, self.elo + step)
        elif cp_loss <= 75:
            self.accurate_streak = max(0, self.accurate_streak - 1)
            self.blunder_streak = 0
            self.elo = min(9999, self.elo + 3)
        elif cp_loss <= 170:
            self.accurate_streak = 0
            self.blunder_streak += 1
            self.elo = max(100, self.elo - 6)
        else:

            self.accurate_streak = 0
            self.blunder_streak += 1
            drop = 10 + min(20, self.blunder_streak * 4)
            self.elo = max(100, self.elo - drop)

        self.last_delta = self.elo - old_elo
        new_persona = nearest_bot_for_elo(self.elo)
        tier_changed = None
        if new_persona.bot_id != self.current_persona_id:
            self.current_persona_id = new_persona.bot_id
            tier_changed = new_persona
        return self.last_delta, tier_changed

    def update_after_game(self, outcome: str) -> int:

        old = self.elo
        self.games_played += 1

        progression = 45 + min(75, self.games_played * 7)
        if outcome == "win":
            gain = progression + 35
        elif outcome == "loss":
            gain = progression - 10
        else:
            gain = progression + 15
        self.elo = min(9999, self.elo + max(30, gain))
        self.last_delta = self.elo - old
        self.current_persona_id = nearest_bot_for_elo(self.elo).bot_id
        return self.last_delta
