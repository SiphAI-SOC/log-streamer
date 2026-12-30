# Contributing

Thank you for contributing to `siphai-log-streamer-blood`!

## Prerequisites

- **Clang 16+**
- **Blood `0.0.28`** (matching `toolchain` in `package.blood`)

## Workflow

1. Fork and create a feature branch from `main`.
2. Keep commits small, focused, and atomic using Conventional Commits (e.g., `feat(ecs): ...`, `fix(cli): ...`, `docs: ...`).
3. Ensure every new helper or module has corresponding offline unit tests in `*_tests.blood` (use `http.Client.Stub` for HTTP calls — tests must not require network access or a live Elastic stack).
4. Before opening a pull request, verify:

```sh
blood pkg lock
blood check
blood lint
blood test
blood build -o siphai-log-streamer
```

## Releases

Releases are cut via annotated semver tags:

```sh
git tag -a vX.Y.Z -m "Release vX.Y.Z: ..."
git push origin vX.Y.Z
```

Pushing a `v*` tag triggers `.github/workflows/release.yml`, which builds compiled binaries for `linux-x86_64`, `linux-arm64`, and `macos-arm64`, generates `SHA256SUMS.txt`, and publishes a GitHub Release.
