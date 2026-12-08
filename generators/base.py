import random
from datetime import datetime, timezone

ECS_VERSION = "8.11.0"


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def ecs_doc(ts: datetime, *, category: list[str], kind: str = "event",
            type_: list[str], outcome: str, host: str, host_ip: str,
            action: str | None = None, **extra) -> dict:
    doc = {
        "@timestamp": ts.isoformat().replace("+00:00", "Z"),
        "ecs": {"version": ECS_VERSION},
        "event": {"kind": kind, "category": category, "type": type_, "outcome": outcome},
        "host": {"name": host, "ip": [host_ip]},
    }
    if action:
        doc["event"]["action"] = action
    doc.update(extra)
    return doc


def validate_required(doc: dict) -> None:
    for p in ["@timestamp", "ecs.version", "event.kind", "event.category", "event.type", "event.outcome", "host.name", "host.ip"]:
        cur = doc
        for part in p.split("."):
            if not isinstance(cur, dict) or part not in cur:
                raise ValueError(f"missing {p}")
            cur = cur[part]
        if cur in (None, "", []):
            raise ValueError(f"empty {p}")


def seeded_rng(seed: int = 42) -> random.Random:
    return random.Random(seed)
