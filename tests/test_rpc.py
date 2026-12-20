"""Layanan gRPC di /rpc: hasilnya harus sama dengan API REST yang sudah diuji di tes lain."""

import struct
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.arithmetic import answer_of
from app.games import pattern_questions
from app.server import app
from app.rpc import belajar_pb2 as pb
from app.rpc.convert import from_message, to_message
from app.rpc.service import SERVICE

from tests.test_api import item

PREFIX = "/rpc/belajar.v1.Belajar"


class RpcError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _types(name):
    method = SERVICE.methods_by_name[name]
    return getattr(pb, method.input_type.name), getattr(pb, method.output_type.name)


def rpc(client: TestClient, name: str, /, **fields):
    """Panggilan unary dengan protokol Connect dan pesan biner."""
    request, response = _types(name)
    res = client.post(
        f"{PREFIX}/{name}",
        content=to_message(request, fields).SerializeToString(),
        headers={"content-type": "application/proto"},
    )
    if res.status_code != 200:
        error = res.json()
        raise RpcError(error["code"], error.get("message", ""))
    return from_message(response.FromString(res.content))


def grpc_web(client: TestClient, name: str, /, **fields):
    """Panggilan dengan protokol gRPC-Web, seperti yang dikirim FE."""
    request, response = _types(name)
    payload = to_message(request, fields).SerializeToString()
    res = client.post(
        f"{PREFIX}/{name}",
        content=b"\x00" + struct.pack(">I", len(payload)) + payload,
        headers={"content-type": "application/grpc-web+proto", "x-grpc-web": "1"},
    )
    assert res.status_code == 200
    message, trailers, data = None, {}, res.content
    while data:
        flag, size = data[0], struct.unpack(">I", data[1:5])[0]
        frame, data = data[5 : 5 + size], data[5 + size :]
        if flag & 0x80:
            for line in frame.decode().strip().split("\r\n"):
                key, _, value = line.partition(":")
                trailers[key.strip().lower()] = value.strip()
        else:
            message = response.FromString(frame)
    if trailers.get("grpc-status", "0") != "0":
        raise RpcError(trailers["grpc-status"], trailers.get("grpc-message", ""))
    return from_message(message), res


@pytest.fixture
def client():
    return TestClient(app)


def test_every_rpc_has_a_handler():
    assert len(SERVICE.methods) == 35


def test_login_over_grpc_web(client):
    user, res = grpc_web(client, "Register", email="tes.grpc@contoh.test", password="rahasia123")
    assert user["email"] == "tes.grpc@contoh.test"
    assert "belajar_membaca_sesi=" in res.headers["set-cookie"]
    assert "httponly" in res.headers["set-cookie"].lower()
    assert rpc(client, "Me") == user

    rpc(client, "Logout")
    with pytest.raises(RpcError) as e:
        rpc(client, "Me")
    assert e.value.code == "unauthenticated"

    other = TestClient(app)
    with pytest.raises(RpcError) as e:
        grpc_web(other, "Login", email="tes.grpc@contoh.test", password="salah12345")
    assert e.value.code == "16"  # UNAUTHENTICATED
    assert grpc_web(other, "Login", email="tes.grpc@contoh.test", password="rahasia123")[0] == user


def test_errors_keep_their_messages(client, make_parent):
    with pytest.raises(RpcError) as e:
        rpc(client, "Register", email="bukan-email", password="rahasia123")
    assert (e.value.code, e.value.message) == ("invalid_argument", "Alamat email tidak valid. Contoh: nama@gmail.com")

    with pytest.raises(RpcError) as e:
        rpc(client, "ListChildren")
    assert e.value.code == "unauthenticated"

    owner = make_parent("pemilik_rpc")
    theirs = rpc(owner, "AddChild", name="Sari")["id"]
    rpc(client, "Register", email="tes.lain.rpc@contoh.test", password="rahasia123")
    with pytest.raises(RpcError) as e:
        rpc(client, "GetProgress", child_id=theirs)
    assert (e.value.code, e.value.message) == ("not_found", "Data anak tidak ditemukan.")

    with pytest.raises(RpcError) as e:
        rpc(owner, "GetExam", child_id=theirs, number=2)
    assert e.value.code == "failed_precondition"


