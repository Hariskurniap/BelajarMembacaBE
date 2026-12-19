"""Materi belajar. Ubah atau tambah materi cukup di file ini, kecuali tahap yang materinya
disimpan di database (lihat reading_bank.py): tahap itu dibuat dengan logika kombinasi.

Tanda "-" di dalam materi adalah pemisah suku kata (dipakai untuk pewarnaan di layar).
Teks materi harus unik di dalam satu tahap karena menjadi kunci catatan kelancaran.
"""

import random

from sqlalchemy.orm import Session

from . import reading_bank

PASS_SCORE = 100  # ujian hanya lulus bila semua soal lancar; yang diulang tidak bisa dinilai lancar
READY_PERCENT = 80  # persen materi lancar sebelum ujian disarankan
MAX_HARD_ITEMS = 10  # soal ujian yang boleh diambil dari materi yang lama dibaca atau sering diulang
WARM_UP_FROM = 3  # mulai tahap ini, latihan didahului pemanasan
WARM_UP_SIZE = 4  # banyaknya huruf, dan banyaknya suku kata, dalam satu pemanasan
# Batas waktu membaca (detik) bila orang tua belum mengaturnya di Data anak.
# Dibaca lebih lama dari ini = masuk pra ujian.
DEFAULT_TIME_LIMITS = {"huruf": 5, "suku_kata": 10, "kata": 10, "kalimat": 15}


def _suku(konsonan: str) -> list[str]:
    return [k + v for k in konsonan for v in "aiueo"]


def _bagian(id: str, title: str, items: str | list[str]) -> dict:
    return {"id": id, "title": title, "items": items.split() if isinstance(items, str) else items}


