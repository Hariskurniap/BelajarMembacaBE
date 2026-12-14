from datetime import date

from app.curriculum import DEFAULT_TIME_LIMITS, MAX_HARD_ITEMS, STAGES, pick_exam_items, stage_items


def add_child(client, name="Budi"):
    return client.post("/api/children", json={"name": name}).json()["id"]


def grade(client, child, stage, kind, pairs, lesson=None):
    return client.post(
        f"/api/children/{child}/attempts",
        json={
            "stage": stage,
            "kind": kind,
            "lesson": lesson,
            "items": [{"text": t, "result": r} for t, r in pairs],
        },
    )


def pre_exam(client, child, stage=1):
    return client.get(f"/api/children/{child}/progress").json()["stages"][stage - 1]["pre_exam"]


def pass_pre_exam(client, child, stage):
    left = {i["text"]: "lancar" for i in pre_exam(client, child, stage)}
    if left:
        assert practice(client, child, left, stage, "pra-ujian").status_code == 201


def exam(client, child, stage, results=None):
    pass_pre_exam(client, child, stage)
    items = client.get(f"/api/children/{child}/stages/{stage}/exam").json()["items"]
    return grade(client, child, stage, "ujian", zip(items, results or ["lancar"] * len(items)))


def practice(client, child, results, stage=1, lesson="vokal"):
    return grade(client, child, stage, "latihan", results.items(), lesson)


def test_curriculum_is_consistent():
    for stage in STAGES:
        items = stage_items(stage)
        assert len(items) == len(set(items))
        picked = pick_exam_items(stage)
        assert len(picked) == len(set(picked)) == stage["exam_size"] >= 15
        assert set(picked) <= set(items)


def test_auth_flow(make_parent):
    c = make_parent("Ibu_Sari")
    assert c.get("/api/auth/me").json()["email"] == "tes.ibu_sari@contoh.test"
    token = c.cookies["belajar_membaca_sesi"]
    assert c.post("/api/auth/logout").status_code == 204
    c.cookies.clear()
    c.cookies.set("belajar_membaca_sesi", token)
    assert c.get("/api/auth/me").status_code == 401  # token lama benar-benar mati
    c.cookies.clear()
    wrong = {"email": "tes.ibu_sari@contoh.test", "password": "salah"}
    right = {"email": "TES.IBU_SARI@contoh.test", "password": "rahasia123"}
    assert c.post("/api/auth/login", json=wrong).status_code == 401
    assert c.post("/api/auth/login", json=right).status_code == 200


def test_register_validation(make_parent):
    c = make_parent("ayah")
    dup = c.post("/api/auth/register", json={"email": "TES.AYAH@contoh.test", "password": "rahasia123"})
    assert dup.status_code == 409
    short = c.post("/api/auth/register", json={"email": "tes.lain@contoh.test", "password": "123"})
    assert short.status_code == 422 and "Password" in short.json()["detail"]
    for email in ("bukan-email", "a@b", "a b@contoh.test", "@contoh.test"):
        bad = c.post("/api/auth/register", json={"email": email, "password": "rahasia123"})
        assert bad.status_code == 422 and "email" in bad.json()["detail"]


def test_login_is_throttled(make_parent):
    c = make_parent("ayah")
    bad = {"email": "tes.ayah@contoh.test", "password": "salah"}
    codes = [c.post("/api/auth/login", json=bad).status_code for _ in range(11)]
    assert codes == [401] * 10 + [429]


def test_parent_cannot_touch_other_family(make_parent):
    a, b = make_parent("ayah"), make_parent("bunda")
    child = add_child(a)
    assert b.get("/api/children").json() == []
    for path in ("progress", "attempts", "stages/1/exam", "evaluation", "reading-times", "overlap"):
        assert b.get(f"/api/children/{child}/{path}").status_code == 404
    assert practice(b, child, {"a": "lancar"}).status_code == 404
    assert b.patch(f"/api/children/{child}", json={"name": "X"}).status_code == 404
    assert b.delete(f"/api/children/{child}").status_code == 404


def test_child_profile(make_parent):
    c = make_parent("ayah")
    born = f"{date.today().year - 5}-03"
    child = c.post("/api/children", json={"name": "Sari", "birth_month": born, "gender": "perempuan"}).json()
    assert child["birth_month"] == born and child["gender"] == "perempuan"
    url = f"/api/children/{child['id']}"
    renamed = c.patch(url, json={"name": "Sari Dewi"}).json()
    assert renamed == {
        "id": child["id"], "name": "Sari Dewi", "birth_month": born, "gender": "perempuan",
        "time_limits": DEFAULT_TIME_LIMITS,
    }
    assert c.patch(url, json={"gender": None}).json()["gender"] is None
    assert c.get(f"{url}/progress").json()["child"]["birth_month"] == born
    for bad in (f"{born}-17", "2021-13", f"{date.today().year + 1}-01", "1990-01"):
        assert c.patch(url, json={"birth_month": bad}).status_code == 422
    for bad in ({"name": ""}, {"name": None}, {"gender": "lain"}):
        assert c.patch(url, json=bad).status_code == 422


