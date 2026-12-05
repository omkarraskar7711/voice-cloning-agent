"""
Unit + integration tests for Callback endpoints.
"""

from datetime import datetime, timedelta, timezone
import pytest

CUSTOMER = {
    "name": "Callback Test User",
    "phone_number": "+911111111111",
    "consent_status": "given",
    "language_preference": "en",
}

CAMPAIGN = {
    "name": "Callback Campaign",
    "product_name": "CB Prod",
    "product_description": "Desc",
    "price": "Free",
    "benefits": "Good",
    "target_audience": "All",
    "pitch_script": "Hi...",
    "language": "en",
}


@pytest.fixture()
def ids(client):
    cust = client.post("/customers", json=CUSTOMER).json()
    camp = client.post("/campaigns", json=CAMPAIGN).json()
    return cust["id"], camp["id"]


def _future(hours: int = 2) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


class TestCreateCallback:
    def test_create_success(self, client, ids):
        cust_id, camp_id = ids
        payload = {
            "customer_id": cust_id,
            "campaign_id": camp_id,
            "scheduled_at": _future(),
            "reason": "Customer requested callback after 2 hours",
        }
        resp = client.post("/callbacks", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "scheduled"
        assert data["customer_id"] == cust_id

    def test_past_date_rejected(self, client, ids):
        cust_id, camp_id = ids
        past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        payload = {"customer_id": cust_id, "campaign_id": camp_id, "scheduled_at": past}
        resp = client.post("/callbacks", json=payload)
        assert resp.status_code == 422


class TestListCallbacks:
    def test_list_all(self, client, ids):
        cust_id, camp_id = ids
        client.post("/callbacks", json={"customer_id": cust_id, "campaign_id": camp_id, "scheduled_at": _future()})
        resp = client.get("/callbacks")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_filter_by_customer(self, client, ids):
        cust_id, camp_id = ids
        client.post("/callbacks", json={"customer_id": cust_id, "campaign_id": camp_id, "scheduled_at": _future()})
        resp = client.get(f"/callbacks?customer_id={cust_id}")
        assert resp.json()["total"] >= 1


class TestUpdateCallback:
    def test_mark_completed(self, client, ids):
        cust_id, camp_id = ids
        cb = client.post(
            "/callbacks",
            json={"customer_id": cust_id, "campaign_id": camp_id, "scheduled_at": _future()},
        ).json()
        resp = client.put(f"/callbacks/{cb['id']}", json={"status": "completed"})
        assert resp.status_code == 200
        assert resp.json()["status"] == "completed"


class TestDeleteCallback:
    def test_delete(self, client, ids):
        cust_id, camp_id = ids
        cb = client.post(
            "/callbacks",
            json={"customer_id": cust_id, "campaign_id": camp_id, "scheduled_at": _future()},
        ).json()
        resp = client.delete(f"/callbacks/{cb['id']}")
        assert resp.status_code == 200
        assert resp.json()["success"] is True
