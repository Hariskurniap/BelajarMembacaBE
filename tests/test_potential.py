from datetime import date, datetime

from app.arithmetic import DEFAULT_TIME_LIMITS, Answers
from app.potential import MIN_EVIDENCE, build_potential, is_overlap
from app.school import GRADES

NO_SYLLABLES = {"strengths": [], "focus": []}


def skills(grade, subject, overlap):
    """(unit, bagian) yang termasuk, atau tidak termasuk, irisan."""
    return [
        (u, i)
        for u, unit in enumerate(GRADES[grade][subject], 1)
        for i, skill in enumerate(unit.skills)
        if is_overlap(subject, skill) == overlap
    ]


def test_overlap_skills_are_found():
    assert skills(1, "bahasa", True)  # bacaan cerita
    assert skills(3, "matematika", True)  # membaca tabel dan diagram
    titles = [GRADES[3]["matematika"][u - 1].skills[i].title for u, i in skills(3, "matematika", True)]
    assert "Membaca tabel" in titles and "Perkalian" not in titles


def test_too_little_data_is_not_scored():
    report = build_potential([("lancar", [0], 1000, 5000)] * (MIN_EVIDENCE - 1), NO_SYLLABLES, {}, {})
    assert report["linguistik"]["score"] is None and report["tendency"] is None
    assert report["linguistik"]["dimensions"][0]["evidence"] == MIN_EVIDENCE - 1


def test_strong_language_and_weak_logic():
    readings = [("lancar", [0, 0], 2000, 10000)] * 18 + [("ragu", [1, 0], 12000, 10000)] * 2
    addition = Answers(
        "penjumlahan",
        DEFAULT_TIME_LIMITS,
        # Hanya 2 + 1 yang benar; sisanya tanda tertukar (4 + 1 dijawab 3). Separuhnya lambat.
        [(2, 1, 3, 2000)] * 5 + [(3, 1, 2, 20000)] * 5 + [(4, 1, 3, 2000)] * 5 + [(1, 2, 1, 20000)] * 5,
    )
    story, plain = skills(1, "bahasa", True)[0], skills(1, "bahasa", False)[0]
    table = skills(3, "matematika", True)[0]
    counting = skills(1, "matematika", False)[:2]
    school = {
        (1, "bahasa"): {story: [True] * 10, plain: [True] * 9 + [False]},
        (3, "matematika"): {table: [False] * 6 + [True] * 4},
        (1, "matematika"): {counting[0]: [True] * 10, counting[1]: [True] * 9 + [False]},
    }
    report = build_potential(readings, NO_SYLLABLES, {"penjumlahan": addition}, school)

    ling = report["linguistik"]
    assert [d["score"] for d in ling["dimensions"]] == [90, 90, 95, None]  # belum main Ketik nama gambar
    assert ling["score"] == 92 and ling["band"] == "mahir"
    assert ling["strengths"][0]["text"].startswith("Kelas 1 · ")

    logic = report["logika"]
    assert [d["score"] for d in logic["dimensions"]] == [25, 50, 77, None, None, None, None, None]  # 1 dari 4 soal hitung benar; 23 dari 30 soal SD
    assert logic["weaknesses"][0]["text"] == "Tanda + dan − tertukar"
    assert any(w["text"] == "Penjumlahan" for w in logic["weaknesses"])
    assert report["tendency"] == "linguistik"

    both = report["irisan"]
    assert [d["score"] for d in both["dimensions"]] == [100, 40, None]
    keys = {s["key"] for s in report["signals"]}
    assert "bacaan_menghambat_matematika" in keys  # soal biasa 95%, soal yang dibaca 40%
    assert "lambat_keduanya" not in keys  # membaca tetap lancar


def test_games_count_toward_logic():
    pattern = [("pola", n, 4, None, 0) for n in range(1, 4)]  # 12 soal, semua benar
    # 10 level peta; level 1 labirin dimainkan ulang dan yang dihitung hanya hasil terakhir.
    maze = [("labirin", 1, 20, 10, 0)] + [("labirin", n, 10, 10, 0) for n in range(1, 6)]
    rabbit = [("kelinci", n, 20, 10, 0) for n in range(1, 6)]
    report = build_potential([], NO_SYLLABLES, {}, {}, pattern + maze + rabbit + [("lama", 1, 5, 5, 0), ("labirin", 999, 5, 5, 0)])
    dims = {d["key"]: d for d in report["logika"]["dimensions"]}
    assert dims["mengenali_pola"]["score"] == 100 and dims["mengenali_pola"]["evidence"] == 12
    assert dims["merencanakan_langkah"]["score"] == 75 and dims["merencanakan_langkah"]["evidence"] == 10
    assert report["logika"]["score"] == 88  # rata-rata ukuran yang sudah dinilai
    assert [s["text"] for s in report["logika"]["strengths"]] == ["Permainan Lanjutkan pola", "Permainan Labirin"]
    assert report["logika"]["weaknesses"][0]["text"] == "Permainan Kelinci cari wortel"


