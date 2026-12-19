from app.games import CHAPTERS, GAMES, LEVELS, MAZE_LEVELS, PATTERN_LEVELS, maze, par, pattern_questions, play, stars


def add_child(client):
    return client.post("/api/children", json={"name": "Budi"}).json()["id"]


def url(child, path=""):
    return f"/api/children/{child}/games{path}"


def test_every_level_can_be_finished():
    assert len(LEVELS) == 20 and all(len(c["levels"]) == 5 for c in CHAPTERS)
    for number, level in enumerate(LEVELS, 1):
        assert sum(row.count("K") for row in level["grid"]) == 1 and any("W" in row for row in level["grid"])
        assert 1 <= par(number) <= 30


def test_play_follows_the_rules():
    first = LEVELS[0]  # K.W
    assert play(first, ["kanan", "kanan"]) == {"ok": True, "steps": 2, "bumps": 0}
    assert play(first, ["kanan"])["ok"] is False
    assert play(first, ["kiri", "kanan", "kanan"]) == {"ok": True, "steps": 3, "bumps": 1}  # tepi peta: tetap di tempat
    assert play(LEVELS[5], ["kanan", "bawah", "kanan", "kanan", "atas"]) == {"ok": True, "steps": 5, "bumps": 1}  # K#W
    assert play(first, ["kanan", "kanan", "kanan"])["ok"] is False  # tidak ada tekanan sesudah selesai
    assert play(LEVELS[15], ["kanan"] * 4)["ok"]  # K.W.W: semua wortel
    assert [stars(1, n) for n in (2, 3, 4, 5)] == [3, 2, 2, 1]


def test_levels_unlock_and_results_are_checked(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    games = c.get(url(child)).json()["games"]
    assert [g["id"] for g in games] == ["pola", "labirin", "kelinci"]
    game = games[2]
    assert game["unlocked"] == 1 and game["best"] == {} and game["goal"] and len(game["how"]) == 4 and game["benefit"]
    assert game["chapters"][0]["levels"][0] == {**LEVELS[0], "number": 1, "par": 2}

    def save(level, moves, ms=4000, first=1500):
        body = {"level": level, "moves": moves, "duration_ms": ms, "first_ms": first}
        return c.post(url(child, "/kelinci/results"), json=body)

    assert save(2, ["kiri"] * 3).status_code == 409  # belum terbuka
    assert save(1, ["kanan"]).status_code == 422  # belum sampai
    assert save(1, ["lompat"]).status_code == 422
    assert save(99, ["kanan"]).status_code == 404
    saved = save(1, ["kiri", "kanan", "kanan"]).json()
    assert saved == {"stars": 2, "best": 2, "next_level": 2, "unlocked": 2, "steps": 3, "par": 2, "mistakes": 1}
    assert save(1, ["kanan", "kanan"], first=9999).json()["best"] == 3
    game = c.get(url(child)).json()["games"][2]
    assert game["best"] == {"1": 3} and game["unlocked"] == 2
    rows = c.get(url(child, "/results?game=kelinci")).json()
    assert [(r["steps"], r["par"], r["mistakes"], r["first_ms"]) for r in rows] == [(2, 2, 0, 4000), (3, 2, 1, 1500)]
    assert c.get("/api/children").json()[0]["last_activity"]
    other = make_parent("ibu")
    assert other.get(url(child)).status_code == other.get(url(child, "/results")).status_code == 404


def test_pattern_questions_are_fixed_and_fair():
    assert len(PATTERN_LEVELS) == 12
    for number in range(1, 13):
        questions = pattern_questions(number)
        assert questions == pattern_questions(number)  # sama setiap kali, supaya server bisa memeriksa
        assert len({tuple(map(str, q["items"])) for q in questions}) == 4
        for q in questions:
            assert q["items"].count(None) == 1 and q["answer"] in q["options"] and len(set(map(str, q["options"]))) == 3
    first = pattern_questions(1)[0]["items"]
    assert first[0] == first[2] != first[1]  # AB: bergantian


def test_pattern_results(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    game = c.get(url(child)).json()["games"][0]
    assert game["chapters"][0]["levels"][0]["questions"] == pattern_questions(1)
    right = [str(q["answer"]) for q in pattern_questions(1)]
    save = lambda level, answers: c.post(
        url(child, "/pola/results"), json={"level": level, "answers": answers, "duration_ms": 8000, "first_ms": 2000}
    )
    assert save(1, right[:2]).status_code == 422
    assert save(2, right).status_code == 409
    assert save(1, ["x", *right[1:]]).json() == {
        "stars": 2, "best": 2, "next_level": 2, "unlocked": 2, "steps": 4, "par": 4, "mistakes": 1
    }
    assert save(1, right).json()["stars"] == 3
    assert save(1, ["x", "x", *right[2:]]).json()["stars"] == 1
    assert GAMES["pola"]["levels"] is PATTERN_LEVELS


def test_mazes_go_from_easy_to_hard():
    assert len(MAZE_LEVELS) == 20 and MAZE_LEVELS[0]["grid"] == ["K...W"]
    sizes = [len(l["grid"]) * len(l["grid"][0]) for l in MAZE_LEVELS]
    assert sizes == sorted(sizes) and sizes[-1] == 17 * 17
    assert maze(4, 4, seed=7) == maze(4, 4, seed=7)  # sama setiap kali
    for number, level in enumerate(MAZE_LEVELS, 1):
        grid = level["grid"]
        assert grid[0][0] == "K" and grid[-1][-1] == "W" and par(number, "labirin") >= len(grid) + len(grid[0]) - 2
    # Tanpa jalan tambahan: tiap ruang terhubung dengan tepat satu jalan (pohon), jadi banyaknya lorong = ruang - 1.
    grid = maze(5, 5, seed=3)
    openings = sum(ch != "#" for r, row in enumerate(grid) for c, ch in enumerate(row) if r % 2 != c % 2)
    assert openings == 5 * 5 - 1


def test_maze_results(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    body = {"level": 1, "moves": ["bawah", "kanan", "kanan", "kanan", "kanan"], "duration_ms": 3000, "first_ms": 800}
    saved = c.post(url(child, "/labirin/results"), json=body).json()
    assert (saved["steps"], saved["par"], saved["mistakes"], saved["stars"]) == (5, 4, 1, 2)
    assert c.get(url(child, "/results?game=labirin")).json()[0]["game"] == "labirin"
