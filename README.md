# ♟ ChessPortable v9.1.1

**12-Language Cross-Platform Pure-Python CLI Chess Suite** by **GenzPX** — zero external dependencies, zero Stockfish required, built for **Termux (Android), Linux, macOS, and Windows**.

Automatically detects your **phone / OS language** on launch (including Android `getprop` locale on Termux!) across **12 world languages**, packed with **40 Bots (150–9999 Elo) incl. UNC. George**, **Adaptive AI (Elo naik terus hingga 9999)**, **Coach + Game Review + Lesson**, **6 Chess Variants (incl. Atomic & Horde)**, **WiFi/Hotspot LAN 2P Multiplayer + Chat**, **UCI Engine Mode (`--uci`)**, **Mistake Retake Analyzer**, **Board Vision Gym & Endgame Lab**, **16 Opening Drills**, **60 Tactical Puzzles + 3m Blitz**, **Control Heatmap**, **Blunder Guard**, **Blindfold Mode**, **8-Player Knockout Cup**, and **10 Board Themes**!

![ChessPortable v9.1.1 Showcase](screenshots/all_screens_showcase.png)

---

## 🚀 What's New in v9.1.1

- **🤖 UNC. George (Elo 9999) + 10 Bot Ultra baru** (30–39): Seraphina, Ragnarok, Zephyr, Titan, Nemesis, Apex, Eclipse, Valhalla, Omnipotent, dan **UNC. George** — engine internal dimaksimalkan (depth 12, waktu berpikir panjang, opening book penuh, tanpa noise) yang dirancang **melampaui batas Stockfish 19** dalam dunia ChessPortable.
- **📈 Adaptif Tanpa Batas (Elo 9999)**: Elo adaptif sekarang **naik terus seiring jumlah game yang dimainkan** (bukan cuma reaksi blunder) — depth & waktu berpikir ikut naik otomatis. Cap 4000 sudah dihapus!
- **🎓 Coach Full Suite**: sesi **Pelatih** pasca-game (`[C]`) dengan rencana latihan adaptif berdasarkan DNA gaya mainmu, plus `coach`/`hint`/`ancaman` in-game.
- **🤝 Aturan Remis Lengkap**: stalemate, pengulangan 3x **dan 5x**, aturan 50 **dan 75 langkah**, materi tidak cukup, **klaim remis manual** (`klaim`), tawaran remis berdasarkan **kesepakatan** (`draw`/`remis`), dan bot yang **menawarkan remis** saat posisi seimbang (balas `ya`/`tidak`).
- **🛡 Hardening Keamanan**: sanitasi teks LAN (anti ANSI-injection), header PGN aman dari injeksi, tanpa `os.system`.
- **🎮 Peningkatan UX**: 2P kini punya `draw`/`resign`, help diperbarui, bot custom bisa dibuat sampai **Elo 9999**.

---

## 🌍 What's New in v4.0.0 ("World Championship")

- **Automatic Phone / OS Language Detection (`Auto` mode)**:
  - Detects your device language automatically on first launch — checking `CHESSPORTABLE_LANG` → **Android/Termux system locale** (`getprop persist.sys.locale`, `persist.sys.language`, `ro.product.locale`) → `LC_ALL` / `LC_MESSAGES` / `LANGUAGE` / `LANG` → `locale.getlocale()` → defaults cleanly to **English (`en`)**!
- **12 Supported World Languages** (with CJK/wide-character-aware terminal box alignment & localized bot dialogues!):
  - 🇬🇧 **English (`en`)** · 🇮🇩 **Bahasa Indonesia (`id`)** · 🇪🇸 **Español (`es`)** · 🇧🇷 **Português (`pt`)** · 🇫🇷 **Français (`fr`)** · 🇩🇪 **Deutsch (`de`)** · 🇷🇺 **Русский (`ru`)** · 🇯🇵 **日本語 (`ja`)** · 🇰🇷 **한국어 (`ko`)** · 🇨🇳 **中文 简体 (`zh`)** · 🇸🇦 **العربية (`ar`)** · 🇮🇳 **हिन्दी (`hi`)**
- **Instant Language Switching Anywhere**:
  - CLI flag: `chessportable --lang en` / `--lang id` / `--lang ja` / `--lang es` / `--lang auto`
  - Settings menu: **`T` → `L`** (interactive 12-language picker, saved to your profile)
  - Quick command (main menu or mid-game): **`lang ja`**, **`lang en`**, **`lang auto`**
