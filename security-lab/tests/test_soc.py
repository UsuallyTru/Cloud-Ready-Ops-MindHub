import json
from datetime import datetime, timezone

from app.routes.web import _sse_payload


class Repo:
    def events_for_run(self, _simulation_id):
        return [{"id": 9, "simulation_id": 7, "event_type": "UNAUTHORIZED_ACCESS", "severity": "MEDIUM", "message": "ACCESS_DENIED user=guest resource=/admin", "created_at": datetime.now(timezone.utc)}]


def test_sse_payload_is_json_serializable_and_has_no_external_siem_claim():
    row = {"id": 9, "simulation_id": 7, "event_type": "UNAUTHORIZED_ACCESS", "severity": "MEDIUM", "message": "ACCESS_DENIED user=guest resource=/admin", "created_at": datetime.now(timezone.utc), "simulation_type": "unauthorized_access", "run_status": "DETECTED"}
    payload = _sse_payload(Repo(), row)
    serialized = json.dumps(payload, default=str)
    assert payload["event_id"] == 9
    assert payload["alert"]["detection_source"] == "Cloud-Ready Detection Engine"
    assert "Wazuh" not in serialized
    assert "SIEM" not in serialized


def test_non_detected_run_never_emits_fake_alert():
    row = {"id": 9, "simulation_id": 7, "event_type": "UNAUTHORIZED_ACCESS", "severity": "MEDIUM", "message": "ACCESS_DENIED user=guest resource=/admin", "created_at": datetime.now(timezone.utc), "simulation_type": "unauthorized_access", "run_status": "COMPLETED"}
    assert _sse_payload(Repo(), row)["alert"] is None


def test_soc_page_labels_external_siem_as_not_configured(client):
    body = client.get("/soc").get_data(as_text=True)
    assert "External SIEM" in body
    assert "NOT CONFIGURED" in body
    assert "Wazuh" not in body
