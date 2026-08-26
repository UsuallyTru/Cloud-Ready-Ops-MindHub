from app.services.catalog import SIMULATIONS, get_simulation
from app.services.playbooks import recommendations


def test_exact_simulation_allowlist():
    assert set(SIMULATIONS) == {"brute_force", "unauthorized_access", "file_integrity"}
    assert get_simulation("anything_else") is None


def test_playbook_mapping_is_deterministic():
    assert recommendations("BRUTE_FORCE")[0] == "Review authentication events."
    assert recommendations("UNAUTHORIZED_ACCESS")
    assert recommendations("FILE_INTEGRITY")
    assert recommendations("UNKNOWN") == []


def test_invalid_simulation_rejected(client):
    response = client.post("/api/simulations/not-allowed")
    assert response.status_code == 400


def test_http_lab_cookie_configuration(app):
    assert app.config["SESSION_COOKIE_SECURE"] is False
