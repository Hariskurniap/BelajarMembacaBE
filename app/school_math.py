"""Materi Matematika SD kelas 1-3. Soalnya dibuat oleh fungsi, sehingga tidak habis diulang.

Tiap fungsi soal menerima random.Random dan menghasilkan Question. Hasilnya harus hanya bergantung
pada `r`, karena server membuat ulang soal yang sama dari benihnya saat menilai jawaban.
"""

from random import Random

from .school_types import Question, Skill, Unit, bank

THINGS = ["🍎", "🍊", "⭐", "🐟", "🌸", "⚽", "🍪", "🐥"]
NAMES = ["Ani", "Budi", "Siti", "Danu", "Rina", "Tono"]
ITEMS = ["kelereng", "permen", "buku", "stiker", "pensil", "kue"]


def number(r: Random, prompt: str, answer: int, picture: str | None = None, steps=(1, 2), unit: str = "") -> Question:
    """Soal berjawaban bilangan; pengecohnya meleset sebesar salah satu `steps`."""
    near = sorted({answer + s * sign for s in steps for sign in (1, -1)} - {answer})
    wrong = r.sample([n for n in near if n >= 0], 2)
    return Question(prompt, f"{answer}{unit}", [f"{n}{unit}" for n in wrong], picture)


def row(thing: str, count: int) -> str:
    """Benda berjajar, lima sebaris supaya mudah dihitung."""
    return "\n".join(thing * min(5, count - i) for i in range(0, count, 5))


# ---------- Membilang ----------


def count_things(low: int, high: int):
    def make(r: Random) -> Question:
        n = r.randint(low, high)
        return number(r, "Ada berapa?", n, row(r.choice(THINGS), n))

    return make


def neighbour(low: int, high: int):
    def make(r: Random) -> Question:
        n = r.randint(low + 1, high - 1)
        if r.random() < 0.5:
            return number(r, f"Bilangan setelah {n} adalah …", n + 1, steps=(1, 2))
        return number(r, f"Bilangan sebelum {n} adalah …", n - 1, steps=(1, 2))

    return make


def tens_and_ones(low: int, high: int):
    def make(r: Random) -> Question:
        n = r.randint(low, high)
        tens, ones = divmod(n, 10)
        kind = r.randrange(3)
        if kind == 0:
            return number(r, f"{n} = {tens} puluhan dan … satuan", ones)
        if kind == 1:
            return number(r, f"{n} = … puluhan dan {ones} satuan", tens)
        return number(r, f"{tens} puluhan dan {ones} satuan adalah …", n, steps=(1, 10))

    return make


def missing_in_order(low: int, high: int):
    def make(r: Random) -> Question:
        start = r.randint(low, high - 4)
        gap = r.randint(1, 3)
        shown = ", ".join("…" if i == gap else str(start + i) for i in range(5))
        return number(r, f"Bilangan yang hilang: {shown}", start + gap, steps=(1, 2, 10))

    return make


def compare(low: int, high: int):
    def make(r: Random) -> Question:
        numbers = r.sample(range(low, high + 1), 3)
        word, best = r.choice([("terbesar", max), ("terkecil", min)])
        answer = best(numbers)
        return Question(f"Mana bilangan yang {word}?", str(answer), [str(n) for n in numbers if n != answer])

    return make


# ---------- Operasi hitung ----------


def join_groups(r: Random) -> Question:
    a, b = r.randint(1, 5), r.randint(1, 5)
    thing = r.choice(THINGS)
    return number(r, f"{a} + {b} = …", a + b, f"{thing * a}\n{thing * b}")


def add(low: int, high: int, story: bool = False):
    """Jumlahnya di antara low dan high."""

    def make(r: Random) -> Question:
        total = r.randint(low, high)
        a = r.randint(1, total - 1)
        b = total - a
        if story:
            who, what = r.choice(NAMES), r.choice(ITEMS)
            return number(r, f"{who} punya {a} {what}, lalu diberi {b} lagi. Berapa {what} {who} sekarang?", total)
        return number(r, f"{a} + {b} = …", total, steps=(1, 2) if high <= 20 else (1, 2, 10))

    return make


