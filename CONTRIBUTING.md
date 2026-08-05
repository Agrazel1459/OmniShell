# Contributing

1. `make install-dev` (also installs the pre-commit hooks)
2. Make your change
3. `make lint && make typecheck && make test`
4. Open a PR using the template — check the boxes for real, not by habit

## Project layout
- `omnishell/` — the package
- `tests/` — pytest suite, no network/API key required (models are mocked)
- `config/` — example model registry
- `docker/`, `deploy/` — container + k8s deployment
- `docs/architecture/decisions/` — ADRs for anything non-obvious
