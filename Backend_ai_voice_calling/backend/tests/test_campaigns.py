"""
Unit + integration tests for Campaign endpoints.
"""

import pytest

VALID_CAMPAIGN = {
    "name": "Summer Health Drive",
    "product_name": "HealthPlus Insurance",
    "product_description": "Comprehensive health coverage for families.",
    "price": "₹999/month",
    "benefits": "Cashless hospitalisation, free OPD, 24x7 support",
    "target_audience": "Families aged 25-55",
    "pitch_script": "Hello, I'm calling about HealthPlus Insurance...",
    "language": "en",
}


class TestCreateCampaign:
    def test_create_success(self, client):
        resp = client.post("/campaigns", json=VALID_CAMPAIGN)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Summer Health Drive"
        assert data["status"] == "draft"

    def test_empty_name_rejected(self, client):
        bad = {**VALID_CAMPAIGN, "name": ""}
        resp = client.post("/campaigns", json=bad)
        assert resp.status_code == 422


class TestListCampaigns:
    def test_list_all(self, client):
        client.post("/campaigns", json=VALID_CAMPAIGN)
        resp = client.get("/campaigns")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_filter_by_status(self, client):
        client.post("/campaigns", json=VALID_CAMPAIGN)
        resp = client.get("/campaigns?status=draft")
        assert resp.status_code == 200
        for item in resp.json()["items"]:
            assert item["status"] == "draft"


class TestStartStopCampaign:
    def test_start_draft_campaign(self, client):
        created = client.post("/campaigns", json=VALID_CAMPAIGN).json()
        resp = client.post(f"/campaigns/{created['id']}/start")
        assert resp.status_code == 200
        assert resp.json()["status"] == "active"

    def test_stop_active_campaign(self, client):
        created = client.post("/campaigns", json=VALID_CAMPAIGN).json()
        client.post(f"/campaigns/{created['id']}/start")
        resp = client.post(f"/campaigns/{created['id']}/stop")
        assert resp.status_code == 200
        assert resp.json()["status"] == "paused"

    def test_start_already_active_fails(self, client):
        created = client.post("/campaigns", json=VALID_CAMPAIGN).json()
        client.post(f"/campaigns/{created['id']}/start")
        resp = client.post(f"/campaigns/{created['id']}/start")
        assert resp.status_code == 400

    def test_start_nonexistent_campaign(self, client):
        resp = client.post("/campaigns/999999/start")
        assert resp.status_code == 404


class TestUpdateDeleteCampaign:
    def test_update_name(self, client):
        created = client.post("/campaigns", json=VALID_CAMPAIGN).json()
        resp = client.put(f"/campaigns/{created['id']}", json={"name": "Winter Drive"})
        assert resp.status_code == 200
        assert resp.json()["name"] == "Winter Drive"

    def test_delete(self, client):
        created = client.post("/campaigns", json=VALID_CAMPAIGN).json()
        resp = client.delete(f"/campaigns/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["success"] is True
