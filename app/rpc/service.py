"""Layanan gRPC (gRPC-Web dan Connect) yang dipakai FE. Dipasang di /rpc oleh main.py.

Setiap RPC memanggil fungsi endpoint yang sama dengan API REST di main.py, *_api.py: aturan, validasi,
dan query-nya tidak diduplikasi. Yang dikerjakan di sini hanya menerjemahkan pesan, cookie, dan error.
"""

import logging
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from http.cookies import SimpleCookie
from types import SimpleNamespace
from typing import Any

from connectrpc.code import Code
from connectrpc.errors import ConnectError
from connectrpc.request import RequestContext
from fastapi import HTTPException, Response
from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from .. import arithmetic_api, calendar_api, family_api, games_api, main, school_api, security
from ..database import get_db
from ..deps import owned_child
from ..models import Child, LoginSession
from ..schemas import (
    ArithmeticAttemptIn,
    ArithmeticAttemptOut,
    ArithmeticSaved,
    AttemptIn,
    AttemptOut,
    ChildIn,
    ChildPatch,
    FamilyGameIn,
    GameResultIn,
    LoginIn,
    RegisterIn,
    SchoolAttemptIn,
    SchoolAttemptOut,
    SchoolSaved,
    UserOut,
)
from . import belajar_pb2
from .belajar_connect import BelajarASGIApplication
from .convert import from_message, to_message

log = logging.getLogger(__name__)

# Status HTTP dari aturan yang sudah ada -> kode gRPC. FE memetakannya balik (FE/src/rpc.js).
CODES = {
    400: Code.INVALID_ARGUMENT,
    401: Code.UNAUTHENTICATED,
    403: Code.PERMISSION_DENIED,
    404: Code.NOT_FOUND,
    409: Code.FAILED_PRECONDITION,
    422: Code.INVALID_ARGUMENT,
    429: Code.RESOURCE_EXHAUSTED,
}
INVALID = "Data yang dikirim tidak valid."


class Call:
    """Satu panggilan RPC: sesi database, login dari cookie, dan cookie yang akan dikirim balik."""

    def __init__(self, ctx: RequestContext, db: Session):
        self.ctx = ctx
        self.db = db
        self.response = Response()  # menampung Set-Cookie dari fungsi endpoint
        self._session: LoginSession | None = None

    def session(self) -> LoginSession:
        if self._session is None:
            cookie = SimpleCookie(self.ctx.request_headers().get("cookie", ""))
            token = cookie[security.COOKIE_NAME].value if security.COOKIE_NAME in cookie else None
            self._session = security.current_session(token, self.db)
        return self._session

    def child(self, args: dict) -> Child:
        return owned_child(need(args, "child_id"), self.session(), self.db)

    def request(self) -> SimpleNamespace:
        """Pengganti Request FastAPI untuk fungsi yang hanya membaca alamat klien."""
        address = self.ctx.client_address()
        return SimpleNamespace(client=SimpleNamespace(host=address.rsplit(":", 1)[0]) if address else None)


def need(args: dict, name: str) -> Any:
    if args.get(name) is None:
        raise HTTPException(422, INVALID)
    return args[name]


def limit(args: dict, default: int, most: int) -> int:
    value = args.get("limit")
    if value is None:
        return default
    if not 1 <= value <= most:
        raise HTTPException(422, INVALID)
    return value


def choice(args: dict, name: str, allowed: tuple[str, ...]) -> str:
    if need(args, name) not in allowed:
        raise HTTPException(422, INVALID)
    return args[name]


def body(model: type[BaseModel], args: dict, *skip: str) -> BaseModel:
    """Isi pesan sebagai model pydantic, seperti badan permintaan REST. Field yang tidak diisi memakai bawaan."""
    return model.model_validate({k: v for k, v in _drop_none(args).items() if k not in skip})