def subtract(low: int, high: int, story: bool = False):
    """Bilangan yang dikurangi di antara low dan high."""

    def make(r: Random) -> Question:
        total = r.randint(low, high)
        b = r.randint(1, total - 1)
        if story:
            who, what = r.choice(NAMES), r.choice(ITEMS)
            return number(r, f"{who} punya {total} {what}. Sebanyak {b} diberikan kepada teman. Berapa sisanya?", total - b)
        return number(r, f"{total} − {b} = …", total - b, steps=(1, 2) if high <= 20 else (1, 2, 10))

    return make


def take_away(r: Random) -> Question:
    total = r.randint(3, 10)
    b = r.randint(1, total - 1)
    thing = r.choice(THINGS)
    return number(r, f"{total} diambil {b}. Sisanya …", total - b, row(thing, total))


def difference(r: Random) -> Question:
    big = r.randint(3, 10)
    small = r.randint(1, big - 1)
    one, two = r.sample(NAMES, 2)
    what = r.choice(ITEMS)
    return number(r, f"{one} punya {big} {what}. {two} punya {small}. Berapa selisihnya?", big - small)


def multiply(r: Random) -> Question:
    a, b = r.randint(2, 10), r.randint(2, 10)
    return number(r, f"{a} × {b} = …", a * b, steps=(1, a, b))


def divide(r: Random) -> Question:
    a, b = r.randint(2, 10), r.randint(2, 10)
    return number(r, f"{a * b} : {b} = …", a)


def place_value(r: Random) -> Question:
    digits = r.sample(range(1, 10), 3)
    n = int("".join(map(str, digits)))
    i = r.randrange(3)
    if r.random() < 0.5:
        return Question(
            f"Pada bilangan {n}, angka {digits[i]} menempati nilai …",
            ["ratusan", "puluhan", "satuan"][i],
            [x for j, x in enumerate(["ratusan", "puluhan", "satuan"]) if j != i],
        )
    values = [digits[i] * k for k in (100, 10, 1)]
    return Question(f"Pada bilangan {n}, nilai angka {digits[i]} adalah …", str(values[i]), [str(v) for j, v in enumerate(values) if j != i])


def unknown_addend(r: Random) -> Question:
    a, x = r.randint(5, 50), r.randint(5, 49)
    shown = f"{a} + … = {a + x}" if r.random() < 0.5 else f"… + {a} = {a + x}"
    return number(r, shown, x, steps=(1, 2, 10))


def unknown_in_subtraction(r: Random) -> Question:
    left, x = r.randint(5, 50), r.randint(5, 49)
    if r.random() < 0.5:
        return number(r, f"{left + x} − … = {left}", x, steps=(1, 2, 10))
    return number(r, f"… − {x} = {left}", left + x, steps=(1, 2, 10))


# ---------- Bentuk ----------

SHAPES = {"segitiga": "🔺🔻", "persegi": "🟦🟥🟨🟩", "lingkaran": "🔵🔴🟡🟢"}
CORNERS = {"segitiga": 3, "persegi": 4, "persegi panjang": 4, "segi lima": 5, "segi enam": 6}


def shape_name(r: Random) -> Question:
    name = r.choice(list(SHAPES))
    return Question("Bentuk apa ini?", name, [s for s in SHAPES if s != name], r.choice(SHAPES[name]))


def shape_parts(r: Random) -> Question:
    name = r.choice(list(CORNERS))
    return number(r, f"Berapa banyak {r.choice(['sisi', 'sudut'])} {name}?", CORNERS[name])


# ---------- Pengukuran ----------


def compare_bars(r: Random) -> Question:
    a, b = r.sample(range(2, 9), 2)
    word, best = r.choice([("lebih panjang", max), ("lebih pendek", min)])
    answer = "A" if best(a, b) == a else "B"
    return Question(f"Pita mana yang {word}?", answer, ["B" if answer == "A" else "A", "sama panjang"], f"A {'🟩' * a}\nB {'🟧' * b}")


def measure_with_clips(r: Random) -> Question:
    n = r.randint(3, 9)
    what = r.choice(["Pensil", "Sendok", "Buku", "Penggaris"])
    return number(r, f"{what} ini sepanjang berapa kotak?", n, "🟦" * n)


CLOCKS = "🕐🕑🕒🕓🕔🕕🕖🕗🕘🕙🕚🕛"


def read_clock(r: Random) -> Question:
    """Jam tepat saja, seperti di buku kelas 2."""
    hour, *others = r.sample(range(1, 13), 3)
    return Question("Pukul berapa ini?", f"pukul {hour}", [f"pukul {n}" for n in others], CLOCKS[hour - 1])


