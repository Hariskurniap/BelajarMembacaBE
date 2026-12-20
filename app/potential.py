"""Laporan potensi: linguistik, logika, dan irisan keduanya. Tidak menyentuh database.

- Linguistik: membaca (ketepatan dan kelancaran) dan Bahasa Indonesia kelas 1-3.
- Logika: aritmatika (ketepatan dan kecepatan), Matematika kelas 1-3, dan permainan logika
  (mengenali pola, merencanakan jalan terpendek di labirin dan kelinci, teka-teki di Balap Logika dan
  Ular Tangga Pintar, dan strategi di Catur Pintar).
- Irisan: kemampuan yang memerlukan keduanya, yaitu memahami bacaan dan petunjuk berurutan
  (pelajaran bahasa), soal matematika yang harus dibaca dulu (tabel, diagram, kalimat), dan soal cerita aritmatika.
- Fokus dan konsentrasi: dari Tangkap fokus (perhatian yang terjaga, menahan diri, kestabilan reaksi)
  dan Cocokkan gambar (daya ingat).
- Kebiasaan belajar: dari semua kegiatan anak di aplikasi. Seberapa teratur berlatih, apakah mengulang
  yang belum berhasil, apakah berpikir dulu sebelum melangkah, dan apakah mencoba beragam kegiatan.

Setiap ukuran memakai jawaban atau bacaan terakhir saja, sama seperti evaluasi lainnya,
dan baru dinilai bila buktinya cukup. Ini pengamatan dari data latihan, bukan tes bakat.
"""

import random
from collections.abc import Iterable
from datetime import date, datetime, timedelta

from .arithmetic import TOPICS as ARITHMETIC_TOPICS
from .arithmetic import Answers
from .games import GAMES
from .school import GRADES, band

MIN_EVIDENCE = 10  # bacaan atau jawaban minimal sebelum sebuah ukuran dinilai
STRONG = 85  # persen benar sebuah bagian pelajaran supaya disebut kelebihan
MIN_SKILL_ANSWERS = 3
BALANCED = 10  # selisih nilai linguistik dan logika yang masih dianggap seimbang
MAX_ITEMS = 4

# Bagian pelajaran yang termasuk irisan, dikenali dari judulnya. Bagian bahasa yang memakai bacaan juga termasuk.
LANGUAGE_LOGIC_WORDS = ("urutan", "petunjuk", "informasi", "aturan")
MATH_READING_WORDS = ("membaca", "kalimat", "cerita")


def _has_passage(skill) -> bool:
    return bool(skill.make(random.Random(0)).passage)


def is_overlap(subject: str, skill) -> bool:
    title = skill.title.lower()
    if subject == "bahasa":
        return _has_passage(skill) or any(w in title for w in LANGUAGE_LOGIC_WORDS)
    return any(w in title for w in MATH_READING_WORDS)


def _percent(right: int, total: int) -> int | None:
    return round(100 * right / total) if total else None


def _dimension(key: str, label: str, source: str, right: float, total: int, needed: int = MIN_EVIDENCE, unit: str = "") -> dict:
    """`needed`: bukti minimal sebelum dinilai, dalam `unit` (kosong = bacaan atau jawaban)."""
    score = _percent(right, total) if total >= needed else None
    return {"key": key, "label": label, "source": source, "score": score, "evidence": total, "needed": needed, "unit": unit}


def _confidence(evidence: int) -> str:
    return "awal" if evidence < 30 else "cukup" if evidence < 100 else "kuat"


def _domain(dimensions: list[dict], strengths: list[dict], weaknesses: list[dict]) -> dict:
    scored = [d["score"] for d in dimensions if d["score"] is not None]
    score = round(sum(scored) / len(scored)) if scored else None
    evidence = sum(d["evidence"] for d in dimensions)
    return {
        "score": score,
        "band": band(score),
        "confidence": _confidence(evidence),
        "evidence": evidence,
        "dimensions": dimensions,
        "strengths": strengths[:MAX_ITEMS],
        "weaknesses": weaknesses[:MAX_ITEMS],
    }


