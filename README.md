# ♟ ChessPortable v3.1.0 ("Meja Catur")

**Catur CLI 100% Pure-Python untuk Termux** oleh **GenzPX** — ringan, tanpa dependency eksternal, tanpa Stockfish, penuh karakter, dan lengkap dari latihan pembukaan sampai meja tonton duel antar bot.

![ChessPortable v3.1.0 Showcase](screenshots/all_screens_showcase.png)

---

## ✨ Apa yang Baru di v3.1.0 ("Meja Catur")

- **🎬 Putar Ulang Pertandingan Interaktif (`H` & `[P]` setelah game)**:
  - Setiap pertandingan otomatis masuk ke **Arsip Riwayat** (hingga 30 game terakhir, lengkap dengan rating, peringkat, pembukaan, dan catatan tiap langkah).
  - Putar ulang langkah demi langkah dengan tombol `Enter/D` (maju), `A` (mundur), `0` (awal), `9` (akhir), `F` (putar papan), lengkap dengan **Bar Evaluasi Posisi** & badge penilaian langkah (`!! Brilian`, `?? Blunder`, `✕ Terlewat`).
- **🍿 Meja Penonton: Bot vs Bot (`W`)**:
  - Adu 2 bot mana saja dari 20 bot (misal **Mittens 1300 vs Kakek Hasan 1550** atau **Noctis 3600 vs Jim 4000**) lengkap dengan komentar saling sahut di papan dan 3 pilihan kecepatan (Enter / Cepat / Santai)!
- **⚠️ Deteksi Ancaman Lawan (`ancaman` / `threat`)**:
  - Ketik `ancaman` saat giliranmu untuk langsung melihat apa yang bakal dilakukan lawan jika kamu lengah — lengkap dengan **sorotan merah di papan** untuk jalur ancaman lawan (skakmat paksa, serbuan ke bidak penting, dll.).
- **📚 Latihan Pembukaan, Akhir Permainan & Custom FEN (`F`)**:
  - 10 posisi latihan terkurasi (**Italian Game**, **Sicilian Najdorf**, **Queen's Gambit**, **Ruy Lopez**, **Fried Liver**, **King's Indian**, **French Advance**, plus 3 Endgame wajib: **Raja+Benteng vs Raja**, **Balapan Pion**, **Menteri vs Benteng**) — atau tempel **FEN Custom** dari mana saja untuk langsung berlatih melawan bot pilihanmu!
- **🧩 35 Puzzle Taktik + Mode Bertahan 3 Nyawa (`♥ ♥ ♥`) + Tantangan Harian (`C`)**:
  - Bank puzzle naik dari 20 jadi **35 soal taktik** (Skakmat Kait, Pengorbanan Yunani, Jebakan Garis Belakang, Garpuan Raja-Menteri, dll.).
  - **Mode Bertahan (3 Nyawa)**: Soal mengalir terus dengan rekor skor terbaik.
  - **Tantangan Harian (`C`)**: 1 puzzle segar per hari dengan penghitung **Streak Harian**!
- **💬 Dialog Pembukaan Khas Tiap Bot + Smart Typo Hint**:
  - 9 bot punya reaksi unik dengan karakter suara masing-masing terhadap langkah pembukaanmu (termasuk suara khas Budi, Tante Sari, Kakek Hasan, Mittens, Jim, dll.).
  - Salah ketik notasi? ChessPortable otomatis menyarankan langkah legal terdekat!
- **🏅 15 Medali Total**: 3 medali baru (*Rajin Harian*, *Ahli Taktik 10+*, *Penonton Setia*).

### Fitur Andalan Lainnya
- **20 Bot Unik (Elo 150 – 4000)**: 10 Bot Klasik (`Starrys` s/d `Jim`) + 10 Bot Ekstra (`Budi` s/d `Noctis`).
- **Mode Adaptif untuk Semua 20 Bot (`A` & `A 0`–`A 19`)** dengan memori & gaya main adaptif per bot.
- **Evaluasi Akhir Lengkap**: Peringkat `S+`–`D`, nilai per fase, **Grafik Momentum**, dan Catatan Langkah (`[V]`).
- **135+ Detektor Pembukaan ECO**, **ARC Auto-Sequence** (`ARC e4 kh3 Bc4`), **Turnamen 10 Bot (`G`)**, **2-Player (`2P`)**, **6 Tema Warna + Unicode/ASCII (`T`)**, Jam Catur, Save/Load, dan Ekspor `.PGN`.

---

## 📱 Instalasi di Termux (via `pkg`)

### Cara 1 — Langsung dari Termux APT Repo (`pkg install`)

```bash
pkg update && pkg install -y curl
mkdir -p $PREFIX/etc/apt/sources.list.d
echo "deb [trusted=yes] https://genzpx.github.io/chessportable ./" > $PREFIX/etc/apt/sources.list.d/chessportable.list
pkg update
pkg install chessportable
```

