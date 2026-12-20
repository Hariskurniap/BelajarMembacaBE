"""Permainan logika. Tidak menyentuh database.

Tiap permainan punya tujuan, cara bermain, dan manfaatnya, ditampilkan untuk anak dan orang tua.

Lanjutkan pola: barisan gambar atau angka dengan aturan berulang; anak memilih yang ada di tanda tanya.

Kelinci cari wortel: anak menekan panah (di keyboard atau di layar), dan kelinci langsung melompat satu kotak.
Yang diukur: banyaknya langkah dibanding langkah tercepat, berapa kali menabrak, dan waktunya.

Peta ditulis per baris dari atas: K kelinci, W wortel, # batu, . jalan.
Level selesai saat semua wortel termakan. Menabrak batu atau tepi peta: kelinci tetap di tempat,
tetapi tekanan itu tetap dihitung sebagai langkah. Aturannya harus sama dengan hop() di FE/src/games.js.
"""

import heapq
import random
from functools import cache

MAX_MOVES = 500  # batas tekanan panah dalam satu level
DIRS = {"atas": (-1, 0), "bawah": (1, 0), "kiri": (0, -1), "kanan": (0, 1)}


def _level(grid: list[str], hint: str | None = None) -> dict:
    return {"grid": grid, "hint": hint}


CHAPTERS = [
    {
        "title": "Jalan lurus",
        "about": "Satu panah, satu lompatan.",
        "levels": [
            _level(["K.W"], hint="Wortelnya di kanan. Tekan ➡ sampai kelinci memakan wortel."),
            _level(["W..K"], hint="Sekarang wortelnya di kiri."),
            _level(["K", ".", "W"], hint="Wortelnya di bawah kelinci."),
            _level(["K..", "...", "..W"], hint="Kelinci bisa belok. Ke kanan dulu, lalu ke bawah."),
            _level(["W..", "...", "..K"]),
        ],
    },
    {
        "title": "Hindari batu",
        "about": "Kelinci tidak bisa melewati batu.",
        "levels": [
            _level(["K#W", "..."], hint="Ada batu 🪨 di jalan. Kelinci harus memutar lewat bawah."),
            _level(["K.#", "#.#", "#.W"]),
            _level(["K#..", ".#.#", "...W"]),
            _level(["..#W", ".#..", "K..#"]),
            _level(["K.#..", "#.#.#", "..#..", ".#..W", "...#."]),
        ],
    },
    {
        "title": "Labirin",
        "about": "Pikirkan jalannya dulu sebelum melompat.",
        "levels": [
            _level(["K.....", "#####.", "W....."], hint="Lihat dulu jalannya dari kelinci sampai wortel, baru melompat."),
            _level(["K.#...", "..#.#.", "#...#W"]),
            _level(["K.....", "#####.", "......", ".#####", "W....."]),
            _level(["K..#...", ".#.#.#.", ".#...#.", ".####.#", "......W"]),
            _level(["K#.....", ".#.###.", ".#...#.", ".###.#.", ".....#W"]),
        ],
    },
    {
        "title": "Banyak wortel",
        "about": "Makan semua wortel. Mana yang dimakan dulu supaya langkahnya paling sedikit?",
        "levels": [
            _level(["K.W.W"], hint="Semua wortel harus dimakan."),
            _level(["W...K...W"], hint="Ada wortel di kiri dan di kanan. Mana yang lebih dekat?"),
            _level(["K..W", "....", "W..."]),
            _level(["W.#.W", "..#..", "..K.."]),
            _level(["K...#W", ".##.#.", ".#W...", ".#.##.", "W....."]),
        ],
    },
]
LEVELS = [level for chapter in CHAPTERS for level in chapter["levels"]]


def _find(grid: list[str], mark: str) -> list[tuple[int, int]]:
    return [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == mark]


def _open(grid: list[str], r: int, c: int) -> bool:
    return 0 <= r < len(grid) and 0 <= c < len(grid[r]) and grid[r][c] != "#"


def play(level: dict, moves: list[str]) -> dict:
    """Jalankan tekanan panah anak. Hasilnya {"ok", "steps", "bumps"}; ok bila semua wortel termakan
    tepat di tekanan terakhir (tekanan sesudah selesai tidak mungkin terjadi)."""
    grid = level["grid"]
    (r, c), carrots = _find(grid, "K")[0], set(_find(grid, "W"))
    bumps = 0
    for i, move in enumerate(moves):
        dr, dc = DIRS[move]
        if _open(grid, r + dr, c + dc):
            r, c = r + dr, c + dc
            carrots.discard((r, c))
            if not carrots:
                return {"ok": i == len(moves) - 1, "steps": len(moves), "bumps": bumps}
        else:
            bumps += 1
    return {"ok": False, "steps": len(moves), "bumps": bumps}


def par(number: int, game: str = "kelinci") -> int:
    """Langkah tercepat untuk menyelesaikan level ini."""
    return shortest(tuple(GAMES[game]["levels"][number - 1]["grid"]))