def _school_skills(school: dict[tuple[int, str], dict[tuple[int, int], Iterable[bool]]], subject: str):
    """(judul, kelas, unit, bagian, irisan?, jawaban terakhir) untuk setiap bagian yang pernah dijawab."""
    for (grade, sub), recent in school.items():
        if sub != subject:
            continue
        units = GRADES[grade][subject]
        for (unit, index), answers in recent.items():
            if not (1 <= unit <= len(units) and index < len(units[unit - 1].skills)):
                continue  # materi yang sudah dihapus
            skill = units[unit - 1].skills[index]
            yield f"Kelas {grade} · {skill.title}", is_overlap(subject, skill), list(answers)


def _school_rows(skills: list[tuple[str, bool, list[bool]]]) -> tuple[list[dict], list[dict]]:
    strengths, weaknesses = [], []
    for title, _, answers in skills:
        if len(answers) < MIN_SKILL_ANSWERS:
            continue
        score = _percent(sum(answers), len(answers))
        row = {"text": title, "detail": f"benar {sum(answers)} dari {len(answers)} ({score}%)", "score": score}
        if score >= STRONG:
            strengths.append(row)
        elif score < 70:
            weaknesses.append(row)
    strengths.sort(key=lambda r: -r["score"])
    weaknesses.sort(key=lambda r: r["score"])
    return strengths, weaknesses


FAMILY_RECENT = 20  # permainan bersama terakhir yang dilihat, per jenis
MIN_FAMILY_CHESS = 3  # permainan catur sebelum strategi dinilai
MIN_PUZZLE_TYPE = 5  # jawaban satu jenis teka-teki sebelum disebut kelebihan atau kekurangan
PUZZLE_TITLES = {
    "pola": "Teka-teki melanjutkan pola",
    "beda": "Teka-teki mencari yang berbeda",
    "banyak": "Teka-teki membandingkan banyak",
    "timbangan": "Teka-teki timbangan (mana yang lebih berat)",
    "angka": "Teka-teki pola angka",
}
CALM_UNDOS = 1  # catur: membatalkan paling banyak sekali dalam satu permainan masih dianggap berpikir dulu


def chess_score(game: dict) -> float:
    """
    Nilai strategi satu permainan catur, 0..1: separuh dari hasilnya (menang 1, seri ½, kalah 0) dan separuh dari
    pertukaran bidak (nilai bidak lawan yang dimakan dibanding semua bidak yang dimakan kedua pihak).
    Jadi anak yang kalah dari bot sulit tetapi pandai bertukar bidak tetap terlihat kemampuannya.
    """
    points = {"menang": 1, "seri": 0.5, "kalah": 0}[game["result"]]
    captured, lost = game["captured"] or 0, game["lost"] or 0
    trade = captured / (captured + lost) if captured + lost else 0.5
    return (points + trade) / 2


MIN_LUDO_CHOICES = 10  # pilihan pion ludo sebelum dinilai


