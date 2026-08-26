from app.services.wazuh import WazuhClient


def test_disabled_wazuh_never_returns_fake_alerts():
    client=WazuhClient({"WAZUH_ENABLED":False,"WAZUH_URL":""})
    assert client.status() == {"configured":False,"message":"Wazuh integration not configured"}
    assert client.recent_alerts() == []