def convert(pairs):
    def make(r: Random) -> Question:
        big, small, factor = r.choice(pairs)
        n = r.randint(2, 9)
        if r.random() < 0.5:
            wrong = [n * k for k in (10, 100, 1000) if k != factor]
            return Question(f"{n} {big} = … {small}", str(n * factor), [str(w) for w in wrong])
        return number(r, f"{n * factor} {small} = … {big}", n)

    return make


# ---------- Pecahan, pola, data ----------


def fraction_picture(r: Random) -> Question:
    colour = r.choice("🟦🟥🟨🟩🟧🟪")
    name, shape = r.choice([("setengah", (1, 1)), ("setengah", (2, 2)), ("seperempat", (1, 3)), ("tiga perempat", (3, 1))])
    others = [x for x in ("setengah", "seperempat", "tiga perempat") if x != name]
    return Question("Bagian yang berwarna adalah …", name, others, colour * shape[0] + "⬜" * shape[1])


def fraction_of(r: Random) -> Question:
    name, parts = r.choice([("Setengah", 2), ("Seperempat", 4)])
    each = r.randint(1, 5)
    return number(r, f"{name} dari {parts * each} kue adalah … kue", each)


def picture_pattern(r: Random) -> Question:
    a, b, c = r.sample(["🔴", "🔵", "🟡", "🟢", "🟣"], 3)
    unit = r.choice([[a, b], [a, a, b], [a, b, b], [a, b, c]])
    length = r.randint(5, 7)
    shown = [unit[i % len(unit)] for i in range(length + 1)]
    answer = shown.pop()
    return Question("Apa berikutnya?", answer, [x for x in (a, b, c) if x != answer], "".join(shown) + " ❓")


def number_pattern(r: Random) -> Question:
    step, start = r.choice([2, 5, 10]), r.randint(1, 10)
    shown = [start + step * i for i in range(4)]
    return number(r, f"Lanjutkan pola: {', '.join(map(str, shown))}, …", start + step * 4, steps=(1, step))


def position(r: Random) -> Question:
    animals = {"kucing": "🐱", "anjing": "🐶", "kelinci": "🐰", "ayam": "🐔", "katak": "🐸"}
    names = r.sample(list(animals), 3)
    where = r.randrange(3)
    prompt = ["Siapa yang paling kiri?", "Siapa yang di tengah?", "Siapa yang paling kanan?"][where]
    return Question(prompt, names[where], [n for i, n in enumerate(names) if i != where], " ".join(animals[n] for n in names))


def chart(labels: dict[str, str], compare_only: bool):
    """Diagram gambar: satu gambar mewakili satu."""

    def make(r: Random) -> Question:
        names = r.sample(list(labels), 3)
        counts = r.sample(range(1, 8), 3)
        picture = "\n".join(f"{labels[n]} {'🟦' * c}" for n, c in zip(names, counts))
        if compare_only:
            word, best = r.choice([("paling banyak", max), ("paling sedikit", min)])
            answer = names[counts.index(best(counts))]
            return Question(f"Mana yang {word}?", answer, [n for n in names if n != answer], picture)
        i = r.randrange(3)
        return number(r, f"Berapa banyak {names[i]}?", counts[i], picture)

    return make


def chart_sum(r: Random) -> Question:
    labels = {"apel": "🍎", "jeruk": "🍊", "pisang": "🍌", "anggur": "🍇"}
    names = r.sample(list(labels), 2)
    a, b = r.sample(range(2, 9), 2)
    picture = f"{labels[names[0]]} {'🟦' * a}\n{labels[names[1]]} {'🟦' * b}"
    if r.random() < 0.5:
        return number(r, f"Berapa jumlah {names[0]} dan {names[1]}?", a + b, picture)
    return number(r, f"Berapa selisih {names[0]} dan {names[1]}?", abs(a - b), picture)


def table(kind: str):
    def make(r: Random) -> Question:
        names = r.sample(NAMES, 4)
        counts = r.sample(range(5, 40), 4)
        picture = "Buku yang dibaca\n" + "\n".join(f"{n}: {c}" for n, c in zip(names, counts))
        if kind == "baca":
            i = r.randrange(4)
            return number(r, f"Berapa buku yang dibaca {names[i]}?", counts[i], picture, steps=(1, 2, 10))
        if r.random() < 0.5:
            i, j = r.sample(range(4), 2)
            return number(r, f"Berapa selisih buku {names[i]} dan {names[j]}?", abs(counts[i] - counts[j]), picture)
        word, best = r.choice([("paling banyak", max), ("paling sedikit", min)])
        answer = names[counts.index(best(counts))]
        return Question(f"Siapa yang membaca {word}?", answer, r.sample([n for n in names if n != answer], 2), picture)

    return make


