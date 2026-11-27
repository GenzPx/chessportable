# ♟ ChessPortable v3.5.0 ("Grandmaster Universe")

**Catur CLI 100% Pure-Python Lintas Platform** oleh **GenzPX** — ringan, tanpa dependency eksternal, tanpa Stockfish, kini hadir dengan **30 Bot + Arsitek Bot Custom**, **6 Varian Catur (termasuk Atomic & Horde!)**, **Multiplayer WiFi/Hotspot LAN 2-HP + Chat**, **Mode Engine UCI (`--uci`)**, **Latihan Ulang Blunder (`Retry Mistakes`)**, **Gym Visi & Lab Endgame (`K`)**, **16 Akademi Pembukaan**, **60 Puzzle + Blitz 3 Menit**, **Heatmap**, **Pelindung Blunder**, **Blindfold**, **Piala Eliminasi 8 Peserta**, **10 Tema Papan**, dan **Paket Multi-Ecosystem (Termux `pkg`, `pip`/`PyPI`, `npm`/`npx`, Debian `apt`, `Homebrew`, `AUR`, `Scoop`, `Docker`)**!

![ChessPortable v3.5.0 Showcase](screenshots/all_screens_showcase.png)

---

## ✨ Apa yang Baru di v3.5.0 ("Grandmaster Universe")

- **💥 2 Varian Liar Baru di Arena Varian (`V` → Total 6 Varian!)**:
  - **Atomic Chess (`5`)**: Setiap tangkapan memicu **ledakan atom 3×3** di sekitar petak mendarat — meledakkan Raja lawan = **menang instan**! (Raja tidak boleh menangkap atau meledakkan dirinya sendiri.)
  - **Horde Chess (`6`)**: **36 Pion Putih** menyerbu formasi lengkap Hitam — perang asimetris penuh adrenalin!
  - Melengkapi **Chess960 (960 posisi resmi FIDE)**, **King of the Hill**, **Three-Check**, dan **Arena Timpang / Odds**!
- **🌐 Multiplayer WiFi / Hotspot LAN (`M`) — Main Bareng 2 HP/PC Tanpa Internet!**:
  - 100% Pure-Python TCP socket + JSON — cukup sambung ke WiFi atau Hotspot HP yang sama!
  - Fitur: **Host Meja** (auto-deteksi IP lokal + PIN ruangan opsional), **Gabung Meja**, sinkronisasi langkah real-time, dan **Live Chat (`chat Halo!`)** di dalam papan!
- **🤖 Mode Protokol UCI Standar (`chessportable --uci`)**:
  - Hubungkan engine ChessPortable langsung ke GUI catur eksternal (**DroidFish, En Croissant, Arena Chess GUI, CuteChess, Lichess-bot**) dan pilih karakter bot lewat opsi UCI `setoption name Bot value Talha`!
- **🔄 Analisis Mendalam & Latihan Ulang Blunder (`[U]` setelah game / di Replay)**:
  - Memindai ulang seluruh pertandinganmu, menemukan setiap kesalahan/blunder (`??`/`?`), lalu mengajakmu **mencoba ulang tepat di posisi blunder itu** sampai menemukan langkah pemenang!
- **🎯 Gym Visi Papan & Lab Endgame (`K`)**:
  - **Speed Coordinates (60 Detik)**: Latihan cepat tebak warna petak (`T/G`) untuk mengasah insting Blindfold.
  - **Tebak Evaluasi Posisi (8 Posisi Tajam)**: Tebak siapa yang unggul (Putih / Seimbang / Hitam).
  - **Lab Endgame Wajib (6 Latihan)**: K+Q, K+R, Jembatan Lucena, Oposisi Raja+Pion, Dua Gajah, & Philidor melawan bot endgame!
- **🎭 30 Bot Unik (+5 Legenda Baru!) & 🛠 Arsitek Bot Custom (`B → +`)**:
  - 5 jagoan baru: **Mbah Dukun (950)**, **Siska (1450)**, **Talha (2350 — Penyihir Pengorbanan!)**, **Magnus (3550 — Maestro Endgame!)**, dan **Chronos (3950 — Penguasa Waktu!)** — semuanya punya versi Adaptif (`A 0`–`A 29`)!
  - **Buat Bot Custom Sendiri (`B → +`)**: Atur sendiri Nama, Elo (`150–4000`), Gaya Main (Agresif / Seimbang / Posisional), & Slogan Pembuka!
