from config import kibana_client

RULES = [
    {
        "rule_id": "siphai-ssh-bruteforce",
        "name": "Siphai: SSH Brute Force (T1110)",
        "description": "Detects repeated failed SSH logins followed by success.",
        "type": "query",
        "language": "kuery",
        "query": 'event.category: "authentication" and event.action: "ssh_login" and event.outcome: "failure"',
        "index": ["logs-system.auth-default"],
        "severity": "high",
        "risk_score": 73,
        "enabled": True,
        "interval": "1m",
        "from": "now-6m",
        "threat": [{"framework": "MITRE ATT&CK", "tactic": {"id": "TA0006", "name": "Credential Access", "reference": "https://attack.mitre.org/tactics/TA0006/"}, "technique": [{"id": "T1110", "name": "Brute Force", "reference": "https://attack.mitre.org/techniques/T1110/"}]}],
    },
    {
        "rule_id": "siphai-encoded-powershell",
        "name": "Siphai: Encoded PowerShell / Suspicious Shell (T1059)",
        "description": "Detects encoded powershell or curl|sh execution.",
        "type": "query",
        "language": "kuery",
        "query": 'process.command_line: (*enc* or *curl*|*sh*)',
        "index": ["logs-endpoint.events.process-default"],
        "severity": "high",
        "risk_score": 70,
        "enabled": True,
        "interval": "1m",
        "from": "now-6m",
        "threat": [{"framework": "MITRE ATT&CK", "tactic": {"id": "TA0002", "name": "Execution", "reference": "https://attack.mitre.org/tactics/TA0002/"}, "technique": [{"id": "T1059", "name": "Command and Scripting Interpreter", "reference": "https://attack.mitre.org/techniques/T1059/"}]}],
    },
    {
        "rule_id": "siphai-c2-beacon",
        "name": "Siphai: Suspicious Outbound C2 Beacon (T1071)",
        "description": "Detects outbound connections to unusual ports.",
        "type": "query",
        "language": "kuery",
        "query": 'network.direction: "outbound" and destination.port: (4444 or 8443)',
        "index": ["logs-endpoint.events.network-default"],
        "severity": "medium",
        "risk_score": 60,
        "enabled": True,
        "interval": "1m",
        "from": "now-6m",
        "threat": [{"framework": "MITRE ATT&CK", "tactic": {"id": "TA0011", "name": "Command and Control", "reference": "https://attack.mitre.org/tactics/TA0011/"}, "technique": [{"id": "T1071", "name": "Application Layer Protocol", "reference": "https://attack.mitre.org/techniques/T1071/"}]}],
    },
]


def _rule_exists(client, rule_id: str) -> dict | None:
    r = client.get("/api/detection_engine/rules", params={"rule_id": rule_id})
    if r.status_code == 200:
        return r.json()
    if r.status_code == 404:
        return None
    if r.status_code >= 400:
        raise RuntimeError(f"get rule failed {r.status_code}: {r.text[:300]}")
    return None


def provision_rules(client=None) -> list[str]:
    if client is None:
        client = kibana_client()
    results = []
    for rule in RULES:
        rid = rule["rule_id"]
        existing = _rule_exists(client, rid)
        if existing:
            # update
            r = client.put("/api/detection_engine/rules", json=rule)
            if r.status_code >= 400:
                raise RuntimeError(f"update rule {rid} failed {r.status_code}: {r.text[:300]}")
            results.append(f"updated {rid}")
        else:
            r = client.post("/api/detection_engine/rules", json=rule)
            if r.status_code >= 400:
                raise RuntimeError(f"create rule {rid} failed {r.status_code}: {r.text[:300]}")
            results.append(f"created {rid}")
    return results


def install_prebuilt(client=None) -> str:
    if client is None:
        client = kibana_client()
    r = client.put("/api/detection_engine/rules/prepackaged")
    if r.status_code >= 400:
        raise RuntimeError(f"install prebuilt failed {r.status_code}: {r.text[:300]}")
    return f"prebuilt install: {r.status_code}"
