"""
Unit + integration tests for Call and Analytics endpoints.
"""

import pytest

CUSTOMER = {
    "name": "Test User",
    "phone_number": "+911234567890",
    "consent_status": "given",
    "language_preference": "en",
}

CAMPAIGN = {
    "name": "Test Campaign",
    "product_name": "TestProd",
    "product_description": "Description",
    "price": "Free",
    "benefits": "All good",
    "target_audience": "Everyone",
    "pitch_script": "Hello...",
    "language": "en",
}


@pytest.fixture()
def setup_campaign_customer(client):
    cust = client.post("/customers", json=CUSTOMER).json()
    camp = client.post("/campaigns", json=CAMPAIGN).json()
    client.post(f"/campaigns/{camp['id']}/start")
    return cust, camp


class TestCallQueue:
    def test_enqueue_calls(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        resp = client.post(f"/campaigns/{camp['id']}/enqueue")
        assert resp.status_code == 200
        assert resp.json()["queued"] >= 1

    def test_enqueue_inactive_campaign_fails(self, client):
        camp = client.post("/campaigns", json=CAMPAIGN).json()
        resp = client.post(f"/campaigns/{camp['id']}/enqueue")
        assert resp.status_code == 400


class TestCallLogs:
    def test_list_calls(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        client.post(f"/campaigns/{camp['id']}/enqueue")
        resp = client.get("/calls")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_get_call_by_id(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        client.post(f"/campaigns/{camp['id']}/enqueue")
        calls = client.get("/calls").json()
        first_id = calls["items"][0]["id"]
        resp = client.get(f"/calls/{first_id}")
        assert resp.status_code == 200
        assert resp.json()["id"] == first_id

    def test_get_nonexistent_call(self, client):
        resp = client.get("/calls/999999")
        assert resp.status_code == 404


class TestInitiateCall:
    def test_mock_call_completes(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        client.post(f"/campaigns/{camp['id']}/enqueue")
        calls = client.get("/calls").json()
        call_id = calls["items"][0]["id"]
        resp = client.post(f"/calls/{call_id}/initiate")
        assert resp.status_code == 200
        data = resp.json()
        assert data["call_status"] == "completed"
        assert data["transcript"] is not None

    def test_call_without_consent_blocked(self, client):
        # Customer without consent
        no_consent = {**CUSTOMER, "phone_number": "+919000000001", "consent_status": "pending"}
        cust = client.post("/customers", json=no_consent).json()
        camp = client.post("/campaigns", json=CAMPAIGN).json()
        client.post(f"/campaigns/{camp['id']}/start")

        # Manually create a call log via enqueue (won't create for pending consent)
        enqueued = client.post(f"/campaigns/{camp['id']}/enqueue").json()
        # No calls should be queued for pending-consent customer
        assert enqueued["queued"] == 0


class TestAIResult:
    def test_ai_result_applied(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        client.post(f"/campaigns/{camp['id']}/enqueue")
        call_id = client.get("/calls").json()["items"][0]["id"]
        client.post(f"/calls/{call_id}/initiate")

        payload = {
            "transcript": "Full conversation...",
            "intent": "purchase",
            "sentiment": "positive",
            "final_outcome": "interested",
            "outcome_notes": "Very keen on buying.",
        }
        resp = client.post(f"/calls/{call_id}/ai-result", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["intent"] == "purchase"
        assert data["sentiment"] == "positive"


class TestAnalytics:
    def test_analytics_returns_data(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        client.post(f"/campaigns/{camp['id']}/enqueue")
        resp = client.get("/analytics")
        assert resp.status_code == 200
        assert "total_calls" in resp.json()

    def test_analytics_filtered_by_campaign(self, client, setup_campaign_customer):
        _, camp = setup_campaign_customer
        client.post(f"/campaigns/{camp['id']}/enqueue")
        resp = client.get(f"/analytics?campaign_id={camp['id']}")
        assert resp.status_code == 200
