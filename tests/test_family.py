from app.potential import build_potential, chess_score

NO_SYLLABLES = {"strengths": [], "focus": []}


def url(child, path=""):
    return f"/api/children/{child}/family-games{path}"


def race(result="menang", rank=1, puzzles=(("timbangan", 3, 3),), opponent="ortu", players=2):
    return {
        "opponent": opponent, "level": "sedang", "result": result, "rank": rank, "players": players,
        "puzzles": [{"type": t, "right": r, "total": n} for t, r, n in puzzles], "duration_ms": 200000,
    }


def chess(result="menang", captured=10, lost=5, undos=0):
    return {
        "game": "catur", "opponent": "bot", "level": "sedang", "result": result, "rank": 1 if result != "kalah" else 2,
        "players": 2, "puzzles": [], "moves": 30, "captured": captured, "lost": lost, "hints": 0, "undos": undos,
        "duration_ms": 600000, "think_ms": 250000,
    }


def test_results_are_checked_and_listed(make_parent):
    c = make_parent("ayah")
    child = c.post("/api/children", json={"name": "Budi"}).json()["id"]
    assert c.post(url(child, "/balap"), json=race()).status_code == 201
    ular = race("kalah", 2, (("pola", 1, 2), ("angka", 0, 1)), "ayah+ibu", 3)
    assert c.post(url(child, "/ular"), json=ular).status_code == 201
    body = chess()
    del body["game"]
    assert c.post(url(child, "/catur"), json=body).status_code == 201

    assert c.post(url(child, "/catur"), json=race()).status_code == 422  # catur tidak memakai teka-teki
    assert c.post(url(child, "/balap"), json=race(opponent="bot")).status_code == 422
    assert c.post(url(child, "/balap"), json=race("kalah", 1)).status_code == 422  # juara 1 berarti menang
    assert c.post(url(child, "/ular"), json=race("menang", 1, players=2, opponent="ibu") | {"rank": 3}).status_code == 422
    assert c.post(url(child, "/balap"), json=race(puzzles=(("pola", 4, 3),))).status_code == 422
    assert c.post(url(child, "/balap"), json=race("seri", 1)).status_code == 422
    assert c.post(url(child, "/domino"), json=race()).status_code == 404
    parent = chess("seri") | {"opponent": "ortu"}
    assert c.post(url(child, "/catur"), json=parent).status_code == 422  # melawan orang tua tidak punya tingkat
    assert c.post(url(child, "/catur"), json=parent | {"level": "-"}).status_code == 201
    assert c.post(url(child, "/catur"), json=parent | {"level": "-", "opponent": "bot"}).status_code == 422
    assert c.post(url(child, "/balap"), json=race(opponent="ibu")).status_code == 201
    assert c.post(url(child, "/balap"), json=race() | {"level": "-"}).status_code == 422

    rows = c.get(url(child)).json()
    assert [r["game"] for r in rows] == ["balap", "catur", "catur", "ular", "balap"]
    rows = rows[1:]
    assert rows[2]["puzzles"] == [{"type": "pola", "right": 1, "total": 2}, {"type": "angka", "right": 0, "total": 1}]
    assert rows[2]["moves"] is None and rows[1]["think_ms"] == 250000 and rows[0]["result"] == "seri"
    assert [r["game"] for r in c.get(url(child, "?game=balap")).json()] == ["balap", "balap"]
    days = c.get(f"/api/children/{child}/calendar").json()["days"]
    assert sum(d["play_count"] for d in days) == 5

    report = c.get(f"/api/children/{child}/potential").json()
    dims = {d["key"]: d for d in report["logika"]["dimensions"]}
    assert dims["teka_teki"]["evidence"] == 9 and dims["strategi_catur"]["evidence"] == 2
    assert make_parent("ibu").get(url(child)).status_code == 404


def test_family_games_count_toward_logic():
    puzzles = [race(puzzles=(("timbangan", 5, 5), ("beda", 1, 3))) | {"game": "balap"} for _ in range(2)]
    games = [chess("menang", 20, 4), chess("kalah", 6, 18, undos=3), chess("seri", 10, 10)]
    report = build_potential([], NO_SYLLABLES, {}, {}, family=puzzles + games)
    dims = {d["key"]: d for d in report["logika"]["dimensions"]}
    assert dims["teka_teki"]["score"] == 75 and dims["teka_teki"]["evidence"] == 16
    # (1 + 20/24)/2, (0 + 6/24)/2, (0.5 + 0.5)/2
    assert dims["strategi_catur"]["score"] == round(100 * ((1 + 20 / 24) / 2 + (6 / 24) / 2 + 0.5) / 3)
    texts = [s["text"] for s in report["logika"]["strengths"]]
    assert "Teka-teki timbangan (mana yang lebih berat)" in texts
    assert report["logika"]["weaknesses"][0]["text"] == "Teka-teki mencari yang berbeda"
    calm = next(d for d in report["kebiasaan"]["dimensions"] if d["key"] == "berpikir_dulu")
    assert calm["evidence"] == 3  # tiga permainan catur, satu dengan banyak membatalkan


def test_chess_score_rewards_good_trades_even_when_losing():
    assert chess_score(chess("kalah", 15, 5)) == 0.375
    assert chess_score(chess("menang", 0, 0)) == 0.75


def test_ludo_choices_count_toward_logic(make_parent):
    c = make_parent("ayah")
    child = c.post("/api/children", json={"name": "Budi"}).json()["id"]
    body = {"opponent": "ayah+ibu", "level": "-", "result": "kalah", "rank": 2, "players": 3, "moves": 40,
            "captured": 3, "lost": 2, "choices": 12, "good_choices": 9, "duration_ms": 1500000}
    assert c.post(url(child, "/ludo"), json=body | {"level": "mudah"}).status_code == 422
    assert c.post(url(child, "/ludo"), json=body).status_code == 201
    assert c.post(url(child, "/ludo"), json=body | {"good_choices": 13}).status_code == 422
    assert c.post(url(child, "/ludo"), json=body | {"opponent": "bot"}).status_code == 422
    row = c.get(url(child, "?game=ludo")).json()[0]
    assert (row["choices"], row["good_choices"], row["captured"], row["moves"]) == (12, 9, 3, 40)
    report = c.get(f"/api/children/{child}/potential").json()
    dims = {d["key"]: d for d in report["logika"]["dimensions"]}
    assert dims["pilihan_ludo"]["score"] == 75 and dims["pilihan_ludo"]["evidence"] == 12
