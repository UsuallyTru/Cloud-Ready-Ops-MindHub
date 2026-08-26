from datetime import date, datetime

from app.services.playbooks import recommendations


DETECTION_RULES = {
    "brute_force": {
        "rule": "BRUTE_FORCE_THRESHOLD",
        "title": "Possible Brute Force Attempt",
        "severity": "HIGH",
        "target": "CloudReady-Web-Application",
        "telemetry": "AUTH_FAILED",
    },
    "unauthorized_access": {
        "rule": "UNAUTHORIZED_ACCESS_RULE",
        "title": "Unauthorized Access Attempt",
        "severity": "MEDIUM",
        "target": "/admin (simulated resource)",
        "telemetry": "ACCESS_DENIED",
    },
    "file_integrity": {
        "rule": "FILE_INTEGRITY_CHANGE",
        "title": "Controlled File Integrity Modification",
        "severity": "HIGH",
        "target": "demo_targets/canary.txt",
        "telemetry": "CANARY_MODIFIED",
    },
}


def _iso(value):
    return value.isoformat() if isinstance(value, (datetime, date)) else value


class DetectionEngine:
    """Deterministic rules over persisted application telemetry."""

    source = "Cloud-Ready Detection Engine"
    ruleset = "Cloud-Ready Internal Rules"

    def __init__(self, repository):
        self.repository = repository

    def evaluate(self, simulation_id, simulation_type=None):
        run = self.repository.run(simulation_id) if hasattr(self.repository, "run") else None
        kind = simulation_type or (run and run["simulation_type"])
        events = self.repository.events_for_run(simulation_id)
        alert = self.build_alert({"id": simulation_id, "simulation_type": kind}, events)
        if alert:
            self.repository.complete_run(simulation_id, "DETECTED")
        return alert

    def build_alert(self, run, events):
        kind = run.get("simulation_type")
        rule = DETECTION_RULES.get(kind)
        if not rule or not events:
            return None
        matching = [event for event in events if str(event.get("message", "")).startswith(rule["telemetry"])]
        if kind == "brute_force" and len(matching) < 5:
            return None
        if kind == "unauthorized_access" and not matching:
            return None
        if kind == "file_integrity":
            matching = [event for event in matching if "changed=true" in event.get("message", "")]
            if not matching:
                return None
        observed = len(matching)
        if kind == "brute_force":
            logic = f"{observed} authentication failures were observed. The threshold for this rule is 5 events."
        elif kind == "unauthorized_access":
            logic = "A controlled ACCESS_DENIED event was persisted for the protected application resource."
        else:
            logic = "The dedicated canary hash changed and the verified file-integrity evidence was persisted."
        timestamp = _iso(matching[-1].get("created_at"))
        return {
            "id": int(run["id"]),
            "simulation_id": int(run["id"]),
            "title": rule["title"], "severity": rule["severity"], "status": "OPEN",
            "rule": rule["rule"], "target": rule["target"], "timestamp": timestamp,
            "detection_source": self.source, "ruleset": self.ruleset,
            "event_type": kind, "telemetry_type": rule["telemetry"],
            "logic": logic, "evidence": matching,
            "recommendations": recommendations(kind),
        }

    def alerts(self, limit=20):
        alerts = []
        for run in self.repository.detected_runs(limit):
            alert = self.build_alert(run, self.repository.events_for_run(run["id"]))
            if alert:
                alerts.append(alert)
        return alerts
