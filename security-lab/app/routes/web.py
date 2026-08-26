from datetime import date, datetime, timezone
import json
import time

from flask import Blueprint, Response, current_app, jsonify, render_template, request, stream_with_context

from app.repositories.database import DatabaseRepository
from app.services.catalog import SIMULATIONS
from app.services.detection import DetectionEngine
from app.services.playbooks import recommendations
from app.services.security_log import SecurityEventLogger
from app.services.simulator import SimulationError, Simulator

web = Blueprint("web", __name__)


def _repo():
    return DatabaseRepository(current_app.config)


def _json_value(value):
    return value.isoformat() if isinstance(value, (datetime, date)) else value


def _serialize(rows):
    serialized = [{key: _json_value(value) for key, value in row.items()} for row in rows]
    for row in serialized:
        if row.get("status") == "WAITING_FOR_WAZUH":
            row["status"] = "COMPLETED_LEGACY"
    return serialized


@web.get("/")
def home():
    employees, database_status = [], "Unavailable"
    try:
        employees = _repo().employees()
        database_status = "Connected"
    except Exception:
        current_app.logger.warning("Employee database check unavailable")
    return render_template("home.html", employees=employees, database_status=database_status)


@web.get("/attack")
def attack():
    return render_template("attack.html", simulations=SIMULATIONS)


@web.post("/api/simulations/<simulation_type>")
def launch_simulation(simulation_type):
    if simulation_type not in SIMULATIONS:
        return jsonify(error="Unsupported simulation type"), 400
    repository = _repo()
    simulator = Simulator(
        repository,
        SecurityEventLogger(current_app.config["PROJECT_ROOT"] / "logs/security-events.log"),
        current_app.config["PROJECT_ROOT"],
        DetectionEngine(repository),
    )
    try:
        result = simulator.run(simulation_type)
        result["pipeline"] = ["Simulation Request", "Flask Backend", "Security Event", "MySQL", "Detection Engine", "SOC Alert"]
        return jsonify(result), 201
    except SimulationError as error:
        return jsonify(error=str(error)), 400
    except Exception:
        current_app.logger.exception("Controlled simulation failed")
        return jsonify(error="Simulation could not be completed. Confirm that the reviewed SQL migration has been applied."), 503


@web.get("/soc")
def soc():
    return render_template("soc.html")


@web.get("/api/soc/feed")
def soc_feed():
    runs, events, db_ready = [], [], True
    try:
        runs = _serialize(_repo().recent_runs())
        events = _serialize(_repo().recent_events())
    except Exception:
        db_ready = False
        current_app.logger.warning("SOC tables unavailable")
    alerts = []
    if db_ready:
        alerts = DetectionEngine(_repo()).alerts()
    return jsonify(
        runs=runs, events=events, alerts=alerts, database_ready=db_ready,
        detection={"active": db_ready, "engine": "Cloud-Ready Internal Rules"},
        external_siem={"configured": False, "message": "Not configured"},
    )


@web.get("/api/soc/baseline")
def soc_baseline():
    try:
        return jsonify(baseline=_repo().latest_event_id(), source="SecurityEvents.id")
    except Exception:
        current_app.logger.warning("SOC baseline unavailable")
        return jsonify(error="SOC baseline temporarily unavailable"), 503


def _sse_payload(repository, row):
    timestamp = _json_value(row["created_at"])
    message = str(row["message"])
    telemetry_type = message.split(" ", 1)[0]
    timeline = [{
        "kind": "EVENT", "label": "EVENT RECEIVED", "event_type": telemetry_type,
        "severity": row["severity"], "timestamp": timestamp,
    }]
    run = {"id": row["simulation_id"], "simulation_type": row["simulation_type"]}
    alert = None
    if row["run_status"] == "DETECTED":
        alert = DetectionEngine(repository).build_alert(run, repository.events_for_run(row["simulation_id"]))
    if alert and alert["evidence"][-1]["id"] == row["id"]:
        timeline.extend([
            {"kind": "RULE", "label": "RULE MATCH", "event_type": alert["rule"], "severity": alert["severity"], "timestamp": timestamp},
            {"kind": "ALERT", "label": "ALERT CREATED", "event_type": alert["title"], "severity": alert["severity"], "timestamp": timestamp},
            {"kind": "RESPONSE", "label": "PLAYBOOK READY", "event_type": f"{alert['title']} Response", "severity": "INFO", "timestamp": timestamp},
        ])
    return {
        "event_id": row["id"], "simulation_id": row["simulation_id"],
        "simulation_type": row["simulation_type"],
        "run_status": "COMPLETED_LEGACY" if row["run_status"] == "WAITING_FOR_WAZUH" else row["run_status"],
        "timeline": timeline, "alert": alert if len(timeline) > 1 else None,
    }


@web.get("/api/soc/stream")
def soc_stream():
    try:
        cursor = int(request.headers.get("Last-Event-ID") or request.args.get("after") or 0)
        cursor = max(0, cursor)
    except (TypeError, ValueError):
        cursor = 0
    config = dict(current_app.config)

    @stream_with_context
    def generate():
        nonlocal cursor
        heartbeat_at = time.monotonic()
        if cursor == 0:
            try:
                cursor = max(0, DatabaseRepository(config).latest_event_id() - 50)
            except Exception:
                cursor = 0
        while True:
            try:
                repository = DatabaseRepository(config)
                rows = repository.events_after(cursor, 50)
                for row in rows:
                    cursor = int(row["id"])
                    payload = json.dumps(_sse_payload(repository, row), default=_json_value, separators=(",", ":"))
                    yield f"id: {cursor}\nevent: security-event\ndata: {payload}\n\n"
                    heartbeat_at = time.monotonic()
                if time.monotonic() - heartbeat_at >= 15:
                    yield f": heartbeat {datetime.now(timezone.utc).isoformat()}\n\n"
                    heartbeat_at = time.monotonic()
            except GeneratorExit:
                return
            except Exception:
                current_app.logger.warning("SSE database poll unavailable")
                yield "event: feed-error\ndata: {\"message\":\"Security event feed temporarily unavailable\"}\n\n"
                time.sleep(3)
            time.sleep(1)

    response = Response(generate(), mimetype="text/event-stream")
    response.headers["Cache-Control"] = "no-cache, no-transform"
    response.headers["X-Accel-Buffering"] = "no"
    response.headers["Connection"] = "keep-alive"
    return response


@web.get("/api/playbooks/<event_type>")
def playbook(event_type):
    actions = recommendations(event_type)
    if not actions:
        return jsonify(error="Unknown event type"), 404
    return jsonify(title="Recommended Response", actions=actions)