FRUITS = {"apel": "🍎", "jeruk": "🍊", "pisang": "🍌", "anggur": "🍇", "semangka": "🍉"}
PETS = {"kucing": "🐱", "ikan": "🐟", "ayam": "🐔", "kelinci": "🐰", "burung": "🐦"}

GRADE_1 = [
    Unit("Membilang sampai 10", "membilang dan menulis 0–10", "Tunjuk bendanya satu per satu sambil berhitung: satu, dua, tiga. Angka terakhir adalah jumlahnya.", "Hitung benda saat bermain.",
         [Skill("Menghitung benda", count_things(1, 10)), Skill("Urutan bilangan", neighbour(0, 11))]),
    Unit("Penjumlahan sampai 10", "menggabungkan dua kelompok", "Menjumlah berarti menggabungkan. 2 apel digabung dengan 3 apel menjadi 5 apel: 2 + 3 = 5.", "Latih soal cerita dengan buah atau mainan.",
         [Skill("Menggabungkan dua kelompok", join_groups), Skill("Soal cerita penjumlahan", add(2, 10, story=True))]),
    Unit("Pengurangan sampai 10", "mengambil dan mencari selisih", "Mengurangi berarti mengambil. 5 kue dimakan 2, sisanya 3: 5 − 2 = 3.", "Praktikkan dengan kancing atau batu.",
         [Skill("Mengambil dari kelompok", take_away), Skill("Mencari selisih", difference)]),
    Unit("Mengenal bentuk", "mengelompokkan bentuk", "Segitiga punya 3 sisi. Persegi punya 4 sisi yang sama. Lingkaran bulat tanpa sudut.", "Cari bentuk di dapur: piring, ubin, dan kotak.",
         [Skill("Nama bentuk", shape_name), Skill("Bentuk benda", bank("""
            Roda sepeda berbentuk …|lingkaran|segitiga|persegi
            Uang logam berbentuk …|lingkaran|persegi|segitiga
            Piring makan biasanya berbentuk …|lingkaran|segitiga|persegi panjang
            Pintu rumah biasanya berbentuk …|persegi panjang|lingkaran|segitiga
            Layar televisi berbentuk …|persegi panjang|segitiga|lingkaran
            Potongan pizza mirip bentuk …|segitiga|lingkaran|persegi
            Papan catur berbentuk …|persegi|lingkaran|segitiga
            """))]),
    Unit("Membilang sampai 20", "memahami puluhan dan satuan", "14 terdiri dari 1 puluhan dan 4 satuan. Satu puluhan sama dengan sepuluh.", "Ikat 10 sedotan menjadi satu puluhan, lalu tambahkan satuannya.",
         [Skill("Puluhan dan satuan", tens_and_ones(11, 19)), Skill("Urutan bilangan", missing_in_order(6, 20))]),
    Unit("Tambah dan kurang sampai 20", "menghitung sampai 20", "Untuk 8 + 5, genapkan dulu jadi 10: 8 + 2 = 10, lalu tambah 3 lagi menjadi 13.", "Main kartu angka: ambil dua kartu, lalu jumlahkan.",
         [Skill("Penjumlahan sampai 20", add(11, 20)), Skill("Pengurangan sampai 20", subtract(11, 20))]),
    Unit("Mengukur panjang", "membandingkan panjang benda", "Untuk membandingkan, luruskan dulu ujung kedua benda. Yang lewat lebih jauh berarti lebih panjang.", "Ukur meja dengan jengkal atau sendok bersama anak.",
         [Skill("Membandingkan panjang", compare_bars), Skill("Mengukur dengan satuan", measure_with_clips)]),
    Unit("Mengenal diagram", "membaca diagram gambar", "Pada diagram gambar, hitung kotak di samping tiap gambar. Baris terpanjang berarti paling banyak.", "Buat diagram buah yang ada di rumah.",
         [Skill("Membaca jumlah", chart(FRUITS, False)), Skill("Paling banyak dan sedikit", chart(FRUITS, True))]),
]