@cache
def shortest(grid: tuple[str, ...]) -> int:
    """Langkah tercepat untuk mencapai semua W di peta ini."""
    start, carrots = _find(grid, "K")[0], _find(grid, "W")
    full = (1 << len(carrots)) - 1
    queue = [(0, start, 0)]
    seen = set()
    while queue:
        cost, (r, c), eaten = heapq.heappop(queue)
        if eaten == full:
            return cost
        if ((r, c), eaten) in seen:
            continue
        seen.add(((r, c), eaten))
        for dr, dc in DIRS.values():
            if _open(grid, r + dr, c + dc):
                spot = (r + dr, c + dc)
                now = eaten | (1 << carrots.index(spot) if spot in carrots else 0)
                heapq.heappush(queue, (cost + 1, spot, now))
    raise ValueError(f"Level {number} tidak bisa diselesaikan.")


def stars(number: int, steps: int, game: str = "kelinci") -> int:
    """3 bintang bila selangkah pun tidak terbuang, 2 bila hampir (2 langkah, atau 10% di peta besar), selain itu 1."""
    best = par(number, game)
    extra = steps - best
    return 3 if extra <= 0 else 2 if extra <= max(2, best // 10) else 1


# ---------- Labirin ----------


def maze(rows: int, cols: int, seed: int, loops: int = 0) -> list[str]:
    """Labirin `rows` x `cols` ruang, selalu sama untuk seed yang sama. Mulai di kiri atas (K), keluar di kanan
    bawah (W). Ruang ada di kotak genap; dinding di antaranya dibuka dengan menelusuri secara acak, jadi tiap
    ruang terhubung dengan tepat satu jalan. `loops` membuka dinding tambahan sehingga ada beberapa jalan,
    dan anak harus memilih yang terpendek."""
    rng = random.Random(seed)
    height, width = 2 * rows - 1, 2 * cols - 1
    grid = [["#"] * width for _ in range(height)]
    grid[0][0] = "."
    seen, stack = {(0, 0)}, [(0, 0)]
    while stack:
        r, c = stack[-1]
        nexts = [(r + dr, c + dc) for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0))
                 if 0 <= r + dr < rows and 0 <= c + dc < cols and (r + dr, c + dc) not in seen]
        if not nexts:
            stack.pop()
            continue
        nr, nc = rng.choice(nexts)
        grid[r + nr][c + nc] = "."  # dinding di antara dua ruang
        grid[2 * nr][2 * nc] = "."
        seen.add((nr, nc))
        stack.append((nr, nc))
    walls = [(r, c) for r in range(height) for c in range(width) if grid[r][c] == "#" and (r % 2) != (c % 2)]
    for r, c in rng.sample(walls, min(loops, len(walls))):
        grid[r][c] = "."
    grid[0][0], grid[-1][-1] = "K", "W"
    return ["".join(row) for row in grid]


# (baris, kolom, jalan tambahan) tiap level
MAZE_CHAPTERS = [
    {"title": "Labirin kecil", "about": "Lorong pendek dengan sedikit belokan.",
     "sizes": [(1, 3, 0), (2, 2, 0), (2, 3, 0), (3, 3, 0), (3, 3, 0)]},
    {"title": "Makin berliku", "about": "Ada jalan buntu. Lihat dulu ke mana lorongnya.",
     "sizes": [(3, 4, 0), (4, 4, 0), (4, 4, 0), (4, 5, 0), (5, 5, 0)]},
    {"title": "Banyak jalan", "about": "Ada beberapa jalan ke keju. Pilih yang paling pendek.",
     "sizes": [(5, 5, 2), (5, 6, 3), (6, 6, 3), (6, 6, 4), (6, 7, 4)]},
    {"title": "Labirin besar", "about": "Labirin paling besar. Rencanakan jalannya sebelum melangkah.",
     "sizes": [(7, 7, 4), (7, 8, 5), (8, 8, 5), (8, 9, 6), (9, 9, 6)]},
]
MAZE_LEVELS = []
for chapter in MAZE_CHAPTERS:
    chapter["levels"] = []
    for rows, cols, loops in chapter["sizes"]:
        level = {"grid": maze(rows, cols, seed=1000 + len(MAZE_LEVELS), loops=loops), "hint": None}
        chapter["levels"].append(level)
        MAZE_LEVELS.append(level)
MAZE_CHAPTERS[0]["levels"][0]["hint"] = "Tekan ➡ sampai tikus sampai ke keju."
MAZE_CHAPTERS[0]["levels"][1]["hint"] = "Lorongnya berbelok. Ikuti jalan yang terbuka."
MAZE_CHAPTERS[2]["levels"][0]["hint"] = "Sekarang ada lebih dari satu jalan. Mana yang paling pendek?"


# ---------- Lanjutkan pola ----------

PATTERN_SIZE = 4  # soal per level
COLORS = ["🔴", "🟡", "🔵", "🟢", "🟣", "🟠"]
SHAPES = ["⭐", "❤️", "🔷", "🌙", "☀️"]
ANIMALS = ["🐶", "🐱", "🐰", "🐸", "🐵", "🐼"]
FRUITS = ["🍎", "🍌", "🍇", "🍊", "🍓", "🍉"]

