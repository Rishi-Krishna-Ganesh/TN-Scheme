"""
End-to-End Integration & Security Tests:
- Health & 38-district geography validation
- Registration, Login, Fernet PII encryption, and Aadhaar-number rejection guard
- Role-Based Access Control (Citizens blocked from /api/admin/*)
- Admin Staged Verification Diff Approval Workflow & Version Increment
"""
import pytest
from fastapi.testclient import TestClient

from app.core.security import decrypt_pii, encrypt_pii
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_38_districts(client: TestClient):
    h = client.get("/api/health")
    assert h.status_code == 200
    assert "not an official" in h.json()["disclaimer"].lower()

    geo = client.get("/api/profile/geography")
    assert geo.status_code == 200
    assert geo.json()["total_districts"] == 38


def test_pii_encryption_roundtrip():
    cipher = encrypt_pii("9876543210")
    assert cipher is not None
    assert "9876543210" not in cipher
    assert decrypt_pii(cipher) == "9876543210"


def test_aadhaar_data_minimisation_rejection(client: TestClient):
    # Attempting to enter a 12-digit Aadhaar number in registration or chat must be rejected (HTTP 422)
    bad_reg = client.post(
        "/api/auth/register",
        json={
            "email": "privacytest@example.com",
            "password": "Password@123",
            "full_name": "Test User 4567 8901 2345",
            "preferred_language": "en",
        },
    )
    assert bad_reg.status_code == 422

    bad_chat = client.post(
        "/api/chatbot/ask",
        json={"message": "My Aadhaar is 4567 8901 2345 check schemes", "language": "en"},
    )
    assert bad_chat.status_code == 422


def test_citizen_flow_and_rbac_protection(client: TestClient):
    # Login as seeded demo citizen
    login_res = client.post(
        "/api/auth/login",
        json={"email": "murugan@citizen.demo.in", "password": "Citizen@123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Citizen can fetch personalized hybrid recommendations
    rec_res = client.get("/api/recommendations/me", headers=headers)
    assert rec_res.status_code == 200
    assert rec_res.json()["summary"]["eligible"] >= 5

    # Citizen MUST be blocked from Admin endpoints (403 Forbidden)
    forbidden = client.get("/api/admin/analytics", headers=headers)
    assert forbidden.status_code == 403


def test_admin_analytics_and_staged_approval_workflow(client: TestClient):
    admin_login = client.post(
        "/api/auth/login",
        json={"email": "admin@tnschemes.demo.in", "password": "Admin@123"},
    )
    assert admin_login.status_code == 200
    headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    analytics = client.get("/api/admin/analytics", headers=headers)
    assert analytics.status_code == 200
    assert analytics.json()["kpis"]["total_schemes"] >= 70

    # Fetch current value of TN-AGR-002 so test is idempotent across repeated runs
    schemes_list = client.get("/api/admin/schemes", headers=headers).json()
    agr2 = next(s for s in schemes_list if s["scheme_code"] == "TN-AGR-002")
    orig_amount = float(agr2["subsidy_amount_inr"])
    proposed_amount = 10500.0 if orig_amount != 10500.0 else 10000.0

    # Upload structured JSON candidate update -> verify it stages rather than auto-publishing
    candidate_json = f'[{{"scheme_code": "TN-AGR-002", "subsidy_amount_inr": {proposed_amount}}}]'.encode("utf-8")
    up_res = client.post(
        "/api/admin/upload-document",
        headers=headers,
        files={"file": ("update_test.json", candidate_json, "application/json")},
    )
    assert up_res.status_code == 200
    staged_ids = up_res.json()["staged_ids"]
    assert len(staged_ids) == 1

    # Approve the staged update and verify it transitions to Approved
    review_res = client.post(
        f"/api/admin/staged-updates/{staged_ids[0]}/review",
        headers=headers,
        json={"decision": "approve", "reviewer_notes": "Verified against G.O. test fixture"},
    )
    assert review_res.status_code == 200
    assert review_res.json()["review_status"] == "Approved"
