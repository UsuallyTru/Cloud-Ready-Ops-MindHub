# Cloud-Ready Security Lab

A professional Flask SOC / Blue Team demonstration for controlled application telemetry. It provides exactly three safe simulations, a real-time SSE SOC view, deterministic internal rules, evidence-backed alerts, MySQL persistence, JSONL security logs, and an investigation workflow.

## Safety model

No simulation attacks a network service. Failed login emits six application events; unauthorized access emits one denied-access event; file integrity appends only to `demo_targets/canary.txt` and verifies its SHA-256 changed. The **Cloud-Ready Detection Engine** evaluates persisted evidence with deterministic rules. No external SIEM is configured or represented as a detection source.

## Local setup

1. Create a virtual environment and install `requirements.txt`.
2. Copy `.env.example` to `.env`, generate a strong `SECRET_KEY`, and set `DB_PASSWORD` without committing the file.
3. The existing `SimulationRuns` and `SecurityEvents` tables are sufficient. The application does not execute `sql/security_demo.sql` or require new grants.
4. Run for local verification only: `python run.py` (binds to `127.0.0.1:5000`).
5. For deployment, review the examples under `deploy/`; use Gunicorn bound to loopback behind the existing Nginx configuration. Nothing in this project installs them.

The home page reads up to 20 records from the existing `Empleados` table. Until the migration is manually applied, that proof can work while simulation persistence and the SOC feed clearly report unavailable demo tables.

## Future SIEM integration

The inactive adapter in `app/services/wazuh.py` remains only as a decoupled future integration boundary and does not participate in the current application flow. The UI reports the external SIEM as **Not configured**. A future adapter must be authenticated and must never synthesize detections.

## Tests

Run `PYTHONPATH=. .venv/bin/python -m pytest -q`. Tests use fakes and temporary paths; they neither contact MySQL nor modify the repository canary.
