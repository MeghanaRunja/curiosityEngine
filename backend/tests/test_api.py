"""API behaviour with a fake AI (see conftest.py). No network, no real database."""
from datetime import datetime

import pytest
from sqlalchemy import select

from app.core.errors import AIResponseError, AIUnavailableError
from app.models.connection import Connection
from app.models.discovery import Discovery
from app.models.exploration import Exploration
from app.models.saved_item import SavedItem
from tests.factories import make_connection, make_discovery, make_exploration


def count(db, model):
    return len(db.scalars(select(model)).all())


def ai_raises(monkeypatch, target, error):
    def boom(*args, **kwargs):
        raise error

    monkeypatch.setattr(target, boom)


class TestHealth:
    def test_health(self, client):
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        assert response.json()["database"] == "connected"


class TestExploreAPI:
    def test_refresh_generates_a_batch(self, client, db, fake_ai):
        response = client.post("/api/v1/explore/refresh")

        assert response.status_code == 201
        items = response.json()
        assert len(items) == 5
        assert all(item["title"].startswith("Fake discovery") for item in items)
        assert len({item["discovery_type"] for item in items}) > 1  # mixed types
        assert len(fake_ai.calls_to("discover")) == 1
        assert fake_ai.calls_to("discover")[0]["kwargs"]["seed"] is None
        assert count(db, Discovery) == 5

    def test_refresh_batches_are_unopened(self, client):
        items = client.post("/api/v1/explore/refresh").json()

        assert all(item["parent_id"] is None for item in items)
        assert all(item["exploration_id"] is None for item in items)

    def test_refresh_count(self, client):
        assert len(client.post("/api/v1/explore/refresh?count=2").json()) == 2

    @pytest.mark.parametrize("count_value", [0, 11])
    def test_refresh_count_is_validated(self, client, count_value):
        response = client.post(f"/api/v1/explore/refresh?count={count_value}")

        assert response.status_code == 422

    def test_feed_is_read_only(self, client, db, fake_ai):
        response = client.get("/api/v1/explore")

        assert response.status_code == 200
        assert response.json() == []
        assert fake_ai.calls == []
        assert count(db, Discovery) == 0

    def test_feed_lists_only_unopened_discoveries(self, client, db):
        unopened = make_discovery(db, title="Unopened")
        exploration = make_exploration(db)
        make_discovery(db, title="Opened root", exploration_id=exploration.id)
        make_discovery(
            db, title="A branch", parent_id=unopened.id, exploration_id=exploration.id
        )

        titles = [item["title"] for item in client.get("/api/v1/explore").json()]

        assert titles == ["Unopened"]

    def test_feed_limit(self, client, db):
        for number in range(4):
            make_discovery(db, title=f"Card {number}")

        assert len(client.get("/api/v1/explore?limit=2").json()) == 2

    @pytest.mark.parametrize("limit", [0, 101])
    def test_feed_limit_is_validated(self, client, limit):
        assert client.get(f"/api/v1/explore?limit={limit}").status_code == 422


