# Siphai Log Streamer (Blood)

[![CI](https://github.com/SiphAI-SOC/log-streamer/actions/workflows/ci.yml/badge.svg)](https://github.com/SiphAI-SOC/log-streamer/actions/workflows/ci.yml)
[![Release](https://github.com/SiphAI-SOC/log-streamer/actions/workflows/release.yml/badge.svg)](https://github.com/SiphAI-SOC/log-streamer/actions/workflows/release.yml)

Production-grade Blood (`0.0.28`) rewrite of `siphai-log-streamer`: a synthetic Elastic Common Schema (ECS `9.6.0`) data stream generator, validator, and Elastic Security detection rule seeder compiled to a standalone native binary.

## Features

- **Strict ECS `9.6.0` Validation**: Every event passes recursive dotted-key checks, 21 required field checks, UTC timestamp ordering, allowed enum validation, IP/MAC/port checks, `network.bytes`/`packets` consistency, OS-consistent process paths, and `related.*` pivoting completeness before ingestion.
- **Realistic Multi-OS Scenarios**:
  - **SSH Brute Force (T1110)** — jittered failed attempts against `web-prod-01`, followed by accepted password login (`SSH_SUCCESS_PID`) and companion PAM session-opened event correlated with the downstream `curl | sh` bash execution and cron persistence.
  - **Encoded PowerShell & Suspicious Shell (T1059)** — UTF-16LE Base64 encoded `powershell.exe` on `WORKSTATION-07` and `curl | sh` on `web-prod-01` (correlated with the SSH login session).
  - **Outbound C2 Beacon (T1071)** — jittered outbound beacons to `203.0.113.77:{4444,8443}` correlated with the PowerShell `process.pid` and `process.entity_id`.
  - **Windows Security Auth (`winlog.event_id: 4625/4624/4672`)** — failed/successful logons and special privilege assignment on `WORKSTATION-07`.
  - **File Drop, Registry/Cron Persistence (T1547) & Package Inventory** — `payload.ps1` creation, `HKCU\...\Run` persistence, `/tmp/x.sh` drop, `/etc/cron.d/siphai-health-sync`, and installed `deb`/`msi` package telemetry.
  - **Web/WAF (T1190), Firewall & VPN** — WAF-blocked SQLi probes, outbound proxy download, benign 200/404 web traffic, perimeter firewall `deny`/internal `allow` flows, and corporate/anomalous VPN sessions.
  - **Baseline Background Traffic** — varied Linux/Windows auth (`ssh`, `sudo`, plus benign SSH failures), process, and network (`https/tls`, `dns` including `NXDOMAIN`, `pgsql`) events.
- **Corelight Community ID v1** computed canonically using SHA-1 + Base64.
- **Deterministic Hashes & Entity IDs** (`md5`, `sha1`, `sha256`, 16-char uppercase SHA-256 `entity_id`).
- **Idempotent Kibana Rule Provisioning** (`setup-rules` with optional `--install-prebuilt`).
- **Single Native Binary** with zero runtime interpreter dependencies.
- **Offline Unit Tests** using Blood's built-in `http.Client.Stub` transport (no live cluster required).

## Installation

### Homebrew (Recommended)

Supported on macOS (Apple Silicon) and Linux (`x86_64`, `arm64`):

```sh
brew tap siphai-soc/tap
brew install siphai-soc/tap/log-streamer
```

Upgrade to the latest release:

```sh
brew update && brew upgrade log-streamer
```

### Prebuilt Binary

Download the archive for your platform (`linux-x86_64`, `linux-arm64`, or `macos-arm64`) and `SHA256SUMS.txt` from [GitHub Releases](https://github.com/SiphAI-SOC/log-streamer/releases):

```sh
tar -xzf log-streamer-v0.2.0-<target>.tar.gz
./log-streamer --version
```

Verify checksum before extracting:

```sh
sha256sum -c SHA256SUMS.txt
# or on macOS:
shasum -a 256 -c SHA256SUMS.txt
```

### Build from Source

Requires **Clang 16+** and **Blood `0.0.28`**.

```sh
blood pkg lock
blood build -o log-streamer
```

## Configuration

Copy `.env.example` to `.env` and edit as needed. Precedence order (highest to lowest):

1. **CLI flags** (may be placed before or after the subcommand)
2. **Process environment variables**
3. **`.env` file** (default `.env`, or custom path via `--env-file`)
4. **Built-in defaults**

| CLI Flag | Env Variable | Default | Description |
| --- | --- | --- | --- |
| `--es-url <url>` | `ES_URL` | `http://localhost:9200` | Elasticsearch base URL |
| `--kibana-url <url>` | `KIBANA_URL` | `http://localhost:5601` | Kibana base URL |
| `--es-api-key <key>` | `ES_API_KEY` | *(empty)* | Elastic API key (`Authorization: ApiKey ...`) |
| `--es-username <user>` | `ES_USERNAME` | *(empty)* | Basic auth username (used if `ES_API_KEY` is unset) |
| `--es-password <pass>` | `ES_PASSWORD` | *(empty)* | Basic auth password |
| `--verify-tls[=<bool>]` / `--no-verify-tls` | `VERIFY_TLS` | `false` | TLS verification flag (`1`, `true`, `yes` / `0`, `false`, `no`) |
| `--env-file <path>` | *(none)* | `.env` | Path to `.env` file |

## Usage

```sh
# One-shot scenario injection (SSH brute force, PowerShell/curl|sh, C2 beacon, baseline)
log-streamer seed
# Compatibility mode flag:
log-streamer --mode seed

# Override .env / environment variables via CLI flags (before or after command)
log-streamer --es-url https://es.example:9200 --es-api-key "$KEY" --verify-tls seed
log-streamer stream --interval 2.0 --count 10 --env-file prod.env --no-verify-tls

# Continuous live log stream simulation (5s interval, infinite by default)
log-streamer stream --interval 5.0
log-streamer stream --interval 2.0 --count 10
log-streamer --mode stream

# Idempotently create/update detection rules in Kibana
log-streamer setup-rules
log-streamer setup-rules --install-prebuilt

# Poll .alerts-security.alerts-default until at least one alert appears
log-streamer verify --timeout 90

# Help & version
log-streamer --help
log-streamer --version
```

### Data Streams & Detection Rules

| Rule ID | Type | MITRE ATT&CK | Data Stream(s) | Severity | Risk Score |
| --- | --- | --- | --- | --- | --- |
| `siphai-ssh-bruteforce` | `threshold` (`source.ip >= 5`) | `TA0006` / `T1110` | `logs-system.auth-default` | high | 73 |
| `siphai-encoded-powershell` | `query` | `TA0002` / `T1059` | `logs-endpoint.events.process-default` | high | 70 |
| `siphai-c2-beacon` | `query` | `TA0011` / `T1071` | `logs-endpoint.events.network-default` | medium | 60 |
| `siphai-persistence-registry-cron` | `query` | `TA0003` / `T1547` | `logs-endpoint.events.registry-default`, `logs-endpoint.events.file-default` | high | 75 |
| `siphai-waf-web-attack` | `query` | `TA0001` / `T1190` | `logs-nginx.access-default` | medium | 65 |

Additional telemetry data streams emitted by `seed` / `stream`:
- `logs-windows.security-default` (Windows Security 4624/4625/4672 auth & privilege events)
- `logs-endpoint.events.package-default` (installed `deb`/`msi` software inventory)
- `logs-firewall.traffic-default` (perimeter `deny` and internal `allow` traffic)
- `logs-vpn.session-default` (corporate and anomalous VPN authentication sessions)

## Development

```sh
blood check     # Type, effect, and ownership checks
blood lint      # Style and idiom checks
blood test      # Offline unit test suite (uses http.Client.Stub)
blood build     # Compile native binary
```

## Security Notice

Blood `0.0.28` is pre-alpha and its `tls` package (`tls.Unaudited`) is **unaudited**. For production TLS transport, run behind a local TLS-terminating proxy or verify environment requirements carefully. The RFC 1321 MD5 helper in `src/md5.blood` is used solely to populate deterministic synthetic ECS `process.hash.md5` fields.

## License

See [LICENSE](LICENSE).
