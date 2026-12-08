# Siphai Sample Log Streamer

Synthetic ECS data stream and detection rule seeder for a local Elastic Security stack.

## Setup

```bash
cp .env.example .env
# edit .env
uv sync
```

## Usage

```bash
# One-shot seed
uv run python cli.py seed
# or
uv run python cli.py --mode seed

# Continuous stream
uv run python cli.py stream --interval 5
uv run python cli.py --mode stream

# Provision detection rules (idempotent)
uv run python cli.py setup-rules
uv run python cli.py setup-rules --install-prebuilt

# Verify alerts
uv run python cli.py verify --timeout 90
```

Data streams written: `logs-system.auth-default`, `logs-endpoint.events.process-default`, `logs-endpoint.events.network-default`.
