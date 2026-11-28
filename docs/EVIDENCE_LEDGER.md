# Evidence ledger

Phase 0 rows refer to the source revision that contains this ledger. Runtime and experiment rows will pin their own revisions and digests. Use the exact command or reproduction steps in the [handoff](handoffs/phase-0.md).

| ID | State | Verification | Outcome and artifact |
| --- | --- | --- | --- |
| FND-E01 | Checked | Read official event, rules and schedule pages on Nov 28 | Deadline, submission requirements, rubrics and discrepancies in [competition](COMPETITION.md) |
| FND-E02 | Implemented (specification) | Cross-check judging evidence, policy transitions, optimizer constraint and metric definitions | [PRD](PRD.md), [architecture](ARCHITECTURE.md), [policy](POLICY_SPEC.md), [benchmark protocol](BENCHMARK_PROTOCOL.md) |
| FND-E03 | Checked | Read the cited authors' publications or official documentation | Six sources and bounded differentiation in [related work](RELATED_WORK.md) |
| FND-E04 | Tested locally | `make install`, then `make check` | Locked install, 1 pytest passed, Ruff and ESLint checks, TypeScript, and webpack production build passed on macOS arm64 |
| FND-E05 | Tested locally | Launch built Studio and Uvicorn on loopback, fetch API and Studio, stop API, fetch Studio again | HTTP 200 with `{"status":"ok"}`, then Studio rendered `Online` and `Unavailable` in the corresponding states |
| FND-E06 | Checked (package metadata) | Inspect PyPI release file names | Python 3.12-compatible FAISS and Torch wheel names for macOS arm64 and Linux x86_64, and pure Python Sentence Transformers wheel. Phase 1 installs and tests chosen versions. |
| FND-E07 | Implemented (CI workflow) | Inspect [.github/workflows/ci.yml](../.github/workflows/ci.yml) | See GitHub Actions for the hosted Linux check of the initial `main` revision. |
| FND-E08 | Deferred | `docker info --format '{{.ServerVersion}}'` | Local CLI 29.9.3 present. Daemon unavailable at the default socket. Docker is outside the foundation verification gate. |
| FND-E09 | Pending owner verification | Check entrant's eligibility, submission form and future judge access to source | Individual student entry is the planning assumption. [Competition](COMPETITION.md) |
| EVA-E01 | Proposed | Implement and execute the frozen paired benchmark | No experimental or model claims from Phase 0. [Protocol](BENCHMARK_PROTOCOL.md) |

## Release evidence

| ID | State | Artifact and outcome |
| --- | --- | --- |
| VEC-E01 | Measured | [Calibration](../benchmarks/reports/calibration.json), [raw search trials](../benchmarks/reports/retrieval-calibration.jsonl) and [scale-only measurements](../benchmarks/reports/scale-only.jsonl). Scale-only ANN recall fell below target. |
| IMM-E01 | Tested with real inference | [Learning trace](../benchmarks/reports/learning.json). Four verified regression cases, automated benchmark approval and one correct checkpoint retry. |
| EVA-E02 | Measured | [Frozen 40-run evaluation](../benchmarks/reports/holdout.jsonl), [summary](../benchmarks/reports/summary.json) and [claims](../benchmarks/reports/claims.json). The prespecified latency target was missed. |
| UI-E01 | Verified locally | [Browser trace and captures](../submission/assets/) and [Studio handoff](handoffs/phase-6.md). Approval uses an automated test session. |
| SUB-E01 | Ready for owner review | [Submission packet](../submission/FINAL_CHECKLIST.md) and [release manifest](../submission/RELEASE_MANIFEST.json). Upload and receipt remain owner actions. |

## Phase 9

| ID | State | Reproducible evidence |
| --- | --- | --- |
| P9-E01 | Independently rerun | [Original](../benchmarks/phase9/evidence/original/), [audit](PHASE9_AUDIT.md). Exact 31.67% old scale recall and unstable original latency comparison. |
| P9-E02 | Measured and tested | [Profiler](../benchmarks/phase9/profile_pipeline.py), [optimized stage profile](../benchmarks/phase9/evidence/optimized/profile.json), [paired validation ablation](../benchmarks/phase9/evidence/validation-ablation.json). |
| P9-E03 | Measured | [10K](../benchmarks/phase9/evidence/ann-confirm-10000.json), [100K](../benchmarks/phase9/evidence/ann-confirm-100000.json) and CSV files. 95% floor met. 100K 99% stretch and a speed advantage at matched quality were not observed. |
| P9-E04 | Measured with real local Qwen | [500 paired primary runs and 40 repeats](../benchmarks/phase9/evidence/heldout/), including exact candidate approval and 50 retries. 30% matched verified p95 target missed. |
| P9-E05 | Verified locally | [Verification handoff](handoffs/phase-9.md), [actual Studio capture](../submission/phase9/studio-benchmarks.png) and [generated charts](../submission/phase9/). |

## Phase 10

The [candidate audit](handoffs/phase-10.md) links the fresh real-model browser session, Docker and clean build checks, independent recount, planner probes and captioned submission film. The [submission closeout](../submission/devpost/) records owner-reported completion and the successful hosted CI for the judging snapshot.
