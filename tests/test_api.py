from fastapi.testclient import TestClient

from ai_crm.api import create_app
from ai_crm.service import CRMService
from ai_crm.store import CRMStore


def test_api_contact_workflow(tmp_path):
    service = CRMService(CRMStore(tmp_path / "api.db"))
    client = TestClient(create_app(service))
    response = client.post(
        "/contacts",
        json={"name": "Mayank", "company": "Builder Labs", "email": "mayank@example.com", "value": 12000},
    )
    assert response.status_code == 201
    contact_id = response.json()["id"]
    assert client.patch(f"/contacts/{contact_id}/stage", json={"stage": "Qualified"}).status_code == 200
    assert client.get("/analytics").json()["weighted_forecast"] == 4200


def test_missing_contact_returns_404(tmp_path):
    client = TestClient(create_app(CRMService(CRMStore(tmp_path / "api.db"))))
    response = client.patch("/contacts/999/stage", json={"stage": "Won"})
    assert response.status_code == 404
