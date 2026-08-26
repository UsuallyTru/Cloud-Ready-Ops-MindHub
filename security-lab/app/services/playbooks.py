PLAYBOOKS = {
    "brute_force": ["Review authentication events.", "Validate whether the account owner initiated the activity.", "Check adjacent authentication telemetry.", "Apply rate limiting or source blocking only if malicious activity is confirmed.", "Escalate according to incident policy."],
    "unauthorized_access": ["Review the denied resource and identity.", "Validate the user's expected privileges.", "Correlate related access events.", "Preserve relevant evidence.", "Escalate confirmed misuse."],
    "file_integrity": ["Verify the changed file and expected owner.", "Compare the canary evidence with its trusted baseline.", "Review related application activity.", "Restore the trusted version if the change was unauthorized.", "Escalate if broader compromise is suspected."],
}


def recommendations(event_type):
    aliases = {"BRUTE_FORCE": "brute_force", "UNAUTHORIZED_ACCESS": "unauthorized_access", "FILE_INTEGRITY": "file_integrity"}
    return PLAYBOOKS.get(aliases.get(event_type, event_type), [])
