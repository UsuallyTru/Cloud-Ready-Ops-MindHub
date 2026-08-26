from app.repositories.database import DatabaseRepository


def test_repository_uses_parameterized_employee_limit():
    class Cursor:
        def execute(self, sql, params): self.sql=sql; self.params=params
        def fetchall(self): return []
        def close(self): pass
    class Connection:
        def __init__(self): self.cursor_instance=Cursor()
        def cursor(self, dictionary=False): return self.cursor_instance
        def close(self): pass
    repo=DatabaseRepository({"DB_HOST":"db","DB_PORT":3306,"DB_NAME":"x","DB_USER":"u","DB_PASSWORD":"p","DB_CONNECT_TIMEOUT":1})
    connection=Connection()
    from contextlib import contextmanager
    @contextmanager
    def fake_connection(): yield connection
    repo.connection=fake_connection
    repo.employees(500)
    assert connection.cursor_instance.params == (50,)
    assert "%s" in connection.cursor_instance.sql
