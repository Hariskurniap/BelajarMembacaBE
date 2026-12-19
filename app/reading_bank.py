"""Bank soal membaca yang disimpan di database (tabel reading_lessons dan reading_items).

Soalnya dibuat dengan logika kombinasi, bukan ditulis satu per satu, supaya setiap vokal
(a, i, u, e, o) dan setiap konsonan (b sampai z) pasti terwakili.

Tahap 3, merangkai dua suku kata (KV-KV):
- Kata pilihan: kata sehari-hari yang sudah ada sejak awal.
- Vokal sama: untuk tiap vokal, 7 bagian. Bagian ke-i memasangkan kelompok konsonan ke-i
  (di depan) dengan kelompok lain (di belakang), jadi tiap vokal memuat ke-21 konsonan,
  baik di suku kata pertama maupun kedua. Contoh vokal a, b-c-d bertemu f-g-h: ba-fa, ca-ga, ...
- Vokal campuran: vokal suku pertama berbeda dengan suku kedua (ba-ju, ku-da). Konsonannya
  bergiliran sehingga ke-21 konsonan muncul di kedua posisi.

Tahap 4, merangkai tiga suku kata, dengan cara tahap 3 tetapi hanya kata sehari-hari supaya anak
paham artinya. Daftar katanya ditulis di EVERYDAY_WORDS tanpa pemisah; pemenggalan, pemeriksaan
pola (tiga suku kata terbuka: KV atau V, misalnya ke-pa-la, u-da-ra), pengelompokan per vokal suku
pertama, dan pembagian menjadi bagian latihan dilakukan otomatis.

Tahap 5, imbuhan, dalam 4 bagian: awalan, sisipan, akhiran, dan konfiks. Kata berimbuhan
dibentuk dari kata dasar dengan aturan imbuhannya (meN- + baca = membaca, meN- + sapu = menyapu,
t + -el- + unjuk = telunjuk), lalu dipotong per suku kata secara otomatis.

Isi ulang bank soal setelah mengubah logika di file ini:

    .venv/Scripts/python -m app.reading_bank 3 4 5

Catatan kelancaran anak tetap aman karena terikat pada teks materi, bukan pada baris tabel.
Setelah diisi ulang, nyalakan ulang backend supaya materinya terbaca.
"""

import sys

from sqlalchemy import Connection, delete, insert, select
from sqlalchemy.orm import Session, selectinload

from .models import ReadingItem, ReadingLesson

VOWELS = "aiueo"
# Sama dengan pembagian di tahap 2, ditambah q, v, x supaya semua konsonan ada.
CONSONANT_GROUPS = ["bcd", "fgh", "jkl", "mnp", "rst", "wyz", "qvx"]
CONSONANTS = "".join(CONSONANT_GROUPS)
MIXED_PER_VOWEL = 3  # kata untuk tiap pasangan vokal campuran, misalnya a lalu u
# Kombinasi yang kebetulan menjadi kata kasar atau tidak pantas untuk anak.
BLOCKED = {"pe-ju", "ta-hi", "pu-ki", "be-go", "bo-do", "ta-i", "te-te", "ko-ti"}

CHOSEN_WORDS = [
    ("kembar", "Suku kata kembar", "ma-ma pa-pa ku-ku gi-gi pi-pi su-su da-da cu-cu"),
    ("vokal-a", "Semua vokal a", "ba-ca ma-ta ka-ca na-ma ra-ja sa-wa ra-sa la-ma"),
    ("campur-1", "Vokal campuran 1", "bo-la bu-ku ba-ju me-ja ku-da sa-pi to-pi ro-ti"),
    ("campur-2", "Vokal campuran 2", "ka-ki gu-la ru-sa pa-di la-gu ka-yu bi-ru du-ri"),
]


def _names(group: str) -> str:
    return ", ".join(group)


