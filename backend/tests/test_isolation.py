"""Proves the Phase 4 safety nets work. If these pass, the other tests can be trusted."""
from app.core.config import settings
from app.models.discovery import Discovery
from tests.factories import make_discovery


# ---- Step 18: the database is isolated ------------------------------------

def test_settings_point_at_memory_not_the_real_file():
    assert settings.database_url == "sqlite://"


def test_session_uses_the_in_memory_database(db):
    assert str(db.get_bind().url) == "sqlite://"


def test_routes_read_from_the_test_database(client, db):
    """If the dependency override missed, the route would query the real engine and 404."""
    discovery = make_discovery(db, title="Only in the test database")

    response = client.get(f"/api/v1/discoveries/{discovery.id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Only in the test database"


def test_unknown_discovery_returns_404(client):
    assert client.get("/api/v1/discoveries/does-not-exist").status_code == 404


def test_data_does_not_leak_between_tests_part_1(db):
    make_discovery(db)
    assert db.query(Discovery).count() == 1


def test_data_does_not_leak_between_tests_part_2(db):
    # Passes in any order: every test starts with empty tables.
    assert db.query(Discovery).count() == 0


# ---- Step 19: the AI is fake ----------------------------------------------

def test_real_api_key_is_blank():
    assert getattr(settings, "openai_api_key", "") == ""


def test_explore_refresh_uses_the_fake_discoverer(client, fake_ai):
    response = client.post("/api/v1/explore/refresh")

    assert response.status_code in (200, 201)
    calls = fake_ai.calls_to("discover")
    assert len(calls) == 1
    assert len(response.json()) == calls[0]["count"]
    assert response.json()[0]["title"].startswith("Fake discovery")


def test_branching_uses_the_fake_explorer(client, db, fake_ai):
    parent = make_discovery(db)

    response = client.post(
        f"/api/v1/discoveries/{parent.id}/branches", json={"count": 2}
    )

    assert response.status_code in (200, 201)
    branches = response.json()
    assert len(fake_ai.calls_to("explore")) == 1
    assert len(branches) == fake_ai.calls_to("explore")[0]["count"]
    assert all(branch["parent_id"] == parent.id for branch in branches)