def test_habits_from_every_activity():
    today = date(2026, 12, 19)
    at = lambda days_ago: datetime(2026, 12, 19 - days_ago, 9)
    activities = (
        # Mulai 14 hari lalu dan berlatih 11 hari; targetnya 10 hari (5 per minggu).
        [("membaca", (1, None), at(d), True) for d in range(10)]
        + [("aritmatika", ("penjumlahan", 1, 1), at(13), False)]
        # Lima bagian gagal di percobaan pertama; empat dicoba lagi, tiga berhasil.
        + [("kelas", (1, "matematika", "latihan", n), at(5), False) for n in range(1, 5)]
        + [("kelas", (1, "matematika", "latihan", n), at(2), n < 4) for n in range(1, 4)]
        + [("aritmatika", ("penjumlahan", 1, 1), at(1), False)]
    )
    games = [("labirin", n, 10, 10, 0 if n <= 6 else 3) for n in range(1, 11)] + [("pola", 1, 4, None, 4)]
    report = build_potential([], NO_SYLLABLES, {}, {}, games, sorted(activities, key=lambda a: a[2]), today)
    habits = {d["key"]: d for d in report["kebiasaan"]["dimensions"]}
    assert habits["keteraturan"]["score"] == 100 and habits["keteraturan"]["evidence"] == 14
    assert habits["ketekunan"]["score"] == 80
    assert habits["berpikir_dulu"]["score"] == 60  # 6 dari 10 level tanpa banyak menabrak
    assert habits["keragaman"]["score"] == 75  # permainan belum pernah dicoba
    texts = [w["text"] for w in report["kebiasaan"]["weaknesses"]]
    assert texts[0] == "Sering melangkah sebelum berpikir"
    assert report["kebiasaan"]["strengths"][0]["detail"] == "11 hari berlatih dalam 14 hari terakhir"


def test_new_child_habits_wait_for_data():
    report = build_potential([], NO_SYLLABLES, {}, {})
    assert all(d["score"] is None for d in report["kebiasaan"]["dimensions"])
    assert report["kebiasaan"]["score"] is None


def test_endpoint_belongs_to_parent(make_parent):
    c = make_parent("ayah")
    child = c.post("/api/children", json={"name": "Budi"}).json()["id"]
    report = c.get(f"/api/children/{child}/potential").json()
    assert report["tendency"] is None and report["signals"] == []
    assert {d["evidence"] for d in report["logika"]["dimensions"]} == {0}
    assert make_parent("ibu").get(f"/api/children/{child}/potential").status_code == 404


def test_typing_counts_toward_language_not_logic():
    # Level 1 dimainkan ulang; yang dihitung hasil terakhir: 12 huruf dari 12 tombol, lalu 16 dari 20, 16 dari 16.
    typing = [("ketik", 1, 30, 12, 18), ("ketik", 1, 12, 12, 0), ("ketik", 2, 20, 16, 4), ("ketik", 3, 16, 16, 0)]
    missing = [("hilang", n, 8, 4, 4) for n in range(1, 4)]  # 12 huruf hilang dari 24 tombol
    report = build_potential([], NO_SYLLABLES, {}, {}, typing + missing)
    dims = {d["key"]: d for d in report["linguistik"]["dimensions"]}
    assert dims["mengeja"]["score"] == 78 and dims["mengeja"]["evidence"] == 72 and dims["mengeja"]["unit"] == "huruf"
    assert report["linguistik"]["strengths"][-1]["text"] == "Permainan Ketik nama gambar"
    assert report["linguistik"]["weaknesses"][-1]["text"] == "Permainan Huruf yang hilang"
    logic = {d["key"]: d for d in report["logika"]["dimensions"]}
    assert logic["merencanakan_langkah"]["evidence"] == 0 and logic["mengenali_pola"]["evidence"] == 0
    habits = {d["key"]: d for d in report["kebiasaan"]["dimensions"]}
    assert habits["berpikir_dulu"]["evidence"] == 0  # salah huruf bukan menabrak