def stage_3_lessons() -> list[dict]:
    """Semua bagian tahap 3, urut seperti tampil di layar."""
    lessons = [
        {"code": code, "title": title, "section": "Kata pilihan", "items": items.split()}
        for code, title, items in CHOSEN_WORDS
    ]
    for v_index, vowel in enumerate(VOWELS):
        for g_index, front in enumerate(CONSONANT_GROUPS):
            # Geser 1 sampai 5 sesuai vokalnya, jadi pasangan kelompoknya berganti tiap vokal
            # dan kelompok depan tidak pernah bertemu dirinya sendiri.
            back = CONSONANT_GROUPS[(g_index + v_index + 1) % len(CONSONANT_GROUPS)]
            lessons.append(
                {
                    "code": f"{vowel}-{front}",
                    "title": f"{_names(front)} bertemu {_names(back)}",
                    "section": f"Vokal {vowel}",
                    "items": [f"{c1}{vowel}-{c2}{vowel}" for c1 in front for c2 in back],
                }
            )
    turn = 0
    for first in VOWELS:
        items = []
        for second in VOWELS:
            if second == first:
                continue
            for _ in range(MIXED_PER_VOWEL):
                # 8 dan 21 tidak punya faktor bersama, jadi konsonan belakang ikut berputar penuh
                # dan tidak pernah sama dengan konsonan depan.
                c1 = CONSONANTS[turn % len(CONSONANTS)]
                c2 = CONSONANTS[(8 * turn + 5) % len(CONSONANTS)]
                items.append(f"{c1}{first}-{c2}{second}")
                turn += 1
        others = ", ".join(v for v in VOWELS if v != first)
        lessons.append(
            {"code": f"campur-{first}", "title": f"{first} bertemu {others}", "section": "Vokal campuran", "items": items}
        )
    return _clean(lessons)


def _clean(lessons: list[dict]) -> list[dict]:
    """Buang kata yang tidak pantas dan teks yang sudah dipakai bagian sebelumnya."""
    seen: set[str] = set()
    for lesson in lessons:
        items = [t for t in dict.fromkeys(lesson["items"]) if t not in BLOCKED and t not in seen]
        seen.update(items)
        lesson["items"] = items
    return [x for x in lessons if x["items"]]


# ---------- Tahap 5: imbuhan ----------

DIGRAPHS = ("ng", "ny", "kh", "sy")
DIPHTHONGS = ("ai", "au", "oi")  # hanya di akhir kata: pan-tai, ke-mi-lau; selain itu ba-ik
ONSETS = {"bl", "br", "dr", "fl", "fr", "gl", "gr", "kl", "kr", "pl", "pr", "sk", "sl", "sp", "st", "sw", "tr"}
# Pemenggalan yang berbeda dari aturan umum.
SYLLABLE_EXCEPTIONS = {
    "nonaktif": "non-ak-tif",
    "sebaiknya": "se-baik-nya",
    "patriotisme": "pa-tri-o-tis-me",
    "asimetris": "a-si-me-tris",
}


def syllables(word: str) -> str:
    """Penggal kata per suku kata, misalnya membaca menjadi mem-ba-ca.

    Konsonan di antara dua vokal: satu ikut suku kata berikutnya (ba-ca), dua dibagi (mem-ba),
    tiga atau lebih menyisakan satu, atau gugus seperti tr, untuk suku berikutnya (sas-tra-wan).
    """
    if word in SYLLABLE_EXCEPTIONS:
        return SYLLABLE_EXCEPTIONS[word]
    tokens, i = [], 0
    while i < len(word):
        step = 2 if word[i:i + 2] in DIGRAPHS else 1
        tokens.append(word[i:i + step])
        i += step
    if len(tokens) >= 2 and tokens[-2] + tokens[-1] in DIPHTHONGS:
        tokens[-2:] = [tokens[-2] + tokens[-1]]
    nuclei = [n for n, t in enumerate(tokens) if t[0] in VOWELS]
    cuts = []
    for left, right in zip(nuclei, nuclei[1:]):
        between = tokens[left + 1:right]
        if len(between) <= 1:
            cuts.append(left + 1)
        elif len(between) == 2:
            cuts.append(left + 2)
        else:
            keep = 2 if "".join(between[-2:]) in ONSETS else 1
            cuts.append(right - keep)
    parts = ["".join(tokens[a:b]) for a, b in zip([0, *cuts], [*cuts, len(tokens)])]
    return "-".join(parts)


