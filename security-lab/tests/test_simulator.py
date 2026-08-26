import json
from pathlib import Path

import pytest

from app.services.security_log import SecurityEventLogger
from app.services.simulator import SimulationError, Simulator


class FakeRepository:
    def __init__(self): self.events=[]; self.status=None
    def create_run(self, kind): self.kind=kind; return 42
    def add_event(self, *event): self.events.append(event)
    def complete_run(self, _run_id, status="COMPLETED"): self.status=status


def build(tmp_path):
    target = tmp_path / "demo_targets"; target.mkdir(); (target / "canary.txt").write_text("baseline", encoding="utf-8")
    repo=FakeRepository(); return Simulator(repo, SecurityEventLogger(tmp_path / "logs/events.log"), tmp_path), repo


def test_failed_login_generates_six_safe_events(tmp_path):
    simulator, repo=build(tmp_path); simulator.run("brute_force")
    assert len(repo.events) == 6
    assert all("AUTH_FAILED" in event[3] for event in repo.events)
    records=[json.loads(line) for line in (tmp_path / "logs/events.log").read_text().splitlines()]
    assert all(record["simulation"] is True for record in records)


def test_file_integrity_only_changes_hardcoded_canary(tmp_path):
    simulator, _=build(tmp_path); other=tmp_path / "do-not-touch.txt"; other.write_text("safe")
    simulator.run("file_integrity")
    assert "controlled-change=" in (tmp_path / "demo_targets/canary.txt").read_text()
    assert other.read_text() == "safe"
    assert simulator.canary_path == (tmp_path / "demo_targets/canary.txt").resolve()


def test_arbitrary_simulation_cannot_modify_paths(tmp_path):
    simulator, _=build(tmp_path)
    with pytest.raises(SimulationError): simulator.run("../../etc/passwd")