Jalankan kapan saja:
```bash
chessportable
```

### Cara 2 — Install File `.deb` dari GitHub Releases

```bash
curl -LO https://github.com/GenzPx/chessportable/releases/download/v3.1.0/chessportable_3.1.0_all.deb
pkg install ./chessportable_3.1.0_all.deb
chessportable
```

### Cara 3 — Install dari Source (Linux / macOS / Termux)

```bash
git clone https://github.com/GenzPx/chessportable.git
cd chessportable
sh install.sh
chessportable
```

---

## 🖼️ Galeri Tampilan

| Menu Utama v3.1.0 | 10 Bot Ekstra (`B`) & Pilih Warna |
| :---: | :---: |
| ![Menu Utama](screenshots/01_main_menu.png) | ![Bot Ekstra](screenshots/02_extra_bots.png) |

| Cek Ancaman Lawan (`ancaman`) & Dialog Hidup | Evaluasi Akhir, Grafik Momentum & Review |
| :---: | :---: |
| ![Ancaman & Dialog](screenshots/03_gameplay_dialogue.png) | ![Evaluasi & Grafik](screenshots/04_eval_graph_review.png) |

| Putar Ulang Interaktif & Riwayat (`H`) | Meja Penonton: Bot vs Bot (`W`) |
| :---: | :---: |
| ![Putar Ulang](screenshots/05_interactive_replay.png) | ![Bot vs Bot](screenshots/06_bot_vs_bot.png) |

| Puzzle Bertahan 3 Nyawa & Tantangan Harian | Latihan Pembukaan, Endgame & Custom FEN (`F`) |
| :---: | :---: |
| ![Puzzle Rush](screenshots/07_puzzles_rush.png) | ![Latihan Pembukaan](screenshots/08_scenarios_fen.png) |

---

## ♟️ Daftar 20 Bot

### 10 Bot Klasik (Menu Utama)
| Tombol | Nama | Elo | Karakter |
| :---: | :--- | :---: | :--- |
| `1` | **Starrys** | 150 | Pemula Santai |
| `2` | **Francesco** | 450 | Tukang Gebrak |
| `3` | **Patricia** | 830 | Penjaga Papan |
| `4` | **Mittens** | 1300 | Kucing Licik |
| `5` | **Jiggy** | 1800 | Ahli Serangan |
| `6` | **Darling** | 2400 | Master Elegan |
| `7` | **Joseph** | 2600 | Grandmaster Taktis |
| `8` | **Diane** | 2800 | Ratu Posisional |
| `9` | **Lucas** | 3245 | Pemburu Puncak |
| `0` | **Jim** | 4000 | Penantang Puncak |

### 10 Bot Ekstra (Ketik `B` atau langsung ketik `10`–`19`)
| Tombol | Nama | Elo | Julukan |
| :---: | :--- | :---: | :--- |
| `10` | **Budi** | 300 | Penjaga Warkop |
| `11` | **Tante Sari** | 620 | Jagoan Komplek |
| `12` | **Raka** | 1050 | Anak Ekskul Catur |
| `13` | **Kakek Hasan** | 1550 | Legenda Pos Ronda |
| `14` | **Nabila** | 1950 | Kapten Klub Kampus |
| `15` | **Surya** | 2150 | Pemburu Gambit |
| `16` | **Kyoko** | 2500 | Ahli Taktik Tokyo |
| `17` | **Viktor** | 2700 | Veteran Papan Tua |
| `18` | **Aria** | 3000 | Grandmaster Kilat |
| `19` | **Noctis** | 3600 | Bayangan Papan |

---

## 🎮 Perintah Penting di Dalam Permainan

- **Notasi / Koordinat**: `e4`, `E4`, `Nf3`, `Bxc6`, `O-O`, `e2e4`, `e8=Q`
- **`ARC <langkah...>`**: Jalan otomatis beruntun tanpa input (contoh: `ARC e4 kh3 Bc4 O-O`, otomatis berhenti jika ada langkah tidak sah)
- **`ancaman`** / **`threat`**: Intip ancaman paling berbahaya dari lawan & sorot di papan
- **`coach`** / **`saran`**: Saran pelatih + deteksi bidak yang tidak terjaga
- **`hint`** / **`moves e2`**: Saran langkah terbaik & sorot kotak sah di papan
- **`undo`** / **`flip`** / **`style`** / **`theme neon`**: Undo, putar papan, ganti Unicode ↔ ASCII, ganti tema
- **`save`** / **`load`** / **`export`**: Simpan permainan & ekspor `.PGN`
- **`gaya`** / **`history`** / **`draw`** / **`resign`**

---

## 🧪 Testing & Build Paket Termux

```bash
python3 -m unittest discover -s tests -v
sh termux-pkg/build_deb.sh
```

---

## 📄 Lisensi

MIT License — © 2026 **GenzPX**