def _family_rows(family: list[dict]):
    """
    Permainan bersama terakhir. Mengembalikan (teka-teki benar, teka-teki, nilai catur per permainan, kelebihan, kekurangan).
    """
    puzzle_games = [f for f in family if f["game"] in ("balap", "ular")][-FAMILY_RECENT:]
    chess = [f for f in family if f["game"] == "catur"][-FAMILY_RECENT:]
    per_type: dict[str, list[int]] = {}
    for f in puzzle_games:
        for p in f["puzzles"]:
            tally = per_type.setdefault(p["type"], [0, 0])
            tally[0] += p["right"]
            tally[1] += p["total"]
    right = sum(r for r, _ in per_type.values())
    total = sum(t for _, t in per_type.values())
    strengths, weaknesses = [], []
    for kind, (r, t) in per_type.items():
        if t < MIN_PUZZLE_TYPE:
            continue
        score = _percent(r, t)
        item = {"text": PUZZLE_TITLES.get(kind, f"Teka-teki {kind}"), "detail": f"benar {r} dari {t} ({score}%)", "score": score}
        if score >= STRONG:
            strengths.append(item)
        elif score < 70:
            weaknesses.append(item)
    scores = [chess_score(f) for f in chess]
    if len(chess) >= MIN_FAMILY_CHESS:
        score = _percent(sum(scores), len(scores))
        count = {k: sum(f["result"] == k for f in chess) for k in ("menang", "seri", "kalah")}
        item = {
            "text": "Strategi Catur Pintar",
            "detail": f"menang {count['menang']}, seri {count['seri']}, kalah {count['kalah']} dari {len(chess)} permainan; "
            f"memakan bidak bernilai {sum(f['captured'] or 0 for f in chess)}, kehilangan {sum(f['lost'] or 0 for f in chess)}",
            "score": score,
        }
        if score >= STRONG:
            strengths.append(item)
        elif score < 50:
            weaknesses.append(item)
    ludo = [f for f in family if f["game"] == "ludo"][-FAMILY_RECENT:]
    good = sum(f["good_choices"] or 0 for f in ludo)
    choices = sum(f["choices"] or 0 for f in ludo)
    if choices >= MIN_LUDO_CHOICES:
        score = _percent(good, choices)
        item = {"text": "Memilih pion di Ludo", "detail": f"{good} dari {choices} pilihan tepat, {len(ludo)} permainan", "score": score}
        if score >= STRONG:
            strengths.append(item)
        elif score < 50:
            weaknesses.append(item)
    strengths.sort(key=lambda r: -r["score"])
    weaknesses.sort(key=lambda r: r["score"])
    return right, total, scores, good, choices, strengths, weaknesses


MIN_FOCUS_LEVELS = 3  # level Tangkap fokus sebelum kestabilan reaksi dinilai
MIN_MEMORY_LEVELS = 5
FOCUS_TEXT = {
    "perhatian": ("Perhatiannya terjaga", "Mudah terlewat saat menunggu"),
    "menahan_diri": ("Pandai menahan diri", "Sering mengetuk sebelum melihat"),
    "kestabilan": ("Reaksinya stabil", "Reaksinya naik-turun, kadang cepat kadang melamun"),
    "daya_ingat": ("Daya ingat kuat", "Sering lupa letak gambar yang sudah terlihat"),
}


def _focus(focus: Iterable[tuple[int, int, int, dict]], memory: list[float]) -> dict:
    """
    Fokus dan konsentrasi. `focus`: hasil Tangkap fokus (level, hewan, yang harus diketuk, rincian), urut lama ke baru;
    yang dihitung hasil terakhir tiap level. `memory`: daya ingat per level Cocokkan gambar, 0..1.
    """
    last = {}
    for level, steps, par, detail in focus:
        if detail:
            last[level] = (steps, par, detail)
    hits = sum(d["hits"] for _, _, d in last.values())
    targets = sum(d["hits"] + d["misses"] for _, _, d in last.values())
    others = sum(steps - par for steps, par, _ in last.values())
    false_taps = sum(d["false_taps"] for _, _, d in last.values())
    # Kestabilan: 1 dikurangi seberapa besar waktu reaksi berubah-ubah dibanding rata-ratanya.
    steady = [max(0.0, 1 - d["rt_sd_ms"] / d["rt_ms"]) for _, _, d in last.values() if d.get("rt_ms")]
    dims = [
        _dimension("perhatian", "Perhatian terjaga", "Tangkap fokus", hits, targets),
        _dimension("menahan_diri", "Menahan diri", "Tangkap fokus", others - false_taps, others),
        _dimension("kestabilan", "Kestabilan reaksi", "Tangkap fokus · level", sum(steady), len(steady), MIN_FOCUS_LEVELS, "level"),
        _dimension("daya_ingat", "Daya ingat", "Cocokkan gambar · level", sum(memory), len(memory), MIN_MEMORY_LEVELS, "level"),
    ]
    rts = [d["rt_ms"] for _, _, d in last.values() if d.get("rt_ms")]
    details = {
        "perhatian": f"terlewat {targets - hits} dari {targets} target",
        "menahan_diri": f"salah ketuk {false_taps} dari {others} hewan yang harus dibiarkan",
        "kestabilan": f"rata-rata reaksi {round(sum(rts) / len(rts)) if rts else '–'} milidetik",
        "daya_ingat": f"{len(memory)} level Cocokkan gambar",
    }
    strengths, weaknesses = [], []
    for d in dims:
        if d["score"] is None:
            continue
        good, bad = FOCUS_TEXT[d["key"]]
        if d["score"] >= STRONG:
            strengths.append({"text": good, "detail": details[d["key"]], "score": d["score"]})
        elif d["score"] < 70:
            weaknesses.append({"text": bad, "detail": details[d["key"]], "score": d["score"]})
    strengths.sort(key=lambda r: -r["score"])
    weaknesses.sort(key=lambda r: r["score"])
    return _domain(dims, strengths, weaknesses)


