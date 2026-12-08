import time

import typer

from config import es_client, kibana_client
from es_client import bulk_ingest, poll_alerts
from generators import gen_ssh_bruteforce, gen_powershell, gen_c2_beacon, gen_baseline
from kibana_client import provision_rules, install_prebuilt

app = typer.Typer(help="Synthetic ECS data stream & detection rule seeder")


def _seed_once():
    client = es_client()
    items = []
    items += gen_ssh_bruteforce()
    items += gen_powershell()
    items += gen_c2_beacon()
    items += gen_baseline()
    res = bulk_ingest(client, items)
    client.close()
    typer.echo(f"seeded {res['ingested']} docs")


@app.command()
def seed():
    """One-shot scenario injection."""
    _seed_once()


@app.command()
def stream(interval: float = typer.Option(5.0, help="seconds between batches"),
          count: int = typer.Option(0, help="number of batches (0 = infinite)")):
    """Continuous live log stream simulation."""
    client = es_client()
    i = 0
    try:
        while True:
            if count and i >= count:
                break
            items = gen_baseline(5) + gen_c2_beacon(2)
            res = bulk_ingest(client, items)
            typer.echo(f"batch {i+1}: {res['ingested']} docs")
            i += 1
            time.sleep(interval)
    except KeyboardInterrupt:
        typer.echo("stopped")
    finally:
        client.close()


@app.command("setup-rules")
def setup_rules(install_prebuilt_flag: bool = typer.Option(False, "--install-prebuilt", help="install Elastic prebuilt rules")):
    """Provision detection rules (idempotent)."""
    kc = kibana_client()
    for msg in provision_rules(kc):
        typer.echo(msg)
    if install_prebuilt_flag:
        typer.echo(install_prebuilt(kc))
    kc.close()


@app.command()
def verify(timeout: int = typer.Option(90, help="seconds to poll")):
    """Poll alerts index for at least one alert."""
    client = es_client()
    ok = poll_alerts(client, timeout)
    client.close()
    typer.echo("alert found" if ok else "no alert within timeout")


@app.callback()
def main(mode: str = typer.Option(None, "--mode", help="seed or stream")):
    if mode == "seed":
        _seed_once()
        raise typer.Exit()
    if mode == "stream":
        stream()
        raise typer.Exit()


if __name__ == "__main__":
    app()
