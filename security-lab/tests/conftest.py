import pytest
from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "SECRET_KEY": "test-secret", "WTF_CSRF_ENABLED": False, "PROJECT_ROOT": tmp_path, "WAZUH_ENABLED": False})


@pytest.fixture
def client(app):
    return app.test_client()
