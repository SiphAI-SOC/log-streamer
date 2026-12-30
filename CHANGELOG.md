# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-12-30

### Added
- Windows Security auth telemetry (`logs-windows.security-default`) emitting `winlog.event_id` `4625`, `4624`, and `4672` events.
- Endpoint file drop, Windows Registry Run key persistence, Linux cron persistence, and installed software package inventory generators (`logs-endpoint.events.file-default`, `logs-endpoint.events.registry-default`, `logs-endpoint.events.package-default`).
- Web/proxy/WAF (`logs-nginx.access-default`), firewall `allow`/`deny` (`logs-firewall.traffic-default`), and VPN session (`logs-vpn.session-default`) generators.
- `related.*` collection for `winlog.event_data.IpAddress`, `winlog.event_data.TargetUserName`, `url.domain`, and `dns.question.name`.
- Benign baseline failure noise: internal SSH password failures and DNS `NXDOMAIN` responses.
- New Kibana detection rules: `siphai-persistence-registry-cron` (`T1547`) and `siphai-waf-web-attack` (`T1190`).
- Rotating scenario batches in `stream` mode covering web/WAF, firewall, VPN/Windows auth, and SSH/PowerShell/persistence.
- Unit tests verifying `build_seed_batch` and rotating `build_stream_batch` outputs against ECS `9.6.0`.

### Changed
- Correlated Linux kill chain on `web-prod-01`: SSH brute force accepted login (`SSH_SUCCESS_PID`), PAM session, `curl | sh` bash execution (`admin`, parent `SSH_SUCCESS_PID`), `/tmp/x.sh` drop, and `/etc/cron.d/siphai-health-sync` creation.
- Upgraded `siphai-ssh-bruteforce` detection rule from `query` to `threshold` (`source.ip >= 5`).

## [0.3.0] - 2026-12-30

### Added
- CLI flag overrides for all `.env` / environment configuration parameters (`--es-url`, `--kibana-url`, `--es-api-key`, `--es-username`, `--es-password`, `--verify-tls`, `--no-verify-tls`, `--env-file`) taking precedence over process env vars and `.env`.

## [0.2.0] - 2026-12-30

### Changed
- Renamed released binary, CLI name, and `--version`/`--help` banners from `siphai-log-streamer` to `log-streamer` to match the repository name.

### Added
- Homebrew tap distribution support via `SiphAI-SOC/homebrew-tap` and automatic `repository_dispatch` trigger on release (`notify-homebrew`).

## [0.1.0] - 2026-12-30

### Added
- Full rewrite of `siphai-log-streamer` in Blood `0.0.28`.
- ECS `9.6.0` JSON builders, RFC 1321 MD5 (for synthetic `process.hash.md5`), Corelight Community ID v1, deterministic SHA-1/SHA-256 hashes, 16-char entity IDs, RFC 4122 UUID v4, and automatic `related.*` collection.
- Host and user inventory matching Linux (`web-prod-01`, `app-prod-02`, `db-prod-01`, `bastion-01`) and Windows (`WORKSTATION-07`, `WORKSTATION-14`) profiles.
- Strict ECS `9.6.0` validator enforcing dotted-key prohibition, 21 required paths, UTC timestamp ordering, enum sets, IP/MAC/port checks, byte/packet sums, OS-consistent paths, and `related.*` pivoting integrity.
- Synthetic log generators for SSH brute force (`T1110`), encoded PowerShell / `curl | sh` (`T1059`), C2 beacons (`T1071`), and baseline background activity.
- `.env` and environment variable configuration loader via `config`.
- Elasticsearch `_bulk` NDJSON ingestion and alert polling client (`es_client`) with offline unit tests via `http.Client.Stub`.
- Idempotent Kibana detection rule provisioning and prebuilt rule installer (`kibana_client`).
- CLI parser and native executable entrypoint (`seed`, `stream`, `setup-rules`, `verify`, `--mode`, `--help`, `--version`).
- GitHub Actions CI (`ci.yml`) and multi-platform binary release (`release.yml`) workflows with SHA-256 checksums.
- Repository documentation: `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, and `.env.example`.