- **All v3.5.0 "Grandmaster Universe" Power Features Included**:
  - **6 Variants (`V`)**: Chess960 (FIDE 960), King of the Hill, Three-Check, Odds Arena, **Atomic Chess (3×3 blast!)**, and **Horde Chess (36 White Pawns!)**.
  - **WiFi / Hotspot LAN Multiplayer (`M`)**: Play 2-phone / 2-PC matches over local WiFi/Hotspot with real-time move sync + Live Chat (`chat hi!`).
  - **Standard UCI Protocol (`chessportable --uci`)**: Plug into DroidFish, En Croissant, Arena Chess GUI, CuteChess, or Lichess-bot (`setoption name Bot value Talha`).
  - **30 Bots + Custom Bot Builder (`B → +`)**: 10 core bots + 20 club/legend bots (150–4000 Elo, each with Evolving Adaptive AI `A 0–29`) + create your own custom bots.
  - **Mistake Retake (`[U]`)**, **Board Vision Gym & Endgame Lab (`K`)**, **16 Opening Drills (`O`)**, **60 Puzzles (`P`)**, **187 ECO Openings**, **10 Themes (`T`)**, **25 Achievements (`R`)**.

---

## 📦 Install Anywhere (Multi-Ecosystem!)

| Ecosystem / Platform | Install Command | Source in Repo |
| :--- | :--- | :--- |
| **Python (`pip` / `pipx` / `uv`)** | `pip install chessportable` · `pipx install chessportable` | `pyproject.toml` |
| **Node.js (`npm` / `npx`)** | `npx chessportable` · `npm install -g chessportable` | `npm-pkg/` |
| **Termux (`pkg`)** | `pkg install chessportable` *(via APT repo below)* | `termux-pkg/build_deb.sh` |
| **Debian / Ubuntu / Kali (`apt`)** | `sudo apt install ./chessportable_9.1.1_linux_all.deb` | `packaging/build_linux_deb.sh` |
| **macOS & Linux (`Homebrew`)** | `brew install ./packaging/homebrew/chessportable.rb` | `packaging/homebrew/chessportable.rb` |
| **Arch Linux (`AUR`)** | `makepkg -si` | `packaging/aur/PKGBUILD` |
| **Windows (`Scoop`)** | `scoop install ./packaging/scoop/chessportable.json` | `packaging/scoop/chessportable.json` |
| **Docker** | `docker build -t chessportable . && docker run -it chessportable` | `Dockerfile` |

### Quick Install on Termux (`pkg`)

```bash
pkg update && pkg install -y curl
mkdir -p $PREFIX/etc/apt/sources.list.d
echo "deb [trusted=yes] https://genzpx.github.io/chessportable ./" > $PREFIX/etc/apt/sources.list.d/chessportable.list
pkg update && pkg install chessportable
chessportable
```

---

## 🖼️ v9.1.1 Screenshots Gallery

| Main Menu (`--lang en` Auto-Detect) | 12-Language Picker (`T → L` / `lang`) |
| :---: | :---: |
| ![Main Menu](screenshots/01_main_menu.png) | ![Language Picker](screenshots/02_extra_bots.png) |

| Variants Arena (`V`: 6 Modes · Atomic & Horde) | Opening Academy (`O` · 16 Drills + Alien Gambit) |
| :---: | :---: |
| ![Variants Arena](screenshots/03_variants_arena.png) | ![Opening Academy](screenshots/04_opening_trainer.png) |

| Heatmap + Royal Gold & Alien Gambit | 8-Player Knockout Cup (`G` · Bracket) |
| :---: | :---: |
| ![Heatmap Gameplay](screenshots/05_heatmap_gameplay.png) | ![Knockout Cup](screenshots/06_knockout_bracket.png) |

| Board Vision Gym & Endgame Lab (`K`) | WiFi LAN (`M`) & Replay + Blunder Retake |
| :---: | :---: |
| ![Vision Gym](screenshots/07_vision_gym.png) | ![WiFi LAN & Replay](screenshots/08_lan_replay.png) |

---

## 🎮 Essential CLI Flags & In-Game Commands

- **CLI Flags**: `chessportable --lang en|id|es|pt|fr|de|ru|ja|ko|zh|ar|hi|auto`, `--uci`, `--bot 0-29`, `--adaptive 0-29`, `--variants`, `--trainer`, `--vision`, `--lan`, `--puzzles`, `--gauntlet`, `--theme sakura`, `--ascii`, `--plain`
- **In-Game Commands**: `lang ja`, `heatmap`, `guard`, `blind` / `peek`, `threat`, `coach`, `hint`, `moves e2`, `ARC e4 Nf3 Bc4`, `undo`, `flip`, `style`, `theme gold`, `save`, `load`, `export`

---

## 🧪 Tests & Multi-Package Builds

```bash
python3 -m unittest discover -s tests -v
python3 -m build
sh npm-pkg/sync_bundle.sh
sh termux-pkg/build_deb.sh
sh packaging/build_linux_deb.sh
```

---

## 📄 License

MIT License — © 2026 **GenzPX**
