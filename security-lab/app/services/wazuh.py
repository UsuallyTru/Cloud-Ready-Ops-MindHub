class WazuhClient:
    """Integration boundary. Real API retrieval can be added without changing routes/UI."""

    def __init__(self, config):
        self.enabled = bool(config.get("WAZUH_ENABLED"))
        self.url = config.get("WAZUH_URL", "")

    @property
    def configured(self):
        return self.enabled and bool(self.url)

    def status(self):
        if not self.configured:
            return {"configured": False, "message": "Wazuh integration not configured"}
        return {"configured": True, "message": "Wazuh integration configured"}

    def recent_alerts(self):
        # Deliberately empty until a real, authenticated adapter is configured.
        return []

