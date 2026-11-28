# Phase 0 handoff

Completed November 28, 2026. Phase 0 establishes the product and experiment contracts and a runnable starter. The private GitHub repository name is `querymune`, matching the engineering contract. The local work folder is `query-mune`.

## Delivered

- [Engineering contract](../ENGINEERING_CONTRACT.md), [competition](../COMPETITION.md), [charter](../PROJECT_CHARTER.md) and [product requirements](../PRD.md).
- [Architecture](../ARCHITECTURE.md), [API contract](../API_CONTRACT.md), [optimizer](../OPTIMIZER_SPEC.md), [threat model](../THREAT_MODEL.md), [policy](../POLICY_SPEC.md) and [decisions](../adr/0001-foundation-decisions.md).
- [Dataset](../DATASET_SPEC.md), [benchmarks](../BENCHMARK_PROTOCOL.md), [related work](../RELATED_WORK.md), [roadmap](../ROADMAP.md), [task graph](../TASKS.md) and [ledger](../EVIDENCE_LEDGER.md).
- [FastAPI health endpoint](../../apps/api/src/querymune/main.py), [Next.js Studio shell](../../apps/web/app/page.tsx), locked dependencies, [smoke test](../../tests/test_health.py), [CI workflow](../../.github/workflows/ci.yml) and [development instructions](../DEVELOPMENT.md).

## Checks

macOS 26.7 arm64, Python 3.12.14, uv 0.12.19, Node 24.0.2, npm 11.4.0 and Git 2.40.1. The commands below assume these tools are on PATH.

| Command or check | Observed result |
| --- | --- |
| `make install` | uv locked sync and npm ci succeeded. npm reported 0 vulnerabilities and a deprecation notice for ESLint 9. |
| `make check` | 1 pytest passed. Ruff lint/format, ESLint, Next type generation, TypeScript, and production Next webpack build passed. |
| Production runtime smoke | Uvicorn returned 200 with `{"status":"ok"}`. Studio returned 200 and rendered online while the API was running, then unavailable after stopping the API. |
| `docker --version` and `docker info --format '{{.ServerVersion}}'` | CLI reports 29.9.3. The default daemon socket was unavailable. |
| PyPI release-file inspection | FAISS CPU 1.16.0 provides compatible cp310 abi3 wheels on Apple Silicon and Linux x86_64. Torch 2.15.0 shows cp312 wheels on both. Sentence Transformers 6.3.0 provides a pure Python wheel. Actual installation and model execution are Phase 1. |

To reproduce the runtime check, build with `make build`, then start the API with `make api` and Studio with `npm --prefix apps/web start` in separate terminals. From a third terminal run the following. Stop the API and fetch Studio again to see `Unavailable`.

```sh
curl -fsS http://127.0.0.1:8000/api/v1/health
curl -fsS http://127.0.0.1:3000/ | rg -o '<dd class="live">Online</dd>'
```

## Gate and prerequisites

| Foundation acceptance | Status |
| --- | --- |
| Official deadline and submission constraints reviewed | PASS |
| Product requirements, architecture, trust boundary, and explicit policy transitions agree | PASS |
| Five baselines, shared mandatory controls, metrics and holdout discipline defined | PASS |
| Locked starter executes, tests pass and production Studio reports actual API state | PASS |
| Task graph and measurable Phase 1 gate documented | PASS |
| Entrant eligibility and judge access to source confirmed | PENDING OWNER before release |
| Docker and real retrieval/model execution | DEFERRED to their implementation phases |

The Phase 0 implementation gate passes. Actual owner time is unreported and no paid model calls were made. Apache-2.0 is selected for the starter. The owner still needs to confirm eligibility and later determine how judges will access the source. No Devpost actions were performed.

The next task is VEC-01. Prepare the versioned synthetic corpus and grouped manifest, then verify a real model and engine in VEC-02 and VEC-03. Continue through VEC-06 only within Phase 1 authorization and stop at its gate.
