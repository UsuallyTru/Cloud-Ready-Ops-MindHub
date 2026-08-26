from contextlib import contextmanager

import mysql.connector


class DatabaseRepository:
    def __init__(self, config):
        self.settings = {
            "host": config["DB_HOST"], "port": config["DB_PORT"],
            "database": config["DB_NAME"], "user": config["DB_USER"],
            "password": config["DB_PASSWORD"], "connection_timeout": config["DB_CONNECT_TIMEOUT"],
        }

    @contextmanager
    def connection(self):
        connection = mysql.connector.connect(**self.settings)
        try:
            yield connection
        finally:
            connection.close()

    def employees(self, limit=20):
        safe_limit = max(1, min(int(limit), 50))
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute("SELECT * FROM Empleados LIMIT %s", (safe_limit,))
                return cursor.fetchall()
            finally:
                cursor.close()

    def create_run(self, simulation_type):
        with self.connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("INSERT INTO SimulationRuns (simulation_type, status) VALUES (%s, %s)", (simulation_type, "RUNNING"))
                connection.commit()
                return cursor.lastrowid
            finally:
                cursor.close()

    def add_event(self, simulation_id, event_type, severity, message):
        with self.connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("INSERT INTO SecurityEvents (simulation_id, event_type, severity, message) VALUES (%s, %s, %s, %s)", (simulation_id, event_type, severity, message))
                connection.commit()
                return cursor.lastrowid
            finally:
                cursor.close()

    def complete_run(self, simulation_id, status="COMPLETED"):
        with self.connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("UPDATE SimulationRuns SET status=%s, completed_at=CURRENT_TIMESTAMP WHERE id=%s", (status, simulation_id))
                connection.commit()
            finally:
                cursor.close()

    def run(self, simulation_id):
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT id, simulation_type, status, started_at, completed_at "
                    "FROM SimulationRuns WHERE id=%s LIMIT 1", (simulation_id,)
                )
                return cursor.fetchone()
            finally:
                cursor.close()

    def events_for_run(self, simulation_id, limit=100):
        safe_limit = max(1, min(int(limit), 100))
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT id, simulation_id, event_type, severity, message, created_at "
                    "FROM SecurityEvents WHERE simulation_id=%s ORDER BY id ASC LIMIT %s",
                    (simulation_id, safe_limit),
                )
                return cursor.fetchall()
            finally:
                cursor.close()

    def events_after(self, event_id, limit=50):
        safe_id = max(0, int(event_id))
        safe_limit = max(1, min(int(limit), 100))
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT e.id, e.simulation_id, e.event_type, e.severity, e.message, "
                    "e.created_at, r.simulation_type, r.status AS run_status "
                    "FROM SecurityEvents e JOIN SimulationRuns r ON r.id=e.simulation_id "
                    "WHERE e.id>%s ORDER BY e.id ASC LIMIT %s", (safe_id, safe_limit)
                )
                return cursor.fetchall()
            finally:
                cursor.close()

    def latest_event_id(self):
        with self.connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("SELECT COALESCE(MAX(id), 0) FROM SecurityEvents")
                return int(cursor.fetchone()[0])
            finally:
                cursor.close()

    def detected_runs(self, limit=20):
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    "SELECT id, simulation_type, status, started_at, completed_at "
                    "FROM SimulationRuns WHERE status=%s ORDER BY id DESC LIMIT %s",
                    ("DETECTED", max(1, min(int(limit), 50))),
                )
                return cursor.fetchall()
            finally:
                cursor.close()

    def recent_runs(self, limit=20):
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id, simulation_type, status, started_at, completed_at FROM SimulationRuns ORDER BY id DESC LIMIT %s", (max(1, min(int(limit), 50)),))
                return cursor.fetchall()
            finally:
                cursor.close()

    def recent_events(self, limit=50):
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id, simulation_id, event_type, severity, message, created_at FROM SecurityEvents ORDER BY id DESC LIMIT %s", (max(1, min(int(limit), 100)),))
                return cursor.fetchall()
            finally:
                cursor.close()
