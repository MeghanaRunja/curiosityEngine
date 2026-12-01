
import pytest
from fastapi.testclient import TestClient


class TestDiscoveryAPI:
    """Tests for /api/v1/discoveries"""

    def test_create_discovery(self, client):
        response = client.post(
            "/api/v1/discoveries",
            json={
                "topic": "Why are the oceans blue?",
                "category": "Science"
            }
        )

        assert response.status_code in (200, 201)

        data = response.json()
        assert "id" in data
        assert "content" in data
        assert data["category"] == "Science"
        assert data["discovery_type"] == "question"

    def test_create_discovery_missing_topic(self, client):
        response = client.post(
            "/api/v1/discoveries",
            json={"category": "Science"}
        )

        assert response.status_code == 422

    def test_create_discovery_missing_category(self, client):
        # Category is optional in DiscoveryCreate.
        # The service/model must still provide a valid DB value.
        response = client.post(
            "/api/v1/discoveries",
            json={"topic": "Why are oceans blue?"}
        )

        assert response.status_code in (200, 201)

    def test_create_discovery_empty_request(self, client):
        response = client.post(
            "/api/v1/discoveries",
            json={}
        )

        assert response.status_code == 422

    def test_retrieve_discovery(self, client):
        create_response = client.post(
            "/api/v1/discoveries",
            json={
                "topic": "How do volcanoes form?",
                "category": "Science"
            }
        )

        discovery_id = create_response.json()["id"]

        response = client.get(
            f"/api/v1/discoveries/{discovery_id}"
        )

        assert response.status_code == 200
        assert response.json()["id"] == discovery_id

    def test_retrieve_nonexistent_discovery(self, client):
        response = client.get(
            "/api/v1/discoveries/nonexistent-id"
        )

        assert response.status_code == 404

    def test_branch_discovery(self, client):
        create_response = client.post(
            "/api/v1/discoveries",
            json={
                "topic": "How does the human brain work?",
                "category": "Science"
            }
        )

        discovery_id = create_response.json()["id"]

        response = client.post(
            f"/api/v1/discoveries/{discovery_id}/branches",
            json={"count": 3}
        )

        assert response.status_code == 200
        assert len(response.json()) == 3

    def test_branch_nonexistent_discovery(self, client):
        response = client.post(
            "/api/v1/discoveries/nonexistent-id/branches",
            json={"count": 3}
        )

        assert response.status_code == 404

    def test_branch_invalid_count(self, client):
        create_response = client.post(
            "/api/v1/discoveries",
            json={
                "topic": "What is gravity?",
                "category": "Science"
            }
        )

        discovery_id = create_response.json()["id"]

        response = client.post(
            f"/api/v1/discoveries/{discovery_id}/branches",
            json={"count": 20}
        )

        assert response.status_code == 422


class TestConnectionAPI:
    """Tests for /api/v1/connections"""

    def test_list_connections(self, client):
        response = client.get("/api/v1/connections")

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_generate_connections(self, client):
        discovery_ids = []

        for topic in [
            "How does the ocean work?",
            "How does climate change affect oceans?"
        ]:
            result = client.post(
                "/api/v1/discoveries",
                json={
                    "topic": topic,
                    "category": "Science"
                }
            )

            assert result.status_code in (200, 201)
            discovery_ids.append(result.json()["id"])

        response = client.post(
            "/api/v1/connections/generate",
            json={"discovery_ids": discovery_ids}
        )

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_retrieve_nonexistent_connection(self, client):
        response = client.get(
            "/api/v1/connections/nonexistent-id"
        )

        assert response.status_code == 404

    def test_explore_nonexistent_connection(self, client):
        response = client.post(
            "/api/v1/connections/nonexistent-id/explore"
        )

        assert response.status_code == 404


class TestExplorationAPI:
    """Tests for /api/v1/explorations"""

    def test_get_exploration(self, client):
        create_response = client.post(
            "/api/v1/discoveries",
            json={
                "topic": "Why are the oceans blue?",
                "category": "Science"
            }
        )

        exploration_id = create_response.json()["exploration_id"]

        response = client.get(
            f"/api/v1/explorations/{exploration_id}"
        )

        assert response.status_code == 200

        data = response.json()

        assert data["id"] == exploration_id
        assert "title" in data
        assert "discoveries" in data
        assert isinstance(data["discoveries"], list)

    def test_get_nonexistent_exploration(self, client):
        response = client.get(
            "/api/v1/explorations/nonexistent-id"
        )

        assert response.status_code == 404


class TestExploreAPI:
    """Tests for /api/v1/explore"""

    def test_get_explore_feed(self, client):
        response = client.get("/api/v1/explore")

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_explore_feed_with_limit(self, client):
        response = client.get(
            "/api/v1/explore?limit=5"
        )

        assert response.status_code == 200
        assert len(response.json()) <= 5

    def test_explore_feed_limit_upper_bound(self, client):
        response = client.get(
            "/api/v1/explore?limit=200"
        )

        assert response.status_code == 200
        assert len(response.json()) <= 100

    def test_explore_feed_limit_lower_bound(self, client):
        response = client.get(
            "/api/v1/explore?limit=0"
        )

        assert response.status_code == 200


class TestSavedItemsAPI:
    """Tests for /api/v1/saved"""

    def test_list_saved_items(self, client):
        response = client.get("/api/v1/saved")

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_save_discovery(self, client):
        create_response = client.post(
            "/api/v1/discoveries",
            json={
                "topic": "How do stars form?",
                "category": "Astronomy"
            }
        )

        discovery_id = create_response.json()["id"]

        response = client.post(
            "/api/v1/saved",
            json={
                "item_type": "discovery",
                "discovery_id": discovery_id
            }
        )

        assert response.status_code in (200, 201)

        data = response.json()
        assert "id" in data

    def test_search_saved_items(self, client):
        response = client.get(
            "/api/v1/saved/search",
            params={"q": "ocean"}
        )

        assert response.status_code == 200

    def test_search_saved_items_no_results(self, client):
        response = client.get(
            "/api/v1/saved/search",
            params={"q": "nonexistent-topic-123"}
        )

        assert response.status_code == 200
        assert response.json() == []

    def test_search_saved_items_missing_query(self, client):
        response = client.get(
            "/api/v1/saved/search"
        )

        assert response.status_code == 422

    def test_remove_nonexistent_saved_item(self, client):
        response = client.delete(
            "/api/v1/saved/nonexistent-id"
        )

        assert response.status_code == 404