GRADE_2 = [
    Unit("Membilang sampai 50", "membaca dan mengurutkan bilangan", "Lihat puluhannya dulu. 32 lebih besar daripada 28 karena 3 puluhan lebih banyak dari 2 puluhan.", "Sebutkan nomor rumah di jalan, lalu cari yang terbesar.",
         [Skill("Mengurutkan bilangan", missing_in_order(10, 50)), Skill("Membandingkan bilangan", compare(10, 50))]),
    Unit("Penjumlahan dan pengurangan", "menghitung dengan puluhan dan satuan", "23 + 14: satuan 3 + 4 = 7, puluhan 2 + 1 = 3, jadi hasilnya 37.", "Jumlahkan harga dua barang mainan saat bermain toko.",
         [Skill("Penjumlahan dua angka", add(21, 99)), Skill("Pengurangan dua angka", subtract(21, 99))]),
    Unit("Bentuk di sekitar kita", "mengenali ciri bangun", "Sisi adalah garis tepi bangun. Sudut adalah tempat dua sisi bertemu.", "Cari benda berbentuk kubus, balok, bola, dan tabung.",
         [Skill("Banyak sisi dan sudut", shape_parts), Skill("Bangun ruang", bank("""
            Dadu berbentuk …|kubus|bola|tabung
            Kelereng berbentuk …|bola|kubus|balok
            Kaleng susu berbentuk …|tabung|bola|kubus
            Kotak sepatu berbentuk …|balok|bola|kerucut
            Topi ulang tahun berbentuk …|kerucut|kubus|balok
            Bangun yang bisa menggelinding ke segala arah adalah …|bola|kubus|balok
            Semua sisi kubus berbentuk …|persegi|lingkaran|segitiga
            """))]),
    Unit("Posisi benda dan pola", "menyebut posisi, melanjutkan pola", "Pola adalah urutan yang berulang. 🔴🔵🔴🔵 berikutnya 🔴.", "Susun sendok dan garpu menjadi pola, lalu minta anak melanjutkan.",
         [Skill("Posisi benda", position), Skill("Pola gambar", picture_pattern), Skill("Pola bilangan", number_pattern)]),
    Unit("Pecahan", "mengenal setengah dan seperempat", "Satu kue dibagi 2 sama besar, tiap bagian disebut setengah. Dibagi 4 sama besar, tiap bagian disebut seperempat.", "Potong roti bersama menjadi 2 lalu 4 bagian sama besar.",
         [Skill("Pecahan pada gambar", fraction_picture), Skill("Setengah dan seperempat dari jumlah", fraction_of)]),
    Unit("Pengukuran", "membandingkan berat dan lama waktu", "Pada timbangan jungkat-jungkit, benda yang lebih berat turun ke bawah. Jarum pendek pada jam menunjukkan pukul berapa.", "Pegang dua benda dan tebak mana yang lebih berat. Sebutkan pukul berapa anak makan dan tidur.",
         [Skill("Membandingkan berat", bank("""
            Di timbangan jungkat-jungkit, semangka turun dan apel naik. Yang lebih berat adalah …|semangka|apel|sama berat
            Mana yang lebih berat?|gajah|kucing|ayam
            Mana yang paling ringan?|kapas|batu bata|buku tebal
            Timbangan jungkat-jungkit seimbang. Artinya kedua benda …|sama berat|sama warna|sama panjang
            1 boneka sama berat dengan 4 bola. 2 boneka sama berat dengan … bola|8|4|6
            Buku sama berat dengan 10 kelereng. Pensil sama berat dengan 3 kelereng. Yang lebih ringan adalah …|pensil|buku|sama berat
            Melon lebih berat dari mangga. Mangga lebih berat dari jeruk. Yang paling berat adalah …|melon|mangga|jeruk
            Melon lebih berat dari mangga. Mangga lebih berat dari jeruk. Yang paling ringan adalah …|jeruk|mangga|melon
            """)), Skill("Membaca jam", read_clock), Skill("Membandingkan lama waktu", bank("""
            Mana yang lebih lama?|tidur malam|mencuci tangan|minum air
            Mana yang paling sebentar?|bersin|belajar di sekolah|tidur malam
            Ibu memasak 2 jam. Ayah menyapu 1 jam. Yang lebih lama adalah …|memasak|menyapu|sama lama
            Kira berolahraga dari pukul 6 sampai pukul 7. Lamanya … jam|1|2|6
            Tika belajar dari pukul 7 sampai pukul 10. Lamanya … jam|3|2|10
            Kita biasanya sarapan pada waktu …|pagi|sore|malam
            Matahari terbenam pada waktu …|sore|pagi|siang
            """))]),
    Unit("Membilang sampai 100", "memahami nilai tempat", "Pada bilangan 64, angka 6 berarti 6 puluhan dan angka 4 berarti 4 satuan.", "Tebak bilangan: beri petunjuk puluhan dan satuannya.",
         [Skill("Nilai tempat", tens_and_ones(21, 99)), Skill("Mengurutkan bilangan", missing_in_order(50, 100))]),
    Unit("Berbagai diagram", "membaca dan membuat diagram", "Dari diagram kita bisa mencari jumlah dan selisih. Baca dulu banyaknya tiap baris.", "Catat cuaca selama seminggu dalam diagram.",
         [Skill("Membaca diagram", chart(PETS, False)), Skill("Jumlah dan selisih", chart_sum)]),
]

