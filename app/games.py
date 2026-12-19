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
            else:
                levels.append({"number": number, "questions": pattern_questions(number)})
        chapters.append({"title": chapter["title"], "about": chapter["about"], "levels": levels})
    keys = ("title", "about", "goal", "how", "benefit", "example")
    return {"id": game, **{k: info[k] for k in keys}, "chapters": chapters}
