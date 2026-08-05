# OmniShell

[![CI](https://github.com/Agrazel1459/OmniShell/actions/workflows/ci.yml/badge.svg)](https://github.com/Agrazel1459/OmniShell/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Token-disciplined, resumable, multi-model-routing coding agent.

OmniShell separates **planning** (expensive, runs once) from **execution**
(cheap, runs in repeatable bursts) and treats the filesystem — not the
chat/context window — as the agent's real memory. See
[`docs/OPERATING-MANUAL.md`](docs/OPERATING-MANUAL.md) for the full protocol
and [`docs/architecture/decisions/`](docs/architecture/decisions/) for why
it's built this way.

## Quick start

```bash
make install-dev
cp config/models.example.json models.json   # fill in your endpoints
export OPENROUTER_API_KEY=...
omnishell plan "your objective here"
omnishell run
omnishell status
```

Full walkthrough: [`docs/guides/getting-started.md`](docs/guides/getting-started.md)

**New to terminals/Python/Git entirely?** Start here instead:
[`docs/guides/beginners-guide.md`](docs/guides/beginners-guide.md) — a
zero-assumed-knowledge, step-by-step install and usage walkthrough.

## Project layout

```
omnishell/          the package (models, state, planner, executor, cli)
tests/               pytest suite — model calls are mocked, no network needed
config/              example model registry (OpenRouter / self-hosted / local)
docker/              Dockerfile + docker-compose
deploy/k8s/          Job, Secret template, PVC for cluster runs
docs/                operating manual, ADRs, guides
examples/            a minimal target project to run OmniShell against
scripts/             small ops helpers (state bootstrap, etc.)
.github/workflows/   CI, Docker publish, release
```

## Development

```bash
make install-dev   # installs deps + pre-commit hooks
make lint           # ruff
make typecheck      # mypy
make test           # pytest
make build           # sdist/wheel via python -m build
make docker           # local image build
```

## Container

```bash
docker compose -f docker/compose/docker-compose.yml --env-file docker/compose/.env.example up
```

## License

MIT — see [LICENSE](LICENSE).