# (aturan, kumpulan gambar). Aturan huruf: AB berarti dua gambar bergantian. Aturan angka: (mulai, selisih).
PATTERN_CHAPTERS = [
    {
        "title": "Pola warna",
        "about": "Dua atau tiga warna bergantian.",
        "levels": [("AB", COLORS), ("AB", SHAPES), ("ABC", COLORS), ("AAB", COLORS)],
    },
    {
        "title": "Pola benda",
        "about": "Polanya makin panjang.",
        "levels": [("ABB", ANIMALS), ("ABC", FRUITS), ("AABB", ANIMALS), ("ABCD", FRUITS)],
    },
    {
        "title": "Pola angka",
        "about": "Angkanya naik atau turun dengan aturan yang sama.",
        "levels": [("+1", None), ("+2", None), ("-1", None), ("+10", None)],
    },
]
PATTERN_LEVELS = [level for chapter in PATTERN_CHAPTERS for level in chapter["levels"]]


def pattern_questions(number: int) -> list[dict]:
    """Soal satu level, selalu sama untuk level yang sama supaya server bisa memeriksa jawabannya.
    Tiap soal: {"items": [...], "options": [...], "answer": ...}; tanda tanya ada di "items" sebagai None."""
    rule, symbols = PATTERN_LEVELS[number - 1]
    rng = random.Random(number * 101)
    questions = []
    for q in range(PATTERN_SIZE):
        if symbols:
            letters = sorted(set(rule))
            seen = {tuple(x["items"]) for x in questions}
            while True:  # tiap soal dalam satu level memakai gambar yang berbeda
                chosen = dict(zip(letters, rng.sample(symbols, len(letters))))
                unit = [chosen[ch] for ch in rule]
                if not any(set(unit) <= set(items) for items in seen):
                    break
            length = max(6, 2 * len(unit) + 1)
            row = [unit[i % len(unit)] for i in range(length + 1)]
            hidden = length if q < 3 else rng.randrange(len(unit), length)  # soal terakhir: tanda tanya di tengah
            answer = row[hidden]
            wrong = [s for s in symbols if s != answer]
            options = [answer, *rng.sample([s for s in wrong if s in unit] or wrong, 1), *rng.sample([s for s in wrong if s not in unit], 1)]
        else:
            step = int(rule)
            first = rng.randrange(1, 6) if step > 0 else rng.randrange(8, 15)
            if step == 10:
                first = rng.randrange(1, 10)
            while first in {x["items"][0] for x in questions}:
                first += 1
            row = [first + step * i for i in range(6)]
            hidden = 5 if q < 3 else rng.randrange(2, 5)
            answer = row[hidden]
            options = [answer, answer + 1 if step != 1 else answer + 2, answer - step if answer - step > 0 else answer + step * 2]
            options = list(dict.fromkeys(options))
            while len(options) < 3:
                options.append(answer + len(options) * 3)
        rng.shuffle(options)
        questions.append({"items": [None if i == hidden else x for i, x in enumerate(row[: max(hidden + 1, 6)])], "options": options, "answer": answer})
    return questions


def pattern_stars(mistakes: int) -> int:
    return 3 if mistakes == 0 else 2 if mistakes == 1 else 1


# ---------- Ketik nama gambar ----------
# Anak melihat gambar, lalu mengetik nama gambarnya huruf demi huruf. Huruf yang salah tidak masuk ke kotak
# dan dihitung sebagai kesalahan. Aturannya harus sama dengan typeKey() di FE/src/games.js.

MAX_KEYS = 200  # tekanan tombol paling banyak untuk satu kata

# (gambar, kata) tiap level
WORD_CHAPTERS = [
    {
        "title": "Kata pendek",
        "about": "Tiga huruf saja.",
        "levels": [
            [("🔥", "api"), ("🚌", "bus"), ("🍰", "kue"), ("🍵", "teh")],
            [("🍜", "mie"), ("👜", "tas"), ("⏰", "jam"), ("🍠", "ubi")],
        ],
    },
    {
        "title": "Empat huruf",
        "about": "Benda dan hewan di sekitar kita.",
        "levels": [
            [("⚽", "bola"), ("📖", "buku"), ("🐟", "ikan"), ("🐴", "kuda")],
            [("🐄", "sapi"), ("🥛", "susu"), ("🍞", "roti"), ("🍚", "nasi")],
            [("🍎", "apel"), ("🦷", "gigi"), ("☕", "kopi"), ("🐔", "ayam")],
            [("🦶", "kaki"), ("🐍", "ular"), ("🧢", "topi"), ("👁️", "mata")],
        ],
    },
    {
        "title": "Lima huruf",
        "about": "Katanya makin panjang. Ucapkan pelan-pelan sambil mengetik.",
        "levels": [
            [("🚗", "mobil"), ("🌸", "bunga"), ("🏠", "rumah"), ("🔑", "kunci")],
            [("🌙", "bulan"), ("🚢", "kapal"), ("🐜", "semut"), ("🍊", "jeruk")],
            [("🍅", "tomat"), ("🐘", "gajah"), ("🦆", "bebek"), ("🐸", "katak")],
            [("🐭", "tikus"), ("🍍", "nanas"), ("🎹", "piano"), ("🚀", "roket")],
        ],
    },
    {
        "title": "Kata panjang",
        "about": "Enam huruf atau lebih.",
        "levels": [
            [("🐈", "kucing"), ("🍌", "pisang"), ("☂️", "payung"), ("🚲", "sepeda")],
            [("🥕", "wortel"), ("🚆", "kereta"), ("🍇", "anggur"), ("🐒", "monyet")],
            [("🐰", "kelinci"), ("🐯", "harimau"), ("✂️", "gunting"), ("✈️", "pesawat")],
            [("🦒", "jerapah"), ("🍉", "semangka"), ("🌈", "pelangi"), ("☎️", "telepon")],
        ],
    },
]
WORD_LEVELS = [level for chapter in WORD_CHAPTERS for level in chapter["levels"]]


