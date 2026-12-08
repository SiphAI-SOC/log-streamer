from datetime import timedelta

from .base import ecs_doc, now_utc

STREAM = "logs-system.auth-default"

HOST = "web-prod-01"
HOST_IP = "10.0.0.5"
SRC_IP = "198.51.100.23"
USER = "admin"


def gen_ssh_bruteforce(count_fail: int = 12) -> list[tuple[str, dict]]:
    out = []
    base = now_utc()
    for i in range(count_fail):
        ts = base - timedelta(seconds=(count_fail - i) * 8)
        doc = ecs_doc(
            ts,
            category=["authentication"],
            type_=["start"],
            outcome="failure",
            host=HOST,
            host_ip=HOST_IP,
            action="ssh_login",
            source={"ip": SRC_IP},
            user={"name": USER},
            service={"type": "ssh"},
            message=f"Failed password for {USER} from {SRC_IP}",
        )
        out.append((STREAM, doc))
    ts = base
    doc = ecs_doc(
        ts,
        category=["authentication"],
        type_=["start"],
        outcome="success",
        host=HOST,
        host_ip=HOST_IP,
        action="ssh_login",
        source={"ip": SRC_IP},
        user={"name": USER},
        service={"type": "ssh"},
        message=f"Accepted password for {USER} from {SRC_IP}",
    )
    out.append((STREAM, doc))
    return out
