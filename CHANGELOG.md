# Changelog

All notable changes to this project are documented here.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [0.1.0] - 2026-08-05
### Added
- Initial release: planner, executor, state layer, CLI (`plan` / `run` / `status`)
- Burst-scoped execution with checkpointing and token-budget enforcement
- Model-class routing (`trivial` / `moderate` / `hard`) with automatic escalation
- Docker + docker-compose + k8s Job/PVC/Secret manifests
- CI (lint/typecheck/test matrix), Docker publish, and release workflows
- ADRs, contributor guide, and getting-started docs
