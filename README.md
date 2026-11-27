# ♟ ChessPortable v3.2.0 ("Grandmaster Arena")

**Catur CLI 100% Pure-Python untuk Termux** oleh **GenzPX** — ringan, tanpa dependency eksternal, tanpa Stockfish, penuh fitur kelas arena mulai dari **Chess960**, **King of the Hill**, **Three-Check**, **Akademi Pembukaan (termasuk Alien Gambit!)**, **25 Bot (Elo 150–4000)**, **50 Puzzle + Blitz 3 Menit**, **Heatmap Kendali Petak**, **Pelindung Blunder**, **Mode Blindfold**, **Piala Eliminasi 8 Peserta**, hingga **Impor PGN ke Replay Interaktif**!

![ChessPortable v3.2.0 Showcase](screenshots/all_screens_showcase.png)

---

## ✨ Apa yang Baru di v3.2.0 ("Grandmaster Arena")

- **✦ Arena Varian Catur (`V`) — 4 Mode Unik**:
  - **Chess960 / Fischer Random**: Mendukung seluruh **960 posisi awal resmi FIDE** (`0–959`, atau acak) — tak ada hafalan teori, murni kreativitas!
  - **King of the Hill (KOTH)**: Sorotan bukit tengah (`d4, e4, d5, e5`) — bawa Rajamu ke puncak bukit untuk menang instan!
  - **Three-Check (3x Skak)**: Penghitung skak real-time — beri 3 kali Skak untuk mengunci kemenangan!
  - **Arena Timpang / Odds**: 4 tantangan seru (*Bot Tanpa Menteri*, *Kamu Tanpa Menteri*, *Bot Tanpa Benteng*, dan *Badai 12 Pion Menyerbu!*).
- **🎓 Akademi Pembukaan & Lab Jebakan (`O`) — 12 Drill Dipandu**:
  - Pelajari **12 pembukaan & gambit ikonik** langkah demi langkah bersama pelatih (termasuk **Alien Gambit `6. Nxf7!!`**, **Fried Liver Attack**, **Stafford Gambit**, **Legal's Mate**, **Evans Gambit**, **Sicilian Najdorf**, **Elephant Trap**, **Englund Gambit**, **London System**, **Ruy Lopez**, **Blackburne Shilling**, & **Anti-Scholar's Mate**).
  - Selesai latihan? Langsung tekan **`[L]`** untuk meneruskan posisi tajam itu melawan bot pilihanmu!
- **🗺 Peta Kendali Petak (`heatmap`), 🛡 Pelindung Blunder (`aman`) & 🕶 Mode Mata Tertutup (`blind` / `peek`)**:
  - **`heatmap` / `kendali`**: Mewarnai papan secara langsung — **Hijau** (dikuasai kamu), **Merah** (dikuasai lawan), **Kuning** (perebutan sengit) + hitungan petak!
  - **`aman` / `guard`**: Peringatan otomatis sebelum kamu menjalankan langkah yang berisiko blunder berat (`>= 2.2 pion`), lengkap dengan saran langkah lebih aman!
  - **`blind` / `peek`**: Bermain catur tanpa melihat bidak (Blindfold Chess) dengan tombol **`peek`** untuk mengintip 1x!
- **🏆 Piala Eliminasi 8 Peserta (`G` → `2`)**:
  - Turnamen bergaya **Knockout Bracket** (Perempat Final → Semifinal → Grand Final) dengan bagan ASCII hidup & 3 divisi (*Piala Klub*, *Piala Master*, *Piala Grandmaster*)!
- **👥 25 Bot Unik (+5 Bot Baru!)**:
  - Kini total **25 Bot** (`10 Klasik + 15 Ekstra`, Elo **150 – 4000**) — kehadiran 5 jagoan baru: **Pak RT (750)**, **Alien (1700 — Raja Alien Gambit!)**, **Dimas (2250)**, **Kaspar (3400)**, dan **Omega (3850)**, semuanya punya dialog unik & versi **Adaptif (`A 0`–`A 24`)**!
