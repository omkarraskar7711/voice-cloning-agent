"""
Unit + integration tests for Customer endpoints.
"""

import io
import pytest


VALID_CUSTOMER = {
    "name": "Rahul Sharma",
    "phone_number": "+919876543210",
    "language_preference": "hi",
    "consent_status": "given",
}


class TestCreateCustomer:
    def test_create_success(self, client):
        resp = client.post("/customers", json=VALID_CUSTOMER)
        assert resp.status_code == 201
        data = resp.json()
        assert data["phone_number"] == "+919876543210"
        assert data["consent_status"] == "given"

    def test_duplicate_phone_rejected(self, client):
        client.post("/customers", json=VALID_CUSTOMER)
        resp = client.post("/customers", json=VALID_CUSTOMER)
        assert resp.status_code == 409

    def test_invalid_phone_rejected(self, client):
        bad = {**VALID_CUSTOMER, "phone_number": "123"}
        resp = client.post("/customers", json=bad)
        assert resp.status_code == 422

    def test_empty_name_rejected(self, client):
        bad = {**VALID_CUSTOMER, "name": "A"}
        resp = client.post("/customers", json=bad)
        assert resp.status_code == 422


class TestGetCustomer:
    def test_get_existing(self, client):
        created = client.post("/customers", json=VALID_CUSTOMER).json()
        resp = client.get(f"/customers/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == created["id"]

    def test_get_nonexistent(self, client):
        resp = client.get("/customers/999999")
        assert resp.status_code == 404


class TestListCustomers:
    def test_list_returns_all(self, client):
        client.post("/customers", json=VALID_CUSTOMER)
        resp = client.get("/customers")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_by_name(self, client):
        client.post("/customers", json=VALID_CUSTOMER)
        resp = client.get("/customers?search=Rahul")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1


class TestUpdateCustomer:
    def test_update_name(self, client):
        created = client.post("/customers", json=VALID_CUSTOMER).json()
        resp = client.put(f"/customers/{created['id']}", json={"name": "Rahul Kumar"})
        assert resp.status_code == 200
        assert resp.json()["name"] == "Rahul Kumar"

    def test_update_nonexistent(self, client):
        resp = client.put("/customers/999999", json={"name": "Nobody"})
        assert resp.status_code == 404


class TestDeleteCustomer:
    def test_delete_existing(self, client):
        created = client.post("/customers", json=VALID_CUSTOMER).json()
        resp = client.delete(f"/customers/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_delete_nonexistent(self, client):
        resp = client.delete("/customers/999999")
        assert resp.status_code == 404


class TestCSVUpload:
    def _make_csv(self, rows: list[str]) -> bytes:
        header = "name,phone_number,language_preference,consent_status"
        lines = [header] + rows
        return "\n".join(lines).encode()

    def test_valid_csv_upload(self, client):
        csv_bytes = self._make_csv(["Priya Patel,+917654321098,en,given"])
        resp = client.post(
            "/customers/upload",
            files={"file": ("customers.csv", io.BytesIO(csv_bytes), "text/csv")},
        )
        assert resp.status_code == 200
        assert resp.json()["created"] == 1

    def test_csv_skips_duplicates(self, client):
        csv_bytes = self._make_csv(["Priya Patel,+917654321098,en,given"])
        client.post("/customers/upload", files={"file": ("c.csv", io.BytesIO(csv_bytes), "text/csv")})
        resp = client.post("/customers/upload", files={"file": ("c.csv", io.BytesIO(csv_bytes), "text/csv")})
        assert resp.json()["skipped_duplicates"] == 1

    def test_csv_reports_invalid_rows(self, client):
        csv_bytes = self._make_csv(["Bad,123,en,given"])  # invalid phone
        resp = client.post(
            "/customers/upload",
            files={"file": ("c.csv", io.BytesIO(csv_bytes), "text/csv")},
        )
        assert resp.json()["error_count"] == 1

    def test_missing_required_column(self, client):
        csv_bytes = b"name,email\nRahul,r@example.com"
        resp = client.post(
            "/customers/upload",
            files={"file": ("c.csv", io.BytesIO(csv_bytes), "text/csv")},
        )
        assert resp.status_code == 422