class TestDiscoveryAPI:
    def test_create_from_seed_topic(self, client, fake_ai):
        response = client.post(
            "/api/v1/discoveries", json={"topic": "deep ocean"}
        )

        assert response.status_code == 201
        assert len(response.json()) == 5
        assert fake_ai.calls_to("discover")[0]["kwargs"]["seed"] == "deep ocean"

    @pytest.mark.parametrize("body", [{}, {"topic": ""}, {"topic": "x"}])
    def test_create_validates_the_topic(self, client, body):
        assert client.post("/api/v1/discoveries", json=body).status_code == 422

    def test_retrieve(self, client, db):
        discovery = make_discovery(db, title="Findable")

        response = client.get(f"/api/v1/discoveries/{discovery.id}")

        assert response.status_code == 200
        assert response.json()["title"] == "Findable"

    def test_retrieve_missing_is_404(self, client):
        response = client.get("/api/v1/discoveries/nonexistent-id")

        assert response.status_code == 404
        assert response.json() == {"detail": "Discovery not found"}

    def test_first_branch_starts_an_exploration(self, client, db, fake_ai):
        parent = make_discovery(db, title="Starting card")

        response = client.post(f"/api/v1/discoveries/{parent.id}/branches", json={})

        assert response.status_code == 201
        branches = response.json()
        assert len(branches) == 3  # default count
        assert all(branch["parent_id"] == parent.id for branch in branches)
        db.refresh(parent)
        assert parent.exploration_id is not None
        assert {branch["exploration_id"] for branch in branches} == {
            parent.exploration_id
        }
        assert count(db, Exploration) == 1
        assert fake_ai.calls_to("explore")[0]["count"] == 3

    def test_branching_from_a_branch_reuses_the_exploration(self, client, db):
        parent = make_discovery(db)
        first = client.post(
            f"/api/v1/discoveries/{parent.id}/branches", json={"count": 2}
        ).json()

        second = client.post(
            f"/api/v1/discoveries/{first[0]['id']}/branches", json={"count": 2}
        ).json()

        assert count(db, Exploration) == 1
        assert {item["exploration_id"] for item in first + second} == {
            first[0]["exploration_id"]
        }
        assert second[0]["parent_id"] == first[0]["id"]

    def test_branching_updates_the_exploration_timestamp(self, client, db):
        parent = make_discovery(db)
        client.post(f"/api/v1/discoveries/{parent.id}/branches", json={})
        db.refresh(parent)
        exploration = db.get(Exploration, parent.exploration_id)
        exploration.updated_at = datetime(2000, 1, 1)
        db.commit()

        client.post(f"/api/v1/discoveries/{parent.id}/branches", json={})

        db.refresh(exploration)
        assert exploration.updated_at > datetime(2000, 1, 1)

    def test_branching_twice_adds_a_second_set(self, client, db):
        parent = make_discovery(db)

        for _ in range(2):
            client.post(f"/api/v1/discoveries/{parent.id}/branches", json={})

        assert count(db, Discovery) == 1 + 3 + 3

    def test_branch_missing_parent_is_404(self, client):
        response = client.post(
            "/api/v1/discoveries/nonexistent-id/branches", json={"count": 3}
        )

        assert response.status_code == 404

    @pytest.mark.parametrize("branch_count", [0, 11])
    def test_branch_count_is_validated(self, client, db, branch_count):
        parent = make_discovery(db)

        response = client.post(
            f"/api/v1/discoveries/{parent.id}/branches", json={"count": branch_count}
        )

        assert response.status_code == 422

    def test_failed_branching_writes_nothing(self, client, db, monkeypatch):
        parent = make_discovery(db)
        ai_raises(
            monkeypatch,
            "app.services.discovery_service.explore_topic",
            AIUnavailableError("down"),
        )

        response = client.post(f"/api/v1/discoveries/{parent.id}/branches", json={})

        assert response.status_code == 503
        assert count(db, Discovery) == 1
        assert count(db, Exploration) == 0


class TestExplorationAPI:
    def test_get_exploration_returns_the_path(self, client, db):
        parent = make_discovery(db, title="Root")
        client.post(f"/api/v1/discoveries/{parent.id}/branches", json={"count": 2})
        db.refresh(parent)

        response = client.get(f"/api/v1/explorations/{parent.exploration_id}")

        assert response.status_code == 200
        body = response.json()
        assert body["title"] == "Root"
        assert len(body["discoveries"]) == 3  # the parent plus two children
        children = [d for d in body["discoveries"] if d["parent_id"] == parent.id]
        assert len(children) == 2

    def test_missing_exploration_is_404(self, client):
        assert client.get("/api/v1/explorations/nonexistent-id").status_code == 404


