# Physical plans and cost model

The optimizer receives a server-built QueryProfile with authorized scope, corpus snapshot, task class, quality floor, latency budget, risk ceiling and policy version. Plan enumeration starts with the authorized partitions and applies the active source and verification constraints.

| Plan family | Physical operators | Eligibility |
| --- | --- | --- |
| ANN | Authorized partition HNSW, bounded efSearch and candidate count, exact rerank | Measurements cover the requested workload and permitted partitions |
| Exact | Authorized partition Flat, top-k selection | Corpus and latency budget allow it |
| Verified exact | Flat against authoritative eligible partitions, evidence verification before model use | Authoritative partition and mandatory verifier available |

Use per-plan calibration grouped by corpus size, index parameters and workload, with sufficient repeated observations and conservative bounds. Feasibility requires fitted quality at or above the floor, upper latency and risk at or below budget, correct authorization and all mandatory controls. Define quality for the relevant search population and report when a policy narrows that population. Treat unknown risk as unavailable for a constrained request. Emit a typed abstention if none are feasible.

Among feasible candidates, minimize a documented weighted sum of normalized latency, estimated work and residual evidence risk, with plan ID as tie-break. Keep estimate units, ranges, sample counts and calibration revision in the PlanDecision. Risk uses documented server-owned evidence signals and is a heuristic. Exact scoring alone offers no security guarantee. Put measured execution cost and latency in distinct trace fields.

Under the hero policy, the controller requires authoritative evidence and verification, making ordinary HNSW infeasible for that task class. The executor selects the authoritative partition Flat index and invokes verification. The plan fingerprint changes when algorithm, partitions, candidate budget or verification operators change. Inspect the actual engine events before claiming a physical change. An unworkable plan produces an abstention.

## Implemented profile

Studio uses top-1 context. The quality floor uses top-1 agreement with exact retrieval over the same eligible partition. Runtime candidates are HNSW (efSearch 8 with exact candidate rerank), eligible Flat, and authoritative verified Flat. The score adds warm p95 milliseconds divided by 10, work units divided by 4, and the risk proxy weighted at 0.15. Work units are 1, 2 and 4, respectively, and the supplier-context proxy is 0.7 when eligible search lacks the authority verifier. These are fixed heuristics. A recognized supplier context after approval requires authoritative verified evidence. The failed candidate and zero-budget routes abstain or reject without adding authority.

## Phase 9 implementation

The Phase 8 score above is retained as a historical reference. The new warm objective combines calibrated end-to-end retrieval p95 and native search p50 in milliseconds. It first enforces applicable policy, supported top-1 fidelity, latency and risk bounds, and excludes dominated candidates within the same authorized scope. Fast and higher effort HNSW execute with separate efSearch and pool settings. The verified candidate set can use HNSW or Flat. Runtime and expanded evaluation use separate calibration files. The semantic study chose Flat on both sides of activation. The tighter source set, verifier, policy version and trace make the physical execution materially different. [Phase 9 calibration](../benchmarks/phase9/evidence/runtime-calibration.json)