AREAS = {"membaca": "Membaca", "aritmatika": "Aritmatika", "kelas": "Pelajaran kelas 1–3", "permainan": "Permainan"}
HABIT_WINDOW = 28  # hari terakhir yang dilihat untuk keteraturan
MIN_HABIT_DAYS = 7  # keteraturan baru dinilai setelah anak memakai aplikasi selama ini
TARGET_DAYS_PER_WEEK = 5
MIN_RETRY_UNITS = 5  # bagian yang gagal di percobaan pertama, sebelum ketekunan dinilai
CALM_BUMPS = 1  # menabrak paling banyak sekali dalam satu level masih dianggap berpikir dulu
HABIT_TEXT = {
    "keteraturan": ("Berlatih dengan teratur", "Jarang berlatih"),
    "ketekunan": ("Tekun mengulang yang belum berhasil", "Jarang mengulang yang belum berhasil"),
    "berpikir_dulu": ("Berpikir dulu sebelum melangkah", "Sering melangkah sebelum berpikir"),
    "keragaman": ("Mencoba beragam kegiatan", "Kegiatannya belum beragam"),
}


def _habits(activities: Iterable[tuple[str, tuple, datetime, bool]], games: list[tuple], today: date | None, family: list[dict] = ()) -> dict:
    """
    `activities`: setiap latihan, ujian, atau permainan: (bidang, bagian, waktu, berhasil), urut lama ke baru.
    `games`: hasil permainan seperti di build_potential, untuk berpikir sebelum melangkah.
    """
    activities = list(activities)
    today = today or date.today()
    days = sorted({at.date() for _, _, at, _ in activities})

    # Keteraturan: hari berlatih dalam 28 hari terakhir, dibanding 5 hari seminggu.
    window = min(HABIT_WINDOW, (today - days[0]).days + 1) if days else 0
    active = sum(1 for d in days if d > today - timedelta(days=window))
    target = window * TARGET_DAYS_PER_WEEK / 7
    regular = _dimension("keteraturan", "Keteraturan berlatih", "Semua kegiatan", 0, window, MIN_HABIT_DAYS, "hari")
    if regular["score"] is not None:
        regular["score"] = min(100, round(100 * active / target))

    # Ketekunan: bagian yang gagal di percobaan pertama, lalu dicoba lagi.
    first: dict[tuple, bool] = {}
    retried: set[tuple] = set()
    succeeded: set[tuple] = set()
    for area, unit, _, passed in activities:
        key = (area, *unit)
        if key not in first:
            first[key] = passed
        elif not first[key]:
            retried.add(key)
            if passed:
                succeeded.add(key)
    failed = [k for k, ok in first.items() if not ok]
    persist = _dimension("ketekunan", "Ketekunan mengulang", "Semua kegiatan", len(retried), len(failed), MIN_RETRY_UNITS, "bagian")

    # Berpikir dulu: level permainan peta tanpa banyak menabrak (hasil terakhir tiap level).
    last = {}
    for game, level, steps, par, mistakes in games:
        if game in GAMES and game not in ("pola", "ketik", "hilang", "cocok", "fokus") and steps:
            last[game, level] = mistakes
    # Catur juga: permainan dengan paling banyak satu kali membatalkan langkah.
    chess = [f for f in family if f["game"] == "catur"][-FAMILY_RECENT:]
    calm = _dimension(
        "berpikir_dulu", "Berpikir sebelum melangkah", "Permainan peta dan catur",
        sum(m <= CALM_BUMPS for m in last.values()) + sum((f["undos"] or 0) <= CALM_UNDOS for f in chess),
        len(last) + len(chess), MIN_EVIDENCE, "level atau permainan",
    )

    # Keragaman: bidang yang pernah dicoba.
    areas = {area for area, *_ in activities}
    varied = _dimension("keragaman", "Mencoba beragam kegiatan", "Semua kegiatan", 0, len(activities), MIN_EVIDENCE, "kegiatan")
    if varied["score"] is not None:
        varied["score"] = _percent(len(areas & AREAS.keys()), len(AREAS))

    dims = [regular, persist, calm, varied]
    details = {
        "keteraturan": f"{active} hari berlatih dalam {window} hari terakhir",
        "ketekunan": f"{len(retried)} dari {len(failed)} bagian yang belum berhasil dicoba lagi, {len(succeeded)} akhirnya berhasil",
        "berpikir_dulu": f"{calm['score']}% level tanpa banyak menabrak dan permainan catur tanpa banyak membatalkan langkah",
        "keragaman": "belum mencoba " + ", ".join(v for k, v in AREAS.items() if k not in areas) if len(areas) < len(AREAS) else "mencoba semua bidang",
    }
    strengths, weaknesses = [], []
    for d in dims:
        if d["score"] is None:
            continue
        good, bad = HABIT_TEXT[d["key"]]
        if d["score"] >= STRONG:
            strengths.append({"text": good, "detail": details[d["key"]], "score": d["score"]})
        elif d["score"] < 70:
            weaknesses.append({"text": bad, "detail": details[d["key"]], "score": d["score"]})
    weaknesses.sort(key=lambda r: r["score"])
    return _domain(dims, strengths, weaknesses)


