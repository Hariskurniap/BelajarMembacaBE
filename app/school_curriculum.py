"""Dasar kurikulum pelajaran SD kelas 1-3, untuk ditampilkan kepada orang tua.

Diperiksa 14 Desember 2026. Bunyi capaian dikutip dari Lampiran II Keputusan Kepala BSKAP
Nomor 046/H/KR/2025, dan judul bab dari daftar isi buku siswanya. Kalau ada aturan atau
edisi buku baru, ubah di sini.
"""

from .school import GRADES, SUBJECTS

NAME = "Kurikulum Merdeka"
CHECKED = "14 Desember 2026"
CATALOG = "https://buku.kemendikdasmen.go.id/katalog/"

RULES = [
    {
        "title": "Permendikbudristek Nomor 12 Tahun 2024",
        "about": "Menetapkan Kurikulum Merdeka untuk PAUD, pendidikan dasar, dan pendidikan menengah.",
        "url": "https://peraturan.bpk.go.id/Details/281847",
    },
    {
        "title": "Permendikdasmen Nomor 13 Tahun 2025",
        "about": "Mengubah sebagian aturan di atas. Kurikulumnya tidak diganti.",
        "url": "https://peraturan.bpk.go.id/Details/322506",
    },
    {
        "title": "Keputusan Kepala BSKAP Nomor 046/H/KR/2025",
        "about": "Menetapkan Capaian Pembelajaran, yaitu kemampuan yang dituju di tiap fase. "
        "Perubahannya pada tahun 2026 hanya menyangkut Pendidikan Agama dan Budi Pekerti.",
        "url": "https://guru.kemendikdasmen.go.id/dokumen/74r6Yln0zK",
    },
]

PHASES = {1: "A", 2: "A", 3: "B"}
PHASE_GRADES = {"A": "kelas 1 dan 2", "B": "kelas 3 dan 4"}

