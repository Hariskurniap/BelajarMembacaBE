from datetime import date, datetime, timedelta, timezone

from app.calendar_api import build_calendar

UTC = timezone.utc


def add_child(client, name="Budi"):
    return client.post("/api/children", json={"name": name}).json()["id"]


def test_days_follow_wib_and_sum_time():
    learning = [
        (datetime(2026, 12, 1, 2, tzinfo=UTC), 60_000),
        (datetime(2026, 12, 1, 18, tzinfo=UTC), 30_000),  # 01.00 WIB tanggal 2
        (datetime(2026, 11, 30, 20, tzinfo=UTC), 5_000),  # 03.00 WIB tanggal 1
    ]
    playing = [(datetime(2026, 12, 1, 3, tzinfo=UTC), 45_000), (datetime(2026, 12, 31, 18, tzinfo=UTC), 1)]  # 1 Jan: bulan lain
    cal = build_calendar("2026-12", learning, playing, date(2026, 12, 19), "2026-11")
    assert cal["month"] == "2026-12" and cal["today"] == "2026-12-19" and len(cal["days"]) == 31
    first, second = cal["days"][0], cal["days"][1]
    assert first == {"date": "2026-12-01", "learn_ms": 65_000, "play_ms": 45_000, "learn_count": 2, "play_count": 1}
    assert second == {"date": "2026-12-02", "learn_ms": 30_000, "play_ms": 0, "learn_count": 1, "play_count": 0}
    assert sum(d["play_count"] for d in cal["days"]) == 1
    assert len(build_calendar("2028-02", [], [], date(2026, 12, 19), None)["days"]) == 29


def test_calendar_is_per_child(make_parent):
    c = make_parent("ayah")
    budi, ani = add_child(c), add_child(c, "Ani")
    body = {"level": 1, "moves": ["kanan", "kanan"], "duration_ms": 40_000, "first_ms": 1000}
    assert c.post(f"/api/children/{budi}/games/kelinci/results", json=body).status_code == 201
    today = datetime.now(timezone(timedelta(hours=7))).date()
    cal = c.get(f"/api/children/{budi}/calendar").json()
    assert cal["month"] == today.strftime("%Y-%m") and cal["first_month"] == cal["month"]
    day = next(d for d in cal["days"] if d["date"] == today.isoformat())
    assert (day["play_ms"], day["play_count"], day["learn_count"]) == (40_000, 1, 0)
    other = c.get(f"/api/children/{ani}/calendar").json()
    assert other["first_month"] is None and all(d["play_count"] == 0 for d in other["days"])
    assert c.get(f"/api/children/{budi}/calendar?month=2026-13").status_code == 422
    assert make_parent("ibu").get(f"/api/children/{budi}/calendar").status_code == 404
