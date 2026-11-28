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
| VEC-01 | P0 | FND-05, FND-08 | 30m | Versioned synthetic corpus, labels, digest manifest, disjoint family split and separate scale workload | Planned |
| VEC-02 | P0 | FND-07, VEC-01 | 35m | Pinned real embedding, reproducible normalization, validated dimensions and cache keys | Planned |
| VEC-03 | P0 | VEC-02 | 35m | Real Flat and HNSW consume the same authorized vector universe, with proven search-effort propagation | Planned |
| VEC-04 | P0 | VEC-01, VEC-03 | 30m | Verify authorized partitions and pre-hydration checks, including high-similarity out-of-scope fixtures | Planned |
| VEC-05 | P0 | VEC-03, VEC-04 | 20m | Stage timings, parameters, provenance and exact-reference recall regenerate from measurements | Planned |
| VEC-06 | P0 | VEC-01–05 | 30m | CLI executes cold/warm real semantic search and passes authorization, result and index tests | Planned |
| OPT-01 | P0 | VEC-06 | 3h | Feasible choice responds to constraints and active policy, with abstention and reasons | Planned |
| AGT-01 | P0 | OPT-01, owner model configuration | 3h | Real inference and local guarded draft produce a trace with provider usage | Planned |
| IMM-01 | P0 | AGT-01 | 4h | Evidence → proposal → validation → owner approval → changed engine execution → idempotent retry | Planned |
| EVA-01 | P0 | IMM-01 | 3.5h | Five paired configurations, frozen split, raw evidence, regenerated claims and limits | Planned |
| UI-01 | P0 | EVA-01 | 3.5h | Accessible live Studio with run IDs, actual trace, policy approval and benchmark explorer | Planned |
| QA-01 | P0 | UI-01 | 4h | Reproducible fresh start, full defensive checks, screenshots and English demo | Planned |
| SUB-01 | P0 | QA-01, owner eligibility and source-access decision | 1.5h | Submission package matches rules, access verified, owner can submit | Planned |

Phase 1 starts at VEC-01 following the Phase 0 gate. Package installation, model download and Linux checks are recorded when they run. Later phase owners expand the corresponding summary row into the next actionable task set before implementation.