# Capaian Pembelajaran per fase dan mata pelajaran, dikutip sesuai naskahnya.
OUTCOMES = {
    ("A", "matematika"): {
        "Bilangan": "Menunjukkan pemahaman dan memiliki intuisi bilangan (number sense) pada bilangan cacah sampai 100; membaca, menulis, menentukan nilai tempat, membandingkan, mengurutkan, serta melakukan komposisi (menyusun) dan dekomposisi (mengurai) bilangan; melakukan operasi penjumlahan dan pengurangan menggunakan benda-benda konkret yang banyaknya sampai 20; dan menunjukkan pemahaman pecahan sebagai bagian dari keseluruhan melalui konteks membagi sebuah benda atau kumpulan benda sama banyak (pecahan yang diperkenalkan adalah setengah dan seperempat).",
        "Aljabar": "Menunjukan pemahaman makna simbol matematika \"=\" dalam suatu kalimat matematika yang terkait dengan penjumlahan dan pengurangan bilangan cacah sampai 20 menggunakan gambar. Murid dapat mengenali, meniru, dan melanjutkan pola bukan bilangan (misalnya, gambar, warna, bunyi/suara).",
        "Pengukuran": "Membandingkan panjang dan berat benda secara langsung, dan membandingkan durasi waktu; mengukur dan mengestimasi panjang dan berat benda menggunakan satuan tidak baku.",
        "Geometri": "Mengenal berbagai bangun datar (segitiga, segiempat, segi banyak, lingkaran) dan bangun ruang (balok, kubus, kerucut, dan bola); melakukan komposisi (penyusunan) dan dekomposisi (penguraian) suatu bangun datar (segitiga, segiempat, dan segi banyak); dan menentukan posisi benda terhadap benda lain (kanan, kiri, depan belakang, bawah, atas).",
        "Analisis Data dan Peluang": "Mengurutkan, menyortir, mengelompokkan, membandingkan, dan menyajikan data dari banyak benda dengan menggunakan turus dan piktogram paling banyak 4 kategori.",
    },
    ("B", "matematika"): {
        "Bilangan": "Memiliki pemahaman dan intuisi bilangan (number sense) pada bilangan cacah sampai 10.000; membaca, menulis, membandingkan, dan mengurutkan bilangan; menentukan dan menggunakan nilai tempat; melakukan komposisi dan dekomposisi bilangan cacah sampai 10.000. Murid dapat melakukan dan menyelesaikan masalah operasi bilangan penjumlahan dan pengurangan bilangan cacah sampai 1.000; melakukan dan menyelesaikan masalah operasi perkalian dan pembagian bilangan cacah sampai 100 dengan bantuan benda konkret, gambar dan simbol; mengenal kelipatan dan faktor. Murid dapat melakukan perbandingan dan pengurutan pecahan dengan pembilang satu dan antar pecahan dengan penyebut yang sama; mengenal dan dapat menerapkan pecahan senilai, memiliki intuisi pecahan dan desimal, serta dapat menentukan pecahan sebagai desimal dan persen.",
        "Aljabar": "Menemukan nilai yang tidak diketahui dalam kalimat matematika yang melibatkan penjumlahan dan pengurangan pada bilangan cacah sampai 100, dengan menggunakan sifat-sifat bilangan dan operasinya. Murid dapat mengidentifikasi, meniru, dan mengembangkan pola gambar atau objek sederhana dan pola bilangan membesar dan mengecil yang dapat melibatkan penjumlahan dan pengurangan pada bilangan cacah sampai 100.",
        "Pengukuran": "Mengukur panjang dan berat benda menggunakan satuan baku; menentukan hubungan antar-satuan baku panjang (cm, m) dan antar-satuan berat (g, kg); serta mengukur dan mengestimasi luas dan volume menggunakan satuan tidak baku dan satuan baku berupa bilangan cacah.",
        "Geometri": "Mendeskripsikan ciri berbagai bentuk bangun datar (segiempat, segitiga, segi banyak); menyusun (komposisi) dan mengurai (dekomposisi) berbagai bangun datar dengan lebih dari satu cara jika memungkinkan.",
        "Analisis Data dan Peluang": "Mengurutkan, membandingkan, menyajikan, menganalisis dan menginterpretasi data dalam bentuk tabel, diagram gambar, piktogram, dan diagram batang (skala satu satuan).",
    },
    ("A", "bahasa"): {
        "Menyimak": "Memahami informasi dari teks nonsastra berbentuk teks aural (teks yang dibacakan dan/atau didengarkan) berupa percakapan yang berkaitan dengan diri, keluarga, dan/atau lingkungan sekitar; dan memahami pesan teks sastra berbentuk teks aural.",
        "Membaca dan Memirsa": "Membaca kata-kata sederhana dengan fasih dari bacaan dan/atau tayangan yang dipirsa tentang diri, keluarga, kesehatan, dan/atau lingkungan sekitar; dan memahami isi bacaan dan/atau tayangan yang dipirsa tentang diri, keluarga, kesehatan, dan/atau lingkungan sekitar.",
        "Berbicara dan Mempresentasikan": "Merespons dengan bertanya tentang sesuatu, menjawab, dan menanggapi komentar orang lain (teman, pendidik, dan/atau orang dewasa) dengan baik dan santun dalam suatu percakapan tentang diri, keluarga, kesehatan, dan/atau lingkungan sekitar; mengungkapkan perasaan dan gagasan secara lisan dengan atau tanpa bantuan gambar; dan menceritakan kembali isi berbagai tipe teks yang dibaca, dipirsa, atau didengar tentang diri, keluarga, kesehatan, dan/atau lingkungan sekitar.",
        "Menulis": "Menulis permulaan dengan benar di atas kertas dan/atau melalui media digital; mengembangkan tulisan tangan yang semakin baik; dan menulis berbagai tipe teks sederhana tentang diri, keluarga, dan/atau lingkungan sekitar dengan beberapa kalimat sederhana.",
    },
    ("B", "bahasa"): {
        "Menyimak": "Memahami ide pokok suatu informasi dari teks nonsastra berbentuk teks aural (teks yang dibacakan dan/atau didengarkan); dan memahami isi teks sastra berbentuk teks aural.",
        "Membaca dan Memirsa": "Membaca kata-kata baru dengan fasih dari bacaan dan/atau tayangan yang dipirsa; dan memahami ide pokok, ide pendukung, pesan, dan informasi dalam teks sastra dan nonsastra berbentuk cetak dan/atau elektronik.",
        "Berbicara dan Mempresentasikan": "Menyajikan pendapat dengan pilihan kata dan sikap tubuh/gestur yang sesuai, menggunakan volume dan intonasi yang tepat sesuai konteks; menanggapi diskusi sesuai tata cara; dan menceritakan kembali isi dan/atau informasi dari berbagai tipe teks yang dibaca, dipirsa, atau didengar.",
        "Menulis": "Menulis berbagai tipe teks sederhana dengan rangkaian kalimat yang beragam; dan menggunakan kaidah kebahasaan dan kosakata baru yang memiliki makna denotatif untuk menulis teks sesuai dengan konteks.",
    },
}

