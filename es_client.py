import json
import time

import httpx

REQUIRED_PATHS = [
    "@timestamp", "ecs.version", "event.kind", "event.category",
    "event.type", "event.outcome", "host.name", "host.ip",
]


def _get(doc: dict, path: str):
    cur = doc
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def validate(doc: dict) -> None:
    for p in REQUIRED_PATHS:
        v = _get(doc, p)
        if v is None or v == "" or v == []:
            raise ValueError(f"missing required ECS field: {p}")


def bulk_ingest(client: httpx.Client, items: list[tuple[str, dict]]) -> dict:
    for _, doc in items:
        validate(doc)
    lines = []
    for stream, doc in items:
        lines.append(json.dumps({"create": {"_index": stream}}))
        lines.append(json.dumps(doc, default=str))
    payload = "\n".join(lines) + "\n"
    r = client.post("/_bulk", content=payload, headers={"Content-Type": "application/x-ndjson"})
    if r.status_code >= 400:
        raise RuntimeError(f"bulk failed {r.status_code}: {r.text[:500]}")
    data = r.json()
    errors = []
    for it in data.get("items", []):
        for res in it.values():
            if res.get("error"):
                errors.append(res["error"])
    if errors:
        raise RuntimeError(f"bulk item errors: {errors[:3]}")
    return {"ingested": len(items), "took": data.get("took")}


def poll_alerts(client: httpx.Client, timeout: int = 90) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        body = {"query": {"match_all": {}}, "size": 1}
        r = client.post("/.alerts-security.alerts-default/_search", json=body)
        if r.status_code == 200:
            total = r.json().get("hits", {}).get("total", {})
            n = total.get("value", 0) if isinstance(total, dict) else total
            if n and n > 0:
                return True
        time.sleep(5)
    return False
