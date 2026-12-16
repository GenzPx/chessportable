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
        from .charlines import pick_line
        line = pick_line(self.bot_id, event)
        if line is not None:
            return line
        from .i18n import intl_bot_line
        intl = intl_bot_line(event)
        if intl is not None:
            return intl
        lines = self.dialogues.get(event) or self.dialogues.get("idle") or ("...",)
        return random.choice(lines)

CORE_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="1",
        bot_id="scurry",
        name="Scurry",
        elo=150,
        title="The Skittish Centipede",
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
        dialogues={},
    ),
    BotProfile(
        key="2",
        bot_id="rex",
        name="Rex",
        elo=450,
        title="The Loyal Pup",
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
        dialogues={},
    ),
    BotProfile(
        key="3",
        bot_id="yuki",
        name="Yuki",
        elo=830,
        title="The Quiet Student",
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
        dialogues={},
    ),
    BotProfile(
        key="4",
        bot_id="mittens",
        name="Mittens",
        elo=1300,
        title="The Sly Cat",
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
        dialogues={},
    ),
    BotProfile(
        key="5",
        bot_id="mateo",
        name="Mateo",
        elo=1800,
        title="The Sharpshooter",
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
        dialogues={},
    ),
    BotProfile(
        key="6",
        bot_id="hugo",
        name="Hugo",
        elo=2400,
        title="The Positional Master",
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
        dialogues={},
    ),
    BotProfile(
        key="7",
        bot_id="jaws",
        name="Jaws",
        elo=2600,
        title="The Deep-Sea Predator",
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
        dialogues={},
    ),
    BotProfile(
        key="8",
        bot_id="elena",
        name="Elena",
        elo=2800,
        title="The Ice-Cold Super-GM",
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
        dialogues={},
    ),
    BotProfile(
        key="9",
        bot_id="oliver",
        name="Oliver",
        elo=3245,
        title="The Prodigy Engine",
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
        dialogues={},
    ),
    BotProfile(
        key="0",
        bot_id="victoria",
        name="Victoria",
        elo=4000,
        title="The Final Boss",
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
        dialogues={},
    ),
)

EXTRA_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="10",
        bot_id="elvin",
        name="Elvin",
        elo=300,
        title="The Daydreamer",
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
        dialogues={},
    ),
    BotProfile(
        key="11",
        bot_id="amara",
        name="Amara",
        elo=620,
        title="The Cheerful Rookie",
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
        dialogues={},
    ),
    BotProfile(
        key="12",
        bot_id="arman",
        name="Arman",
        elo=1050,
        title="The Ambitious Clubber",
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
        dialogues={},
    ),
    BotProfile(
        key="13",
        bot_id="hans",
        name="Hans",
        elo=1550,
        title="The Old Strategist",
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
        dialogues={},
    ),
    BotProfile(
        key="14",
        bot_id="aisha",
        name="Aisha",
        elo=1950,
        title="The Structured Captain",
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
        dialogues={},
    ),
    BotProfile(
        key="15",
        bot_id="dmitri",
        name="Dmitri",
        elo=2150,
        title="The Gambit Hunter",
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
        dialogues={},
    ),
    BotProfile(
        key="16",
        bot_id="mei",
        name="Mei",
        elo=2500,
        title="The Tactical Genius",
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
        dialogues={},
    ),
    BotProfile(
        key="17",
        bot_id="lars",
        name="Lars",
        elo=2700,
        title="The Board Veteran",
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
        dialogues={},
    ),
    BotProfile(
        key="18",
        bot_id="howler",
        name="Howler",
        elo=3000,
        title="The Alpha Predator",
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
        dialogues={},
    ),
    BotProfile(
        key="19",
        bot_id="leila",
        name="Leila",
        elo=3600,
        title="The Silent Machine",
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
        dialogues={},
    ),
    BotProfile(
        key="20",
        bot_id="carlos",
        name="Carlos",
        elo=750,
        title="The Street Player",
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
        dialogues={},
    ),
    BotProfile(
        key="21",
        bot_id="fangs",
        name="Fangs",
        elo=1700,
        title="The Venomous Trickster",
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
        dialogues={},
    ),
    BotProfile(
        key="22",
        bot_id="inky",
        name="Inky",
        elo=2250,
        title="The Endgame Squeeze",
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
        dialogues={},
    ),
    BotProfile(
        key="23",
        bot_id="rusty",
        name="Rusty",
        elo=3400,
        title="The Cunning Fox",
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
        dialogues={},
    ),
    BotProfile(
        key="24",
        bot_id="snappy",
        name="Snappy",
        elo=3850,
        title="The River Ambusher",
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
        dialogues={},
    ),
    BotProfile(
        key="25",
        bot_id="hoot",
        name="Hoot",
        elo=950,
        title="The Night Thinker",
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
        dialogues={},
    ),
    BotProfile(
        key="26",
        bot_id="sofia",
        name="Sofia",
        elo=1450,
        title="The Blitz Princess",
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
        dialogues={},
    ),
    BotProfile(
        key="27",
        bot_id="nadia",
        name="Nadia",
        elo=2350,
        title="The Queen of Sacrifices",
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
        dialogues={},
    ),
    BotProfile(
        key="28",
        bot_id="isabella",
        name="Isabella",
        elo=3550,
        title="The Endgame Maestro",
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
        dialogues={},
    ),
    BotProfile(
        key="29",
        bot_id="andrei",
        name="Andrei",
        elo=3950,
        title="The Master of Time",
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
        dialogues={},
    ),
)