def _nasal(prefix: str, base: str) -> str:
    """Awalan meN- dan peN-: bunyi n menyesuaikan huruf pertama kata dasar."""
    head = base[0]
    if base.startswith(("ng", "ny")) or head in "lmnrwy":
        return prefix + base  # melempar, menyatakan
    if head in "bfv":
        return prefix + "m" + base  # membaca
    if head == "p":
        return prefix + "m" + base[1:]  # memukul
    if head == "t":
        return prefix + "n" + base[1:]  # menulis
    if head in "dcjz":
        return prefix + "n" + base  # mencuci
    if head == "s":
        return prefix + "ny" + base[1:]  # menyapu
    if head == "k":
        return prefix + "ng" + base[1:]  # mengirim
    return prefix + "ng" + base  # mengambil, menggoreng


BER_EXCEPTIONS = {"ajar": "belajar", "kerja": "bekerja"}


def attach(prefix: str, base: str, suffix: str = "") -> str:
    """Pasang awalan dan akhiran pada kata dasar: ("meN", "masuk", "kan") menjadi memasukkan."""
    if prefix in ("meN", "peN"):
        word = _nasal(prefix[:2], base)
    elif prefix == "ber":
        word = BER_EXCEPTIONS.get(base) or ("be" + base if base[0] == "r" else "ber" + base)
    elif prefix == "memper":
        word = "memper" + base
    else:
        word = prefix + base
    return word + suffix


def insert_infix(infix: str, base: str) -> str:
    """Sisipan masuk setelah konsonan pertama: -el- + tunjuk menjadi telunjuk."""
    return base[0] + infix + base[1:]


# (awalan, kata dasar). Kata yang tidak dibentuk dari aturan ditulis langsung dengan awalan "".
PREFIXES = [
    ("meN", "baca tulis sapu ambil pukul kirim cuci goreng"),  # mem-, men-, meny-, meng-
    ("di", "baca tulis makan minum"),
    ("ber", "lari kerja ajar renang"),
    ("ter", "jatuh baik tulis"),
    ("peN", "baca tulis lari"),
    ("pe", "tani"),  # pe- tanpa perubahan bunyi
    ("per", "besar panjang tajam"),
    ("se", "kampung tiap indah"),
    ("ke", "kasih tua dua"),
    ("pra", "sejarah sangka"),
    ("maha", "siswa kuasa"),
    ("swa", "layan sembada"),
    ("non", "formal aktif"),
    ("anti", "karat biotik"),
    ("sub", "bab judul"),
    ("antar", "kota negara"),
    ("a", "moral simetris"),
    ("eks", "narapidana"),
    ("tuna", "netra wisma"),
]
INFIXES = [
    ("el", "tunjuk gembung tapak getar"),
    ("em", "getar kilau guruh tali gilang"),
    ("er", "gigi suling kudung"),
    ("in", "kerja sambung"),
]
SUFFIXES = [
    ("kan", "bawa bersih ambil masuk"),
    ("i", "datang dekat jauh siram"),
    ("an", "makan baca minum main"),
    ("nya", "rumah indah buku kucing"),
    ("wan", "sastra warta"),
    ("wati", "karya warta"),
    ("man", "seni budi"),
    ("is", "human ideal"),
    ("isme", "nasional patriot"),
    ("isasi", "modern global"),
]
# Kata serapan yang tidak bisa dibentuk dengan menyambung: (kata, akhiran, kata dasar atau None).
BORROWED_SUFFIXES = [
    ("aktif", "if", None),
    ("produktif", "if", "produk"),
    ("kreatif", "if", None),
    ("nasional", "al", None),
    ("tradisional", "al", "tradisi"),
    ("aktivitas", "itas", "aktif"),
    ("kualitas", "itas", None),
    ("biologi", "logi", None),
    ("geologi", "logi", None),
]
CONFIXES = [
    ("ke", "an", "adil hujan baik bersih"),
    ("peN", "an", "bangun tulis baca"),
    ("per", "an", "tani kebun"),
    ("ber", "an", "lari hambur"),
    ("ber", "kan", "dasar senjata"),
    ("meN", "kan", "masuk nyata"),
    ("meN", "i", "siram datang"),
    ("di", "kan", "masuk nyata"),
    ("di", "i", "siram datang"),
    ("memper", "kan", "juang"),
    ("se", "nya", "baik sungguh"),
]