STAGES = [
    {
        "number": 1,
        "kind": "huruf",  # menentukan batas waktunya
        "title": "Mengenal huruf",
        "example": "a",
        "description": "Anak mengenali bentuk dan bunyi setiap huruf.",
        "tip": "Sebutkan bunyi hurufnya dulu, lalu minta anak menirukan. Cukup 5 huruf dalam sekali duduk.",
        "exam_size": 15,
        "lessons": [
            _bagian("vokal", "Huruf vokal", "a i u e o"),
            _bagian("b-g", "b sampai g", "b c d f g"),
            _bagian("h-m", "h sampai m", "h j k l m"),
            _bagian("n-s", "n sampai s", "n p q r s"),
            _bagian("t-z", "t sampai z", "t v w x y z"),
        ],
    },
    {
        "number": 2,
        "kind": "suku_kata",
        "title": "Konsonan bertemu vokal",
        "example": "ba",
        "description": "Menggabungkan satu konsonan dan satu vokal menjadi suku kata.",
        "tip": "Baca langsung “ba”, tidak perlu dieja “be-a-ba”, supaya anak lebih cepat merangkai kata.",
        "exam_size": 15,
        "lessons": [
            _bagian("bcd", "b, c, d", _suku("bcd")),
            _bagian("fgh", "f, g, h", _suku("fgh")),
            _bagian("jkl", "j, k, l", _suku("jkl")),
            _bagian("mnp", "m, n, p", _suku("mnp")),
            _bagian("rst", "r, s, t", _suku("rst")),
            _bagian("wyz", "w, y, z", _suku("wyz")),
            _bagian("qvx", "q, v, x", _suku("qvx")),
        ],
    },
    {
        "number": 3,
        "kind": "kata",
        "title": "Merangkai dua suku kata",
        "example": "ba-ca",
        "description": "Menyambung dua suku kata, misalnya ba-ca menjadi baca.",
        "tip": "Setelah anak membaca per suku kata, minta ia mengulang lebih cepat tanpa jeda: ba-ca, baca. Banyak latihan di sini sengaja bukan kata sungguhan, misalnya fa-ja, supaya anak benar-benar merangkai bunyi, bukan menebak kata yang sudah ia hafal.",
        "exam_size": 15,
        # Dari database. Isi bawaan ini hanya dipakai sampai load_bank() dijalankan.
        "lessons": [
            {"id": x["code"], "title": x["title"], "section": x["section"], "items": x["items"]}
            for x in reading_bank.stage_3_lessons()
        ],
    },
    {
        "number": 4,
        "kind": "kata",
        "title": "Merangkai tiga suku kata",
        "example": "ke-pa-la",
        "description": "Menyambung tiga suku kata menjadi kata sehari-hari, misalnya ke-pa-la menjadi kepala.",
        "tip": "Sama seperti tahap 3: baca per suku kata, lalu ulangi lebih cepat tanpa jeda. Semua katanya kata sehari-hari, jadi tanyakan artinya, misalnya “Kepala ada di mana?”",
        "exam_size": 15,
        # Dari database. Isi bawaan ini hanya dipakai sampai load_bank() dijalankan.
        "lessons": [
            {"id": x["code"], "title": x["title"], "section": x["section"], "items": x["items"]}
            for x in reading_bank.three_syllable_lessons()
        ],
    },
    {
        "number": 5,
        "kind": "kata",
        "title": "Imbuhan",
        "example": "mem-ba-ca",
        "description": "Membaca kata berimbuhan: awalan, sisipan, akhiran, dan konfiks (awalan dan akhiran sekaligus).",
        "tip": "Tunjuk kata dasarnya dulu, misalnya “baca”, lalu baca bersama imbuhannya: “mem-ba-ca”. Ingatkan bahwa huruf pertama kata dasar kadang luluh: sapu menjadi me-nya-pu.",
        "exam_size": 15,
        # Dari database. Isi bawaan ini hanya dipakai sampai load_bank() dijalankan.
        "lessons": [
            {"id": x["code"], "title": x["title"], "section": x["section"], "items": x["items"], "parts": x["parts"]}
            for x in reading_bank.affix_lessons()
        ],
    },
    {
        "number": 6,
        "kind": "kata",
        "title": "Akhiran ng dan imbuhan",
        "example": "bu-rung",
        "description": "Membaca suku kata berakhiran ng, lalu kata berimbuhan di depan, tengah, dan belakang.",
        "tip": "Huruf n dan g di akhir dibaca satu bunyi: “bu-rung”, bukan “bu-run-g”. Untuk kata berimbuhan, baca kata dasarnya dulu, misalnya “pasang”, lalu “di-pasang”.",
        "exam_size": 15,
        "lessons": [
            _bagian("akhiran-ng", "Akhiran ng", "bu-rung ku-cing pi-sang ka-cang be-nang ka-rung da-ging ba-wang"),
            _bagian("imbuhan-depan", "Imbuhan depan: ber, me, di, ter, se", "be-re-nang ber-bin-cang me-ma-sang me-nen-dang di-ku-rung di-gen-dong ter-bu-ang se-o-rang"),
            _bagian("imbuhan-tengah", "Imbuhan tengah: el, em, er", "ge-lem-bung se-ru-ling ge-mi-lang te-lun-juk te-la-pak ge-ri-gi ge-me-tar te-ma-li"),
            _bagian("imbuhan-belakang", "Imbuhan belakang: kan, lah, nya", "pa-sang-kan tu-ang-kan te-rang-kan pu-lang-kan te-nang-kan da-tang-lah ba-rang-nya u-ang-nya"),
        ],
    },
    {
        "number": 7,
        "kind": "kata",
        "title": "Membaca satu kata",
        "example": "bunga",
        "description": "Membaca kata utuh tanpa pemisah suku kata.",
        "tip": "Kalau anak berhenti di tengah kata, tunjuk suku katanya satu per satu, jangan langsung dibacakan.",
        "exam_size": 15,
        "lessons": [
            _bagian("di-rumah", "Benda di rumah", "buku sapu meja kursi pintu lampu bantal botol"),
            _bagian("ng-ny", "Bunyi ng dan ny", "bunga angin burung kucing pisang uang nyanyi nyamuk"),
            _bagian("tiga-suku", "Tiga suku kata", "sepatu kepala sepeda boneka kelapa celana jendela pelangi"),
            _bagian("vokal-dekat", "Vokal berdampingan", "air daun laut buah baik pulau pantai kerbau"),
        ],
    },
    {
        "number": 8,
        "kind": "kalimat",
        "title": "Membaca satu kalimat",
        "example": "Ini buku.",
        "description": "Membaca kalimat pendek sampai selesai dan memahami isinya.",
        "tip": "Setelah membaca, tanyakan isinya, misalnya “Siapa yang minum susu?” Nilai lancar bila anak bisa membaca dan menjawab.",
        "exam_size": 15,
        "lessons": [
            _bagian("dua-kata", "Dua kata", ["Ini buku.", "Itu bola.", "Mama makan.", "Adik tidur.", "Ayam lari.", "Saya minum."]),
            _bagian("tiga-kata", "Tiga kata", ["Ini bola saya.", "Mama beli ikan.", "Kakak baca buku.", "Adik minum susu.", "Papa cuci mobil.", "Kucing makan ikan."]),
            _bagian("kalimat-panjang", "Empat kata atau lebih", ["Saya suka makan roti.", "Burung terbang di langit.", "Ibu memasak nasi di dapur.", "Adik bermain bola di taman.", "Kami pergi ke rumah nenek.", "Ayah membaca buku di teras."]),
        ],
    },
]

