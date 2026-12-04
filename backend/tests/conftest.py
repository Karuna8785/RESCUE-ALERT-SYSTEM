import asyncio
from pathlib import Path
import tempfile

import httpx
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.db.base import Base
from app.db.init_db import seed_database
from app.db.session import get_db
from app.main import app, rate_limiter


class SyncASGIClient:
    """Synchronous test client backed by httpx.ASGITransport (avoids Starlette portal hangs)."""

    def __init__(self, asgi_app) -> None:
        self._app = asgi_app
        self._runner = asyncio.Runner()
        self._client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=asgi_app),
            base_url="http://testserver",
        )

    def request(self, method: str, url: str, **kwargs) -> httpx.Response:
        return self._runner.run(self._client.request(method, url, **kwargs))

    def get(self, url: str, **kwargs) -> httpx.Response:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> httpx.Response:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs) -> httpx.Response:
        return self.request("PUT", url, **kwargs)

    def patch(self, url: str, **kwargs) -> httpx.Response:
        return self.request("PATCH", url, **kwargs)

    def delete(self, url: str, **kwargs) -> httpx.Response:
        return self.request("DELETE", url, **kwargs)

    def close(self) -> None:
        self._runner.run(self._client.aclose())
        self._runner.close()


@pytest.fixture(scope="session")
def test_db_path():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir) / "test_rescue.db"


@pytest.fixture(scope="function")
def client(test_db_path):
    rate_limiter.reset()
    if test_db_path.exists():
        test_db_path.unlink()

    engine = create_engine(
        f"sqlite:///{test_db_path.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = SyncASGIClient(app)
    try:
        yield test_client
    finally:
        test_client.close()
        app.dependency_overrides.clear()
        engine.dispose()


def login_headers(client: SyncASGIClient, email: str, password: str) -> dict:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def user_headers(client: SyncASGIClient) -> dict:
    settings = get_settings()
    return login_headers(client, settings.SEED_USER_EMAIL, settings.SEED_USER_PASSWORD)


@pytest.fixture()
def admin_headers(client: SyncASGIClient) -> dict:
    settings = get_settings()
    return login_headers(client, settings.SEED_ADMIN_EMAIL, settings.SEED_ADMIN_PASSWORD)
