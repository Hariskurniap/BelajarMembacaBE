from app.arithmetic import (
    DEFAULT_TIME_LIMITS,
    FORMS,
    SESSION_SIZE,
    TOPICS,
    Answers,
    answer_of,
    completes_stage,
    make_options,
    solve,
    stage_facts,
)


def add_child(client):
    return client.post("/api/children", json={"name": "Budi"}).json()["id"]


def url(child, path=""):
    return f"/api/children/{child}/arithmetic{path}"


def first_section(topic, stage):
    """Bagian pertama tahap ini, atau 0 bila tahapnya tidak dibagi."""
    stages = TOPICS.get(topic, {"stages": []})["stages"]
    return 1 if stage <= len(stages) and stages[stage - 1]["sections"] else 0


def all_units(topic):
    return [(s["number"], u["number"]) for s in TOPICS[topic]["stages"] for u in s["sections"] or [{"number": 0}]]


def questions(client, child, topic="penjumlahan", stage=1, kind="latihan", section=None):
    section = first_section(topic, stage) if section is None else section
    res = client.get(url(child, f"/{topic}/{stage}/questions?kind={kind}&section={section}"))
    return res.json()["items"] if res.status_code == 200 else res.status_code


def save(client, child, pairs, topic="penjumlahan", stage=1, kind="latihan", section=None):
    """`pairs` berisi (a, b, jawaban) atau (a, b, jawaban, bentuk)."""
    section = first_section(topic, stage) if section is None else section
    items = [{"a": a, "b": b, "answer": n, "duration_ms": 900, "form": (*form, "hasil")[0]} for a, b, n, *form in pairs]
    body = {"topic": topic, "stage": stage, "section": section, "kind": kind, "items": items}
    return client.post(url(child, "/attempts"), json=body)


def right(topic, items):
    return [(i["a"], i["b"], answer_of(topic, i["a"], i["b"], i["form"]), i["form"]) for i in items]


def finish(client, child, topic, stage, kind, section=None):
    items = questions(client, child, topic, stage, kind, section)
    return save(client, child, right(topic, items), topic, stage, kind, section)


def pass_until(client, child, topic, stage, section):
    """Lulus latihan dan ujian semua tahap dan bagian sebelum (stage, section)."""
    for unit in all_units(topic)[: all_units(topic).index((stage, section))]:
        finish(client, child, topic, *unit[:1], "latihan", unit[1])
        finish(client, child, topic, *unit[:1], "ujian", unit[1])


def progress(client, child, topic="penjumlahan"):
    return next(t for t in client.get(url(child)).json()["topics"] if t["id"] == topic)


def part(topic_progress, stage=1, section=1):
    """Progres satu bagian, atau satu tahap bila tidak dibagi."""
    s = topic_progress["stages"][stage - 1]
    return s["sections"][section - 1] if s["sections"] else s


def test_content_is_valid():
    for topic, content in TOPICS.items():
        seen = set()
        for number, stage in enumerate(content["stages"], 1):
            assert stage["number"] == number and str(number) in DEFAULT_TIME_LIMITS
            facts = stage_facts(topic, stage)
            assert len(facts) == len(set(facts)) >= SESSION_SIZE and not seen & set(facts)
            seen |= set(facts)
            forms = {f for s in stage["sections"] or [stage] for f in s["forms"]}
            for a, b in facts:
                assert 1 <= a and (b == 0 if topic == "angka" else 1 <= b)
                assert 1 <= solve(topic, a, b) <= stage["high"] <= 100
                for form in forms:
                    options = make_options(topic, stage, (a, b), form)
                    assert len(set(options)) == len(options) == stage["options"]
                    assert answer_of(topic, a, b, form) in options
                    assert all(0 <= n <= (100 if topic == "angka" else stage["high"]) for n in options)