class TestSavedAPI:
    def test_save_a_discovery(self, client, db):
        discovery = make_discovery(db)

        response = client.post(
            "/api/v1/saved",
            json={"item_type": "discovery", "discovery_id": discovery.id},
        )

        assert response.status_code == 201
        assert response.json()["discovery_id"] == discovery.id

    def test_saving_twice_returns_the_same_item(self, client, db):
        discovery = make_discovery(db)
        body = {"item_type": "discovery", "discovery_id": discovery.id}

        first = client.post("/api/v1/saved", json=body)
        second = client.post("/api/v1/saved", json=body)

        assert (first.status_code, second.status_code) == (201, 200)
        assert first.json()["id"] == second.json()["id"]
        assert count(db, SavedItem) == 1

    def test_save_a_connection(self, client, db):
        connection = make_connection(db, make_discovery(db), make_discovery(db))

        response = client.post(
            "/api/v1/saved",
            json={"item_type": "connection", "connection_id": connection.id},
        )

        assert response.status_code == 201

    @pytest.mark.parametrize(
        "body",
        [
            {"item_type": "discovery"},
            {"item_type": "discovery", "discovery_id": "a", "connection_id": "b"},
            {"item_type": "connection", "discovery_id": "a"},
            {"item_type": "banana", "discovery_id": "a"},
            {},
        ],
    )
    def test_invalid_bodies_are_422(self, client, body):
        assert client.post("/api/v1/saved", json=body).status_code == 422

    def test_saving_a_missing_target_is_404(self, client):
        response = client.post(
            "/api/v1/saved",
            json={"item_type": "discovery", "discovery_id": "nonexistent-id"},
        )

        assert response.status_code == 404

    def test_list_includes_titles_for_both_kinds(self, client, db):
        discovery = make_discovery(db, title="Saved discovery", category="physics")
        connection = make_connection(
            db, discovery, make_discovery(db), title="Saved link"
        )
        for body in (
            {"item_type": "discovery", "discovery_id": discovery.id},
            {"item_type": "connection", "connection_id": connection.id},
        ):
            client.post("/api/v1/saved", json=body)

        items = client.get("/api/v1/saved").json()

        assert {item["title"] for item in items} == {"Saved discovery", "Saved link"}
        assert all(item["summary"] for item in items)

    def test_list_filters(self, client, db):
        physics = make_discovery(db, title="P", category="physics")
        biology = make_discovery(db, title="B", category="biology")
        link = make_connection(db, physics, biology)
        for body in (
            {"item_type": "discovery", "discovery_id": physics.id},
            {"item_type": "discovery", "discovery_id": biology.id},
            {"item_type": "connection", "connection_id": link.id},
        ):
            client.post("/api/v1/saved", json=body)

        by_type = client.get("/api/v1/saved?item_type=connection").json()
        by_category = client.get("/api/v1/saved?category=physics").json()

        assert [item["item_type"] for item in by_type] == ["connection"]
        assert [item["title"] for item in by_category] == ["P"]
        assert client.get("/api/v1/saved?item_type=banana").status_code == 422

    def test_delete(self, client, db):
        discovery = make_discovery(db)
        saved = client.post(
            "/api/v1/saved",
            json={"item_type": "discovery", "discovery_id": discovery.id},
        ).json()

        first = client.delete(f"/api/v1/saved/{saved['id']}")
        second = client.delete(f"/api/v1/saved/{saved['id']}")

        assert first.status_code == 204
        assert first.content == b""
        assert second.status_code == 404
        assert db.get(Discovery, discovery.id) is not None  # only the bookmark went

    def test_search_matches_title_and_content(self, client, db):
        by_title = make_discovery(db, title="Octopus hearts", content="Three of them.")
        by_content = make_discovery(db, title="Cephalopods", content="An octopus ink.")
        other = make_discovery(db, title="Volcanoes", content="Hot rock.")
        for discovery in (by_title, by_content, other):
            client.post(
                "/api/v1/saved",
                json={"item_type": "discovery", "discovery_id": discovery.id},
            )

        titles = {
            item["title"]
            for item in client.get("/api/v1/saved/search", params={"q": "octopus"}).json()
        }

        assert titles == {"Octopus hearts", "Cephalopods"}

    def test_search_covers_saved_connections(self, client, db):
        link = make_connection(
            db, make_discovery(db), make_discovery(db), title="Reefs and cities"
        )
        client.post(
            "/api/v1/saved",
            json={"item_type": "connection", "connection_id": link.id},
        )

        found = client.get("/api/v1/saved/search", params={"q": "reefs"}).json()

        assert [item["title"] for item in found] == ["Reefs and cities"]

    def test_search_only_returns_saved_items(self, client, db):
        make_discovery(db, title="Octopus hearts")  # never saved

        assert client.get("/api/v1/saved/search", params={"q": "octopus"}).json() == []

    def test_search_treats_percent_literally(self, client, db):
        plain = make_discovery(db, title="Plain title")
        percent = make_discovery(db, title="100% certain")
        for discovery in (plain, percent):
            client.post(
                "/api/v1/saved",
                json={"item_type": "discovery", "discovery_id": discovery.id},
            )

        found = client.get("/api/v1/saved/search", params={"q": "%"}).json()

        assert [item["title"] for item in found] == ["100% certain"]

    def test_search_requires_a_query(self, client):
        assert client.get("/api/v1/saved/search").status_code == 422
        assert client.get("/api/v1/saved/search?q=").status_code == 422