def test_update_child_sends_only_given_fields(make_parent):
    c = make_parent("ubah_rpc")
    child = rpc(c, "AddChild", name="Budi", birth_month="2020-05", gender="laki-laki")["id"]
    limits = {"huruf": 9, "suku_kata": 9, "kata": 9, "kalimat": 9}
    saved = rpc(c, "UpdateChild", child_id=child, time_limits=limits, fields=["time_limits"])
    assert saved["time_limits"] == limits
    assert (saved["name"], saved["birth_month"]) == ("Budi", "2020-05")
    # Dikirim tanpa isi = null = kembali ke bawaan.
    reset = rpc(c, "UpdateChild", child_id=child, fields=["time_limits", "birth_month"])
    assert reset["time_limits"] != limits
    assert reset["birth_month"] is None
    assert reset["name"] == "Budi"


def _same(value):
    """Untuk membandingkan RPC dan REST: null sama dengan tidak ada, dan waktu dibandingkan sebagai waktu."""
    if isinstance(value, dict):
        return {str(k): _same(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [_same(v) for v in value]
    if isinstance(value, str) and len(value) > 18 and value[4] == "-" and value[10] == "T":
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    return value


def test_rpc_matches_rest(make_parent):
    c = make_parent("sama_rpc")
    child = rpc(c, "AddChild", name="Budi")["id"]

    # Membaca: latihan dengan pengulangan, lalu dengan tanda tepat.
    saved = rpc(c, "SaveAttempt", child_id=child, stage=1, kind="latihan", lesson="vokal",
                items=[item("a", "ragu", [1], 4000), item("i", "lancar"), item("u", "belum", [0], 9000)])
    assert saved["items"][0]["repeats"] == [1]
    assert saved["items"][1]["checks"] == [500]

    # Aritmatika: satu latihan dijawab benar.
    topic = rpc(c, "GetArithmetic", child_id=child)["topics"][0]
    first = topic["stages"][0]
    section = first["sections"][0]["section"] if first["sections"] else 0
    asked = rpc(c, "GetArithmeticQuestions", child_id=child, topic=topic["id"], number=1, kind="latihan", section=section)
    answers = [{**{k: q[k] for k in ("a", "b", "form")}, "answer": answer_of(topic["id"], q["a"], q["b"], q["form"]),
                "duration_ms": 1500} for q in asked["items"]]
    rpc(c, "SaveArithmeticAttempt", child_id=child, topic=topic["id"], stage=1, section=section, kind="latihan", items=answers)

    # Pelajaran SD: satu latihan, satu jawaban salah.
    questions = rpc(c, "GetSchoolQuestions", child_id=child, grade=1, subject="bahasa", kind="latihan", number=1)["items"]
    school = [{"id": q["id"], "answer": q["answer"], "duration_ms": 2000} for q in questions]
    school[0]["answer"] = next(o for o in questions[0]["options"] if o != questions[0]["answer"])
    rpc(c, "SaveSchoolAttempt", child_id=child, grade=1, subject="bahasa", kind="latihan", number=1, items=school)

    # Permainan pola level 1.
    game = rpc(c, "SaveGameResult", child_id=child, game="pola", level=1,
               answers=[str(q["answer"]) for q in pattern_questions(1)], duration_ms=30000, first_ms=2000)
    assert game["stars"] == 3

    # Permainan bersama: satu catur melawan bot.
    chess = rpc(c, "SaveFamilyGame", child_id=child, result={
        "game": "catur", "opponent": "bot", "level": "mudah", "result": "menang", "rank": 1, "players": 2,
        "moves": 20, "captured": 12, "lost": 3, "hints": 1, "undos": 0, "duration_ms": 300000, "think_ms": 120000})
    assert chess["captured"] == 12 and chess["puzzles"] == []

    base = f"/api/children/{child}"
    pairs = [
        ("Me", {}, "/api/auth/me"),
        ("GetCurriculum", {}, "/api/curriculum"),
        ("GetSchoolCurriculum", {}, "/api/school/curriculum"),
        ("ListChildren", {}, "/api/children"),
        ("GetProgress", {"child_id": child}, f"{base}/progress"),
        ("GetEvaluation", {"child_id": child}, f"{base}/evaluation"),
        ("GetSkillReport", {"child_id": child}, f"{base}/report"),
        ("GetPotential", {"child_id": child}, f"{base}/potential"),
        ("GetReadingTimes", {"child_id": child}, f"{base}/reading-times"),
        ("GetOverlap", {"child_id": child}, f"{base}/overlap"),
        ("ListAttempts", {"child_id": child}, f"{base}/attempts"),
        ("ListAttempts", {"child_id": child, "stage": 1, "limit": 1}, f"{base}/attempts?stage=1&limit=1"),
        ("GetArithmetic", {"child_id": child}, f"{base}/arithmetic"),
        ("ListArithmeticAttempts", {"child_id": child}, f"{base}/arithmetic/attempts"),
        ("GetSchool", {"child_id": child}, f"{base}/school"),
        ("GetSchoolSubject", {"child_id": child, "grade": 1, "subject": "bahasa"}, f"{base}/school/1/bahasa"),
        ("ListSchoolAttempts", {"child_id": child, "grade": 1, "subject": "bahasa"},
         f"{base}/school/attempts?grade=1&subject=bahasa"),
        ("GetGames", {"child_id": child}, f"{base}/games"),
        ("ListGameResults", {"child_id": child, "game": "pola"}, f"{base}/games/results?game=pola"),
        ("ListFamilyGames", {"child_id": child}, f"{base}/family-games"),
        ("GetCalendar", {"child_id": child}, f"{base}/calendar"),
        ("GetCalendar", {"child_id": child, "month": "2026-02"}, f"{base}/calendar?month=2026-02"),
    ]
    # Pemanasan diacak, jadi yang dibandingkan hanya bentuknya.
    warm = rpc(c, "GetWarmUp", child_id=child)["items"]
    assert warm and all(isinstance(x, str) for x in warm)
    assert len(warm) == len(c.get(f"{base}/warm-up").json()["items"])
    for name, fields, path in pairs:
        rest = c.get(path)
        assert rest.status_code == 200, path
        assert _same(rpc(c, name, **fields)) == _same(rest.json()), name


def test_affix_warm_up_mixes_text_and_objects(make_parent):
    from app.curriculum import STAGES

    c = make_parent("imbuhan_rpc")
    child = rpc(c, "AddChild", name="Budi")["id"]
    affix = next(s for s in STAGES if any(lesson.get("parts") for lesson in s["lessons"]))
    # Tahap imbuhan masih terkunci untuk anak baru; isinya tetap bisa diuji lewat konverter.
    lesson = next(lesson for lesson in affix["lessons"] if lesson.get("parts"))
    word = next(iter(lesson["parts"]))
    value = {"items": [{"text": "ba-ca", "affix": "me-", "word": word}, {"text": "tu-lis", "affix": "me-"}]}
    assert from_message(pb.WarmUp.FromString(to_message(pb.WarmUp, value).SerializeToString())) == {
        "items": [{"text": "ba-ca", "affix": "me-", "word": word}, {"text": "tu-lis", "affix": "me-", "word": None}]
    }
    plain = {"items": ["a", "ba"]}
    assert from_message(to_message(pb.WarmUp, plain)) == plain
    with pytest.raises(RpcError) as e:
        rpc(c, "GetWarmUp", child_id=child, stage=affix["number"], lesson=lesson["id"])
    assert e.value.code == "failed_precondition"


def test_oversized_request_is_rejected(client):
    huge = b"\x0a" + b"\xff\xff\xff\x07" + b"x" * 2_000_000  # satu field teks sebesar 2 MB
    res = client.post(f"{PREFIX}/Login", content=huge, headers={"content-type": "application/proto"})
    assert res.status_code != 200
    assert res.json()["code"] == "resource_exhausted"