def _game_rows(games: Iterable[tuple[str, int, int, int, int]]):
    """
    Hasil terakhir tiap level permainan, dari (permainan, level, langkah, langkah tercepat, salah) urut lama ke baru.
    Mengembalikan (soal pola benar, soal pola, ketepatan langkah per level peta, daya ingat per level Cocokkan gambar,
    kelebihan, kekurangan). Ketik nama gambar dan Huruf yang hilang tidak termasuk: hasilnya masuk ke linguistik
    lewat _typing_rows.
    """
    last = {}
    for game, level, steps, par, mistakes in games:
        if game in GAMES and 1 <= level <= len(GAMES[game]["levels"]) and steps:
            last[game, level] = (steps, par, mistakes)
    pattern_right = pattern_total = 0
    planning = []  # 0..1 per level: langkah tercepat dibagi langkah anak
    memory = []  # 0..1 per level Cocokkan gambar: 1 dikurangi lupa per pasangan
    per_game: dict[str, list[float]] = {}
    for (game, _), (steps, par, mistakes) in last.items():
        if game in ("ketik", "hilang"):
            continue
        if game == "fokus":
            continue  # masuk ke fokus lewat _focus
        if game == "cocok":
            memory.append(max(0, 1 - (mistakes or 0) / (par or 1)))  # masuk ke fokus, bukan logika
            continue
        if game == "pola":
            pattern_right += steps - mistakes
            pattern_total += steps
            per_game.setdefault(game, []).append((steps - mistakes) / steps)
        else:
            score = min(1, (par or steps) / steps)
            planning.append(score)
            per_game.setdefault(game, []).append(score)
    strengths, weaknesses = [], []
    for game, scores in per_game.items():
        if len(scores) < MIN_SKILL_ANSWERS:
            continue
        score = _percent(sum(scores), len(scores))
        what = "soal benar" if game == "pola" else "jalan terpendek"
        row = {"text": f"Permainan {GAMES[game]['title']}", "detail": f"{score}% {what}, {len(scores)} level", "score": score}
        if score >= STRONG:
            strengths.append(row)
        elif score < 70:
            weaknesses.append(row)
    return pattern_right, pattern_total, planning, memory, strengths, weaknesses


