from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import security
from .database import get_db
from .deps import owned_child
from .games import (
    GAMES, GRID_GAMES, MAX_KEYS, TYPING_GAMES, catalog, focus_items, focus_play, focus_stars, match_cards, match_play, match_stars, par, pattern_questions,
    pattern_stars, play, stars, to_type, type_word, typing_items, typing_stars,
)
from .models import Child, GameResult, LoginSession
from .schemas import GameResultIn

router = APIRouter(prefix="/api/children/{child_id}/games")


def _best(db: Session, child: Child, game: str) -> dict[int, int]:
    """Bintang terbaik per level yang sudah selesai."""
    return dict(
        db.execute(
            select(GameResult.level, func.max(GameResult.stars))
            .where(GameResult.child_id == child.id, GameResult.game == game)
            .group_by(GameResult.level)
        ).all()
    )


def _progress(db: Session, child: Child, game: str) -> dict:
    best = _best(db, child, game)
    # Level terbuka berurutan: yang pertama, dan satu sesudah level terjauh yang sudah selesai.
    unlocked = min(max(best, default=0) + 1, len(GAMES[game]["levels"]))
    return {**catalog(game), "best": best, "unlocked": unlocked}


@router.get("")
def games(child: Child = Depends(owned_child), db: Session = Depends(get_db)):
    """Semua permainan beserta level yang sudah selesai dan bintangnya."""
    return {"games": [_progress(db, child, game) for game in GAMES]}


@router.post("/{game}/results", status_code=201)
def save_result(
    game: str,
    data: GameResultIn,
    child: Child = Depends(owned_child),
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
):
    if game not in GAMES or not 1 <= data.level <= len(GAMES[game]["levels"]):
        raise HTTPException(404, "Level tidak ditemukan.")
    if data.level > _progress(db, child, game)["unlocked"]:
        raise HTTPException(409, f"Level {data.level} terbuka setelah level {data.level - 1} selesai.")
    detail = None
    if game in GRID_GAMES:
        if not data.moves:
            raise HTTPException(422, "Belum ada langkah.")
        result = play(GAMES[game]["levels"][data.level - 1], data.moves)
        if not result["ok"]:
            raise HTTPException(422, "Langkahnya belum menyelesaikan level ini.")
        steps, best, mistakes = result["steps"], par(data.level, game), result["bumps"]
        earned = stars(data.level, steps, game)
    elif game in TYPING_GAMES:
        words = [to_type(word, shown) for _, word, shown in typing_items(game, data.level)]
        if not data.answers or len(data.answers) != len(words) or any(len(keys) > MAX_KEYS for keys in data.answers):
            raise HTTPException(422, "Semua gambar harus diketik namanya.")
        typed = [type_word(word, keys.lower()) for word, keys in zip(words, data.answers)]
        if not all(t["ok"] for t in typed):
            raise HTTPException(422, "Ketikannya belum menyelesaikan level ini.")
        steps = sum(t["keys"] for t in typed)  # semua tekanan tombol
        best = sum(map(len, words))  # banyaknya huruf yang harus diketik
        mistakes = sum(t["mistakes"] for t in typed)
        earned = typing_stars(mistakes)
    elif game == "fokus":
        detail = focus_play(data.level, data.answers or [])
        if detail is None:
            raise HTTPException(422, "Ketukannya tidak cocok dengan level ini.")
        steps = len(focus_items(data.level))  # semua hewan yang muncul
        best = sum(i["tap"] for i in focus_items(data.level))  # yang harus diketuk
        mistakes = detail["misses"] + detail["false_taps"]
        earned = focus_stars(detail["misses"], detail["false_taps"])
    elif game == "cocok":
        flips = [int(a) for a in data.answers or [] if a.isdigit()]
        if not flips or len(flips) != len(data.answers):
            raise HTTPException(422, "Belum ada kartu yang dibuka.")
        cards = match_cards(data.level)
        result = match_play(cards, flips)
        if not result["ok"]:
            raise HTTPException(422, "Kartunya belum menyelesaikan level ini.")
        steps, best, mistakes = result["turns"], len(cards) // 2, result["lapses"]
        earned = match_stars(data.level, mistakes)
    else:
        questions = pattern_questions(data.level)
        if not data.answers or len(data.answers) != len(questions):
            raise HTTPException(422, "Semua soal harus dijawab.")
        steps = best = len(questions)
        mistakes = sum(given != str(q["answer"]) for given, q in zip(data.answers, questions))
        earned = pattern_stars(mistakes)
    db.add(
        GameResult(
            child_id=child.id,
            login_session_id=session.id,
            game=game,
            level=data.level,
            blocks=steps,
            par=best,
            mistakes=mistakes,
            duration_ms=data.duration_ms,
            first_ms=min(data.first_ms, data.duration_ms),
            stars=earned,
            detail=detail,
        )
    )
    db.commit()
    progress = _progress(db, child, game)
    following = data.level + 1 if data.level < len(GAMES[game]["levels"]) else None
    return {
        "stars": earned,
        "best": progress["best"][data.level],
        "next_level": following,
        "unlocked": progress["unlocked"],
        "steps": steps,
        "par": best,
        "mistakes": mistakes,
        **({"detail": detail} if detail else {}),
    }


@router.get("/results")
def results(
    child: Child = Depends(owned_child),
    db: Session = Depends(get_db),
    game: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
):
    """Hasil permainan terbaru, untuk melihat perkembangan logika dan kecepatan mengambil keputusan."""
    query = select(GameResult).where(GameResult.child_id == child.id).order_by(GameResult.id.desc()).limit(limit)
    if game:
        query = query.where(GameResult.game == game)
    return [
        {
            "game": r.game,
            "level": r.level,
            "steps": r.blocks,
            "par": r.par,
            "mistakes": r.mistakes,
            "duration_ms": r.duration_ms,
            "first_ms": r.first_ms,
            "stars": r.stars,
            "detail": r.detail,
            "created_at": r.created_at,
        }
        for r in db.scalars(query)
    ]
