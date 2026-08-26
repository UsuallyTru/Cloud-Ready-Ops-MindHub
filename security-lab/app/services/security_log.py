import json
import logging
from datetime import datetime, timezone
from pathlib import Path


class SecurityEventLogger:
    def __init__(self, log_path):
        path = Path(log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(f"security-events:{path}")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        if not self.logger.handlers:
            handler = logging.FileHandler(path, encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(message)s"))
            self.logger.addHandler(handler)

    def emit(self, event_type, severity, simulation_id, source="application", **safe_fields):
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "severity": severity,
            "simulation_id": simulation_id,
            "source": source,
            "simulation": True,
        }
        record.update(safe_fields)
        self.logger.info(json.dumps(record, separators=(",", ":"), ensure_ascii=True))
        return record

