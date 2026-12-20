"""Permainan bersama: Balap Logika, Ular Tangga Pintar, Catur Pintar, dan Ludo.

Permainannya berjalan di FE (bersama orang tua atau bot). Yang disimpan di sini hasilnya dari sisi anak,
supaya perkembangan dan potensinya bisa dilihat orang tua dan guru.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import security
from .database import get_db
from .deps import owned_child
from .models import Child, FamilyGame, LoginSession
from .schemas import FamilyGameIn

router = APIRouter(prefix="/api/children/{child_id}/family-games")

FAMILY_GAMES = {
    # "ortu": catatan lama, sebelum anak memilih Ayah atau Ibu.
    "balap": {"title": "Balap Logika", "opponents": ("ayah", "ibu", "ortu")},
    "ular": {"title": "Ular Tangga Pintar", "opponents": ("ayah", "ibu", "ayah+ibu")},
    "catur": {"title": "Catur Pintar", "opponents": ("bot", "ayah", "ibu", "ortu")},
    "ludo": {"title": "Ludo", "opponents": ("ayah", "ibu", "ayah+ibu")},
}


def row(r: FamilyGame) -> dict:
    return {
        "game": r.game,
        "opponent": r.opponent,
        "level": r.level,
        "result": r.result,
        "rank": r.rank,
        "players": r.players,
        "puzzles": [{"type": t, "right": v[0], "total": v[1]} for t, v in r.puzzles.items()],
        "moves": r.moves,
        "captured": r.captured,
        "lost": r.lost,
        "hints": r.hints,
        "undos": r.undos,
        "duration_ms": r.duration_ms,
        "think_ms": r.think_ms,
        "choices": r.choices,
        "good_choices": r.good_choices,
        "created_at": r.created_at,
    }


@router.post("/{game}", status_code=201)
def save(
    game: str,
    data: FamilyGameIn,
    child: Child = Depends(owned_child),
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    if game not in FAMILY_GAMES:
        raise HTTPException(404, "Permainan tidak ditemukan.")
    if data.opponent not in FAMILY_GAMES[game]["opponents"]:
        raise HTTPException(422, "Lawan tidak cocok dengan permainannya.")
    if data.rank > data.players or (data.result == "menang") != (data.rank == 1 and data.result != "seri"):
        raise HTTPException(422, "Hasil dan urutan juara tidak cocok.")
    if any(p.right > p.total for p in data.puzzles) or len({p.type for p in data.puzzles}) != len(data.puzzles):
        raise HTTPException(422, "Jumlah teka-teki tidak cocok.")
    chess = game == "catur"
    ludo = game == "ludo"
    board = chess or ludo  # permainan papan: langkah dan bidak yang dimakan
    if board and data.puzzles:
        raise HTTPException(422, "Permainan ini tidak memakai teka-teki.")
    if ludo and (data.choices or 0) < (data.good_choices or 0):
        raise HTTPException(422, "Jumlah pilihan tidak cocok.")
    if (data.level == "-") != (board and data.opponent != "bot"):
        raise HTTPException(422, "Tingkat tidak cocok dengan lawannya: tanpa tingkat (-) hanya untuk catur atau ludo melawan orang tua.")
    if data.result == "seri" and not chess:
        raise HTTPException(422, "Hanya catur yang bisa seri.")
    record = FamilyGame(
        child_id=child.id,
        login_session_id=session.id,
        game=game,
        opponent=data.opponent,
        level=data.level,
        result=data.result,
        rank=data.rank,
        players=data.players,
        puzzles={p.type: [p.right, p.total] for p in data.puzzles},
        moves=data.moves if board else None,
        captured=data.captured if board else None,
        lost=data.lost if board else None,
        choices=data.choices if ludo else None,
        good_choices=data.good_choices if ludo else None,
        hints=data.hints if chess else None,
        undos=data.undos if chess else None,
        duration_ms=data.duration_ms,
        think_ms=min(data.think_ms, data.duration_ms) if chess and data.think_ms is not None else None,
    )
    db.add(record)
    db.commit()
    return row(record)


@router.get("")
def results(
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
    game: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
):
    """Permainan bersama terbaru, yang terbaru lebih dulu."""
    query = select(FamilyGame).where(FamilyGame.child_id == child.id).order_by(FamilyGame.id.desc()).limit(limit)
    if game:
        query = query.where(FamilyGame.game == game)
    return [row(r) for r in db.scalars(query)]
