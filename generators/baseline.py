from datetime import timedelta

from .base import ecs_doc, now_utc, seeded_rng

AUTH_STREAM = "logs-system.auth-default"
PROC_STREAM = "logs-endpoint.events.process-default"
NET_STREAM = "logs-endpoint.events.network-default"


def gen_baseline(n: int = 20) -> list[tuple[str, dict]]:
    rng = seeded_rng()
    out = []
    base = now_utc()
    for _ in range(n):
        ts = base - timedelta(seconds=rng.randint(0, 300))
        kind = rng.choice(["auth", "proc", "net"])
        if kind == "auth":
            doc = ecs_doc(
                ts,
                category=["authentication"],
                type_=["start"],
                outcome="success",
                host="web-prod-01",
                host_ip="10.0.0.5",
                action="ssh_login",
                source={"ip": f"10.0.0.{rng.randint(2, 50)}"},
                user={"name": rng.choice(["admin", "deploy", "ubuntu"])},
                service={"type": "ssh"},
            )
            out.append((AUTH_STREAM, doc))
        elif kind == "proc":
            doc = ecs_doc(
                ts,
                category=["process"],
                type_=["start"],
                outcome="success",
                host="workstation-07",
                host_ip="10.0.0.20",
                action="process_started",
                process={"pid": rng.randint(1000, 9000), "name": rng.choice(["bash", "python3", "curl"]), "command_line": "ls -la", "parent": {"name": "bash", "pid": 1}},
                user={"name": "jdoe"},
            )
            out.append((PROC_STREAM, doc))
        else:
            doc = ecs_doc(
                ts,
                category=["network"],
                type_=["connection"],
                outcome="success",
                host="workstation-07",
                host_ip="10.0.0.20",
                action="network_connection",
                destination={"ip": "93.184.216.34", "port": 443},
                source={"ip": "10.0.0.20"},
                network={"direction": "outbound", "transport": "tcp", "protocol": "tcp"},
            )
            out.append((NET_STREAM, doc))
    return out
