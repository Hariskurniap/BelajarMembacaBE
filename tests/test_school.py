import pytest

from app.school import GRADES, QUESTION_COUNT, UNIT_COUNT, band, build_question, pick, semester_score, semester_units

ALL_UNITS = [(g, s, n) for g, subjects in GRADES.items() for s, units in subjects.items() for n in range(1, len(units) + 1)]


def add_child(client):
    return client.post("/api/children", json={"name": "Budi"}).json()["id"]


def url(child, path=""):
    return f"/api/children/{child}/school{path}"


def questions(client, child, kind, number, grade=1, subject="matematika"):
    res = client.get(url(child, f"/{grade}/{subject}/{kind}/{number}/questions"))
    return res.json()["items"] if res.status_code == 200 else res.status_code


def save(client, child, items, kind, number, wrong=0, grade=1, subject="matematika", repeat=False):
    """Jawab semua soal; `wrong` soal pertama dijawab salah, lalu dibetulkan bila `repeat`."""
    answers = [
        {"id": q["id"], "answer": next(o for o in q["options"] if (o == q["answer"]) == (i >= wrong)), "duration_ms": 900}
        for i, q in enumerate(items)
    ]
    if repeat:
        answers += [{"id": q["id"], "answer": q["answer"], "duration_ms": 900} for q in items[:wrong]]
    body = {"grade": grade, "subject": subject, "kind": kind, "number": number, "items": answers}
    return client.post(url(child, "/attempts"), json=body)


def finish(client, child, kind, number, **options):
    place = {k: v for k, v in options.items() if k in ("grade", "subject")}
    return save(client, child, questions(client, child, kind, number, **place), kind, number, **options).json()


def progress(client, child, grade=1, subject="matematika"):
    return client.get(url(child, f"/{grade}/{subject}")).json()


def test_all_units_from_the_framework_exist():
    assert UNIT_COUNT == len(ALL_UNITS) == 45
    assert [len(units) for subjects in GRADES.values() for units in subjects.values()] == [8, 8, 8, 8, 5, 8]


@pytest.mark.parametrize("grade,subject,number", ALL_UNITS)
def test_every_unit_has_valid_questions(grade, subject, number):
    unit = GRADES[grade][subject][number - 1]
    assert unit.title and unit.goal and unit.intro and unit.tip and len(unit.skills) >= 2
    for skill in unit.skills:
        for row in getattr(skill.make, "rows", []):
            assert len(row) == 4 and len(set(row[1:])) == 3, row
    for skill in range(len(unit.skills)):
        for seed in range(300):
            q = build_question(grade, subject, f"{number}.{skill}.{seed}")
            assert len(q["options"]) == len(set(q["options"])) == 3, q
            assert q["answer"] in q["options"] and q["prompt"], q
            assert q == build_question(grade, subject, q["id"])
    for count in (QUESTION_COUNT["latihan"], QUESTION_COUNT["tes"]):
        for _ in range(10):
            picked = pick(grade, subject, [number], count)
            assert len({(q["prompt"], q["picture"]) for q in picked}) == len(picked) == count
            assert {q["skill"] for q in picked} == set(range(len(unit.skills))) or count < len(unit.skills)


def test_curriculum_covers_every_unit(make_parent):
    data = make_parent("ayah").get("/api/school/curriculum").json()
    assert data["name"] == "Kurikulum Merdeka" and len(data["rules"]) == 3
    assert [g["phase"] for g in data["grades"]] == ["A", "A", "B"]
    for grade in data["grades"]:
        for subject in grade["subjects"]:
            assert [u["title"] for u in subject["units"]] == [u.title for u in GRADES[grade["grade"]][subject["id"]]]
            official = {o["element"] for o in subject["outcomes"]}
            assert all(u["elements"] and set(u["elements"]) <= official for u in subject["units"])
            assert subject["book"]["url"].startswith("https://buku.kemendikdasmen.go.id/")


def test_arithmetic_answers_are_right():
    for grade, number in ((1, 2), (1, 3), (1, 6), (2, 2), (3, 1), (3, 2)):
        for skill in range(len(GRADES[grade]["matematika"][number - 1].skills)):
            for seed in range(200):
                q = build_question(grade, "matematika", f"{number}.{skill}.{seed}")
                if "=" in q["prompt"]:
                    left, right = q["prompt"].replace("…", q["answer"]).split("=")
                    left = left.replace("−", "-").replace("×", "*").replace(":", "/")
                    assert eval(left) == int(right), q


def test_scoring_rules():
    assert [band(n) for n in (100, 85, 84, 70, 69, 50, 49, 0, None)] == [
        "mahir", "mahir", "cakap", "cakap", "berkembang", "berkembang", "bimbingan", "bimbingan", None,
    ]
    assert semester_score([90, 80, 70, 80], 90) == 83  # contoh di dokumen
    assert semester_score([90, None], 90) is None and semester_score([90, 80], None) is None
    five = GRADES[3]["matematika"]
    assert list(semester_units(five, 1)) == [1, 2, 3] and list(semester_units(five, 2)) == [4, 5]