GRADE_3 = [
    Unit("Bilangan cacah sampai 1.000", "memakai empat operasi hitung", "Perkalian adalah penjumlahan berulang: 3 × 4 = 4 + 4 + 4 = 12. Pembagian adalah kebalikannya: 12 : 3 = 4.", "Hafalkan satu baris perkalian setiap minggu.",
         [Skill("Nilai tempat sampai 1.000", place_value), Skill("Penjumlahan sampai 100", add(40, 100)), Skill("Pengurangan sampai 100", subtract(40, 100)),
          Skill("Perkalian", multiply), Skill("Pembagian", divide)]),
    Unit("Kalimat matematika", "mencari nilai yang belum diketahui", "Untuk 7 + … = 12, hitung 12 − 7 = 5. Jadi yang hilang adalah 5.", "Main tebak angka: “Aku tambah 5 jadi 12, aku berapa?”",
         [Skill("Kalimat penjumlahan", unknown_addend), Skill("Kalimat pengurangan", unknown_in_subtraction)]),
    Unit("Panjang dan berat", "mengukur dan mengubah satuan", "1 m = 100 cm, 1 km = 1.000 m, dan 1 kg = 1.000 g.", "Baca berat di kemasan makanan, lalu ubah ke gram.",
         [Skill("Mengubah satuan panjang", convert([("m", "cm", 100), ("km", "m", 1000), ("cm", "mm", 10)])), Skill("Mengubah satuan berat", convert([("kg", "g", 1000)])),
          Skill("Memilih satuan", bank("""
            Panjang pensil paling cocok diukur dengan …|cm|km|kg
            Jarak antarkota diukur dengan …|km|cm|g
            Berat sekarung beras diukur dengan …|kg|cm|mm
            Berat sebutir telur diukur dengan …|g|km|m
            Panjang lapangan sepak bola diukur dengan …|m|mm|g
            Tebal uang logam diukur dengan …|mm|km|kg
            """))]),
    Unit("Unsur bangun datar", "menyebut ciri bangun datar", "Garis sejajar tidak pernah bertemu, seperti rel kereta. Garis tegak lurus bertemu membentuk sudut siku-siku.", "Cari garis sejajar dan sudut siku-siku di rumah.",
         [Skill("Banyak sisi dan sudut", shape_parts), Skill("Garis dan ciri bangun", bank("""
            Dua garis yang tidak pernah bertemu disebut garis …|sejajar|tegak lurus|lengkung
            Dua garis yang membentuk sudut siku-siku disebut garis …|tegak lurus|sejajar|lengkung
            Rel kereta yang lurus adalah contoh garis …|sejajar|tegak lurus|lengkung
            Bangun dengan 4 sisi sama panjang dan 4 sudut siku-siku adalah …|persegi|segitiga|lingkaran
            Bangun yang tidak punya sudut adalah …|lingkaran|persegi|segitiga
            Sisi yang berhadapan pada persegi panjang …|sama panjang|selalu berbeda|saling berpotongan
            Semua sudut persegi panjang adalah sudut …|siku-siku|lancip|tumpul
            Sudut yang lebih kecil dari siku-siku disebut sudut …|lancip|tumpul|lurus
            """))]),
    Unit("Data dalam tabel", "membuat dan membaca tabel", "Cari nama di tabel, lalu baca angka di barisnya. Untuk membandingkan, lihat angka terbesar dan terkecil.", "Buat tabel jam tidur keluarga selama seminggu.",
         [Skill("Membaca tabel", table("baca")), Skill("Membandingkan data", table("banding"))]),
]
