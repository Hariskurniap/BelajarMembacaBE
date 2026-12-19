from collections.abc import Callable
from dataclasses import dataclass
from random import Random


@dataclass
class Question:
    prompt: str
    answer: str
    wrong: list[str]  # pengecoh
    picture: str | None = None  # emoji atau tabel kecil, boleh beberapa baris
    passage: str | None = None  # bacaan


@dataclass
class Skill:
    """Satu bagian dari unit. Yang lemah lebih sering muncul di latihan."""

    title: str
    make: Callable[[Random], Question]


@dataclass
class Unit:
    title: str
    goal: str  # "anak dapat …"
    intro: str  # kenalan singkat sebelum latihan
    tip: str  # saran di rumah
    skills: list[Skill]


def bank(lines: str, passage: str | None = None) -> Callable[[Random], Question]:
    """Soal tetap, satu per baris: pertanyaan|jawaban benar|pengecoh|pengecoh."""
    rows = [[part.strip() for part in line.split("|")] for line in lines.strip().splitlines()]

    def make(r: Random) -> Question:
        prompt, answer, *wrong = r.choice(rows)
        return Question(prompt, answer, wrong, passage=passage)

    make.rows = rows
    return make
