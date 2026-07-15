import pytest

from ai_crm.service import CRMService
from ai_crm.store import CRMStore


@pytest.fixture
def crm(tmp_path):
    return CRMService(CRMStore(tmp_path / "crm.db"))


def test_contact_pipeline_and_forecast(crm):
    contact = crm.add_contact("Mayank Singh", "Builder Labs", "mayank@example.com", 10000)
    crm.move_stage(contact["id"], "Proposal")
    dashboard = crm.dashboard()
    assert dashboard["contacts"] == 1
    assert dashboard["pipeline_value"] == 10000
    assert dashboard["weighted_forecast"] == 6500


def test_search_is_case_insensitive(crm):
    crm.add_contact("Maya Chen", "Northstar", "maya@example.com")
    assert crm.list_contacts("north")[-1]["name"] == "Maya Chen"


def test_invalid_contact_is_rejected(crm):
    with pytest.raises(ValueError):
        crm.add_contact("", "Company", "invalid")


def test_interaction_changes_recommendations(crm):
    contact = crm.add_contact("Omar", "Atlas", "omar@example.com")
    assert "no interaction" in crm.recommendations()[0]
    crm.log_interaction(contact["id"], "Call", "Discussed scope")
    assert all("no interaction" not in item for item in crm.recommendations())


def test_task_validation_and_count(crm):
    contact = crm.add_contact("Nina", "Aperture", "nina@example.com")
    crm.add_task(contact["id"], "Send proposal", "2026-08-01")
    assert crm.dashboard()["open_tasks"] == 1

