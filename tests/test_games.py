from app.games import CHAPTERS, GAMES, LEVELS, MAZE_LEVELS, PATTERN_LEVELS, MISSING_LEVELS, WORD_LEVELS, maze, par, pattern_questions, play, stars, to_type, type_word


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
    assert [g["id"] for g in games] == ["pola", "labirin", "kelinci", "ketik", "hilang"]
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


def test_typing_words_are_simple():
    assert len(WORD_LEVELS) == 14 and all(len(level) == 4 for level in WORD_LEVELS)
    words = [w for level in WORD_LEVELS for _, w in level]
    assert len(set(words)) == len(words) and all(w.isalpha() and w.islower() for w in words)
    lengths = [max(len(w) for _, w in level) for level in WORD_LEVELS]
    assert lengths == sorted(lengths)  # makin panjang


def test_type_word_follows_the_rules():
    assert type_word("kue", "kue") == {"ok": True, "keys": 3, "mistakes": 0}
    assert type_word("kue", "kxuue") == {"ok": True, "keys": 5, "mistakes": 2}  # huruf salah tidak mengisi kotak
    assert type_word("kue", "ku")["ok"] is False
    assert type_word("kue", "kuex")["ok"] is False  # tidak ada tombol sesudah kata selesai


def test_typing_results(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    game = c.get(url(child)).json()["games"][3]
    assert game["id"] == "ketik" and game["chapters"][0]["levels"][0]["words"][0] == ["🔥", "api", "___"]
    save = lambda level, answers: c.post(
        url(child, "/ketik/results"), json={"level": level, "answers": answers, "duration_ms": 20000, "first_ms": 1500}
    )
    right = ["api", "bus", "kue", "teh"]
    assert save(1, right[:3]).status_code == 422
    assert save(1, ["ap", *right[1:]]).status_code == 422
    assert save(2, right).status_code == 409
    saved = save(1, ["aopi", "bus", "kxyue", "teh"]).json()
    assert saved == {"stars": 1, "best": 1, "next_level": 2, "unlocked": 2, "steps": 15, "par": 12, "mistakes": 3}
    assert save(1, ["API", *right[1:]]).json()["stars"] == 3  # huruf besar sama dengan huruf kecil
    rows = c.get(url(child, "/results?game=ketik")).json()
    assert [(r["steps"], r["par"], r["mistakes"]) for r in rows] == [(12, 12, 0), (15, 12, 3)]


def test_missing_letters_get_harder():
    assert len(MISSING_LEVELS) == 13 and all(len(level) == 4 for level in MISSING_LEVELS)
    words = [w for level in MISSING_LEVELS for _, w, _ in level]
    assert len(set(words)) == len(words) and all(w.isalpha() and w.islower() for w in words)
    for level in MISSING_LEVELS:
        for _, word, shown in level:
            assert len(shown) == len(word) and shown[0] == word[0] and "_" in shown  # huruf pertama selalu tampil
            assert all(m in ("_", ch) for m, ch in zip(shown, word))
    hidden = [sum(s.count("_") for _, _, s in level) for level in MISSING_LEVELS]
    assert hidden[0] == 4 and hidden[-1] == 4 * 7 and hidden == sorted(hidden)  # makin banyak yang hilang
    assert to_type("kasur", "k__ur") == "as"


def test_missing_results(make_parent):
    c = make_parent("ayah")
    child = add_child(c)
    game = c.get(url(child)).json()["games"][4]
    assert game["id"] == "hilang" and game["chapters"][0]["levels"][0]["words"] == [list(x) for x in MISSING_LEVELS[0]]
    right = [to_type(w, s) for _, w, s in MISSING_LEVELS[0]]  # satu huruf tiap kata
    save = lambda answers: c.post(
        url(child, "/hilang/results"), json={"level": 1, "answers": answers, "duration_ms": 9000, "first_ms": 1200}
    )
    assert save(["x", *right[1:]]).status_code == 422
    saved = save(["q" + right[0], *right[1:]]).json()
    assert (saved["stars"], saved["steps"], saved["par"], saved["mistakes"]) == (2, 5, 4, 1)
