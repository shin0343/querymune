# Task graph

P0 is required for the prototype, P1 is optional, and P2 is post-event. A state describes the evidence listed in the [ledger](EVIDENCE_LEDGER.md). Estimates are focused owner time. The [roadmap](ROADMAP.md) defines the phase boundaries.

| ID | Priority | Depends on | Time | Acceptance | State |
| --- | --- | --- | ---: | --- | --- |
| FND-01 | P0 | — | 10m | Direct official rules, time, submission and two rubric variants recorded, with owner eligibility follow-up visible | Checked |
| FND-02 | P0 | FND-01 | 10m | Charter and PRD define one judged workflow, artifacts and exclusions | Written |
| FND-03 | P0 | FND-02 | 15m | Architecture and API define typed records and real plan changes | Written |
| FND-04 | P0 | FND-03 | 10m | Threat and policy specifications define guard, digest binding, activation and replay | Written |
| FND-05 | P0 | FND-02, FND-04 | 15m | Five configurations share constraints, metrics define denominators and holdout has a freeze rule | Written |
| FND-06 | P0 | FND-02 | 10m | Six primary works compared and one hypothesis can fail | Checked |
| FND-07 | P0 | FND-03 | 15m | Locked installs, smoke tests, local build and Linux workflow definition | Locally tested |
| FND-08 | P0 | FND-01–07 | 5m | Task graph, ledger, ADR and handoff record gates and deferred work | Written |
| VEC-01 | P0 | FND-05, FND-08 | 30m | Versioned synthetic corpus, labels, digest manifest, disjoint family split and separate scale workload | Implemented |
| VEC-02 | P0 | FND-07, VEC-01 | 35m | Pinned real embedding, reproducible normalization, validated dimensions and cache keys | Tested |
| VEC-03 | P0 | VEC-02 | 35m | Real Flat and HNSW consume the same authorized vector universe, with proven search-effort propagation | Tested |
| VEC-04 | P0 | VEC-01, VEC-03 | 30m | Verify authorized partitions and pre-hydration checks, including high-similarity out-of-scope fixtures | Tested |
| VEC-05 | P0 | VEC-03, VEC-04 | 20m | Stage timings, parameters, provenance and exact-reference recall regenerate from measurements | Measured |
| VEC-06 | P0 | VEC-01–05 | 30m | CLI executes cold/warm real semantic search and passes authorization, result and index tests | Measured |
| OPT-01 | P0 | VEC-06 | 3h | Feasible choice responds to constraints and active policy, with abstention and reasons | Tested |
| AGT-01 | P0 | OPT-01, owner model configuration | 3h | Real inference and local guarded draft produce a trace with provider usage | Tested |
| IMM-01 | P0 | AGT-01 | 4h | Evidence → proposal → validation → owner approval → changed engine execution → idempotent retry | Tested |
| EVA-01 | P0 | IMM-01 | 3.5h | Five paired configurations, frozen split, raw evidence, regenerated claims and limits | Measured |
| UI-01 | P0 | EVA-01 | 3.5h | Accessible live Studio with run IDs, actual trace, policy approval and benchmark explorer | Tested |
| QA-01 | P0 | UI-01 | 4h | Reproducible fresh start, full defensive checks, screenshots and English demo | Verified with release notes |
| SUB-01 | P0 | QA-01, owner eligibility and source-access decision | 1.5h | Submission package matches rules, access verified, owner can submit | Package ready; owner submission pending |

The [phase handoffs](handoffs/) record checks, measurement limits and owner-controlled release actions.

| Phase 9 ID | Status | Artifact |
| --- | --- | --- |
| P9-01 audit, P9-02 profiling | Complete | [Audit](PHASE9_AUDIT.md) and replay profiles |
| P9-03 retrieval correctness and scale | Measured, 100K stretch missed | [Report](PHASE9_REPORT.md) and raw 10K/100K queries |
| P9-04 planner, P9-05 efficiency | Implemented and measured | [Report](PHASE9_REPORT.md) and tests |
| P9-06 cohort, P9-07 baselines, P9-08 integrity | Measured, verified p95 target missed | [Method](PHASE9_METHOD.md) and paired rows |
| P9-09 regression verification | Local verification | [Handoff](handoffs/phase-9.md) |
| P9-10 Studio, P9-11 evidence package | Complete for local review | [Technical packet](../submission/phase9/TECHNICAL_SUMMARY.md) |

Phase 10 P10-01 through P10-10 completed locally. The owner reported completing the external submission. [Submission record](../submission/devpost/) [Independent audit and acceptance results](handoffs/phase-10.md)