class TestConnectionAPI:
    def three_discoveries(self, db):
        return [make_discovery(db, title=f"Topic {n}") for n in range(3)]

    def test_generate_connects_every_pair(self, client, db, fake_ai):
        ids = [d.id for d in self.three_discoveries(db)]

        response = client.post("/api/v1/connections/generate", json={"discovery_ids": ids})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 3
        assert len(fake_ai.calls_to("connect")) == 3
        assert count(db, Connection) == 3
        assert all(item["discovery_a_title"].startswith("Topic") for item in body)
        assert all(item["created_at"] for item in body)

    def test_generating_again_makes_no_new_calls(self, client, db, fake_ai):
        ids = [d.id for d in self.three_discoveries(db)]
        client.post("/api/v1/connections/generate", json={"discovery_ids": ids})

        again = client.post(
            "/api/v1/connections/generate", json={"discovery_ids": list(reversed(ids))}
        )

        assert len(again.json()) == 3
        assert len(fake_ai.calls_to("connect")) == 3  # still just the first run
        assert count(db, Connection) == 3

    def test_only_new_pairs_are_generated(self, client, db, fake_ai):
        first, second, third = self.three_discoveries(db)
        client.post(
            "/api/v1/connections/generate",
            json={"discovery_ids": [first.id, second.id]},
        )

        response = client.post(
            "/api/v1/connections/generate",
            json={"discovery_ids": [first.id, second.id, third.id]},
        )

        assert len(response.json()) == 3
        assert len(fake_ai.calls_to("connect")) == 1 + 2

    @pytest.mark.parametrize(
        "ids", [[], ["only-one"], ["a", "b", "c", "d", "e", "f", "g"], ["a", "a"]]
    )
    def test_generate_validates_the_id_list(self, client, ids):
        response = client.post("/api/v1/connections/generate", json={"discovery_ids": ids})

        assert response.status_code == 422

    def test_generate_with_unknown_id_is_404(self, client, db):
        known = make_discovery(db)

        response = client.post(
            "/api/v1/connections/generate",
            json={"discovery_ids": [known.id, "nonexistent-id"]},
        )

        assert response.status_code == 404

    def test_a_failure_part_way_stores_nothing(self, client, db, monkeypatch, fake_ai):
        ids = [d.id for d in self.three_discoveries(db)]
        calls = []

        def second_call_fails(**kwargs):
            calls.append(kwargs)
            if len(calls) == 2:
                raise AIUnavailableError("down")
            return fake_ai.connect(**kwargs)

        monkeypatch.setattr(
            "app.services.connection_service.connect_topics", second_call_fails
        )

        response = client.post("/api/v1/connections/generate", json={"discovery_ids": ids})

        assert response.status_code == 503
        assert count(db, Connection) == 0

    def test_list_and_retrieve(self, client, db):
        a, b = make_discovery(db, title="Reefs"), make_discovery(db, title="Cities")
        connection = make_connection(db, a, b, title="Complex systems")

        listed = client.get("/api/v1/connections").json()
        one = client.get(f"/api/v1/connections/{connection.id}")

        assert [item["title"] for item in listed] == ["Complex systems"]
        assert one.status_code == 200
        assert {one.json()["discovery_a_title"], one.json()["discovery_b_title"]} == {
            "Reefs",
            "Cities",
        }

    def test_empty_list(self, client):
        assert client.get("/api/v1/connections").json() == []

    def test_retrieve_missing_is_404(self, client):
        assert client.get("/api/v1/connections/nonexistent-id").status_code == 404

    def test_explore_a_connection_starts_an_exploration(self, client, db):
        connection = make_connection(
            db,
            make_discovery(db),
            make_discovery(db),
            title="Complex systems",
            explanation="Both are systems.",
        )

        response = client.post(f"/api/v1/connections/{connection.id}/explore")

        assert response.status_code == 201
        root = response.json()
        assert root["title"] == "Complex systems"
        assert root["content"] == "Both are systems."
        assert root["parent_id"] is None
        assert root["exploration_id"] is not None

        # From here it is an ordinary discovery: it can be branched.
        branch = client.post(f"/api/v1/discoveries/{root['id']}/branches", json={})
        assert branch.status_code == 201
        assert count(db, Exploration) == 1

    def test_explore_missing_connection_is_404(self, client):
        assert client.post("/api/v1/connections/nonexistent-id/explore").status_code == 404


