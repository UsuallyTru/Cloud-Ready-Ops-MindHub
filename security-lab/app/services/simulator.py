from datetime import datetime, timezone
import hashlib
from pathlib import Path

from app.services.catalog import get_simulation


class SimulationError(Exception):
    pass


class Simulator:
    def __init__(self, repository, event_logger, project_root, detection_engine=None):
        self.repository = repository
        self.event_logger = event_logger
        root = Path(project_root).resolve()
        self.canary_path = (root / "demo_targets" / "canary.txt").resolve()
        expected_parent = (root / "demo_targets").resolve()
        if self.canary_path.parent != expected_parent:
            raise ValueError("Unsafe canary path")
        self.detection_engine = detection_engine

    def run(self, simulation_type):
        definition = get_simulation(simulation_type)
        if not definition:
            raise SimulationError("Unsupported simulation type")
        simulation_id = self.repository.create_run(simulation_type)
        trace = ["Scenario initialized"]
        try:
            if simulation_type == "brute_force":
                for sequence in range(1, 7):
                    message = f"AUTH_FAILED user=admin source=simulation simulation=true sequence={sequence}/6"
                    self.repository.add_event(simulation_id, "BRUTE_FORCE", "HIGH", message)
                    self.event_logger.emit("AUTH_FAILED", "HIGH", simulation_id, user="admin", sequence=sequence)
                    trace.append(f"AUTH_FAILED {sequence}/6")
            elif simulation_type == "unauthorized_access":
                message = "ACCESS_DENIED user=guest resource=/admin simulation=true"
                self.repository.add_event(simulation_id, "UNAUTHORIZED_ACCESS", "MEDIUM", message)
                self.event_logger.emit("ACCESS_DENIED", "MEDIUM", simulation_id, user="guest", resource="/admin")
                trace.append("ACCESS_DENIED persisted")
            elif simulation_type == "file_integrity":
                before = hashlib.sha256(self.canary_path.read_bytes()).hexdigest()
                timestamp = datetime.now(timezone.utc).isoformat()
                with self.canary_path.open("a", encoding="utf-8") as canary:
                    canary.write(f"\ncontrolled-change={timestamp}")
                after = hashlib.sha256(self.canary_path.read_bytes()).hexdigest()
                changed = before != after
                message = (
                    "CANARY_MODIFIED path=demo_targets/canary.txt simulation=true "
                    f"changed={'true' if changed else 'false'} before_sha256={before} after_sha256={after}"
                )
                self.repository.add_event(simulation_id, "FILE_INTEGRITY", "HIGH", message)
                self.event_logger.emit("CANARY_MODIFIED", "HIGH", simulation_id, path="demo_targets/canary.txt", changed=changed, before_sha256=before, after_sha256=after)
                trace.append("Canary hash change verified" if changed else "Canary hash unchanged")
            alert = self.detection_engine.evaluate(simulation_id, simulation_type) if self.detection_engine else None
            status = "DETECTED" if alert else "COMPLETED"
            if not self.detection_engine:
                self.repository.complete_run(simulation_id, status)
            return {"simulation_id": simulation_id, "status": status, "event_type": definition["event_type"], "trace": trace, "alert": alert}
        except Exception:
            try:
                self.repository.complete_run(simulation_id, "FAILED")
            finally:
                raise