def test_first_stages_stay_within_ten():
    for topic in ("penjumlahan", "pengurangan"):
        for stage in TOPICS[topic]["stages"][:2]:
            assert stage["high"] <= 10 and stage["options"] == 2


def test_addition_has_varied_stages():
    stages = TOPICS["penjumlahan"]["stages"]
    assert len(stages) == 8
    assert all(10 in pair for pair in stage_facts("penjumlahan", stages[2]))  # sepuluh ditambah satuan
    assert all(a < 10 and b < 10 and a + b > 10 for a, b in stage_facts("penjumlahan", stages[3]))
    assert all(a % 10 == b % 10 == 0 for a, b in stage_facts("penjumlahan", stages[4]))
    assert all(a % 10 + b % 10 >= 10 for a, b in stage_facts("penjumlahan", stages[7]))  # menyimpan
    assert all(a % 10 + b % 10 < 10 for s in stages[5:7] for a, b in stage_facts("penjumlahan", s))


def test_stages_unlock_one_by_one(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    for topic in TOPICS:
        assert questions(c, child, topic, 2) == 409
        assert questions(c, child, topic, 1, "ujian") == 409  # latihan dulu
        units = all_units(topic)
        for index, (stage, section) in enumerate(units):
            saved = finish(c, child, topic, stage, "latihan", section).json()
            assert saved["attempt"]["passed"] and saved["can_exam"] and saved["next"] is None
            if index + 1 < len(units):
                assert questions(c, child, topic, *units[index + 1][:1], section=units[index + 1][1]) == 409
            saved = finish(c, child, topic, stage, "ujian", section).json()
            assert saved["attempt"]["score"] == 100 and saved["attempt"]["passed"]
            following = units[index + 1] if index + 1 < len(units) else None
            assert saved["next"] == (following and {"stage": following[0], "section": following[1]})
            assert saved["next_stage"] == (following[0] if following and following[0] != stage else None)
        assert all(s["status"] == "lulus" for s in progress(c, child, topic)["stages"])
    summary = c.get("/api/children").json()[0]
    assert summary["arithmetic_passed"] == summary["arithmetic_total"] == 13
    assert summary["last_activity"] and summary["passed_count"] == 0  # membaca tidak terpengaruh


def test_first_stage_is_split_into_sections(make_parent):
    sections = TOPICS["penjumlahan"]["stages"][0]["sections"]
    assert [s["forms"] for s in sections] == [("hasil",), ("gambar",), ("cerita",), ("kanan", "kiri"), ("bersusun",)]
    assert completes_stage("penjumlahan", 1, 5) and completes_stage("penjumlahan", 1, 0)  # 0: sebelum dibagi
    assert not completes_stage("penjumlahan", 1, 4)
    assert not completes_stage("penjumlahan", 1, 1) and completes_stage("penjumlahan", 2, 0)
    assert completes_stage("pengurangan", 1, 0)
    c = make_parent("ayah")
    child = add_child(c)
    finish(c, child, "penjumlahan", 1, "latihan", 1)
    finish(c, child, "penjumlahan", 1, "ujian", 1)
    stage = progress(c, child)["stages"][0]
    assert [s["status"] for s in stage["sections"]] == ["lulus", "terbuka", "terkunci", "terkunci", "terkunci"]
    assert stage["status"] == "terbuka" and progress(c, child)["stages"][1]["status"] == "terkunci"
    assert c.get("/api/children").json()[0]["arithmetic_passed"] == 0  # tahapnya belum lulus
    # Bagian baru dikuasai sendiri: soal yang sama, bentuk berbeda.
    assert (stage["sections"][1]["mastered"], stage["sections"][1]["total"]) == (0, 10)
    assert {q["form"] for q in questions(c, child, section=2)} == {"gambar"}
    res = c.get(url(child, "/penjumlahan/1/questions?kind=latihan&section=3")).status_code
    assert res == 409
    pass_until(c, child, "penjumlahan", 1, 3)
    res = c.get(url(child, "/penjumlahan/1/questions?kind=latihan&section=3")).json()
    assert res["slow_ms"] == 20_000 and res["title"] == "Penjumlahan tahap 1 bagian 3: Soal cerita"


def test_one_mistake_fails_the_exam(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    finish(c, child, "penjumlahan", 1, "latihan")
    pairs = right("penjumlahan", questions(c, child, kind="ujian"))
    a, b, n, form = pairs[0]
    saved = save(c, child, [(a, b, n + 1, form), *pairs[1:]], kind="ujian").json()
    assert saved["attempt"]["score"] == 90 and not saved["attempt"]["passed"] and not saved["can_exam"]
    stage = part(progress(c, child))
    assert stage["unfinished"] == [{"a": a, "b": b, "answer": n + 1, "duration_ms": 900, "form": form}] and stage["status"] == "terbuka"
    assert questions(c, child, kind="ujian") == 409
    assert (a, b) in {(i["a"], i["b"]) for i in questions(c, child)}
    assert finish(c, child, "penjumlahan", 1, "latihan").json()["can_exam"]


def test_practice_passes_after_correcting(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    pairs = right("penjumlahan", questions(c, child))
    a, b, n, form = pairs[0]
    wrong = [(a, b, n + 1, form), *pairs[1:]]
    assert not save(c, child, wrong).json()["attempt"]["passed"]
    assert not save(c, child, pairs[1:]).json()["attempt"]["passed"]  # berhenti di tengah
    saved = save(c, child, [*wrong, pairs[0]]).json()["attempt"]
    assert saved["passed"] and saved["score"] == 90 and len(saved["items"]) == 11


def test_mistakes_and_patterns(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    save(c, child, [(2, 3, 4), (2, 3, 1), (2, 3, 5), (1, 1, 2), (1, 2, 5)])
    topic = progress(c, child)
    assert topic["mistakes"] == [
        {"a": 2, "b": 3, "wrong": 2, "tries": 3, "answers": [1, 4]},
        {"a": 1, "b": 2, "wrong": 1, "tries": 1, "answers": [5]},
    ]
    assert topic["patterns"] == {"meleset_satu": 1, "tanda_tertukar": 1, "meleset_jauh": 1}
    stage = part(topic)
    assert (stage["mastered"], stage["untried"], stage["total"]) == (2, 7, 10)
    assert progress(c, child, "pengurangan")["mistakes"] == []
    save(c, child, [(2, 3, 5)] * 5 + [(1, 2, 3)] * 5)  # sudah benar berkali-kali
    assert progress(c, child)["mistakes"] == []


def test_questions_prefer_mistakes():
    stage = TOPICS["penjumlahan"]["stages"][1]
    answers = Answers("penjumlahan", DEFAULT_TIME_LIMITS, [(5, 5, 9, 1), (4, 4, 7, 1), (4, 4, 8, 1), (3, 3, 6, 15001)])
    for kind in ("latihan", "ujian"):
        for _ in range(20):
            picked = [(q["a"], q["b"]) for q in answers.pick(stage, kind)]
            assert {(5, 5), (4, 4), (3, 3)} <= set(picked) and len(set(picked)) == SESSION_SIZE


def test_rejects_bad_attempts(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert save(c, child, [(9, 9, 18)]).status_code == 422
    assert save(c, child, [(1, 1, -1)]).status_code == 422
    assert save(c, child, []).status_code == 422
    assert save(c, child, [(1, 1, 2)], topic="perkalian").status_code == 404
    assert save(c, child, [(1, 1, 2)], stage=9).status_code == 404
    assert save(c, child, [(3, 3, 6)], stage=2).status_code == 409
    assert save(c, child, [(1, 1, 2)], section=0).status_code == 404  # tahap 1 sudah dibagi
    assert save(c, child, [(1, 1, 2)], section=9).status_code == 404
    assert save(c, child, [(1, 1, 2)], section=2).status_code == 409
    finish(c, child, "penjumlahan", 1, "latihan")
    assert save(c, child, [(1, 1, 2)], kind="ujian").status_code == 422


def test_history_and_privacy(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    finish(c, child, "penjumlahan", 1, "latihan")
    finish(c, child, "pengurangan", 1, "latihan")
    page = c.get(url(child, "/attempts?limit=1")).json()
    assert [a["topic"] for a in page] == ["pengurangan"]
    assert [a["topic"] for a in c.get(url(child, f"/attempts?before={page[0]['id']}")).json()] == ["penjumlahan"]
    assert len(c.get(url(child, "/attempts?topic=penjumlahan")).json()) == 1
    other = make_parent("ibu")
    assert other.get(url(child)).status_code == other.get(url(child, "/attempts")).status_code == 404
    assert save(other, child, [(1, 1, 2)]).status_code == 404
    assert c.delete(f"/api/children/{child}").status_code == 204


def test_slow_answers_must_be_repeated(make_parent):
    c = make_parent("ayah")
    child = add_child(c)

    def save_timed(timed, kind="latihan"):
        items = [{"a": a, "b": b, "answer": a + b, "duration_ms": ms} for a, b, ms in timed]
        body = {"topic": "penjumlahan", "stage": 1, "section": 1, "kind": kind, "items": items}
        return c.post(url(child, "/attempts"), json=body).json()

    res = c.get(url(child, "/penjumlahan/1/questions?kind=latihan&section=1")).json()
    assert res["slow_ms"] == 10_000
    (a, b), *rest = [(i["a"], i["b"]) for i in res["items"]]
    rest = [(x, y, 1000) for x, y in rest]
    assert save_timed([(a, b, 10_000), *rest])["attempt"]["passed"]  # tepat di batas
    saved = save_timed([(a, b, 10_001), *rest])
    assert saved["attempt"]["score"] == 100 and not saved["attempt"]["passed"] and not saved["can_exam"]
    assert questions(c, child, kind="ujian") == 409
    stage = part(progress(c, child))
    assert stage["unfinished"] == [{"a": a, "b": b, "answer": a + b, "duration_ms": 10_001, "form": "hasil"}]
    assert stage["slowest"][0] == {"a": a, "b": b, "average_ms": 10_000, "last_ms": 10_001, "longest_ms": 10_001}
    assert progress(c, child)["mistakes"] == []  # lama bukan salah hitung
    assert save_timed([(a, b, 10_001), *rest, (a, b, 1000)])["can_exam"]

    saved = save_timed([(a, b, 60_000), *rest], "ujian")  # waktu tidak menggagalkan ujian
    assert saved["attempt"]["passed"] and saved["next"] == {"stage": 1, "section": 2} and not saved["can_exam"]


def test_parent_sets_time_limits(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    finish(c, child, "pengurangan", 1, "latihan")  # 0,9 detik per soal
    path = f"/api/children/{child}"
    limits = {**DEFAULT_TIME_LIMITS, "1": 20, "2": 30}
    assert c.patch(path, json={"arithmetic_time_limits": limits}).json()["arithmetic_time_limits"] == limits
    assert [s["slow_ms"] for s in progress(c, child, "pengurangan")["stages"]] == [20_000, 30_000]
    full = DEFAULT_TIME_LIMITS
    for bad in ({"1": 5}, {**full, "1": 0}, {**full, "9": 5}, {**full, "1": "5"}, {**full, "1": 301}):
        assert c.patch(path, json={"arithmetic_time_limits": bad}).status_code == 422
    saved = c.patch(path, json={"arithmetic_time_limits": None}).json()
    assert saved["arithmetic_time_limits"] == DEFAULT_TIME_LIMITS


def test_every_addition_stage_has_the_same_sections():
    expected = [("hasil",), ("gambar",), ("cerita",), ("kanan", "kiri"), ("bersusun",)]
    for stage in TOPICS["penjumlahan"]["stages"]:
        assert [s["forms"] for s in stage["sections"]] == expected
    assert all(not s["sections"] for s in TOPICS["pengurangan"]["stages"])
    assert [answer_of("penjumlahan", 3, 2, f) for f in FORMS] == [5, 5, 2, 3, 5, 5, 5]
    assert answer_of("penjumlahan", 43, 21, "bersusun") == 64


def test_mixed_forms_are_spread_evenly():
    stage = {**TOPICS["penjumlahan"]["stages"][1], "forms": FORMS}
    picked = Answers("penjumlahan", DEFAULT_TIME_LIMITS, []).pick(stage, "latihan")
    assert {q["form"] for q in picked} == set(FORMS)  # 10 soal, 7 bentuk: semuanya muncul
    assert all(answer_of("penjumlahan", q["a"], q["b"], q["form"]) in q["options"] for q in picked)


def test_missing_number_answers(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    pass_until(c, child, "penjumlahan", 1, 4)
    items = questions(c, child, section=4)
    assert {q["form"] for q in items} == {"kanan", "kiri"}
    a, b = items[0]["a"], items[0]["b"]
    rest = right("penjumlahan", items[1:])
    # 3 + ? = 5 dijawab 5 (menyalin hasilnya): salah, dan dicatat sebagai 3 + 2 = 8.
    saved = save(c, child, [(a, b, a + b, "kanan"), *rest], section=4).json()
    assert saved["attempt"]["score"] == 90 and saved["attempt"]["items"][0]["form"] == "kanan"
    mistake = progress(c, child)["mistakes"][0]
    assert (mistake["a"], mistake["b"], mistake["answers"]) == (a, b, [2 * a + b])
    unfinished = part(progress(c, child), 1, 4)["unfinished"]
    assert unfinished == [{"a": a, "b": b, "answer": a + b, "duration_ms": 900, "form": "kanan"}]
    assert progress(c, child)["stages"][0]["unfinished"] == [{**unfinished[0], "section": 4}]
    assert save(c, child, [(a, b, a, "kiri")], section=4).json()["attempt"]["score"] == 100  # ? + b = a + b
    assert part(progress(c, child), 1, 4)["unfinished"] == []


def test_forms_must_belong_to_the_section(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    items = right("pengurangan", questions(c, child, "pengurangan"))
    a, b, n, _ = items[0]
    assert save(c, child, [(a, b, b, "kanan"), *items[1:]], "pengurangan").status_code == 422
    items = right("penjumlahan", questions(c, child))
    assert save(c, child, [(*items[0][:3], "cerita"), *items[1:]]).status_code == 422


def test_number_recognition(make_parent):
    stages = TOPICS["angka"]["stages"]
    assert list(TOPICS)[0] == "angka"  # muncul paling depan
    assert [stage_facts("angka", s)[0] for s in stages] == [(1, 0), (11, 0), (21, 0)]
    assert all([u["forms"] for u in s["sections"]] == [("nama",), ("hitung",), ("urutan",)] for s in stages)
    assert make_options("angka", stages[1], (12, 0), "nama").count(12) == 1
    assert any(21 in make_options("angka", stages[1], (12, 0), "nama") for _ in range(50))  # digit terbalik
    c = make_parent("ayah")
    child = add_child(c)
    items = questions(c, child, "angka")
    assert sorted(i["a"] for i in items) == list(range(1, 11)) and {i["form"] for i in items} == {"nama"}
    assert [i["a"] for i in items] != list(range(1, 11)) or [i["a"] for i in questions(c, child, "angka")] != list(range(1, 11))
    saved = save(c, child, [(i["a"], 0, i["a"] + 1, "nama") for i in items], "angka").json()
    assert saved["attempt"]["score"] == 0
    assert progress(c, child, "angka")["patterns"]["meleset_satu"] == 10
