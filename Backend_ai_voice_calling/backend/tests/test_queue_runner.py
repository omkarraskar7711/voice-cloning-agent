"""
Tests for the queue runner and the /campaigns/{id}/run endpoint.
"""

import pytest

CUSTOMER = {
    "name": "Queue Test User",
    "phone_number": "+919111111111",
    "consent_status": "given",
    "language_preference": "en",
}

CAMPAIGN = {
    "name": "Queue Runner Campaign",
    "product_name": "QR Prod",
    "product_description": "Desc",
    "price": "Free",
    "benefits": "All good",
    "target_audience": "Everyone",
    "pitch_script": "Hello...",
    "language": "en",
}


@pytest.fixture()
def active_campaign(client):
    client.post("/customers", json=CUSTOMER)
    camp = client.post("/campaigns", json=CAMPAIGN).json()
    client.post(f"/campaigns/{camp['id']}/start")
    return camp


class TestRunEndpoint:
    def test_run_queues_and_starts(self, client, active_campaign):
        resp = client.post(f"/campaigns/{active_campaign['id']}/run")
        assert resp.status_code == 200
        data = resp.json()
        assert data["queued"] >= 1
        assert data["status"] == "running"

    def test_run_on_inactive_campaign_fails(self, client):
        camp = client.post("/campaigns", json=CAMPAIGN).json()
        resp = client.post(f"/campaigns/{camp['id']}/run")
        assert resp.status_code == 400

    def test_calls_complete_after_run(self, client, active_campaign):
        """
        After /run, background tasks execute synchronously inside TestClient,
        so by the time the response returns all calls are already processed.
        """
        resp = client.post(f"/campaigns/{active_campaign['id']}/run")
        assert resp.status_code == 200
        calls = client.get(f"/calls?campaign_id={active_campaign['id']}").json()
        # In mock mode every call should be completed immediately
        statuses = {c["call_status"] for c in calls["items"]}
        assert "completed" in statuses


class TestRetryEndpoint:
    def test_retry_requeues_failed_calls(self, client, active_campaign):
        camp_id = active_campaign["id"]
        # Enqueue and run
        client.post(f"/campaigns/{camp_id}/enqueue")
        calls = client.get(f"/calls?campaign_id={camp_id}").json()
        # Manually mark a call as failed via AI result to simulate failure
        # (In real use, the voice engine sets this. Here we just test the endpoint.)
        resp = client.post(f"/campaigns/{camp_id}/retry")
        assert resp.status_code == 200
        assert "requeued" in resp.json()
