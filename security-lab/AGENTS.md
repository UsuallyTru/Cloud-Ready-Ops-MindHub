# Project guardrails

- This is a controlled educational security lab. Never implement real attacks.
- Work only inside this repository; do not alter AWS networking, OS services, Nginx, SSH, system users, or MySQL permissions.
- Never execute `sql/security_demo.sql` automatically.
- The only mutable FIM target is `demo_targets/canary.txt`.
- Never claim a Wazuh detection unless a real Wazuh response confirms it.
- Secrets belong only in environment variables and must never be logged or sent to the browser.

## Authorized DEMO deployment exception

For the current DEMO deployment stage only, the following operations are authorized:

- Verify the existing MySQL connection and effective application permissions without changing grants.
- Run the automated tests and controlled application simulations, including real persistence checks.
- Configure Gunicorn behind systemd, bound exclusively to `127.0.0.1`.
- Create `cloudready-security.service` and enable/start/restart that service as required.
- Back up the existing Nginx configuration, configure Nginx as a reverse proxy to Gunicorn on `127.0.0.1`, run `nginx -t`, and reload Nginx only after a successful test.
- Validate `/`, `/attack`, and `/soc`, plus the resulting database rows and `logs/security-events.log`.

This exception does not authorize AWS, Security Group, Route Table, SSH, system-user, port-exposure, MySQL-user, or MySQL-permission changes. Do not run `GRANT`, `DROP`, or `sql/security_demo.sql`; do not expose Gunicorn or MySQL publicly; do not install Wazuh Server; keep `WAZUH_ENABLED=false`; and do not claim a Wazuh detection without a real Wazuh response.
