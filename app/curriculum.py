"""Materi belajar. Ubah atau tambah materi cukup di file ini.

Tanda "-" di dalam materi adalah pemisah suku kata (dipakai untuk pewarnaan di layar).
Teks materi harus unik di dalam satu tahap karena menjadi kunci catatan kelancaran.
"""

import random

PASS_SCORE = 80  # nilai minimal lulus ujian
READY_PERCENT = 80  # persen materi lancar sebelum ujian disarankan
MAX_HARD_ITEMS = 10  # soal ujian yang boleh diambil dari materi yang lama dibaca atau sering diulang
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
        ],
    },
    {
        "number": 3,
        "kind": "kata",
        "title": "Merangkai dua suku kata",
        "example": "ba-ca",
        "description": "Menyambung dua suku kata, misalnya ba-ca menjadi baca.",
        "tip": "Setelah anak membaca per suku kata, minta ia mengulang lebih cepat tanpa jeda: ba-ca, baca.",
        "exam_size": 15,
        "lessons": [
            _bagian("kembar", "Suku kata kembar", "ma-ma pa-pa ku-ku gi-gi pi-pi su-su da-da cu-cu"),
            _bagian("vokal-a", "Semua vokal a", "ba-ca ma-ta ka-ca na-ma ra-ja sa-wa ra-sa la-ma"),
            _bagian("campur-1", "Vokal campuran 1", "bo-la bu-ku ba-ju me-ja ku-da sa-pi to-pi ro-ti"),
            _bagian("campur-2", "Vokal campuran 2", "ka-ki gu-la ru-sa pa-di la-gu ka-yu bi-ru du-ri"),
        ],
    },
    {
        "number": 4,
        "kind": "kata",
        "title": "Suku kata berakhiran konsonan",
        "example": "ma-kan",
        "description": "Membaca suku kata yang ditutup konsonan, misalnya kan pada ma-kan.",
        "tip": "Tutup huruf terakhirnya dengan jari: baca “ma-ka” dulu, lalu buka huruf n menjadi “ma-kan”.",
        "exam_size": 15,
        "lessons": [
            _bagian("akhir-n", "Akhiran n", "ma-kan i-kan hu-jan bu-lan ko-ran ja-lan ta-man a-wan"),
            _bagian("akhir-mrs", "Akhiran m, r, s", "mi-num ma-lam a-yam ti-dur te-lur ku-mis ka-pas be-ras"),
            _bagian("akhir-lain", "Akhiran h, k, l, p, t", "ru-mah me-rah lo-bak bo-tol ka-pal a-tap se-mut o-bat"),
            _bagian("tengah", "Konsonan di tengah", "pin-tu lam-pu ban-tal kur-si gar-pu man-di tem-pat sum-pit"),
        ],
    },
    {
        "number": 5,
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
        "number": 6,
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
        "number": 7,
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


def stage_items(stage: dict) -> list[str]:
    return [item for lesson in stage["lessons"] for item in lesson["items"]]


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
