SIMULATIONS = {
    "brute_force": {
        "title": "Failed Login / Brute Force Simulation",
        "description": "Generates a controlled burst of application authentication failures.",
        "severity": "HIGH",
        "target": "CloudReady-Web-Application",
        "event_type": "BRUTE_FORCE",
        "telemetry": "6 × AUTH_FAILED",
        "explanation": "Creates six AUTH_FAILED telemetry records. It does not contact SSH or attempt network passwords.",
    },
    "unauthorized_access": {
        "title": "Unauthorized Access Simulation",
        "description": "Records a denied request to a protected application resource.",
        "severity": "MEDIUM",
        "target": "/admin (simulated resource)",
        "event_type": "UNAUTHORIZED_ACCESS",
        "telemetry": "1 × ACCESS_DENIED",
        "explanation": "Emits one ACCESS_DENIED event without attempting an authentication bypass.",
    },
    "file_integrity": {
        "title": "File Integrity Modification Simulation",
        "description": "Safely changes the dedicated repository canary.",
        "severity": "HIGH",
        "target": "demo_targets/canary.txt",
        "event_type": "FILE_INTEGRITY",
        "telemetry": "CANARY_MODIFIED + SHA-256 evidence",
        "explanation": "Appends a timestamp only to the hardcoded canary and verifies its hash changed.",
    },
}


def get_simulation(simulation_type):
    return SIMULATIONS.get(simulation_type)