def _label(prefix: str = "", suffix: str = "", infix: str = "") -> str:
    """Nama imbuhan untuk layar: meN- tampil sebagai me-, konfiks sebagai ke-...-an."""
    if infix:
        return f"-{infix}-"
    front = f"{prefix.replace('N', '')}-" if prefix else ""
    back = f"-{suffix}" if suffix else ""
    return f"{front}...{back}" if front and back else front or back


def affix_lessons() -> list[dict]:
    # (kata berimbuhan, kata dasar, imbuhan) untuk tiap bagian.
    words = {
        "awalan": [(attach(p, b), b, _label(p)) for p, bases in PREFIXES for b in bases.split()],
        "sisipan": [(insert_infix(i, b), b, _label(infix=i)) for i, bases in INFIXES for b in bases.split()],
        "akhiran": [(attach("", b, s), b, _label(suffix=s)) for s, bases in SUFFIXES for b in bases.split()]
        + [(w, b, _label(suffix=s)) for w, s, b in BORROWED_SUFFIXES],
        "konfiks": [(attach(p, b, s), b, _label(p, s)) for p, s, bases in CONFIXES for b in bases.split()],
    }
    titles = {
        "awalan": "Awalan: me-, di-, ber-, ter-, pe-, per-, se-, ke-, dan lainnya",
        "sisipan": "Sisipan: -el-, -em-, -er-, -in-",
        "akhiran": "Akhiran: -kan, -i, -an, -nya, -wan, -wati, dan lainnya",
        "konfiks": "Konfiks: ke-an, pe-an, ber-an, me-kan, di-i, dan lainnya",
    }
    lessons = []
    for code, entries in words.items():
        parts = {
            syllables(w): {"base": b and syllables(b), "affix": affix} for w, b, affix in entries
        }
        lessons.append({"code": code, "title": titles[code], "section": "", "items": list(parts), "parts": parts})
    return _clean(lessons)


# ---------- Tahap 4: tiga suku kata, kata sehari-hari ----------

EVERYDAY_WORDS = """
    kepala kelapa sepatu sepeda celana kereta delima cerita kenari lemari melati merica mereka
    pepaya perahu petani penari pelari pemuda rebana remaja selada selasa semoga sepupu gereja
    kemeja kemiri kecapi kenapa berapa telaga cemara kemudi dewasa berani segera ketua kecoa semua
    balita kamera garasi karate bahasa bahaya cahaya wanita agama radio bajuku kakiku mataku mamaku papaku
    siapa biola piano piala biasa kimono piyama ibuku pipiku gigiku
    komodo boneka polisi koala domino gorila topiku bolaku rotiku
    gurita busana buaya udara utara suami kuali cuaca juara bukuku susuku
"""
THREE_SYLLABLE_LESSON_SIZE = 8


def _first_vowel(word: str) -> str:
    return next(c for c in word if c in VOWELS)


