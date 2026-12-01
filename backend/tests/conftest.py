"""Shared pytest fixtures (build guide Phase 4, Steps 18 and 19).

Two guarantees for every test:
  1. The database is a throwaway in-memory SQLite database, never curiosity.db.
  2. The AI functions are fakes, so no test can reach the real OpenAI API.
"""
import os

# These two lines must run before anything imports `app`. Settings() reads the
# environment when app.core.config is first imported, and environment variables
# beat .env, so the real database path and the real API key can never load.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["OPENAI_API_KEY"] = ""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (registers every table on Base.metadata)
from app.core.config import settings
from app.database.base import Base
from app.database.database import get_db
from app.main import app as fastapi_app
from app.models.enums import DiscoveryType

BACKEND_DIR = Path(__file__).resolve().parents[1]

# Where each AI function is *used*. Patch the name in the module that calls it,
# not in the module that defines it. If you rename a function or move the import,
# change it here and nowhere else.
AI_PATCH_TARGETS = {
    "discover": "app.services.discovery_service.discover_topics",
    "explore": "app.services.discovery_service.explore_topic",
    "connect": "app.services.connection_service.connect_topics",
}


# --------------------------------------------------------------------------
# Step 18: an isolated database
# --------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def real_database_untouched():
    """Fail the run if any test touched the real curiosity.db file."""
    path = BACKEND_DIR / "curiosity.db"
    before = path.stat().st_mtime_ns if path.exists() else None
    yield
    after = path.stat().st_mtime_ns if path.exists() else None
    assert before == after, (
        "The test run created or modified backend/curiosity.db. "
        "Something is using the real engine instead of the test database."
    )


@pytest.fixture
def test_engine():
    # StaticPool keeps one connection alive. An in-memory SQLite database exists
    # only inside its connection, so a second connection would see no tables.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db(test_engine):
    session = sessionmaker(bind=test_engine, autoflush=False)()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    # Overrides are keyed by the function object, so this only works because
    # app.database.database is imported under one name (Step 13).
    fastapi_app.dependency_overrides[get_db] = override_get_db

    # Deliberately NOT `with TestClient(...)`: entering it would run the app's
    # lifespan, which creates tables on the real engine.
    test_client = TestClient(fastapi_app)
    try:
        yield test_client
    finally:
        fastapi_app.dependency_overrides.clear()


# --------------------------------------------------------------------------
# Step 19: a fake AI
# --------------------------------------------------------------------------

class AttrDict(dict):
    """A dict whose keys also work as attributes: item['title'] and item.title."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as error:
            raise AttributeError(name) from error


def _count(args, kwargs, default):
    """Find the `count` argument whether it was passed by keyword or position."""
    if isinstance(kwargs.get("count"), int):
        return kwargs["count"]
    for value in reversed(args):
        if isinstance(value, int) and not isinstance(value, bool):
            return value
    return default


class FakeAI:
    """Replaces the three AI functions. Returns fixed, valid data and records calls."""

    def __init__(self):
        self.calls = []

    def calls_to(self, function):
        return [call for call in self.calls if call["function"] == function]

    def _record(self, function, count, args, kwargs):
        self.calls.append(
            {"function": function, "count": count, "args": args, "kwargs": kwargs}
        )

    def _items(self, label, count):
        types = list(DiscoveryType)
        return [
            AttrDict(
                title=f"Fake {label} {i + 1}",
                content=f"Fake content for {label} {i + 1}.",
                category="test",
                discovery_type=types[i % len(types)],
            )
            for i in range(count)
        ]

    def discover(self, *args, **kwargs):
        count = _count(args, kwargs, 5)
        self._record("discover", count, args, kwargs)
        return self._items("discovery", count)

    def explore(self, *args, **kwargs):
        count = _count(args, kwargs, 3)
        self._record("explore", count, args, kwargs)
        return self._items("branch", count)

    def connect(self, *args, **kwargs):
        self._record("connect", None, args, kwargs)
        return AttrDict(
            title="Fake connection",
            relationship="Fake connection",
            explanation="Fake explanation of how these two topics are connected.",
        )


@pytest.fixture(autouse=True)
def fake_ai(monkeypatch):
    """Applied to every test automatically. Tests can also request it by name."""
    fake = FakeAI()
    monkeypatch.setattr(AI_PATCH_TARGETS["discover"], fake.discover)
    monkeypatch.setattr(AI_PATCH_TARGETS["explore"], fake.explore)
    monkeypatch.setattr(AI_PATCH_TARGETS["connect"], fake.connect)
    # Belt and braces: if a test ever reaches the real client, it has no key.
    monkeypatch.setattr(settings, "openai_api_key", "", raising=False)
    return fake
