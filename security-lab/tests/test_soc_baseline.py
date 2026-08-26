from contextlib import contextmanager

import app.routes.web as web_routes
from app.repositories.database import DatabaseRepository


def test_baseline_endpoint_returns_latest_event_without_mutation(client, monkeypatch):
    class Repository:
        def latest_event_id(self):
            return 73

    monkeypatch.setattr(web_routes, "_repo", lambda: Repository())
    response = client.get("/api/soc/baseline")
    assert response.status_code == 200
    assert response.get_json() == {"baseline": 73, "source": "SecurityEvents.id"}


def test_latest_event_id_repository_query_is_read_only():
    class Cursor:
        def execute(self, sql): self.sql = sql
        def fetchone(self): return (91,)
        def close(self): pass
    class Connection:
        def __init__(self): self.cursor_instance = Cursor()
        def cursor(self): return self.cursor_instance
        def close(self): pass

    repo = DatabaseRepository({"DB_HOST":"db","DB_PORT":3306,"DB_NAME":"x","DB_USER":"u","DB_PASSWORD":"p","DB_CONNECT_TIMEOUT":1})
    connection = Connection()
    @contextmanager
    def fake_connection(): yield connection
    repo.connection = fake_connection
    assert repo.latest_event_id() == 91
    assert connection.cursor_instance.sql == "SELECT COALESCE(MAX(id), 0) FROM SecurityEvents"
    assert "DELETE" not in connection.cursor_instance.sql.upper()
    assert "UPDATE" not in connection.cursor_instance.sql.upper()


def test_soc_defaults_to_live_session_with_history_hidden(client):
    body = client.get("/soc").get_data(as_text=True)
    assert "LIVE SESSION" in body
    assert "Historical data hidden" in body
    assert "Show historical events" in body
    assert "Reset live session" in body
    assert 'id="history-panel" class="hidden"' in body


def test_frontend_persists_baseline_and_reconnects_after_it():
    source = open("app/static/js/app.js", encoding="utf-8").read()
    assert "sessionStorage.setItem(BASELINE_KEY" in source
    assert "sessionStorage.getItem(BASELINE_KEY" in source
    assert "?after=${encodeURIComponent(currentBaseline)}" in source
    assert "fetchCurrentBaseline()" in source
    assert ".replaceChildren()" in source