class TestAIOutage:
    """The design rule: saving and reading keep working when the AI is down."""

    @pytest.fixture(autouse=True)
    def ai_is_down(self, monkeypatch):
        for target in (
            "app.services.discovery_service.discover_topics",
            "app.services.discovery_service.explore_topic",
            "app.services.connection_service.connect_topics",
        ):
            ai_raises(monkeypatch, target, AIUnavailableError("down"))

    def test_generation_endpoints_return_503(self, client, db):
        discovery = make_discovery(db)
        other = make_discovery(db)

        responses = [
            client.post("/api/v1/explore/refresh"),
            client.post("/api/v1/discoveries", json={"topic": "deep ocean"}),
            client.post(f"/api/v1/discoveries/{discovery.id}/branches", json={}),
            client.post(
                "/api/v1/connections/generate",
                json={"discovery_ids": [discovery.id, other.id]},
            ),
        ]

        assert [r.status_code for r in responses] == [503] * 4
        assert all("detail" in r.json() for r in responses)

    def test_unusable_ai_answers_return_502(self, client, monkeypatch):
        ai_raises(
            monkeypatch,
            "app.services.discovery_service.discover_topics",
            AIResponseError("bad shape"),
        )

        assert client.post("/api/v1/explore/refresh").status_code == 502

    def test_reading_and_saving_still_work(self, client, db):
        discovery = make_discovery(db)

        assert client.get("/api/v1/explore").status_code == 200
        assert client.get(f"/api/v1/discoveries/{discovery.id}").status_code == 200
        saved = client.post(
            "/api/v1/saved",
            json={"item_type": "discovery", "discovery_id": discovery.id},
        )
        assert saved.status_code == 201
        assert client.get("/api/v1/saved").status_code == 200
        assert client.delete(f"/api/v1/saved/{saved.json()['id']}").status_code == 204