def test_unit_flow(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert questions(c, child, "tes", 1) == 409  # latihan dulu
    assert questions(c, child, "latihan", 2) == 409  # unit 1 dulu
    items = questions(c, child, "latihan", 1)
    assert len(items) == 5
    assert not save(c, child, items, "latihan", 1, wrong=2).json()["can_test"]  # yang salah belum dibetulkan
    saved = save(c, child, items, "latihan", 1, wrong=2, repeat=True).json()
    assert saved["attempt"]["passed"] and saved["attempt"]["score"] == 60 and saved["can_test"] and saved["weak"]

    failed = finish(c, child, "tes", 1, wrong=4)
    assert failed["attempt"]["score"] == 60 and not failed["attempt"]["passed"]
    assert failed["band"] == "berkembang" and failed["next_unit"] is None and not failed["can_test"]
    assert questions(c, child, "tes", 1) == 409  # ulang bagian yang lemah
    finish(c, child, "latihan", 1)
    passed = finish(c, child, "tes", 1, wrong=3)
    assert passed["attempt"]["score"] == 70 and passed["attempt"]["passed"] and passed["next_unit"] == 2
    finish(c, child, "tes", 1, wrong=9)  # nilai terbaik yang dipakai
    unit = progress(c, child)["units"][0]
    assert (unit["status"], unit["score"], unit["band"], unit["test_count"]) == ("lulus", 70, "cakap", 3)
    assert progress(c, child)["units"][1]["status"] == "terbuka"
    assert progress(c, child, 1, "bahasa")["units"][0]["practice_count"] == 0


def test_semester_score(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    place = {"grade": 3, "subject": "matematika"}
    for unit, wrong in ((1, 1), (2, 2), (3, 3)):
        assert questions(c, child, "semester", 1, **place) == 409
        finish(c, child, "latihan", unit, **place)
        saved = finish(c, child, "tes", unit, wrong=wrong, **place)
        assert saved["open_semester"] == (1 if unit == 3 else None)
    items = questions(c, child, "semester", 1, **place)
    assert len(items) == 20 and {q["unit"] for q in items} == {1, 2, 3}
    assert save(c, child, items, "semester", 1, wrong=2, **place).json()["attempt"]["score"] == 90
    semester = progress(c, child, 3)["semesters"][0]
    assert (semester["test_score"], semester["score"], semester["band"]) == (90, 83, "cakap")
    assert progress(c, child, 3)["semesters"][1]["score"] is None


def test_progress_shows_weak_skills_and_mistakes(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    items = [build_question(1, "bahasa", f"1.0.{seed}") for seed in range(4)] + [build_question(1, "bahasa", "1.1.0")]
    save(c, child, items, "latihan", 1, wrong=3, subject="bahasa")
    report = progress(c, child, 1, "bahasa")
    assert [(s["right"], s["total"], s["weak"]) for s in report["units"][0]["skills"]] == [(1, 4, True), (1, 1, False)]
    assert [m["prompt"] for m in report["mistakes"]] == [q["prompt"] for q in reversed(items[:3])]
    assert all(m["answer"] != m["right_answer"] for m in report["mistakes"])
    page = c.get(url(child, "/attempts?grade=1&subject=bahasa")).json()
    assert len(page) == 1 and len(page[0]["items"]) == 5
    assert c.get(url(child, "/attempts?grade=2&subject=bahasa")).json() == []


def test_overview_and_child_summary(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    finish(c, child, "latihan", 1)
    finish(c, child, "tes", 1)
    finish(c, child, "tes", 1)
    grades = c.get(url(child)).json()["grades"]
    assert [g["grade"] for g in grades] == [1, 2, 3]
    assert [(s["id"], s["passed"], s["total"]) for s in grades[0]["subjects"]] == [("matematika", 1, 8), ("bahasa", 0, 8)]
    summary = c.get("/api/children").json()[0]
    assert (summary["school_passed"], summary["school_total"]) == (1, 45) and summary["last_activity"]


def test_rejects_bad_requests(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    assert questions(c, child, "latihan", 1, 4) == questions(c, child, "latihan", 1, 1, "ipa") == 404
    assert questions(c, child, "latihan", 99) == questions(c, child, "semester", 3) == 404
    good = questions(c, child, "latihan", 1)
    for change in ({"id": "2.0.1"}, {"id": "1.9.1"}, {"id": "x"}, {"answer": "ngawur"}):
        body = {"id": good[0]["id"], "answer": good[0]["answer"], "duration_ms": 1, **change}
        data = {"grade": 1, "subject": "matematika", "kind": "latihan", "number": 1, "items": [body]}
        assert c.post(url(child, "/attempts"), json=data).status_code == 422
    finish(c, child, "latihan", 1)
    assert save(c, child, good, "tes", 1).status_code == 422  # kurang dari 10 soal
    other = make_parent("ibu")
    assert other.get(url(child)).status_code == other.get(url(child, "/1/bahasa")).status_code == 404
    assert save(other, child, good, "latihan", 1).status_code == 404