- **🧩 50 Puzzle Taktik + Balapan Waktu 3 Menit (`P` → `4`)**:
  - Bank soal naik ke **50 puzzle terverifikasi** (Smothered Mate, Boden's Mate, Epaulette Mate, Opera Mate, Skewer, Deflection, Promotion Trap, dll.) + mode baru **Puzzle Blitz 3 Menit (180 detik)**!
- **📥 Impor PGN (`H` → `I`) + 164 Pembukaan ECO**:
  - Tempel teks PGN atau path file `.pgn` dari Chess.com / Lichess untuk langsung memutar ulang langkah demi langkah di **Replay Viewer**!
  - Detektor pembukaan kini mengenali **164 lini ECO**, termasuk **B15 Caro-Kann — Alien Gambit!!**.
- **🎨 8 Tema Papan (`T`) & 🏅 20 Medali Total**:
  - 2 tema baru: **Emerald Forest** & **Cyber Matrix**, plus 5 medali baru (*Penjelajah Varian*, *Sarjana Pembukaan*, *Penakluk Alien*, *Master Mata Tertutup*, *Kilat Taktik*).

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
curl -LO https://github.com/GenzPx/chessportable/releases/download/v3.2.0/chessportable_3.2.0_all.deb
pkg install ./chessportable_3.2.0_all.deb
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

## 🖼️ Galeri Tampilan v3.2.0

| Menu Utama v3.2.0 | 15 Bot Ekstra (`B` · Total 25 Bot) |
| :---: | :---: |
| ![Menu Utama](screenshots/01_main_menu.png) | ![Bot Ekstra](screenshots/02_extra_bots.png) |

| Arena Varian (`V`: Chess960 / KOTH / 3x / Odds) | Akademi Pembukaan (`O` · 12 Drill + Alien Gambit) |
| :---: | :---: |
| ![Arena Varian](screenshots/03_variants_arena.png) | ![Akademi Pembukaan](screenshots/04_opening_trainer.png) |

| Peta Kendali Petak (`heatmap`) & Alien Gambit | Piala Eliminasi 8 Peserta (`G` · Bagan KO) |
| :---: | :---: |
| ![Heatmap Alien Gambit](screenshots/05_heatmap_gameplay.png) | ![Piala Eliminasi](screenshots/06_knockout_bracket.png) |

| Evaluasi Akhir & Grafik Momentum | Putar Ulang Interaktif & Impor PGN (`H`) |
| :---: | :---: |
| ![Evaluasi & Grafik](screenshots/07_eval_graph_review.png) | ![Putar Ulang & PGN](screenshots/08_interactive_replay.png) |

---

## ♟️ Daftar 25 Bot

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

### 15 Bot Ekstra (Ketik `B` atau langsung ketik `10`–`24`)
| Tombol | Nama | Elo | Julukan |
| :---: | :--- | :---: | :--- |
| `10` | **Budi** | 300 | Penjaga Warkop |
| `11` | **Tante Sari** | 620 | Jagoan Komplek |
| `20` | **Pak RT** | 750 | Master Catur Pos Kamling |
| `12` | **Raka** | 1050 | Anak Ekskul Catur |
| `13` | **Kakek Hasan** | 1550 | Legenda Pos Ronda |
| `21` | **Alien** | 1700 | Pengorban Kuda Galaksi |
| `14` | **Nabila** | 1950 | Kapten Klub Kampus |
| `15` | **Surya** | 2150 | Pemburu Gambit |
| `22` | **Dimas** | 2250 | Master Nasional |
| `16` | **Kyoko** | 2500 | Ahli Taktik Tokyo |
| `17` | **Viktor** | 2700 | Veteran Papan Tua |
| `18` | **Aria** | 3000 | Grandmaster Kilat |
| `23` | **Kaspar** | 3400 | Grandmaster Legenda |
| `19` | **Noctis** | 3600 | Bayangan Papan |
| `24` | **Omega** | 3850 | Mesin Puncak |

---

## 🎮 Perintah Penting di Dalam Permainan

- **Notasi / Koordinat**: `e4`, `E4`, `Nf3`, `Bxc6`, `O-O`, `e2e4`, `e8=Q`
- **`ARC <langkah...>`**: Jalan otomatis beruntun tanpa input (`ARC e4 kh3 Bc4 O-O`)
- **`heatmap`** / **`kendali`**: Peta kendali petak (Hijau=milikmu, Merah=lawan, Kuning=sengit)
- **`aman`** / **`guard`**: Pelindung Blunder — peringatan otomatis sebelum salah langkah besar
- **`blind`** / **`peek`**: Mode Mata Tertutup (Blindfold) + intip 1x
- **`ancaman`** / **`threat`**: Intip ancaman paling berbahaya lawan & sorot di papan
- **`coach`** / **`saran`**: Saran pelatih + deteksi bidak tak terjaga
- **`hint`** / **`moves e2`**: Saran langkah terbaik & sorot kotak sah
- **`undo`** / **`flip`** / **`style`** / **`theme emerald`**: Undo, putar papan, ganti Unicode ↔ ASCII, ganti 8 tema warna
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
