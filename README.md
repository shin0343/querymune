# Querymune

**Adaptive Retrieval. Verified Defense.**

Querymune is a security-aware retrieval project for AI agents. The first use case is a procurement assistant that prepares a local draft from synthetic policies and vendor documents. The planned workflow lets an operator validate and approve a retrieval policy after a document-driven failure, then inspect the changed physical search plan and retry from a pre-effect checkpoint.

This repository is at Phase 0. It contains a runnable API and Studio shell. Studio reports live API connectivity. Retrieval, agent inference, policy evolution, and benchmarks are upcoming milestones.

## Run locally

Install Python 3.12, Node.js 24, npm, and [uv](https://docs.astral.sh/uv/). Run `make install`, then use two terminals from the repository root.

```sh
make api
```

```sh
make web
```

Open [Studio](http://127.0.0.1:3000). The API liveness endpoint is [available locally](http://127.0.0.1:8000/api/v1/health). Run `make check` for tests, lint, type checking, and the production web build.

- [Product requirements and judging evidence](docs/PRD.md)
- [Architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md)
- [Experiment protocol](docs/BENCHMARK_PROTOCOL.md) and [evidence ledger](docs/EVIDENCE_LEDGER.md)
- [Development guide](docs/DEVELOPMENT.md) and [phase status](docs/TASKS.md)