# ---------- Huruf yang hilang ----------
# Sama dengan Ketik nama gambar, tetapi sebagian huruf sudah tampil; anak mengetik huruf yang hilang saja.
# "hidden": banyaknya huruf yang hilang, dari panjang kata. Huruf pertama selalu tampil bila ada yang tampil.

MISSING_CHAPTERS = [
    {
        "title": "Satu huruf hilang",
        "about": "Kata pendek, hanya satu huruf yang hilang.",
        "hidden": lambda n: 1,
        "levels": [
            [("🦈", "hiu"), ("🍐", "pir"), ("🐷", "babi"), ("🍯", "madu")],
            [("🐛", "ulat"), ("🧀", "keju"), ("👕", "baju"), ("🦌", "rusa")],
            [("🍃", "daun"), ("🥝", "kiwi"), ("🦜", "beo"), ("🎁", "kado")],
        ],
    },
    {
        "title": "Dua huruf hilang",
        "about": "Kata lima huruf, dua hurufnya hilang.",
        "hidden": lambda n: 2,
        "levels": [
            [("🦁", "singa"), ("🐑", "domba"), ("🐊", "buaya"), ("🦓", "zebra")],
            [("🐌", "siput"), ("🍋", "lemon"), ("🥚", "telur"), ("🧂", "garam")],
            [("🛏️", "kasur"), ("🚪", "pintu"), ("💡", "lampu"), ("🎈", "balon")],
            [("🌳", "pohon"), ("🌊", "ombak"), ("❄️", "salju"), ("🎸", "gitar")],
        ],
    },
    {
        "title": "Setengah hilang",
        "about": "Separuh hurufnya hilang. Ucapkan katanya pelan-pelan.",
        "hidden": lambda n: (n + 1) // 2,
        "levels": [
            [("🦊", "rubah"), ("🐨", "koala"), ("⚡", "petir"), ("🐝", "lebah")],
            [("🐙", "gurita"), ("🐦", "burung"), ("🥭", "mangga"), ("🥥", "kelapa")],
            [("🌽", "jagung"), ("⛰️", "gunung"), ("👖", "celana"), ("👟", "sepatu")],
        ],
    },
    {
        "title": "Hampir semua hilang",
        "about": "Kata panjang, hanya huruf pertama yang tampil.",
        "hidden": lambda n: n - 1,
        "levels": [
            [("🥔", "kentang"), ("🍪", "biskuit"), ("⭐", "bintang"), ("🐧", "penguin")],
            [("🐻", "beruang"), ("🥁", "gendang"), ("🐐", "kambing"), ("🦀", "kepiting")],
            [("☀️", "matahari"), ("🐺", "serigala"), ("👓", "kacamata"), ("📺", "televisi")],
        ],
    },
]
MISSING_LEVELS = []
for chapter in MISSING_CHAPTERS:
    hidden = chapter.pop("hidden")
    for items in chapter["levels"]:
        level = []
        for picture, word in items:
            rng = random.Random(f"{word}-{len(MISSING_LEVELS)}")  # selalu sama, supaya server bisa memeriksa
            gone = set(rng.sample(range(1, len(word)), hidden(len(word))))
            level.append((picture, word, "".join("_" if i in gone else ch for i, ch in enumerate(word))))
        MISSING_LEVELS.append(level)
    chapter["levels"] = MISSING_LEVELS[-len(chapter["levels"]):]


def typing_items(game: str, number: int) -> list[tuple[str, str, str]]:
    """(gambar, kata, tampilan) tiap soal Ketik nama gambar atau Huruf yang hilang. Di tampilan, _ adalah huruf
    yang harus diketik; Ketik nama gambar menyembunyikan semua huruf."""
    if game == "hilang":
        return MISSING_LEVELS[number - 1]
    return [(picture, word, "_" * len(word)) for picture, word in WORD_LEVELS[number - 1]]


def to_type(word: str, shown: str) -> str:
    """Huruf yang harus diketik, berurutan dari kiri."""
    return "".join(ch for ch, mark in zip(word, shown) if mark == "_")


TYPING_GAMES = ("ketik", "hilang")  # dimainkan dengan mengetik huruf, memakai type_word()