ULTRA_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="30",
        bot_id="natasha",
        name="Natasha",
        elo=4200,
        title="The Relentless",
        color_code="\033[38;5;213m",
        max_depth=10,
        think_time=2.6,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.10,
        positional=1.45,
        dialogues={},
    ),
    BotProfile(
        key="31",
        bot_id="bjorn",
        name="Bjorn",
        elo=4600,
        title="The Berserker",
        color_code="\033[38;5;202m",
        max_depth=11,
        think_time=2.9,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.55,
        positional=1.15,
        dialogues={},
    ),
    BotProfile(
        key="32",
        bot_id="freya",
        name="Freya",
        elo=5000,
        title="The Invisible Wind",
        color_code="\033[38;5;123m",
        max_depth=12,
        think_time=3.2,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.25,
        positional=1.35,
        dialogues={},
    ),
    BotProfile(
        key="33",
        bot_id="hector",
        name="Hector",
        elo=5500,
        title="The Colossus",
        color_code="\033[38;5;178m",
        max_depth=13,
        think_time=3.5,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="solid",
        aggression=1.05,
        positional=1.55,
        dialogues={},
    ),
    BotProfile(
        key="34",
        bot_id="katarina",
        name="Katarina",
        elo=6200,
        title="The Avenger",
        color_code="\033[38;5;201m",
        max_depth=14,
        think_time=3.9,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.45,
        positional=1.30,
        dialogues={},
    ),
    BotProfile(
        key="35",
        bot_id="rafael",
        name="Rafael",
        elo=7000,
        title="The Evolved",
        color_code="\033[38;5;51m",
        max_depth=15,
        think_time=4.3,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.30,
        positional=1.45,
        dialogues={},
    ),
    BotProfile(
        key="36",
        bot_id="minji",
        name="Min-Ji",
        elo=7800,
        title="The Total Eclipse",
        color_code="\033[38;5;141m",
        max_depth=16,
        think_time=4.8,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="tricky",
        aggression=1.40,
        positional=1.25,
        dialogues={},
    ),
    BotProfile(
        key="37",
        bot_id="valentin",
        name="Valentin",
        elo=8600,
        title="The God of War",
        color_code="\033[38;5;208m",
        max_depth=18,
        think_time=5.4,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="sharp",
        aggression=1.50,
        positional=1.40,
        dialogues={},
    ),
    BotProfile(
        key="38",
        bot_id="zara",
        name="Zara",
        elo=9300,
        title="The All-Knowing",
        color_code="\033[38;5;226m",
        max_depth=20,
        think_time=6.2,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.20,
        positional=1.60,
        dialogues={},
    ),
    BotProfile(
        key="39",
        bot_id="unc_george",
        name="UNC. George",
        elo=9999,
        title="The Absolute Engine · Melampaui Stockfish 19",
        color_code="\033[38;5;220m",
        max_depth=22,
        think_time=8.0,
        use_quiescence=True,
        use_pruning=True,
        noise_cp=0,
        blunder_rate=0.0,
        book_prob=1.0,
        book_style="master",
        aggression=1.35,
        positional=1.55,
        dialogues={},
    ),
)

CREATOR_BOTS: Tuple[BotProfile, ...] = (
    BotProfile(
        key="40",
        bot_id="genz",
        name="Genz",
        elo=100,
        title="The Creator",
        color_code="\033[95m",
        max_depth=1,
        think_time=0.15,
        use_quiescence=False,
        use_pruning=False,
        noise_cp=320,
        blunder_rate=0.32,
        book_prob=0.0,
        book_style="none",
        aggression=1.5,
        positional=0.85,
        dialogues={},
    ),
)

BOTS: Tuple[BotProfile, ...] = CORE_BOTS + EXTRA_BOTS + ULTRA_BOTS + CREATOR_BOTS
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
        (11 if elo < 9300 else 18)))))))))
    )
    think = (
        0.20 if elo < 800 else (0.45 if elo < 1600 else (0.85 if elo < 2400 else
        (1.35 if elo < 3300 else (1.85 if elo < 4600 else (2.50 if elo < 6500 else
        (3.50 if elo < 8500 else (5.50 if elo < 9600 else 7.50)))))))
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