MATH_AUTHORS = "Dara Retno Wulan dan Rasfaniwaty"
BOOKS = {
    (1, "matematika"): {"title": "Matematika untuk SD/MI Kelas I", "detail": f"{MATH_AUTHORS}, 2022", "url": CATALOG + "Matematika-untuk-SDMI-Kelas-I"},
    (2, "matematika"): {"title": "Matematika untuk SD/MI Kelas II", "detail": f"{MATH_AUTHORS}, 2022", "url": CATALOG + "matematika-untuk-sdmi-kelas-ii"},
    (3, "matematika"): {"title": "Matematika untuk SD/MI Kelas III", "detail": "Susanto dan tim, 2022", "url": CATALOG + "matematika-untuk-sdmi-kelas-iii"},
    (1, "bahasa"): {
        "title": "Bahasa Indonesia: Aku Bisa! untuk SD/MI Kelas I (Edisi Revisi)",
        "detail": "Sofie Dewayani, 2023",
        "url": CATALOG + "bahasa-indonesia-aku-bisa-untuk-sd-mi-kelas-i-edisi-revisi",
    },
    (2, "bahasa"): {
        "title": "Bahasa Indonesia: Keluargaku Unik untuk SD/MI Kelas II (Edisi Revisi)",
        "detail": "Eni Priyanti dan Widjati Hartiningtyas, 2024",
        "url": CATALOG + "bahasa-indonesia-keluargaku-unik-untuk-sd-mi-kelas-ii-edisi-revisi",
    },
    (3, "bahasa"): {
        "title": "Bahasa Indonesia: Kawan Seiring untuk SD/MI Kelas III",
        "detail": "Edisi pertama, 2022",
        "url": CATALOG + "bahasa-indonesia-kawan-seiring-untuk-sdmi-kelas-iii-edisi-revisi",
        "link": "Lihat edisi revisi 2025",
        "note": "Buku ini sudah direvisi pada 2025 dan babnya kini 4. Unit di aplikasi masih mengikuti 8 bab "
        "edisi pertama, jadi urutannya bisa berbeda dari buku di sekolah. Edisi pertamanya sudah tidak ada "
        "di katalog resmi, sehingga judul babnya belum bisa dicocokkan ulang.",
    },
}

BIL, ALJ, UKUR, GEO, DATA = "Bilangan", "Aljabar", "Pengukuran", "Geometri", "Analisis Data dan Peluang"
BACA, BICARA, TULIS = "Membaca dan Memirsa", "Berbicara dan Mempresentasikan", "Menulis"

