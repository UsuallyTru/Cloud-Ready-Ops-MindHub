from datetime import datetime, timezone

from app.services.detection import DetectionEngine


def event(number, message, severity="HIGH"):
    return {
        "id": number, "simulation_id": 42, "event_type": "BRUTE_FORCE",
        "severity": severity, "message": message,
        "created_at": datetime(2026, 8, 25, 15, 10, number, tzinfo=timezone.utc),
    }


def test_brute_force_threshold_creates_high_alert():
    events = [event(i, f"AUTH_FAILED sequence={i}/6") for i in range(1, 7)]
    alert = DetectionEngine(None).build_alert({"id": 42, "simulation_type": "brute_force"}, events)
    assert alert["rule"] == "BRUTE_FORCE_THRESHOLD"
    assert alert["severity"] == "HIGH"
    assert len(alert["evidence"]) == 6
    assert "threshold for this rule is 5" in alert["logic"]


def test_brute_force_below_threshold_does_not_alert():
    events = [event(i, f"AUTH_FAILED sequence={i}/4") for i in range(1, 5)]
    assert DetectionEngine(None).build_alert({"id": 42, "simulation_type": "brute_force"}, events) is None


def test_unauthorized_access_detection_is_medium():
    events = [event(1, "ACCESS_DENIED user=guest resource=/admin", "MEDIUM")]
    alert = DetectionEngine(None).build_alert({"id": 42, "simulation_type": "unauthorized_access"}, events)
    assert alert["rule"] == "UNAUTHORIZED_ACCESS_RULE"
    assert alert["severity"] == "MEDIUM"


def test_file_integrity_requires_verified_change_evidence():
    unchanged = [event(1, "CANARY_MODIFIED path=demo_targets/canary.txt changed=false")]
    changed = [event(1, "CANARY_MODIFIED path=demo_targets/canary.txt changed=true before_sha256=a after_sha256=b")]
    engine = DetectionEngine(None)
    assert engine.build_alert({"id": 42, "simulation_type": "file_integrity"}, unchanged) is None
    assert engine.build_alert({"id": 42, "simulation_type": "file_integrity"}, changed)["rule"] == "FILE_INTEGRITY_CHANGE"
