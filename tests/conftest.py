"""Tes memakai database BelajarMembaca, di dalam transaksi yang selalu dibatalkan.

Tidak ada data tes yang tersimpan dan data asli tidak berubah.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import security
from app.database import engine, get_db
from app.main import app
from app.migrate import migrate


@pytest.fixture(scope="session", autouse=True)
def migrated():
    migrate()


@pytest.fixture(autouse=True)
def rolled_back():
    security._failures.clear()
    with engine.connect() as conn:
        transaction = conn.begin()

        def test_db():
            # commit() di dalam aplikasi hanya menutup savepoint, bukan transaksi ini.
            with Session(conn, expire_on_commit=False, join_transaction_mode="create_savepoint") as db:
                yield db

        app.dependency_overrides[get_db] = test_db
        yield
        app.dependency_overrides.clear()
        transaction.rollback()


@pytest.fixture
def make_parent():
    def make(name: str) -> TestClient:
        client = TestClient(app)
        # Awalan ini menjaga tes tidak bentrok dengan akun asli.
        res = client.post(
            "/api/auth/register", json={"email": f"tes.{name}@contoh.test", "password": "rahasia123"}
        )
        assert res.status_code == 201
        return client

    return make