# Tiap unit: judul bab di buku, lalu elemen Capaian Pembelajaran yang dilatih.
CHAPTERS = {
    (1, "matematika"): [
        ("Ayo Membilang sampai dengan 10", [BIL]),
        ("Penjumlahan sampai dengan 10", [BIL]),
        ("Pengurangan sampai dengan 10", [BIL]),
        ("Mengenal Bentuk", [GEO]),
        ("Ayo Membilang sampai dengan 20", [BIL]),
        ("Penjumlahan dan Pengurangan sampai dengan 20", [BIL]),
        ("Mengukur Panjang Benda", [UKUR]),
        ("Mengenal Diagram", [DATA]),
    ],
    (2, "matematika"): [
        ("Ayo Membilang sampai dengan 50", [BIL]),
        ("Penjumlahan dan Pengurangan", [BIL]),
        ("Bentuk di Sekitar Kita", [GEO]),
        ("Posisi Benda dan Pola di Sekitar Kita", [GEO, ALJ]),
        ("Pecahan", [BIL]),
        ("Pengukuran", [UKUR]),
        ("Ayo Membilang sampai dengan 100", [BIL]),
        ("Berbagai Diagram", [DATA]),
    ],
    (3, "matematika"): [
        ("Bilangan Cacah sampai 1.000", [BIL]),
        ("Kalimat Matematika", [ALJ]),
        ("Pengukuran Panjang dan Berat", [UKUR]),
        ("Unsur-Unsur Bangun Datar", [GEO]),
        ("Penyajian Data dalam Tabel", [DATA]),
    ],
    (1, "bahasa"): [
        ("Bunyi Apa?", [BACA]),
        ("Ayo, Bermain!", [BACA]),
        ("Awas Kuman!", [BACA]),
        ("Aku Bisa!", [BACA]),
        ("Teman Baru", [BACA, BICARA]),
        ("Temanku Berbeda", [BACA]),
        ("Aku Ingin", [BICARA]),
        ("Di Sekitar Rumah", [TULIS]),
    ],
    (2, "bahasa"): [
        ("Mengenal Perasaan", [BACA, BICARA]),
        ("Menjaga Kesehatan", [BACA]),
        ("Berhati-hati di Mana Saja", [BACA]),
        ("Keluargaku Unik", [BACA]),
        ("Berteman dalam Keragaman", [BICARA]),
        ("Bijak Memakai Uang", [BACA]),
        ("Sayang Lingkungan", [BACA]),
        ("Hobi yang Jadi Prestasi", [TULIS]),
    ],
    (3, "bahasa"): [
        ("Ayo, Main!", [BACA, TULIS]),
        ("Kawan Seiring", [BACA]),
        ("Pengobar Semangat", [BACA]),
        ("Senyum di Sekitarku", [BACA, TULIS]),
        ("Bola-Bola Cokelat", [BACA]),
        ("Tersesat", [BACA, BICARA]),
        ("Aku dan si Merah", [BACA, TULIS]),
        ("Sahabat dari Seberang", [BACA, TULIS]),
    ],
}


def _subject(grade: int, subject: str) -> dict:
    outcomes = OUTCOMES[PHASES[grade], subject]
    chapters = CHAPTERS[grade, subject]
    trained = {element for _, elements in chapters for element in elements}
    return {
        "id": subject,
        "title": SUBJECTS[subject],
        "book": {"link": "Lihat bukunya", "note": None, **BOOKS[grade, subject]},
        "outcomes": [{"element": e, "text": text, "trained": e in trained} for e, text in outcomes.items()],
        "units": [
            {"number": n, "title": unit.title, "goal": unit.goal, "chapter": chapter, "elements": elements}
            for n, (unit, (chapter, elements)) in enumerate(zip(GRADES[grade][subject], chapters, strict=True), 1)
        ],
    }


def curriculum() -> dict:
    return {
        "name": NAME,
        "checked": CHECKED,
        "rules": RULES,
        "grades": [
            {
                "grade": grade,
                "phase": phase,
                "phase_grades": PHASE_GRADES[phase],
                "subjects": [_subject(grade, subject) for subject in GRADES[grade]],
            }
            for grade, phase in PHASES.items()
        ],
    }