def test_practice_keeps_latest_result(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    first = practice(c, child, {"a": "belum", "i": "ragu", "u": "lancar"}).json()
    assert first["score"] == 50 and not first["passed"]
    practice(c, child, {"a": "lancar"}, lesson="pra-ujian")
    stage = c.get(f"/api/children/{child}/progress").json()["stages"][0]
    assert stage["results"] == {"a": "lancar", "i": "ragu", "u": "lancar"}
    assert stage["mastered"] == 2 and stage["practice_count"] == 2
    assert stage["status"] == "terbuka"  # latihan saja tidak meluluskan


def test_exam_unlocks_next_stage(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert practice(c, child, {"ba": "lancar"}, 2, "bcd").status_code == 409
    fail = exam(c, child, 1, ["lancar"] * 11 + ["ragu"] + ["belum"] * 3).json()
    assert fail["score"] == 76 and not fail["passed"]
    assert c.get(f"/api/children/{child}/stages/2/exam").status_code == 409
    ok = exam(c, child, 1, ["lancar"] * 12 + ["belum"] * 3).json()
    assert ok["score"] == 80 and ok["passed"]
    statuses = [s["status"] for s in c.get(f"/api/children/{child}/progress").json()["stages"]]
    assert statuses == ["lulus", "terbuka"] + ["terkunci"] * 5


def test_all_stages_and_history(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in range(1, 8):
        assert exam(c, child, stage).status_code == 201
    assert c.get("/api/children").json()[0]["current_stage"] is None
    page = c.get(f"/api/children/{child}/attempts?limit=4").json()
    assert [a["stage"] for a in page] == [7, 6, 5, 4]
    rest = c.get(f"/api/children/{child}/attempts?before={page[-1]['id']}").json()
    assert [a["stage"] for a in rest] == [3, 2, 1]


def read(client, child, stage, lesson, repeats, times=None, result=None):
    """Latihan dengan hitungan pengulangan: {"ku-da": [2, 0]}, dan waktu baca: {"ku-da": 6000}."""
    items = [
        {
            "text": t,
            "result": result or ("ragu" if any(r) else "lancar"),
            "repeats": r,
            "duration_ms": (times or {}).get(t),
        }
        for t, r in repeats.items()
    ]
    body = {"stage": stage, "kind": "latihan", "lesson": lesson, "items": items}
    return client.post(f"/api/children/{child}/attempts", json=body)


def test_repeats_are_recorded_and_evaluated(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/evaluation"
    practice(c, child, {"a": "belum"})  # tanpa hitungan, seperti data lama
    assert c.get(url).json() == {"huruf": [], "suku_kata": [], "kata": [], "kalimat": []}
    for stage in range(1, 7):
        exam(c, child, stage)

    saved = read(c, child, 3, "campur-1", {"ku-da": [2, 0], "bu-ku": [0, 1]}).json()
    assert saved["items"][0] == {
        "text": "ku-da", "result": "ragu", "repeats": [2, 0], "duration_ms": None
    }
    read(c, child, 3, "kembar", {"ku-ku": [0, 0]})
    read(c, child, 6, "di-rumah", {"buku": [3]})
    read(c, child, 7, "dua-kata", {"Ini buku.": [0, 2]})

    report = c.get(url).json()
    assert report["suku_kata"] == [
        {"text": "ku", "repeats": 3, "readings": 3, "last": 0, "sources": ["bu-ku", "ku-da"]}
    ]
    assert [(r["text"], r["repeats"]) for r in report["kata"]] == [("buku", 6), ("kuda", 2)]
    assert report["kata"][0]["sources"] == ["Ini buku."]
    assert [(r["text"], r["repeats"]) for r in report["kalimat"]] == [("Ini buku.", 2)]
    assert [r["text"] for r in report["huruf"]] == ["k", "u"]  # k lebih khas daripada u

    for _ in range(5):  # sudah lancar berkali-kali: tidak lagi jadi kendala
        read(c, child, 2, "jkl", {"ku": [0]})
    assert c.get(url).json()["suku_kata"] == []


def test_affix_stage_counts_syllables(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in range(1, 5):
        exam(c, child, stage)
    assert read(c, child, 5, "imbuhan-depan", {"di-ku-rung": [0, 0, 2]}).status_code == 201
    report = c.get(f"/api/children/{child}/evaluation").json()
    assert [r["text"] for r in report["suku_kata"]] == ["rung"]
    assert [r["text"] for r in report["kata"]] == ["dikurung"]
    pass_pre_exam(c, child, 5)
    assert "bu-rung" in c.get(f"/api/children/{child}/stages/5/exam").json()["items"]


def test_exam_prefers_repeated_items(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in (1, 2):
        exam(c, child, stage)
    read(c, child, 3, "campur-1", {"ku-da": [4, 0]})
    practice(c, child, {"ro-ti": "belum"}, 3, "campur-1")
    pass_pre_exam(c, child, 3)  # yang tadinya sulit tetap diutamakan
    for _ in range(5):
        items = c.get(f"/api/children/{child}/stages/3/exam").json()["items"]
        # ku-ku dan bu-ku belum dilatih, tetapi memuat suku kata yang sulit.
        assert {"ku-da", "ku-ku", "bu-ku", "ro-ti"} <= set(items)
    stage = STAGES[2]
    hard = dict.fromkeys(stage_items(stage), 1) | dict.fromkeys(stage["lessons"][0]["items"], 9)
    picked = pick_exam_items(stage, hard)
    assert set(stage["lessons"][0]["items"]) <= set(picked)
    assert MAX_HARD_ITEMS < len(set(picked)) == 15


def test_exam_requires_pre_exam(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/stages/1/exam"
    items = c.get(url).json()["items"]
    for reading in (
        {"repeats": {"a": [1]}, "result": "ragu"},
        {"repeats": {"a": [0]}, "result": "belum"},
        {"repeats": {"a": [0]}, "times": {"a": 5001}},
    ):
        assert read(c, child, 1, "vokal", **reading).status_code == 201
        locked = c.get(url)
        assert locked.status_code == 409 and "1 materi" in locked.json()["detail"]
        assert grade(c, child, 1, "ujian", [(t, "lancar") for t in items]).status_code == 409
        assert read(c, child, 1, "pra-ujian", {"a": [0]}, {"a": 5000}).status_code == 201
        assert c.get(url).status_code == 200


def test_pre_exam_lists_repeated_and_slow_items(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert pre_exam(c, child) == []
    read(
        c, child, 1, "vokal",
        {"a": [0], "i": [2], "u": [0], "e": [0]},
        {"a": 5000, "i": 1200, "u": 5001, "e": 9000},  # tepat 5 detik belum termasuk lama
    )
    assert pre_exam(c, child) == [
        {"text": "e", "result": "lancar", "repeats": [0], "duration_ms": 9000},
        {"text": "u", "result": "lancar", "repeats": [0], "duration_ms": 5001},
        {"text": "i", "result": "ragu", "repeats": [2], "duration_ms": 1200},
    ]
    saved = read(c, child, 1, "pra-ujian", {"e": [0], "i": [0]}, {"e": 2000, "i": 7000})
    assert saved.status_code == 201
    assert [r["text"] for r in pre_exam(c, child)] == ["i", "u"]  # e sudah cepat dan tidak diulang


def test_pre_exam_can_be_repeated_after_passing(make_parent):
    c = make_parent("ayah")
    child = add_child(c)

    def again():
        return c.get(f"/api/children/{child}/progress").json()["stages"][0]["pre_exam_again"]

    assert again() == []
    read(c, child, 1, "vokal", {"a": [0], "i": [0]}, {"a": 1000, "i": 2000})
    assert again() == ["i", "a"]  # belum ada yang bermasalah: semua yang pernah dilatih
    read(c, child, 1, "vokal", {"a": [1]}, {"a": 1000})
    pass_pre_exam(c, child, 1)
    assert pre_exam(c, child) == [] and again() == ["a"]
    read(c, child, 1, "pra-ujian", {"a": [2]})  # mengulang lalu salah: ujian terkunci lagi
    assert c.get(f"/api/children/{child}/stages/1/exam").status_code == 409


def test_exam_prefers_slowest_items(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    exam(c, child, 1)
    consonants = {x["id"]: x["items"] for x in STAGES[1]["lessons"]}
    slow = consonants["bcd"][:MAX_HARD_ITEMS]
    read(c, child, 2, "bcd", {t: [0] for t in slow}, dict.fromkeys(slow, 12000))
    read(c, child, 2, "fgh", {"fa": [0], "fi": [9]}, {"fa": 20000, "fi": 1000})
    pass_pre_exam(c, child, 2)
    hits = set()
    for _ in range(5):
        items = set(c.get(f"/api/children/{child}/stages/2/exam").json()["items"])
        assert "fa" in items and len(items & set(slow)) >= MAX_HARD_ITEMS - 1
        hits |= items
    assert len(hits) > 15  # sisanya tetap acak


def test_time_limits_follow_kind_and_parent(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}"
    exam(c, child, 1)
    read(c, child, 1, "vokal", {"a": [0]}, {"a": 7000})
    read(c, child, 2, "bcd", {"ba": [0], "bi": [0]}, {"ba": 7000, "bi": 10001})
    assert [r["text"] for r in pre_exam(c, child, 1)] == ["a"]  # huruf 5 detik
    assert [r["text"] for r in pre_exam(c, child, 2)] == ["bi"]  # suku kata 10 detik

    limits = {"huruf": 8, "suku_kata": 6, "kata": 10, "kalimat": 20}
    assert c.patch(url, json={"time_limits": limits}).json()["time_limits"] == limits
    c.patch(url, json={"name": "Sari"})  # menyimpan profil tidak menghapus batas waktu
    assert pre_exam(c, child, 1) == []
    assert [r["text"] for r in pre_exam(c, child, 2)] == ["bi", "ba"]
    pass_pre_exam(c, child, 2)
    assert c.get(f"{url}/stages/2/exam").json()["slow_ms"] == 6000
    for bad in ({**limits, "kata": 0}, {**limits, "kata": 301}, {**limits, "kata": "x"}, {"kata": 5}):
        assert c.patch(url, json={"time_limits": bad}).status_code == 422
    assert c.patch(url, json={"time_limits": None}).json()["time_limits"] == DEFAULT_TIME_LIMITS


def test_reading_times_report(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/reading-times"
    for stage in range(1, 7):
        exam(c, child, stage)  # tanpa waktu, seperti data lama
    assert c.get(url).json() == {"huruf": [], "suku_kata": [], "kata": [], "kalimat": []}
    for ms in (90000, 1000, 2000, 3000, 4000, 5000):  # yang pertama sudah di luar 5 bacaan terakhir
        read(c, child, 1, "vokal", {"a": [0]}, {"a": ms})
    read(c, child, 1, "vokal", {"i": [0]}, {"i": 4000})
    read(c, child, 3, "campur-1", {"bu-ku": [0, 0]}, {"bu-ku": 6000})
    read(c, child, 6, "di-rumah", {"buku": [0]}, {"buku": 3000})
    read(c, child, 7, "dua-kata", {"Ini buku.": [0, 0]}, {"Ini buku.": 8000})
    report = c.get(url).json()
    assert [r["text"] for r in report["huruf"]] == ["i", "a"]
    assert report["huruf"][1] == {"text": "a", "average_ms": 3000, "last_ms": 5000, "longest_ms": 5000}
    assert report["kata"] == [{"text": "buku", "average_ms": 4500, "last_ms": 3000, "longest_ms": 6000}]
    assert report["kalimat"][0]["text"] == "Ini buku." and report["suku_kata"] == []


def test_overlap_needs_both_problems(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/overlap"
    read(
        c, child, 1, "vokal",
        {"a": [3], "i": [3], "u": [0], "e": [1], "o": [4]},
        {"a": 6000, "i": 5000, "u": 9000, "e": 8000},  # o diulang tanpa catatan waktu
    )
    assert c.get(url).json() == {
        "huruf": [
            {"text": "a", "repeats": 3, "average_ms": 6000},
            {"text": "e", "repeats": 1, "average_ms": 8000},
        ],
        "suku_kata": [], "kata": [], "kalimat": [],
    }
    read(c, child, 1, "pra-ujian", {"a": [0]}, {"a": 1000})  # rata-rata turun ke bawah batas
    assert [r["text"] for r in c.get(url).json()["huruf"]] == ["e"]


def test_repeated_item_cannot_be_fluent(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert read(c, child, 1, "vokal", {"a": [1]}, result="lancar").status_code == 422
    assert read(c, child, 1, "vokal", {"a": [1]}, result="belum").status_code == 201
    for bad in (-1, 3_600_001, "lama"):
        assert read(c, child, 1, "vokal", {"a": [0]}, {"a": bad}).status_code == 422


def test_rejects_wrong_repeats(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for bad in ([1, 2], [], [-1], [100], ["x"]):
        assert read(c, child, 1, "vokal", {"a": bad}).status_code == 422


def test_rejects_wrong_items(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert practice(c, child, {"zzz": "lancar"}).status_code == 422
    assert practice(c, child, {"a": "hebat"}).status_code == 422
    assert practice(c, child, {"a": "lancar"}, lesson="tidak-ada").status_code == 404
    assert grade(c, child, 1, "ujian", [("a", "lancar")]).status_code == 422


def test_delete_child_removes_history(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    practice(c, child, {"a": "lancar"})
    assert c.delete(f"/api/children/{child}").status_code == 204
    assert c.get("/api/children").json() == []
