from datetime import timedelta

from .base import ecs_doc, now_utc

STREAM = "logs-endpoint.events.network-default"

HOST = "workstation-07"
HOST_IP = "10.0.0.20"
DST_IP = "203.0.113.77"
DST_PORT = 4444


def gen_c2_beacon(beacons: int = 6) -> list[tuple[str, dict]]:
    out = []
    base = now_utc()
    for i in range(beacons):
        ts = base - timedelta(seconds=(beacons - i) * 30)
        doc = ecs_doc(
            ts,
            category=["network"],
            type_=["connection"],
            outcome="success",
            host=HOST,
            host_ip=HOST_IP,
            action="network_connection",
            destination={"ip": DST_IP, "port": DST_PORT},
            source={"ip": HOST_IP},
            network={"direction": "outbound", "transport": "tcp", "protocol": "tcp"},
        )
        out.append((STREAM, doc))
    return out