- **🧩 60 Puzzle Taktik (`+10 baru`, termasuk `exf8=N#!!`) · 🎓 16 Akademi Pembukaan (`+King's, Danish, Vienna, Caro-Kann`) · 📚 187 ECO · 🎨 10 Tema (`+Sakura Blossom`, `+Royal Gold`) · 🏅 25 Medali!**

---

## 📦 Cara Install (Multi-Ecosystem!)

| Ekosistem / Platform | Perintah Install | Paket di Repo |
| :--- | :--- | :--- |
| **Termux (`pkg`)** | `pkg install chessportable` *(via APT repo)* / `pkg install ./chessportable_3.5.0_all.deb` | `termux-pkg/build_deb.sh` |
| **Python (`pip` / `pipx` / `uv`)** | `pip install chessportable` / `pipx install chessportable` / `pip install .` | `pyproject.toml` |
| **Node.js (`npm` / `npx`)** | `npm install -g chessportable` / `npx chessportable` | `npm-pkg/` |
| **Debian / Ubuntu / Kali (`apt`)** | `sudo apt install ./chessportable_3.5.0_linux_all.deb` | `packaging/build_linux_deb.sh` |
| **macOS & Linux (`Homebrew`)** | `brew install ./packaging/homebrew/chessportable.rb` | `packaging/homebrew/chessportable.rb` |
| **Arch Linux (`AUR`)** | `makepkg -si` *(siap publish ke AUR)* | `packaging/aur/PKGBUILD` |
| **Windows (`Scoop`)** | `scoop install ./packaging/scoop/chessportable.json` | `packaging/scoop/chessportable.json` |
| **Docker** | `docker build -t chessportable . && docker run -it chessportable` | `Dockerfile` |

### Instalasi Cepat di Termux (`pkg`)

```bash
pkg update && pkg install -y curl
mkdir -p $PREFIX/etc/apt/sources.list.d
echo "deb [trusted=yes] https://genzpx.github.io/chessportable ./" > $PREFIX/etc/apt/sources.list.d/chessportable.list
pkg update && pkg install chessportable
chessportable
```

---

## 🖼️ Galeri Tampilan v3.5.0

| Menu Utama v3.5.0 | 20 Bot Ekstra & Custom Bot (`B` · Total 30 Bot!) |
| :---: | :---: |
| ![Menu Utama](screenshots/01_main_menu.png) | ![Bot Ekstra](screenshots/02_extra_bots.png) |

| Arena Varian (`V`: 6 Mode · Atomic & Horde!) | Akademi Pembukaan (`O` · 16 Drill + Alien Gambit) |
| :---: | :---: |
| ![Arena Varian](screenshots/03_variants_arena.png) | ![Akademi Pembukaan](screenshots/04_opening_trainer.png) |

| Heatmap + Royal Gold & Alien Gambit | Piala Eliminasi 8 Peserta (`G` · Bagan KO) |
| :---: | :---: |
| ![Heatmap Alien Gambit](screenshots/05_heatmap_gameplay.png) | ![Piala Eliminasi](screenshots/06_knockout_bracket.png) |

| Gym Visi & Lab Endgame (`K`) | Multiplayer WiFi LAN (`M`) & Replay + Blunder Retake |
| :---: | :---: |
| ![Gym Visi & Endgame](screenshots/07_vision_gym.png) | ![WiFi LAN & Replay](screenshots/08_lan_replay.png) |

---

## 🎮 Perintah Penting & Flag CLI

- **Flag CLI**: `chessportable --uci`, `--bot 27`, `--adaptive 28`, `--variants`, `--trainer`, `--vision`, `--lan`, `--puzzles`, `--gauntlet`, `--theme sakura`
- **Di Dalam Permainan**: `heatmap`, `aman` (blunder guard), `blind` / `peek`, `ancaman`, `coach`, `hint`, `moves e2`, `ARC e4 kh3 Bc4`, `undo`, `flip`, `style`, `theme gold`, `save`, `load`, `export`

---

## 🧪 Testing & Build Semua Paket

```bash
python3 -m unittest discover -s tests -v
sh termux-pkg/build_deb.sh
sh packaging/build_linux_deb.sh
sh npm-pkg/sync_bundle.sh
```

---

## 📄 Lisensi

MIT License — © 2026 **GenzPX**