STAGE_BY_NUMBER = {s["number"]: s for s in STAGES}


def load_bank(db: Session) -> None:
    """Ganti bagian latihan dengan isi bank soal di database, untuk tahap yang punya isinya."""
    for number, lessons in reading_bank.load(db).items():
        STAGE_BY_NUMBER[number]["lessons"] = lessons


def stage_items(stage: dict) -> list[str]:
    return [item for lesson in stage["lessons"] for item in lesson["items"]]


def pick_warm_up(hard: dict[str, list[str]]) -> list[str]:
    """Huruf lalu suku kata untuk pemanasan; yang paling sulit didahulukan.

    Bila yang sulit kurang dari WARM_UP_SIZE, sisanya huruf vokal dan suku kata tahap 2 secara acak.
    """
    easy = {"huruf": STAGES[0]["lessons"][0]["items"], "suku_kata": stage_items(STAGES[1])}
    picked = []
    for kind, items in easy.items():
        chosen = list(dict.fromkeys([*hard[kind], *random.sample(items, len(items))]))[:WARM_UP_SIZE]
        picked += random.sample(chosen, len(chosen))
    return picked


def stage_parts(stage: dict) -> dict[str, dict]:
    """Kata dasar dan imbuhan tiap materi; kosong bila tahap ini bukan tahap imbuhan."""
    return {t: x for lesson in stage["lessons"] for t, x in lesson.get("parts", {}).items() if x.get("base")}


def pick_affix_warm_up(items: list[str], parts: dict[str, dict], hard: set[str]) -> list[dict]:
    """Pemanasan tahap imbuhan, menggambarkan soal yang akan muncul.

    Kartu pertama contoh utuh (ba-ca + me- = mem-ba-ca), diambil dari materi yang sudah mudah.
    Sesudahnya WARM_UP_SIZE kata dasar dari soal yang akan dibaca, beserta imbuhan yang nanti
    dipasang. Yang sulit didahulukan, lalu imbuhan dan kata dasar yang berbeda-beda.
    """
    known = [t for t in random.sample(items, len(items)) if t in parts]
    if not known:
        return []
    example = next((t for t in known if t not in hard), known[0])
    rest = sorted((t for t in known if t != example), key=lambda t: t not in hard)
    chosen, affixes, bases = [], {parts[example]["affix"]}, {parts[example]["base"]}
    for fresh_only in (True, False):
        for t in rest:
            x = parts[t]
            if len(chosen) == WARM_UP_SIZE or t in chosen or x["base"] in bases:
                continue
            if fresh_only and x["affix"] in affixes and t not in hard:
                continue
            chosen.append(t)
            affixes.add(x["affix"])
            bases.add(x["base"])
    first = {"text": parts[example]["base"], "affix": parts[example]["affix"], "word": example}
    return [first, *({"text": parts[t]["base"], "affix": parts[t]["affix"]} for t in chosen)]


def pick_exam_items(stage: dict, priority: dict | None = None) -> list[str]:
    """Utamakan materi di dalam `priority`, mulai dari yang nilainya terbesar.

    Sisanya acak, diambil bergiliran dari tiap bagian agar semua bagian terwakili.
    """
    priority = priority or {}
    items = stage_items(stage)
    hard = [i for i in random.sample(items, len(items)) if i in priority]
    picked = sorted(hard, key=priority.get, reverse=True)[:MAX_HARD_ITEMS]

    pools = [[i for i in lesson["items"] if i not in picked] for lesson in stage["lessons"]]
    for pool in pools:
        random.shuffle(pool)
    random.shuffle(pools)
    while len(picked) < stage["exam_size"]:
        for pool in pools:
            if pool and len(picked) < stage["exam_size"]:
                picked.append(pool.pop())
    random.shuffle(picked)
    return picked