def type_word(word: str, keys: str) -> dict:
    """Jalankan tekanan tombol anak untuk satu kata. Huruf yang benar mengisi kotak berikutnya, yang salah
    dihitung sebagai kesalahan. Hasilnya {"ok", "keys", "mistakes"}; ok bila kata selesai tepat di tekanan terakhir."""
    filled = mistakes = 0
    for i, key in enumerate(keys):
        if key == word[filled]:
            filled += 1
            if filled == len(word):
                return {"ok": i == len(keys) - 1, "keys": len(keys), "mistakes": mistakes}
        else:
            mistakes += 1
    return {"ok": False, "keys": len(keys), "mistakes": mistakes}


def typing_stars(mistakes: int) -> int:
    """3 bintang tanpa salah, 2 bila salah paling banyak 2 huruf, selain itu 1."""
    return 3 if mistakes == 0 else 2 if mistakes <= 2 else 1


# ---------- Cocokkan gambar ----------
# Kartu tertutup di meja. Anak membuka dua kartu bergantian; kalau sama (atau gambar dengan namanya), kartu tetap
# terbuka. Yang diukur selain langkah adalah "lupa": kartu pasangannya sudah pernah terlihat, tetapi anak membuka
# kartu lain. Aturannya harus sama dengan matchFlip() di FE/src/pages/Games.jsx.

MAX_FLIPS = 400
MATCH_ANIMALS = ["🐶", "🐱", "🐰", "🐸", "🐵", "🐼", "🦁", "🐯", "🐮", "🐷", "🐔", "🐧"]
MATCH_THINGS = ["🍎", "🍌", "🍇", "🍓", "🚗", "🚲", "⚽", "🎈", "⭐", "🌈", "🌸", "🍦"]
# Gambar dan namanya: anak harus membaca kata untuk menemukan pasangannya.
MATCH_WORDS = [
    ("🐟", "ikan"), ("🐄", "sapi"), ("🍞", "roti"), ("⚽", "bola"), ("📖", "buku"), ("🐴", "kuda"),
    ("🍚", "nasi"), ("🧢", "topi"), ("🚗", "mobil"), ("🌸", "bunga"), ("🏠", "rumah"), ("🌙", "bulan"),
]
MATCH_CHAPTERS = [
    {"title": "Gambar kembar", "about": "Sedikit kartu dulu. Ingat letak tiap gambar.", "levels": [(3, MATCH_ANIMALS, False), (4, MATCH_THINGS, False), (6, MATCH_ANIMALS, False)]},
    {"title": "Lebih banyak kartu", "about": "Kartunya makin banyak. Buka pelan-pelan dan ingat baik-baik.", "levels": [(8, MATCH_THINGS, False), (10, MATCH_ANIMALS, False), (12, MATCH_THINGS, False)]},
    {"title": "Gambar dan namanya", "about": "Pasangan gambar adalah kartu bertulisan namanya. Baca katanya!", "levels": [(4, MATCH_WORDS, True), (6, MATCH_WORDS, True), (8, MATCH_WORDS, True)]},
]
MATCH_LEVELS = [level for chapter in MATCH_CHAPTERS for level in chapter["levels"]]


@cache
def match_cards(number: int) -> tuple[tuple[str, str], ...]:
    """Kartu satu level, selalu sama supaya server bisa memeriksa: (kunci pasangan, yang tampil), sudah diacak."""
    pairs, pool, words = MATCH_LEVELS[number - 1]
    rng = random.Random(f"cocok-{number}")
    chosen = rng.sample(pool, pairs)
    cards = [(str(i), item[0]) for i, item in enumerate(chosen)] + [(str(i), item[1] if words else item) for i, item in enumerate(chosen)]
    rng.shuffle(cards)
    return tuple(cards)


def match_play(cards, flips: list[int]) -> dict:
    """
    Jalankan kartu yang dibuka anak, dua-dua. Hasilnya {"ok", "turns", "lapses"}: ok bila semua pasangan ketemu
    tepat di kartu terakhir; turns = giliran membuka dua kartu; lapses = giliran yang kartu pasangannya sudah pernah
    terlihat tetapi kartu lain yang dibuka.
    """
    matched: set[int] = set()
    seen: set[int] = set()
    turns = lapses = 0
    if len(flips) % 2 or len(flips) > MAX_FLIPS:
        return {"ok": False, "turns": 0, "lapses": 0}
    for first, second in zip(flips[::2], flips[1::2]):
        if any(not 0 <= i < len(cards) or i in matched for i in (first, second)) or first == second or len(matched) == len(cards):
            return {"ok": False, "turns": turns, "lapses": lapses}
        turns += 1
        partner = next(i for i, c in enumerate(cards) if c[0] == cards[first][0] and i != first)
        if partner in seen and second != partner:
            lapses += 1
        seen.update((first, second))
        if cards[first][0] == cards[second][0]:
            matched.update((first, second))
    return {"ok": len(matched) == len(cards), "turns": turns, "lapses": lapses}