def _typing_rows(games: Iterable[tuple[str, int, int, int, int]]):
    """
    Hasil terakhir tiap level Ketik nama gambar dan Huruf yang hilang. Mengembalikan (huruf, tekanan tombol,
    kelebihan, kekurangan); huruf dibagi tekanan tombol adalah ketepatan mengeja.
    """
    last = {}
    for game, level, steps, par, mistakes in games:
        if game in ("ketik", "hilang") and 1 <= level <= len(GAMES[game]["levels"]) and steps and par:
            last[game, level] = (steps, par)
    letters = sum(par for _, par in last.values())
    keys = sum(steps for steps, _ in last.values())
    strengths, weaknesses = [], []
    for game in ("ketik", "hilang"):
        mine = [v for (g, _), v in last.items() if g == game]
        if len(mine) < MIN_SKILL_ANSWERS:
            continue
        score = _percent(sum(p for _, p in mine), sum(s for s, _ in mine))
        row = {"text": f"Permainan {GAMES[game]['title']}", "detail": f"{score}% huruf tepat, {len(mine)} level", "score": score}
        if score >= STRONG:
            strengths.append(row)
        elif score < 70:
            weaknesses.append(row)
    return letters, keys, strengths, weaknesses


def build_potential(
    readings: Iterable[tuple[str, list[int] | None, int | None, int]],
    syllables: dict,
    arithmetic: dict[str, Answers],
    school: dict[tuple[int, str], dict[tuple[int, int], Iterable[bool]]],
    games: Iterable[tuple[str, int, int, int, int]] = (),
    activities: Iterable[tuple[str, tuple, datetime, bool]] = (),
    today: date | None = None,
    family: Iterable[dict] = (),
    focus: Iterable[tuple[int, int, int, dict]] = (),
) -> dict:
    """
    `readings`: bacaan terakhir tiap materi membaca, berisi (hasil, pengulangan, milidetik, batas milidetik).
    `syllables`: rapor kemampuan membaca (report.build_report), untuk kelebihan dan kekurangan per suku kata.
    `arithmetic`: Answers per topik aritmatika. `school`: jawaban terakhir per bagian, per (kelas, mapel).
    `games`: hasil permainan (permainan, level, langkah, langkah tercepat, salah), urut lama ke baru.
    `activities`: semua latihan, ujian, dan permainan (bidang, bagian, waktu, berhasil), untuk kebiasaan belajar.
    `family`: permainan bersama (family_api.row), urut lama ke baru.
    `focus`: hasil Tangkap fokus (level, hewan, yang harus diketuk, rincian), urut lama ke baru.
    """
    games = list(games)
    family = list(family)
    # ---------- Linguistik ----------
    accurate = timed = quick = repeated = 0
    readings = list(readings)
    for result, repeats, duration, limit in readings:
        clean = not any(repeats or ()) and result != "belum"
        accurate += clean
        repeated += not clean
        if duration is not None:
            timed += 1
            quick += duration <= limit
    language = list(_school_skills(school, "bahasa"))
    language_answers = [a for _, _, answers in language for a in answers]
    language_strong, language_weak = _school_rows(language)
    reading_strong = [
        {"text": f"Membaca “{r['text']}”", "detail": f"tepat {r['right']} dari {r['readings']}"}
        for r in syllables["strengths"][:2]
    ]
    reading_weak = [
        {"text": f"Membaca “{r['text']}”", "detail": "sering diulang" if "diulang" in r["reasons"] else "lama berhenti" if "lama" in r["reasons"] else "belum tepat"}
        for r in syllables["focus"][:2]
    ]
    letters, keys, typing_strong, typing_weak = _typing_rows(games)
    linguistic = _domain(
        [
            _dimension("ketepatan_membaca", "Ketepatan membaca", "Membaca", accurate, len(readings)),
            _dimension("kelancaran_membaca", "Kelancaran membaca", "Membaca", quick, timed),
            _dimension("bahasa", "Bahasa Indonesia", "Kelas 1–3", sum(language_answers), len(language_answers)),
            _dimension("mengeja", "Mengeja kata", "Permainan", letters, keys, unit="huruf"),
        ],
        language_strong[:2] + reading_strong + language_strong[2:] + typing_strong,
        reading_weak + language_weak + typing_weak,
    )

    # ---------- Logika ----------
    right = fast = total = 0
    story_right = story_total = plain_right = plain_total = 0  # soal cerita aritmatika masuk irisan
    patterns = {"meleset_satu": 0, "tanda_tertukar": 0, "meleset_jauh": 0}
    topic_rows = []
    for topic, answers in arithmetic.items():
        topic_right = topic_total = 0
        for (a, b), given in answers.recent.items():
            for answer, duration, form in given:
                ok = answers.is_right((a, b), answer, form)
                topic_right += ok
                topic_total += 1
                if form == "cerita":
                    story_right += ok
                    story_total += 1
                else:
                    plain_right += ok
                    plain_total += 1
                fast += duration <= answers.limit_ms[a, b]
        right += topic_right
        total += topic_total
        for kind, count in answers.patterns().items():
            patterns[kind] += count
        if topic_total >= MIN_EVIDENCE:
            topic_rows.append((ARITHMETIC_TOPICS[topic]["title"], _percent(topic_right, topic_total), topic_right, topic_total))
    math = list(_school_skills(school, "matematika"))
    math_answers = [a for _, _, answers in math for a in answers]
    math_strong, math_weak = _school_rows(math)
    arithmetic_strong = [
        {"text": title, "detail": f"benar {r} dari {t} ({score}%)", "score": score}
        for title, score, r, t in topic_rows if score >= STRONG
    ]
    arithmetic_weak = [
        {"text": title, "detail": f"benar {r} dari {t} ({score}%)", "score": score}
        for title, score, r, t in topic_rows if score < 70
    ]
    wrong = sum(patterns.values())
    if patterns["tanda_tertukar"] >= 2 and patterns["tanda_tertukar"] * 3 >= wrong:
        arithmetic_weak.insert(0, {"text": "Tanda + dan − tertukar", "detail": f"{patterns['tanda_tertukar']} dari {wrong} jawaban salah"})
    pattern_right, pattern_total, planning, memory, game_strong, game_weak = _game_rows(games)
    puzzle_right, puzzle_total, chess, ludo_good, ludo_choices, family_strong, family_weak = _family_rows(family)
    logic = _domain(
        [
            _dimension("ketepatan_berhitung", "Ketepatan berhitung", "Aritmatika", right, total),
            _dimension("kecepatan_berhitung", "Kecepatan berhitung", "Aritmatika", fast, total),
            _dimension("matematika", "Matematika", "Kelas 1–3", sum(math_answers), len(math_answers)),
            _dimension("mengenali_pola", "Mengenali pola", "Permainan", pattern_right, pattern_total),
            _dimension("merencanakan_langkah", "Merencanakan langkah", "Permainan · level", sum(planning), len(planning)),
            _dimension("teka_teki", "Teka-teki logika", "Balap Logika dan Ular Tangga", puzzle_right, puzzle_total),
            _dimension("pilihan_ludo", "Memilih langkah", "Ludo", ludo_good, ludo_choices, MIN_LUDO_CHOICES, "pilihan"),
            _dimension("strategi_catur", "Strategi catur", "Catur Pintar", sum(chess), len(chess), MIN_FAMILY_CHESS, "permainan"),
        ],
        arithmetic_strong + math_strong + game_strong + family_strong,
        arithmetic_weak + math_weak + game_weak + family_weak,
    )

    # ---------- Irisan ----------
    comprehension = [a for _, overlap, answers in language if overlap for a in answers]
    math_reading = [a for _, overlap, answers in math if overlap for a in answers]
    overlap_skills = [s for s in language if s[1]] + [s for s in math if s[1]]
    overlap_strong, overlap_weak = _school_rows(overlap_skills)
    plain_math = [a for _, overlap, answers in math if not overlap for a in answers]
    both = _domain(
        [
            _dimension("memahami_bacaan", "Memahami bacaan dan petunjuk", "Bahasa kelas 1–3", sum(comprehension), len(comprehension)),
            _dimension("soal_dibaca", "Soal matematika yang perlu dibaca", "Matematika kelas 1–3", sum(math_reading), len(math_reading)),
            _dimension("soal_cerita", "Soal cerita berhitung", "Aritmatika", story_right, story_total),
        ],
        overlap_strong,
        overlap_weak,
    )

    # Tanda-tanda yang muncul di kedua bidang sekaligus.
    signals = []
    dims = {d["key"]: d["score"] for domain in (linguistic, logic, both) for d in domain["dimensions"]}
    reading_speed, counting_speed = dims["kelancaran_membaca"], dims["kecepatan_berhitung"]
    if reading_speed is not None and counting_speed is not None:
        if reading_speed < 70 and counting_speed < 70:
            signals.append({"key": "lambat_keduanya", "reading": reading_speed, "counting": counting_speed})
        elif reading_speed >= 85 and counting_speed >= 85:
            signals.append({"key": "cepat_keduanya", "reading": reading_speed, "counting": counting_speed})
    careless_reading = _percent(repeated, len(readings)) if len(readings) >= MIN_EVIDENCE else None
    careless_counting = _percent(patterns["meleset_satu"], total) if total >= MIN_EVIDENCE else None
    if careless_reading is not None and careless_counting is not None and careless_reading >= 30 and careless_counting >= 15:
        signals.append({"key": "kurang_teliti", "reading": careless_reading, "counting": careless_counting})
    plain = _percent(sum(plain_math), len(plain_math)) if len(plain_math) >= MIN_EVIDENCE else None
    if plain is not None and dims["soal_dibaca"] is not None and plain - dims["soal_dibaca"] >= 15:
        signals.append({"key": "bacaan_menghambat_matematika", "plain": plain, "reading": dims["soal_dibaca"]})
    plain_sums = _percent(plain_right, plain_total) if plain_total >= MIN_EVIDENCE else None
    if plain_sums is not None and dims["soal_cerita"] is not None and plain_sums - dims["soal_cerita"] >= 15:
        signals.append({"key": "cerita_menghambat_hitung", "plain": plain_sums, "reading": dims["soal_cerita"]})

    habits = _habits(activities, games, today, family)
    calm = next(d["score"] for d in habits["dimensions"] if d["key"] == "berpikir_dulu")
    if calm is not None and careless_counting is not None and calm < 70 and careless_counting >= 15:
        signals.append({"key": "terburu_buru", "calm": calm, "counting": careless_counting})

    tendency = None
    if linguistic["score"] is not None and logic["score"] is not None:
        gap = linguistic["score"] - logic["score"]
        tendency = "seimbang" if abs(gap) < BALANCED else "linguistik" if gap > 0 else "logika"
    return {
        "linguistik": linguistic,
        "logika": logic,
        "irisan": both,
        "kebiasaan": habits,
        "fokus": _focus(focus, memory),
        "signals": signals,
        "tendency": tendency,
        "min_evidence": MIN_EVIDENCE,
    }
