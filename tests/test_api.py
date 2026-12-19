from datetime import date

from app.evaluation import split_parts
from app.arithmetic import DEFAULT_TIME_LIMITS as ARITHMETIC_TIME_LIMITS
from app.curriculum import DEFAULT_TIME_LIMITS, MAX_HARD_ITEMS, STAGES, pick_exam_items, stage_items


def add_child(client, name="Budi"):
    return client.post("/api/children", json={"name": name}).json()["id"]


def item(text, result, repeats=None, duration_ms=None):
    """Satu bacaan. Lancar hanya sah bila semua bagian ditandai tepat dalam batas waktu."""
    reading = {"text": text, "result": result, "repeats": repeats, "duration_ms": duration_ms}
    if result == "lancar":
        reading["duration_ms"] = 1000 if duration_ms is None else duration_ms
        at = reading["duration_ms"]
        reading["checks"] = [min(500, at) if isinstance(at, int) else 500] * len(split_parts(text))
    return reading


def grade(client, child, stage, kind, pairs, lesson=None):
    return client.post(
        f"/api/children/{child}/attempts",
        json={"stage": stage, "kind": kind, "lesson": lesson, "items": [item(t, r) for t, r in pairs]},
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
        "arithmetic_time_limits": ARITHMETIC_TIME_LIMITS,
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
    fail = exam(c, child, 1, ["lancar"] * 14 + ["belum"]).json()
    assert fail["score"] == 93 and not fail["passed"]
    fail = exam(c, child, 1, ["lancar"] * 14 + ["ragu"]).json()  # satu kurang lancar pun gagal
    assert fail["score"] == 96 and not fail["passed"]
    assert c.get(f"/api/children/{child}/stages/1/exam").status_code == 409  # pra ujian dulu
    assert c.get(f"/api/children/{child}/stages/2/exam").status_code == 409
    ok = exam(c, child, 1).json()
    assert ok["score"] == 100 and ok["passed"]
    statuses = [s["status"] for s in c.get(f"/api/children/{child}/progress").json()["stages"]]
    assert statuses == ["lulus", "terbuka"] + ["terkunci"] * 6


def test_all_stages_and_history(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in range(1, 9):
        assert exam(c, child, stage).status_code == 201
    assert c.get("/api/children").json()[0]["current_stage"] is None
    page = c.get(f"/api/children/{child}/attempts?limit=4").json()
    assert [a["stage"] for a in page] == [8, 7, 6, 5]
    rest = c.get(f"/api/children/{child}/attempts?before={page[-1]['id']}").json()
    assert [a["stage"] for a in rest] == [4, 3, 2, 1]


def read(client, child, stage, lesson, repeats, times=None, result=None):
    """Latihan dengan hitungan pengulangan: {"ku-da": [2, 0]}, dan waktu baca: {"ku-da": 6000}.

    Tanpa `result`: lancar, kecuali diulang atau melewati batas waktu bawaan (kurang lancar).
    """
    limit_ms = 1000 * DEFAULT_TIME_LIMITS[STAGES[stage - 1]["kind"]]

    def judged(text, counts):
        if result:
            return result
        ms = (times or {}).get(text)
        return "ragu" if any(counts) or (isinstance(ms, int) and ms > limit_ms) else "lancar"

    items = [item(t, judged(t, r), r, (times or {}).get(t)) for t, r in repeats.items()]
    body = {"stage": stage, "kind": "latihan", "lesson": lesson, "items": items}
    return client.post(f"/api/children/{child}/attempts", json=body)


def test_repeats_are_recorded_and_evaluated(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/evaluation"
    practice(c, child, {"a": "belum"})  # tanpa hitungan, seperti data lama
    assert c.get(url).json() == {"huruf": [], "suku_kata": [], "kata": [], "kalimat": []}
    for stage in range(1, 8):
        exam(c, child, stage)

    saved = read(c, child, 3, "campur-1", {"ku-da": [2, 0], "bu-ku": [0, 1]}).json()
    assert saved["items"][0] == {
        "text": "ku-da", "result": "ragu", "repeats": [2, 0], "duration_ms": None, "checks": None, "undos": None
    }
    read(c, child, 3, "kembar", {"ku-ku": [0, 0]})
    read(c, child, 7, "di-rumah", {"buku": [3]})
    read(c, child, 8, "dua-kata", {"Ini buku.": [0, 2]})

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
    for stage in range(1, 6):
        exam(c, child, stage)
    assert read(c, child, 6, "imbuhan-depan", {"di-ku-rung": [0, 0, 2]}).status_code == 201
    report = c.get(f"/api/children/{child}/evaluation").json()
    assert [r["text"] for r in report["suku_kata"]] == ["rung"]
    assert [r["text"] for r in report["kata"]] == ["dikurung"]
    pass_pre_exam(c, child, 6)
    assert "bu-rung" in c.get(f"/api/children/{child}/stages/6/exam").json()["items"]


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
        # Kata bersuku ku lainnya belum dilatih, tetapi memuat suku kata yang sulit.
        assert "ku-da" in items
        assert sum("ku" in t.split("-") for t in items) >= MAX_HARD_ITEMS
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
        {"text": "e", "result": "ragu", "repeats": [0], "duration_ms": 9000},
        {"text": "u", "result": "ragu", "repeats": [0], "duration_ms": 5001},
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
    # a tetap tertinggal: 7 detik melewati batas lama, jadi dinilai kurang lancar, bukan lancar.
    assert [r["text"] for r in pre_exam(c, child, 1)] == ["a"]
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
    practice(c, child, {"a": "belum"})  # tanpa waktu, seperti data lama
    assert c.get(url).json() == {"huruf": [], "suku_kata": [], "kata": [], "kalimat": []}
    for stage in range(1, 8):
        exam(c, child, stage)
    # Bacaan ujian tadi (1 detik) tergeser: hanya 5 bacaan terakhir yang dihitung.
    for ms in (90000, 1000, 2000, 3000, 4000, 5000):  # 90 detik juga sudah di luar 5 bacaan terakhir
        read(c, child, 1, "vokal", {"a": [0]}, {"a": ms})
    for _ in range(5):
        read(c, child, 1, "vokal", {"i": [0]}, {"i": 4000})
    for _ in range(3):
        read(c, child, 3, "campur-1", {"bu-ku": [0, 0]}, {"bu-ku": 6000})
    for _ in range(2):
        read(c, child, 7, "di-rumah", {"buku": [0]}, {"buku": 3000})
    read(c, child, 8, "dua-kata", {"Ini buku.": [0, 0]}, {"Ini buku.": 8000})
    report = c.get(url).json()
    assert [r["text"] for r in report["huruf"]][:2] == ["i", "a"]  # huruf lain dari ujian hanya 1 detik
    assert report["huruf"][1] == {"text": "a", "average_ms": 3000, "last_ms": 5000, "longest_ms": 5000}
    assert report["kata"][0] == {"text": "buku", "average_ms": 4800, "last_ms": 3000, "longest_ms": 6000}
    assert report["kalimat"][0]["text"] == "Ini buku."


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


def test_practice_passes_after_clean_rereading(make_parent):
    c = make_parent("ayah")
    child = add_child(c)

    def save(readings, lesson="vokal"):
        items = [item(t, "ragu" if n or ms > 5000 else "lancar", [n], ms) for t, n, ms in readings]
        body = {"stage": 1, "kind": "latihan", "lesson": lesson, "items": items}
        res = c.post(f"/api/children/{child}/attempts", json=body)
        assert res.status_code == 201
        return res.json()

    def stage():
        return c.get(f"/api/children/{child}/progress").json()["stages"][0]

    texts = next(x["items"] for x in STAGES[0]["lessons"] if x["id"] == "vokal")
    rest = [(t, 0, 1000) for t in texts[1:]]
    a = texts[0]
    assert save([(a, 0, 5000), *rest])["passed"]  # tepat di batas waktu
    for bad in ((a, 1, 1000), (a, 0, 5001)):
        assert not save([bad, *rest])["passed"]
        assert not save([bad, *rest, (a, 1, 1000)])["passed"]  # bacaan ulang harus bersih
        assert not save([bad, *rest, (a, 0, 5001)])["passed"]
        assert save([bad, *rest, (a, 1, 1000), (a, 0, 1000)])["passed"]
    for result in ("ragu", "belum"):  # tidak lancar, walau tanpa pengulangan
        assert not practice(c, child, {**dict.fromkeys(texts, "lancar"), a: result}).json()["passed"]
    assert not save(rest)["passed"]  # belum semua materi dibaca
    assert stage()["passed_lessons"] == ["vokal"]

    saved = save([(a, 4, 1000), *rest, (a, 0, 1000)])
    assert saved["score"] == int(100 * (len(texts) - 0.5) / len(texts))  # dari bacaan pertama
    assert [i["text"] for i in saved["items"]] == [*texts, a]
    assert stage()["pre_exam"] == []  # bacaan terakhir yang berlaku

    save([(a, 1, 1000)])
    assert not save([(a, 1, 1000)], "pra-ujian")["passed"]
    assert save([(a, 4, 1000), (a, 0, 1000)], "pra-ujian")["passed"]


def test_warm_up_prefers_hard_letters_and_syllables(make_parent):
    c = make_parent("ayah")
    child = add_child(c)

    def warm_up():
        items = c.get(f"/api/children/{child}/warm-up").json()["items"]
        assert len(items) == len(set(items)) == 8
        assert all(len(i) == 1 for i in items[:4]) and all(len(i) > 1 for i in items[4:])
        return set(items)

    assert warm_up() & set("aiueo")  # belum ada data: huruf vokal dan suku kata acak
    exam(c, child, 1)
    read(c, child, 1, "t-z", {"x": [4], "z": [0], "w": [0]}, {"x": 1000, "z": 12000, "w": 1000})
    read(c, child, 2, "bcd", {"ci": [3], "du": [0], "ba": [0]}, {"ci": 1000, "du": 25000, "ba": 1000})
    before = c.get(f"/api/children/{child}/progress").json()
    for _ in range(5):
        assert {"x", "z", "ci", "du"} <= warm_up()
    assert c.get(f"/api/children/{child}/progress").json() == before
    assert make_parent("ibu").get(f"/api/children/{child}/warm-up").status_code == 404


def test_fluent_needs_every_part_checked_in_time(make_parent):
    """Tidak ada jalan pintas untuk lancar: semua bagian tepat, berurutan, dalam batas waktu."""
    c = make_parent("ayah")
    child = add_child(c)
    for stage in (1, 2):
        exam(c, child, stage)

    def save(**reading):
        body = {"text": "ku-da", "repeats": [0, 0], "duration_ms": 4000, **reading}
        res = c.post(
            f"/api/children/{child}/attempts",
            json={"stage": 3, "kind": "latihan", "lesson": "campur-1", "items": [body]},
        )
        return res.status_code

    assert save(result="lancar", checks=[1500, 3000]) == 201
    assert save(result="lancar", checks=[1500, 1500]) == 201  # dua tanda dalam milidetik yang sama
    assert save(result="lancar") == 422  # tanpa tanda tepat
    assert save(result="lancar", checks=[1500, None]) == 422  # ada yang belum ditandai
    assert save(result="lancar", checks=[3000, 1500]) == 422  # tidak berurutan
    assert save(result="lancar", checks=[1500, 5000]) == 422  # melewati waktu baca
    assert save(result="lancar", checks=[1500]) == 422  # jumlahnya tidak sesuai
    assert save(result="lancar", checks=[1500, 3000], duration_ms=10001) == 422  # lewat batas 10 detik
    assert save(result="lancar", checks=[1500, 3000], duration_ms=None) == 422
    assert save(result="ragu", checks=[1500, None], repeats=[0, 1], undos=2) == 201
    assert save(result="ragu", checks=[1500, 3000], repeats=[0, 1]) == 422  # yang diulang bukan tepat
    assert save(result="belum", undos=1000) == 422
    saved = c.get(f"/api/children/{child}/attempts?limit=1").json()[0]["items"][0]
    assert saved["checks"] == [1500, None] and saved["undos"] == 2


def test_skill_report_lists_strengths_and_focus(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/report"
    for stage in (1, 2):
        exam(c, child, stage)
    first = c.get(url).json()
    # 30 soal ujian, masing-masing baru sekali dibaca: belum cukup untuk disebut dikuasai.
    assert first["readings"] == 30 and first["strengths"] == [] and first["focus"] == []
    assert first["accuracy"] == {"now": 100, "before": None}

    def save(text, result, repeats, checks, ms):
        reading = {"text": text, "result": result, "repeats": repeats, "checks": checks, "duration_ms": ms}
        body = {"stage": 3, "kind": "latihan", "lesson": "campur-1", "items": [reading]}
        assert c.post(f"/api/children/{child}/attempts", json=body).status_code == 201

    # Soal ujian di atas diacak, jadi suku kata di bawah bisa saja sudah sekali dibaca di ujian.
    for _ in range(3):
        save("bo-la", "lancar", [0, 0], [800, 1600], 1700)  # cepat dan selalu tepat
        save("ku-da", "ragu", [2, 0], [None, 3000], 3100)  # ku diulang
        save("me-ja", "ragu", [0, 0], [1000, 10000], 10100)  # berhenti 9 detik sebelum ja (wajar 5 detik)
    report = c.get(url).json()
    assert {r["text"] for r in report["strengths"]} == {"bo", "la", "me", "da"}
    bo = next(r for r in report["strengths"] if r["text"] == "bo")
    assert bo["kind"] == "suku_kata" and bo["right"] == bo["readings"] >= 3 and bo["repeats"] == 0
    focus = {r["text"]: r for r in report["focus"]}
    assert list(focus) == ["ku", "ja"]  # yang tidak pernah tepat didahulukan
    assert focus["ku"]["reasons"] == ["diulang"] and focus["ku"]["right"] <= 1
    assert focus["ja"]["reasons"] == ["lama"] and focus["ja"]["average_pause_ms"] > focus["ja"]["budget_ms"]
    assert report["accuracy"] == {"now": 94, "before": None}  # 45 dari 48 bagian tepat
    assert make_parent("ibu").get(url).status_code == 404


def test_stage_3_bank_covers_every_vowel_and_consonant():
    from app.database import SessionLocal
    from app.models import ReadingItem
    from app.reading_bank import BLOCKED, CONSONANTS, VOWELS

    stage = STAGES[2]
    assert stage["lessons"][0]["id"] == "kembar"  # dibaca dari database, urutannya tetap
    items = stage_items(stage)
    syllables = [s for t in items for s in t.split("-")]
    front = {t.split("-")[0] for t in items}
    back = {t.split("-")[1] for t in items}
    for v in VOWELS:
        for c in CONSONANTS:
            assert c + v in front and c + v in back
    sections = {x["section"] for x in stage["lessons"]}
    assert {f"Vokal {v}" for v in VOWELS} | {"Vokal campuran", "Kata pilihan"} == sections
    assert not BLOCKED & set(items) and all(len(s) == 2 for s in syllables)
    with SessionLocal() as db:
        assert db.query(ReadingItem).filter(ReadingItem.stage == 3).count() == len(items)


def test_generated_lesson_can_be_practised(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in (1, 2):
        exam(c, child, stage)
    lesson = next(x for x in STAGES[2]["lessons"] if x["id"] == "e-qvx")
    saved = practice(c, child, dict.fromkeys(lesson["items"], "ragu"), 3, "e-qvx")
    assert saved.status_code == 201
    assert practice(c, child, {"ba-ca": "ragu"}, 3, "e-qvx").status_code == 422  # bukan isi bagian ini


def test_stage_5_is_four_affix_lessons():
    from app.reading_bank import attach, insert_infix, syllables

    stage = STAGES[4]
    assert [x["id"] for x in stage["lessons"]] == ["awalan", "sisipan", "akhiran", "konfiks"]
    items = set(stage_items(stage))
    for word in ("mem-ba-ca", "me-nya-pu", "me-ngam-bil", "te-lun-juk", "ki-ner-ja", "ma-ka-nan", "me-ma-suk-kan"):
        assert word in items
    assert attach("meN", "tulis") == "menulis" and attach("peN", "baca") == "pembaca"
    assert attach("ber", "renang") == "berenang" and attach("meN", "siram", "i") == "menyirami"
    assert insert_infix("em", "getar") == "gemetar"
    assert syllables("sastrawan") == "sas-tra-wan" and syllables("kemilau") == "ke-mi-lau"
    assert syllables("eksnarapidana") == "eks-na-ra-pi-da-na"


def test_stage_5_pre_exam_and_exam_cover_all_lessons(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in (1, 2, 3, 4):
        exam(c, child, stage)
    lessons = {x["id"]: x["items"] for x in STAGES[4]["lessons"]}
    assert practice(c, child, {"mem-ba-ca": "ragu"}, 5, "sisipan").status_code == 422  # isi awalan
    assert practice(c, child, {"te-lun-juk": "belum"}, 5, "sisipan").status_code == 201
    practice(c, child, {"me-ma-suk-kan": "ragu"}, 5, "konfiks")
    assert {r["text"] for r in pre_exam(c, child, 5)} == {"te-lun-juk", "me-ma-suk-kan"}
    assert c.get(f"/api/children/{child}/stages/5/exam").status_code == 409
    pass_pre_exam(c, child, 5)
    items = c.get(f"/api/children/{child}/stages/5/exam").json()["items"]
    assert len(items) == 15 and all(any(i in x for x in lessons.values()) for i in items)
    assert all(set(items) & set(x) for x in lessons.values())  # keempat bagian terwakili


def test_stage_5_warm_up_previews_the_lesson(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    url = f"/api/children/{child}/warm-up"
    assert c.get(url, params={"stage": 5, "lesson": "awalan"}).status_code == 409  # tahap 5 belum terbuka
    for stage in (1, 2, 3, 4):
        exam(c, child, stage)
    lessons = {x["id"]: x for x in STAGES[4]["lessons"]}
    for lesson in lessons:
        cards = c.get(url, params={"stage": 5, "lesson": lesson}).json()["items"]
        example, *rest = cards
        parts = lessons[lesson]["parts"]
        assert parts[example["word"]] == {"base": example["text"], "affix": example["affix"]}
        assert len(rest) == 4 and all("word" not in x for x in rest)
        assert all({"base": x["text"], "affix": x["affix"]} in parts.values() for x in rest)
        assert len({x["text"] for x in cards}) == len(cards)  # kata dasarnya berbeda-beda
    practice(c, child, {"te-lun-juk": "belum"}, 5, "sisipan")
    for _ in range(5):
        cards = c.get(url, params={"stage": 5, "lesson": "pra-ujian"}).json()["items"]
        assert cards[0]["word"] == "te-lun-juk"  # satu-satunya isi pra ujian
        assert len(cards) == 1
        rest = c.get(url, params={"stage": 5, "lesson": "sisipan"}).json()["items"]
        assert rest[0].get("word") != "te-lun-juk" and rest[1]["text"] == "tun-juk"  # yang sulit tidak jadi contoh
    assert c.get(url, params={"stage": 5, "lesson": "tidak-ada"}).status_code == 404
    assert all(isinstance(i, str) for i in c.get(url, params={"stage": 3, "lesson": "kembar"}).json()["items"])


def test_stage_4_is_everyday_three_syllable_words():
    from app.reading_bank import VOWELS, is_open_three_syllable

    stage = STAGES[3]
    items = stage_items(stage)
    assert all(is_open_three_syllable(t) for t in items)
    assert {"ke-pa-la", "se-pa-tu", "i-bu-ku", "go-ri-la", "u-da-ra"} <= set(items)
    assert {x["section"] for x in stage["lessons"]} == {f"Suku pertama bervokal {v}" for v in VOWELS}
    for lesson in stage["lessons"]:
        vowel = lesson["section"][-1]
        assert all(next(c for c in t if c in VOWELS) == vowel for t in lesson["items"])
        assert 4 <= len(lesson["items"]) <= 11


def test_stages_shifted_for_three_syllables(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for stage in (1, 2, 3):
        exam(c, child, stage)
    lesson = STAGES[3]["lessons"][0]
    assert practice(c, child, dict.fromkeys(lesson["items"], "ragu"), 4, lesson["id"]).status_code == 201
    assert practice(c, child, {"mem-ba-ca": "ragu"}, 5, "awalan").status_code == 409  # tahap 5 masih terkunci
    exam(c, child, 4)
    assert practice(c, child, {"mem-ba-ca": "ragu"}, 5, "awalan").status_code == 201
    assert [s["number"] for s in STAGES] == list(range(1, 9))