def _drop_none(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _drop_none(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [_drop_none(v) for v in value]
    return value


def out(model: type[BaseModel], value: Any) -> dict:
    """Objek database -> dict, lewat model keluaran yang sama dengan REST."""
    return model.model_validate(value).model_dump()


# ---------- Akun ----------


def register(a: dict, c: Call):
    return out(UserOut, main.register(body(RegisterIn, a), c.response, c.db))


def login(a: dict, c: Call):
    return out(UserOut, main.login(body(LoginIn, a), c.request(), c.response, c.db))


def logout(a: dict, c: Call):
    main.logout(c.response, c.session(), c.db)
    return {}


def me(a: dict, c: Call):
    return out(UserOut, main.me(c.session(), c.db))


# ---------- Materi ----------


def get_curriculum(a: dict, c: Call):
    return main.curriculum(c.session())


def get_school_curriculum(a: dict, c: Call):
    return main.get_school_curriculum()


# ---------- Anak ----------


def list_children(a: dict, c: Call):
    return main.list_children(c.session(), c.db)


def add_child(a: dict, c: Call):
    return main.add_child(body(ChildIn, a), c.session(), c.db)


def update_child(a: dict, c: Call):
    child = c.child(a)
    # Hanya field yang dikirim; yang dikirim tanpa isi berarti null (kembali ke bawaan).
    sent = {name: _drop_none(a.get(name)) for name in a["fields"] if name in ChildPatch.model_fields}
    return main.update_child(ChildPatch.model_validate(sent), child, c.db)


def delete_child(a: dict, c: Call):
    main.delete_child(c.child(a), c.db)
    return {}


# ---------- Membaca ----------


def get_progress(a: dict, c: Call):
    return main.progress(c.child(a), c.db)


def get_evaluation(a: dict, c: Call):
    return main.evaluation(c.child(a), c.db)


def get_skill_report(a: dict, c: Call):
    return main.skill_report(c.child(a), c.db)


def get_potential(a: dict, c: Call):
    return main.potential(c.child(a), c.db)


def get_reading_times(a: dict, c: Call):
    return main.times(c.child(a), c.db)


def get_overlap(a: dict, c: Call):
    return main.repeated_and_slow(c.child(a), c.db)


def get_warm_up(a: dict, c: Call):
    return main.warm_up(c.child(a), c.db, a["stage"], a["lesson"])


def get_exam(a: dict, c: Call):
    return main.exam_questions(need(a, "number"), c.child(a), c.db)


def save_attempt(a: dict, c: Call):
    child = c.child(a)
    return out(AttemptOut, main.save_attempt(body(AttemptIn, a, "child_id"), child, c.session(), c.db))


def list_attempts(a: dict, c: Call):
    rows = main.history(c.child(a), c.db, a["stage"], a["before"], limit(a, 30, 100))
    return [out(AttemptOut, r) for r in rows]


# ---------- Aritmatika ----------


def get_arithmetic(a: dict, c: Call):
    return arithmetic_api.progress(c.child(a), c.db)


def get_arithmetic_questions(a: dict, c: Call):
    child = c.child(a)
    kind = choice(a, "kind", ("latihan", "ujian"))
    return arithmetic_api.questions(need(a, "topic"), need(a, "number"), kind, a["section"] or 0, child, c.db)


def save_arithmetic_attempt(a: dict, c: Call):
    child = c.child(a)
    saved = arithmetic_api.save_attempt(body(ArithmeticAttemptIn, a, "child_id"), child, c.session(), c.db)
    return out(ArithmeticSaved, saved)


def list_arithmetic_attempts(a: dict, c: Call):
    rows = arithmetic_api.history(c.child(a), c.db, a["topic"], a["before"], limit(a, 30, 100))
    return [out(ArithmeticAttemptOut, r) for r in rows]


# ---------- Pelajaran SD ----------


def get_school(a: dict, c: Call):
    return school_api.overview(c.child(a), c.db)


def get_school_subject(a: dict, c: Call):
    return school_api.progress(need(a, "grade"), need(a, "subject"), c.child(a), c.db)


def get_school_questions(a: dict, c: Call):
    child = c.child(a)
    kind = choice(a, "kind", ("latihan", "tes", "semester"))
    return school_api.questions(need(a, "grade"), need(a, "subject"), kind, need(a, "number"), child, c.db)


def save_school_attempt(a: dict, c: Call):
    child = c.child(a)
    saved = school_api.save_attempt(body(SchoolAttemptIn, a, "child_id"), child, c.session(), c.db)
    return out(SchoolSaved, saved)


def list_school_attempts(a: dict, c: Call):
    child = c.child(a)
    rows = school_api.history(need(a, "grade"), need(a, "subject"), child, c.db, a["before"], limit(a, 30, 100))
    return [out(SchoolAttemptOut, r) for r in rows]


# ---------- Permainan ----------


def get_games(a: dict, c: Call):
    return games_api.games(c.child(a), c.db)


def save_game_result(a: dict, c: Call):
    child = c.child(a)
    data = body(GameResultIn, a, "child_id", "game")
    return games_api.save_result(need(a, "game"), data, child, c.session(), c.db)


def list_game_results(a: dict, c: Call):
    return games_api.results(c.child(a), c.db, a["game"], limit(a, 100, 500))


# ---------- Permainan bersama ----------


def save_family_game(a: dict, c: Call):
    child = c.child(a)
    result = need(a, "result")
    data = body(FamilyGameIn, result, "game", "created_at")
    return family_api.save(need(result, "game"), data, child, c.session(), c.db)


def list_family_games(a: dict, c: Call):
    return family_api.results(c.child(a), c.db, a["game"], limit(a, 100, 500))


# ---------- Kalender ----------


def get_calendar(a: dict, c: Call):
    return calendar_api.calendar(a["month"], c.child(a), c.db)


HANDLERS: dict[str, Callable[[dict, Call], Any]] = {
    "Register": register,
    "Login": login,
    "Logout": logout,
    "Me": me,
    "GetCurriculum": get_curriculum,
    "GetSchoolCurriculum": get_school_curriculum,
    "ListChildren": list_children,
    "AddChild": add_child,
    "UpdateChild": update_child,
    "DeleteChild": delete_child,
    "GetProgress": get_progress,
    "GetEvaluation": get_evaluation,
    "GetSkillReport": get_skill_report,
    "GetPotential": get_potential,
    "GetReadingTimes": get_reading_times,
    "GetOverlap": get_overlap,
    "GetWarmUp": get_warm_up,
    "GetExam": get_exam,
    "SaveAttempt": save_attempt,
    "ListAttempts": list_attempts,
    "GetArithmetic": get_arithmetic,
    "GetArithmeticQuestions": get_arithmetic_questions,
    "SaveArithmeticAttempt": save_arithmetic_attempt,
    "ListArithmeticAttempts": list_arithmetic_attempts,
    "GetSchool": get_school,
    "GetSchoolSubject": get_school_subject,
    "GetSchoolQuestions": get_school_questions,
    "SaveSchoolAttempt": save_school_attempt,
    "ListSchoolAttempts": list_school_attempts,
    "GetGames": get_games,
    "SaveGameResult": save_game_result,
    "ListGameResults": list_game_results,
    "SaveFamilyGame": save_family_game,
    "ListFamilyGames": list_family_games,
    "GetCalendar": get_calendar,
}


# ---------- Pembungkus ----------


@contextmanager
def _database() -> Iterator[Session]:
    # Sama dengan Depends(get_db), termasuk penggantinya di tes (transaksi yang dibatalkan).
    sessions = main.app.dependency_overrides.get(get_db, get_db)()
    try:
        yield next(sessions)
    finally:
        sessions.close()


def _validation_message(exc: ValidationError) -> str:
    """Sama dengan validation_error di main.py."""
    first = exc.errors()[0]
    return str(first["ctx"]["error"]) if first["type"] == "value_error" else INVALID


def _run(name: str, request: Any, ctx: RequestContext) -> Any:
    method = SERVICE.methods_by_name[name]
    with _database() as db:
        call = Call(ctx, db)
        try:
            value = HANDLERS[name](from_message(request), call)
        except HTTPException as e:
            raise ConnectError(CODES.get(e.status_code, Code.UNKNOWN), str(e.detail)) from None
        except ValidationError as e:
            raise ConnectError(Code.INVALID_ARGUMENT, _validation_message(e)) from None
        finally:
            for cookie in call.response.headers.getlist("set-cookie"):
                ctx.response_headers().add("set-cookie", cookie)
        return to_message(getattr(belajar_pb2, method.output_type.name), value)


def _endpoint(name: str):
    async def handle(self, request, ctx: RequestContext):
        try:
            # Fungsi endpoint dan SQLAlchemy di sini sinkron: dijalankan di thread pool seperti FastAPI.
            return await run_in_threadpool(_run, name, request, ctx)
        except ConnectError:
            raise
        except Exception:
            log.exception("RPC %s gagal", name)
            raise ConnectError(Code.INTERNAL, "Server sedang bermasalah. Coba lagi sebentar lagi.") from None

    return handle


def _snake(name: str) -> str:
    return "".join(f"_{ch.lower()}" if ch.isupper() else ch for ch in name).lstrip("_")


SERVICE = belajar_pb2.DESCRIPTOR.services_by_name["Belajar"]
missing = set(SERVICE.methods_by_name) ^ set(HANDLERS)
if missing:
    raise RuntimeError(f"RPC tanpa pasangan di HANDLERS atau belajar.proto: {sorted(missing)}")

BelajarService = type("BelajarService", (), {_snake(name): _endpoint(name) for name in HANDLERS})
# Batas ukuran satu permintaan. Yang terbesar yang sah (latihan 1000 bacaan) jauh di bawah ini.
MAX_REQUEST_BYTES = 1_000_000
rpc_app = BelajarASGIApplication(BelajarService(), read_max_bytes=MAX_REQUEST_BYTES)