def three_syllable_lessons() -> list[dict]:
    """Kata sehari-hari tiga suku kata, dikelompokkan per vokal suku pertama seperti tahap 3.

    Di dalam kelompok, kata diurutkan menurut suku pertamanya (ba, ca, da, ..., lalu yang
    diawali vokal) dan dibagi menjadi bagian berisi THREE_SYLLABLE_LESSON_SIZE kata.
    """
    order = {c: n for n, c in enumerate(CONSONANTS + VOWELS)}
    words = [syllables(w) for w in dict.fromkeys(EVERYDAY_WORDS.split())]
    lessons = []
    for vowel in VOWELS:
        group = sorted((w for w in words if _first_vowel(w) == vowel), key=lambda w: (order[w[0]], w))
        size = THREE_SYLLABLE_LESSON_SIZE
        chunks = [group[i:i + size] for i in range(0, len(group), size)]
        if len(chunks) > 1 and len(chunks[-1]) < size // 2:
            rest = chunks.pop()
            chunks[-1] += rest  # sisa yang sedikit digabung ke bagian sebelumnya
        for n, chunk in enumerate(chunks, 1):
            heads = ", ".join(dict.fromkeys(w.split("-")[0] for w in chunk))
            lessons.append(
                {"code": f"tiga-{vowel}-{n}", "title": f"Diawali {heads}", "section": f"Suku pertama bervokal {vowel}", "items": chunk}
            )
    return _clean(lessons)


def is_open_three_syllable(text: str) -> bool:
    """ke-pa-la, u-da-ra: tepat tiga suku kata, masing-masing satu vokal dengan atau tanpa satu konsonan di depan."""
    parts = text.split("-")
    return len(parts) == 3 and all(
        p[-1] in VOWELS and (len(p) == 1 or (len(p) == 2 and p[0] in CONSONANTS)) for p in parts
    )


GENERATORS = {3: stage_3_lessons, 4: three_syllable_lessons, 5: affix_lessons}


def seed(conn: Connection | Session, stage: int, generator=None) -> int:
    """Ganti seluruh bank soal satu tahap dengan hasil generator. Mengembalikan jumlah materi.

    Migrasi menyebut generatornya sendiri supaya tetap benar bila nomor tahap kelak bergeser.
    """
    conn.execute(delete(ReadingLesson).where(ReadingLesson.stage == stage))
    total = 0
    for position, lesson in enumerate((generator or GENERATORS[stage])()):
        lesson_id = conn.execute(
            insert(ReadingLesson)
            .values(stage=stage, code=lesson["code"], title=lesson["title"], section=lesson["section"], position=position)
            .returning(ReadingLesson.id)
        ).scalar_one()
        conn.execute(
            insert(ReadingItem),
            [
                {"lesson_id": lesson_id, "stage": stage, "text": t, "position": i, **lesson.get("parts", {}).get(t, {})}
                for i, t in enumerate(lesson["items"])
            ],
        )
        total += len(lesson["items"])
    return total


def load(db: Session) -> dict[int, list[dict]]:
    """Bagian latihan dari database, per tahap, dalam bentuk yang sama dengan curriculum.STAGES."""
    lessons: dict[int, list[dict]] = {}
    rows = db.scalars(
        select(ReadingLesson).options(selectinload(ReadingLesson.items)).order_by(ReadingLesson.stage, ReadingLesson.position)
    )
    for row in rows:
        lesson = {"id": row.code, "title": row.title, "section": row.section, "items": [i.text for i in row.items]}
        parts = {i.text: {"base": i.base, "affix": i.affix} for i in row.items if i.affix}
        if parts:
            lesson["parts"] = parts
        lessons.setdefault(row.stage, []).append(lesson)
    return lessons


if __name__ == "__main__":
    from .database import SessionLocal
    from .migrate import migrate

    stages = [int(x) for x in sys.argv[1:]] or list(GENERATORS)
    migrate()
    with SessionLocal() as session:
        for number in stages:
            print(f"Tahap {number}: {seed(session, number)} materi.")
        session.commit()