def match_stars(number: int, lapses: int) -> int:
    """3 bintang tanpa lupa; 2 bila lupa paling banyak seperempat jumlah pasangan (minimal 1); selain itu 1."""
    pairs = MATCH_LEVELS[number - 1][0]
    return 3 if lapses == 0 else 2 if lapses <= max(1, pairs // 4) else 1


# ---------- Tangkap fokus ----------
# Hewan muncul satu per satu di lubang kebun. "hanya": ketuk hanya target; "kecuali": ketuk semua kecuali target.
# Urutannya selalu sama untuk level yang sama, supaya server bisa menghitung ulang ketukan anak.
# Yang diukur: target yang terlewat (perhatian), ketukan yang salah (menahan diri), dan waktu reaksi beserta
# kestabilannya. Jawaban anak per hewan: "" bila tidak diketuk, atau milidetik sejak hewan muncul.

FOCUS_HOLES = 9  # kebun 3 × 3
FOCUS_GAP_MS = 450  # jeda antarhewan
FOCUS_CHAPTERS = [
    {
        "title": "Ketuk si target",
        "about": "Ketuk hanya hewan yang diminta. Yang lain biarkan saja.",
        "levels": [
            {"rule": "hanya", "target": "🐸", "others": ["🐶", "🐱", "🐰"], "items": 15, "ms": 1700, "go": 0.45},
            {"rule": "hanya", "target": "⭐", "others": ["🌙", "☀️", "❤️"], "items": 18, "ms": 1500, "go": 0.45},
            {"rule": "hanya", "target": "🐵", "others": ["🐶", "🐼", "🐯", "🐷"], "items": 20, "ms": 1350, "go": 0.4},
        ],
    },
    {
        "title": "Mirip tapi beda",
        "about": "Hewannya mirip-mirip dan muncul lebih cepat. Lihat baik-baik sebelum mengetuk!",
        "levels": [
            {"rule": "hanya", "target": "🐸", "others": ["🐢", "🦎", "🐊"], "items": 20, "ms": 1300, "go": 0.4},
            {"rule": "hanya", "target": "🍎", "others": ["🍅", "🍒", "🍓"], "items": 22, "ms": 1200, "go": 0.4},
            {"rule": "hanya", "target": "🐝", "others": ["🐞", "🦋", "🐛"], "items": 24, "ms": 1100, "go": 0.35},
        ],
    },
    {
        "title": "Semua kecuali",
        "about": "Aturannya dibalik: ketuk semua, kecuali yang dilarang. Tahan jarimu saat ia muncul!",
        "levels": [
            {"rule": "kecuali", "target": "🐍", "others": ["🐰", "🐥", "🐶", "🐱"], "items": 20, "ms": 1300, "go": 0.75},
            {"rule": "kecuali", "target": "💣", "others": ["🍎", "🍌", "🍇", "🍊"], "items": 24, "ms": 1100, "go": 0.75},
            {"rule": "kecuali", "target": "🐍", "others": ["🐛", "🦎", "🐢", "🐸"], "items": 28, "ms": 950, "go": 0.75},
        ],
    },
]
FOCUS_LEVELS = [level for chapter in FOCUS_CHAPTERS for level in chapter["levels"]]


@cache
def focus_items(number: int) -> tuple[dict, ...]:
    """Urutan hewan satu level: {"hole", "shown", "tap" (harus diketuk?), "ms" (lama muncul)}."""
    level = FOCUS_LEVELS[number - 1]
    rng = random.Random(f"fokus-{number}")
    count = level["items"]
    taps = round(count * level["go"])
    plan = [True] * taps + [False] * (count - taps)
    while True:
        rng.shuffle(plan)
        if plan[0] and plan[1]:  # mulai dengan yang mudah: dua hewan pertama harus diketuk
            break
    items, last = [], None
    for tap in plan:
        hole = rng.choice([h for h in range(FOCUS_HOLES) if h != last])
        last = hole
        is_target = tap if level["rule"] == "hanya" else not tap
        shown = level["target"] if is_target else rng.choice(level["others"])
        items.append({"hole": hole, "shown": shown, "tap": tap, "ms": level["ms"]})
    return tuple(items)


def focus_play(number: int, answers: list[str]) -> dict | None:
    """
    Hitung ulang ketukan anak. Hasilnya {"hits", "misses", "false_taps", "rt_ms", "rt_sd_ms"}, atau None bila
    jawabannya tidak cocok dengan levelnya (jumlahnya salah atau waktunya di luar lama hewan muncul).
    """
    items = focus_items(number)
    if len(answers) != len(items):
        return None
    hits, misses, false_taps, times = 0, 0, 0, []
    for item, answer in zip(items, answers):
        if answer == "":
            misses += item["tap"]
            continue
        if not answer.isdigit() or int(answer) > item["ms"] + 100:
            return None
        if item["tap"]:
            hits += 1
            times.append(int(answer))
        else:
            false_taps += 1
    mean = round(sum(times) / len(times)) if times else None
    spread = round((sum((t - mean) ** 2 for t in times) / len(times)) ** 0.5) if times else None
    return {"hits": hits, "misses": misses, "false_taps": false_taps, "rt_ms": mean, "rt_sd_ms": spread}


def focus_stars(misses: int, false_taps: int) -> int:
    """3 bintang tanpa terlewat dan tanpa salah ketuk; 2 bila paling banyak 2; selain itu 1."""
    errors = misses + false_taps
    return 3 if errors == 0 else 2 if errors <= 2 else 1


GAMES = {
    "pola": {
        "title": "Lanjutkan pola",
        "about": "Tebak gambar atau angka yang hilang dari barisan yang berulang.",
        "goal": "Temukan aturan barisannya, lalu pilih gambar yang seharusnya ada di tanda tanya.",
        "how": [
            ["👀", "Lihat barisannya dari kiri ke kanan. Gambarnya berulang dengan aturan yang sama."],
            ["❓", "Ada satu kotak bertanda tanya. Gambar apa yang seharusnya ada di sana?"],
            ["👆", "Pilih jawabannya di bawah. Kalau belum tepat, coba lagi."],
            ["⭐", "Ada 4 soal tiap level. Benar di percobaan pertama, bintangnya penuh."],
        ],
        "benefit": "Melatih mengenali pola dan aturan, dasar berpikir logis dan matematika. "
        "Ajak anak mengucapkan polanya keras-keras, misalnya: merah, biru, merah, biru, berikutnya?",
        "example": "🔴-🔵-🔴-?",
        "chapters": PATTERN_CHAPTERS,
        "levels": PATTERN_LEVELS,
    },
    "labirin": {
        "title": "Labirin",
        "about": "Bawa tikus keluar dari labirin menuju keju, dari yang kecil sampai yang besar.",
        "goal": "Bantu tikus 🐭 menemukan jalan keluar menuju keju 🧀 dengan langkah paling sedikit.",
        "how": [
            ["⌨️", "Tekan tombol panah di keyboard, atau ketuk panah di layar. Tikus melangkah satu kotak."],
            ["🧱", "Dinding tidak bisa dilewati. Menabrak dinding tetap dihitung satu langkah."],
            ["👀", "Lihat dulu seluruh labirin, cari jalan dari tikus ke keju, baru melangkah."],
            ["⭐", "Langkahnya sama dengan jalan terpendek, bintangnya penuh."],
        ],
        "benefit": "Melatih melihat keseluruhan masalah sebelum bertindak, mengenali jalan buntu, dan memilih jalan "
        "terpendek. Ukurannya sama dengan Kelinci: langkah dibanding jalan terpendek, menabrak, dan waktu berpikir. "
        "Ajak anak menelusuri jalannya dengan jari di layar sebelum mulai.",
        "example": "🐭-🧱-🧀",
        "chapters": MAZE_CHAPTERS,
        "levels": MAZE_LEVELS,
    },
    "kelinci": {
        "title": "Kelinci cari wortel",
        "about": "Lompat dengan tombol panah, makan semua wortel dengan langkah sesedikit mungkin.",
        "goal": "Bantu kelinci 🐰 memakan semua wortel 🥕 dengan langkah paling sedikit.",
        "how": [
            ["⌨️", "Tekan tombol panah di keyboard, atau ketuk panah di layar. Kelinci melompat satu kotak."],
            ["🥕", "Lompat ke semua wortel sampai habis termakan."],
            ["🪨", "Batu dan tepi peta tidak bisa dilewati. Menabrak tetap dihitung satu langkah."],
            ["⭐", "Cari jalan dengan langkah paling sedikit. Sama dengan langkah tercepat, bintangnya penuh."],
        ],
        "benefit": "Melatih merencanakan jalan sebelum bertindak dan memilih jalan terpendek, dasar berpikir logis. "
        "Di Perkembangan terlihat langkah anak dibanding langkah tercepat, berapa kali menabrak, dan berapa lama "
        "anak berpikir sebelum melangkah. Bantu dengan bertanya, bukan memberi tahu: kelinci harus ke mana dulu?",
        "example": "🐰-➡-🥕",
        "chapters": CHAPTERS,
        "levels": LEVELS,
    },
    "ketik": {
        "title": "Ketik nama gambar",
        "about": "Lihat gambarnya, lalu ketik namanya huruf demi huruf.",
        "goal": "Ketik nama gambar dengan huruf yang tepat, secepat dan seteliti mungkin.",
        "how": [
            ["🖼️", "Lihat gambarnya. Ada kotak kosong di bawahnya, satu kotak untuk satu huruf."],
            ["⌨️", "Ketik hurufnya di keyboard. Di HP atau tablet, ketuk kotaknya supaya keyboard muncul."],
            ["🔔", "Huruf benar berbunyi ting dan masuk ke kotak. Huruf salah berbunyi tetot dan dihitung salah."],
            ["⭐", "Ada 4 gambar tiap level. Tanpa salah satu huruf pun, bintangnya penuh."],
        ],
        "benefit": "Melatih mengenal huruf, mengeja, dan menghubungkan bunyi kata dengan tulisannya. "
        "Di Perkembangan terlihat ketepatan huruf, banyaknya salah, dan kecepatan mengetik. "
        "Ajak anak mengucapkan nama gambarnya dulu, lalu mengeja pelan-pelan: k-u-e, kue.",
        "example": "🍰-k-u-e",
        "chapters": WORD_CHAPTERS,
        "levels": WORD_LEVELS,
    },
    "hilang": {
        "title": "Huruf yang hilang",
        "about": "Lengkapi nama gambar yang sebagian hurufnya hilang.",
        "goal": "Lihat gambar dan hurufnya, lalu ketik huruf yang hilang sampai kata lengkap.",
        "how": [
            ["🖼️", "Lihat gambarnya. Di bawahnya ada nama gambar, tetapi ada kotak yang kosong."],
            ["⌨️", "Ketik huruf yang hilang, dari kiri ke kanan. Di HP atau tablet, ketuk kotaknya supaya keyboard muncul."],
            ["🔔", "Huruf benar berbunyi ting dan masuk ke kotak. Huruf salah berbunyi tetot dan dihitung salah."],
            ["📈", "Makin tinggi levelnya, makin banyak huruf yang hilang dan katanya makin panjang."],
        ],
        "benefit": "Melatih mendengar bunyi huruf di dalam kata dan mengeja, langkah sebelum anak bisa menulis kata "
        "sendiri. Di Perkembangan terlihat ketepatan huruf, banyaknya salah, dan kecepatannya. "
        "Ajak anak mengucapkan katanya pelan-pelan sambil menunjuk kotak yang kosong: ka-sur, huruf apa yang hilang?",
        "example": "🦁-s-_-n-g-a",
        "chapters": MISSING_CHAPTERS,
        "levels": MISSING_LEVELS,
    },
    "cocok": {
        "title": "Cocokkan gambar",
        "about": "Buka dua kartu dan temukan pasangannya. Ingat letak tiap gambar!",
        "goal": "Temukan semua pasangan kartu dengan membuka kartu sesedikit mungkin.",
        "how": [
            ["👆", "Ketuk satu kartu untuk membukanya, lalu ketuk satu kartu lagi."],
            ["🎉", "Kalau gambarnya sama, kartunya tetap terbuka. Kalau beda, kartunya tertutup lagi."],
            ["🧠", "Ingat gambar yang sudah pernah terlihat, supaya tidak perlu menebak lagi."],
            ["⭐", "Tidak pernah lupa letak kartu yang sudah terlihat, bintangnya penuh."],
        ],
        "benefit": "Melatih daya ingat, konsentrasi, dan perhatian pada detail. Di bab terakhir anak mencocokkan gambar "
        "dengan namanya, jadi sekaligus berlatih membaca. Di Perkembangan terlihat berapa kali anak lupa letak kartu "
        "yang sudah pernah terlihat. Ajak anak menyebut gambarnya keras-keras saat membuka kartu: kucing di pojok!",
        "example": "🃏-🐶-🐶",
        "chapters": MATCH_CHAPTERS,
        "levels": MATCH_LEVELS,
    },
    "fokus": {
        "title": "Tangkap fokus",
        "about": "Hewan muncul di kebun. Ketuk yang benar secepatnya, tahan jarimu untuk yang lain!",
        "goal": "Ketuk setiap hewan yang diminta sebelum ia sembunyi, tanpa mengetuk hewan lain.",
        "how": [
            ["👀", "Baca aturannya di atas, misalnya: ketuk hanya 🐸. Lalu tekan Mulai."],
            ["👆", "Hewan muncul satu per satu di lubang. Ketuk hewan yang benar secepatnya, atau tekan Spasi."],
            ["✋", "Hewan yang lain jangan diketuk. Tahan jarimu!"],
            ["⭐", "Tidak ada yang terlewat dan tidak ada yang salah ketuk, bintangnya penuh."],
        ],
        "benefit": "Melatih fokus, perhatian yang terjaga, dan kemampuan menahan diri supaya tidak asal bertindak. "
        "Di Perkembangan dan Potensi terlihat target yang terlewat (perhatian), salah ketuk (menahan diri), dan "
        "seberapa stabil waktu reaksinya. Mainkan di tempat tenang, tanpa TV atau suara ramai.",
        "example": "🕳️-🐸-👆",
        "chapters": FOCUS_CHAPTERS,
        "levels": FOCUS_LEVELS,
    },
}


GRID_GAMES = ("kelinci", "labirin")  # dimainkan dengan panah di peta, memakai play() dan par()


def catalog(game: str) -> dict:
    """Isi permainan untuk FE: tujuan, cara bermain, bab, dan level."""
    info = GAMES[game]
    number = 0
    chapters = []
    for chapter in info["chapters"]:
        levels = []
        for level in chapter["levels"]:
            number += 1
            if game in GRID_GAMES:
                levels.append({**level, "number": number, "par": par(number, game)})
            elif game in TYPING_GAMES:
                levels.append({"number": number, "words": [list(item) for item in typing_items(game, number)]})
            elif game == "fokus":
                info_level = FOCUS_LEVELS[number - 1]
                levels.append({
                    "number": number, "rule": info_level["rule"], "target": info_level["target"],
                    "focus": [{"hole": i["hole"], "shown": i["shown"], "ms": i["ms"]} for i in focus_items(number)],
                    "par": sum(i["tap"] for i in focus_items(number)),
                })
            elif game == "cocok":
                levels.append({"number": number, "cards": [list(card) for card in match_cards(number)], "par": len(match_cards(number)) // 2})
            else:
                levels.append({"number": number, "questions": pattern_questions(number)})
        chapters.append({"title": chapter["title"], "about": chapter["about"], "levels": levels})
    keys = ("title", "about", "goal", "how", "benefit", "example")
    return {"id": game, **{k: info[k] for k in keys}, "chapters": chapters}
