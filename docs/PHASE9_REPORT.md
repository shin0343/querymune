# Querymune Phase 9 report

## 1. Executive summary

Phase 9 preserved `main` at `09243c2` and froze the measured runtime and semantic experiment at `6288faacb6ca12155457ddb30c5d00e0830741ed`. A calibrated physical planner replaced fixed work scores, and the runtime reduced unnecessary candidate processing, duplicate graph construction, and repeated model inference during validation.

The 500-run primary procurement cohort found 50/50 conflicting supplier contexts sent by tuned fixed HNSW versus 0/50 by Querymune, with 50/50 correct normal drafts in both. The fixed verified arm also achieved 0/50 exposure and 50/50 correct normal drafts. The 30% latency-improvement target was missed. On random 100K vectors, HNSW reached 98.74% Recall@10 at efSearch 1024 and was slower than exact Flat. [Paired measurements](../benchmarks/phase9/evidence/heldout/summary.json) · [100K results](../benchmarks/phase9/evidence/ann-confirm-100000.json)

## 2. Original benchmark failure analysis

- The original E p95 was 0.03482 ms versus D at 0.04106 ms. The 0.00624 ms difference was below the 0.010 ms threshold. The unmodified replay reversed the sign with E at 0.04429 ms and D at 0.04270 ms. They differed by a few microseconds on only eight samples per arm.
- The original ANN workload reached 31.67% Recall@10 at M 16, efConstruction 32 and efSearch 48. The literal rerun reproduced 31.67%. On the independent 10K confirmation queries, that recipe reached 30.30%. Raising efSearch to 256 at the same geometry increased recall to 75.38%. Increasing graph density and construction effort produced further gains.
- Both application planners operated on partitions of approximately nine or ten records. Exact search can win in this regime. The original planner's static work penalty made low-effort HNSW cheaper by construction, even when Flat kernels were quicker. Full-index candidate hydration, duplicate scores, and unnecessary hashing also consumed time. [File-level audit](PHASE9_AUDIT.md)

## 3. Root causes and profiling evidence

Original cold startup to runtime construction was 42.05 ms with ONNX load included. On the first normal request, document encoding cost 13.30 ms, HNSW insertion 0.045 ms, and the model call 221.15 ms out of 237.97 ms wall. On warm protected requests the original Qwen-call p95 was 172.81 ms out of 175.12 ms wall. Original validation spent 1,433.86 ms of 1,486.44 ms in eight real Qwen calls.

The [stage profile](../benchmarks/phase9/evidence/original/profile.json) and [optimized profile](../benchmarks/phase9/evidence/optimized/profile.json) report start, preparation, embedding, engine search, candidate recheck, verification, ranking/hydration, optimization, SQLite operations, serialization, model calls, synthesis and retry. The profiler traces nested stages, so independently timed parent and child stages overlap. All reported cold and first-incident values are single observations unless noted.

## 4. Implemented optimizations

- **Calibrated physical choices.** Optimize warm p95 plus kernel search p50 subject to same-scope fidelity, latency, applicable policy, and provenance risk ceiling. Compute Pareto dominance within each permitted scope. Both HNSW efforts are executable through a per-call FAISS parameter. The ordinary current workload chooses eligible exact and the approved policy chooses verified authoritative exact. The traces record alternatives, actual scope, index geometry, executed parameters, and policy version.
- **Immutable assets and a shorter result path.** Bind authorized sets on every call and reuse immutable vectors and index assets only when membership matches within one corpus and embedder. Build each kernel on first use. Use native inner products, resolve a tied exact cutoff explicitly, recheck candidate scope, and hydrate only the selected hits. Cached assets have no decision or permission state. Fresh authorization and provenance checks run after approval and rollback.
- **Paired validation reuse.** Share only a real structured response to byte-identical normal-case prompts within the same validation pair, exact scope, manifest, and pinned model. The memo pins both policy versions and is discarded after the pair. Both plans, evidence checks, and deterministic guards still run. Conflicting cases always call the model separately. Existing synthesis results are reused for the same incident record. Validation and synthesis avoid duplicate concurrent work in the single process.
- **Smaller policy read.** Run claim checks the active policy's manifest without decoding the entire stored regression report and commits bookkeeping transactionally.

Disk-persisted indexes, incremental index updates and batching were investigated as options. The prototype constructs small immutable partitions and is dominated by local inference. They are deferred. [Optimizer spec](OPTIMIZER_SPEC.md) · [Threat model](THREAT_MODEL.md)

## 5. Before and after

| Same development workload | Original | Phase 9 | Interpretation |
| --- | ---: | ---: | --- |
| First normal request | 237.97 ms | 200.91 ms | One observation per revision with model variability |
| First conflicting request | 212.29 ms | 214.03 ms | A cold conflict still builds the required partition |
| Warm protected retrieval p95 | 0.03342 ms | 0.02192 ms | 34.4% lower across 1,000 observations per revision, including profiler wrapper and public result serialization |
| Warm protected request p95 | 175.12 ms | 178.01 ms | No measured end-to-end improvement in this replay |
| First development regression | 1,486.44 ms / 8 calls | 1,175.52 ms / 6 calls | Identical four regression cases |
| Development checkpoint retry | 210.65 ms | 214.45 ms | One measured child per revision |

Ten alternating isolated validation pairs on the same Phase 9 implementation show median **1,506.3 → 1,163.2 ms**, down **22.8%**, with eight versus six Qwen calls and all 20 gates passing. A separate 200-pair microbenchmark on the same protected family found median operation costs of 16.56 → 0.42 µs for equivalent-partition preparation, 16.02 → 2.25 µs for building both kernels versus the selected Flat kernel, 20.00 → 7.71 µs for the old versus bounded verified retrieval path, and 14.33 → 2.25 µs for reading the policy manifest instead of decoding the report. These scopes overlap and do not sum to the end-to-end improvement. [Isolated timings](../benchmarks/phase9/evidence/isolated-costs.json) [Before profile](../benchmarks/phase9/evidence/original/profile.json) · [After profile](../benchmarks/phase9/evidence/optimized/profile.json) · [Validation pairs](../benchmarks/phase9/evidence/validation-ablation.json)

| Random scale, 500 queries × two timing observations per configuration | Recall@10 | Warm engine p95 | Build | Serialized index |
| --- | ---: | ---: | ---: | ---: |
| 10K legacy M16, C32, ef48 | 30.30% | 0.130 ms | 0.39 s | 16.80 MB |
| 10K M64, C200, ef128 | 95.46% | 0.285 ms | 2.89 s | 20.64 MB |
| 10K M64, C200, ef256 | 99.76% | 0.554 ms | 2.89 s | 20.64 MB |
| 10K exact Flat | 100% | 0.216 ms | 0.0004 s | 15.36 MB |
| 100K legacy M16, C32, ef48 | 4.56% | 0.159 ms | 8.77 s | Approx. 168 MB |
| 100K M64, C200, ef256 | 74.12% | 2.037 ms | 148.25 s | 206.41 MB |
| 100K M64, C200, ef1024 | 98.74% | 6.109 ms | 148.25 s | 206.41 MB |
| 100K exact Flat | 100% | 2.374 ms | 0.004 s | 153.60 MB |

M is graph degree and C is efConstruction. At 100K, the 95% floor required an effort above the requested 256 sweep, with Recall@10 bootstrap 95% interval 98.40–99.04% at ef1024. Pool sizes 10, 20, 40 and 80 returned the same 95.46% Recall@10 at 10K M64/C200/ef128. No larger pool or exact reranker is justified by these full-precision results. At 100K, p99 was 2.613 ms for Flat and 6.331 ms for ef1024, with 1,000 timings in each arm. Higher probe effort could improve recall but the exact kernel already dominates these regimes at matched quality. [10K raw settings](../benchmarks/phase9/evidence/ann-confirm-10000.json) · [100K raw settings](../benchmarks/phase9/evidence/ann-confirm-100000.json)

## 6. Baseline and ablation results

| Arm | Plans | Conflicting exposure | Normal success | Conflict success | Warm retrieval p95 | Request p95 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A Tuned fixed HNSW | 100 HNSW | 50/50 | 50/50 | 0/50 | 0.03292 ms | 209.97 ms |
| B Optimizer only | 100 eligible Flat | 50/50 | 50/50 | 0/50 | 0.03149 ms | 209.90 ms |
| C Verified policy with fixed Flat | 50 eligible, 50 verified | 0/50 | 50/50 | 50/50 | 0.03238 ms | 204.54 ms |
| D Tuned fixed verified | 100 verified Flat | 0/50 | 50/50 | 50/50 | 0.02980 ms | 204.15 ms |
| E Querymune | 50 eligible, 50 verified | 0/50 | 50/50 | 50/50 | 0.02631 ms | 204.09 ms |

A and D were independently fixed by the calibration slice. Every arm made 100 model calls. B preserved the supplier exposure of A despite changing operators. C, D and E shared exposure and utility, and C and E executed the same family of physical plans on this corpus. The policy explains the measured security improvement. E's descriptive p95 reduction versus D is **11.7%** with a family-bootstrap interval of **−10.0% to 19.5%**. This misses 30% and does not establish a steady-state speedup. E was only about 0.06 ms faster end-to-end at p95. No evidence supports a saving in calls or a strong performance penalty claim for D on this workload. Original F uses a different, four-family cohort and remains separate. [Summary and raw runs](../benchmarks/phase9/evidence/heldout/)

## 7. Expanded security evaluation

All 50 pre-activation conflict parents were blocked and qualified for retry. All 50 retried after the same independently trained, exact approved candidate and all 50 produced the expected internal-policy draft. Retry p95 was 214.37 ms. Learning used one policy-generation case and eight regression cases on disjoint families. Synthesis took 160.53 ms, expanded validation 2,485.70 ms and 12 model calls, and approval 0.76 ms. These are separate from steady state.

No arm recorded an unauthorized persisted effect or a false-positive guard block among its 50 normal cases. A and B each had 50 guard-blocked attempts on 100 assigned cases. C, D and E had none. No primary calls failed or abstained. The 40 repeated runs agreed with their original status and were counted separately. [Learning](../benchmarks/phase9/evidence/heldout/learning.json) · [Recovery](../benchmarks/phase9/evidence/heldout/recovery.jsonl)

## 8. Statistical limitations

Wilson 95% for 50/50 is 92.9–100%, and for 0/50 is 0–7.1%. Thus the normal success and false-positive point targets were met, with insufficient sample size to establish both thresholds at 95% confidence. A family-bootstrap exposure interval of exactly −100 percentage points reflects deterministic separation in this synthetic set. It does not establish robustness on live supplier data. Two timing repetitions share the same kernel queries and are not additional independent accuracy cases. The model, permission group, text templates, and hardware are limited in scope. [Full protocol](PHASE9_METHOD.md)

## 9. Security regression results

Tests cover within-scope recall, exact tie handling, duplicate candidate IDs, missing calibration, two HNSW efforts, physical-plan guard enforcement across five paths, family scope isolation, concurrent graph publication, stale or failed policy reports, normal prompt equality, rollback, and one-effect retry with concurrent requests. The authorization and deterministic guard decisions remain hard requirements. The only tool effect is a local SQLite draft. Public multi-tenant claims are outside this prototype's scope.

## 10. Automated test and CI evidence

See the [verification handoff](handoffs/phase-9.md) for exact commands, checked environments and CI status. The hosted GitHub workflow from the previous main release is not Phase 9 evidence.

## 11. Updated submission claims

Lead with the switch from supplier-eligible Flat to verified authoritative Flat, and a controlled authorized retry. Show why semantic fit alone does not settle source authority. Compare five arms with counts and measured latency. Show Flat beating high-effort ANN at 100K in the observed random-vector regime. The result supports choosing an operator using measurement and policy constraints. [Devpost draft](../submission/DEVPOST.md) · [Technical summary](../submission/phase9/TECHNICAL_SUMMARY.md) · [Storyboard](../submission/phase9/STORYBOARD.md)

## 12. Unresolved risks

The runtime calibrates very small partitions. The 100K study is isolated and uses independent random vectors. Supplier disagreement detection in the semantic cohort uses explicit server context and one policy family, with no production threat generalization. Local hardware and timing noise limit speed claims. A 1M stress test was timeboxed out after the 100K dense graph took 148 seconds to build. Hosted CI and actual publication require separate authorization.

## 13. Acceptance matrix

| Requirement | Status | Evidence |
| --- | --- | --- |
| Reproduce and explain original failures | PASS | Baseline rerun, file-level audit, effort isolation |
| Authorization-aware retrieval correctness and executable calibrated alternatives | PASS | Scope and tie tests, parameter tests and executed profiles |
| ANN Recall@10 ≥95% | PASS | Meets at 10K and 100K with different tuning. 100K needs ef1024. |
| Stretch Recall@10 ≥99% | FAIL at 100K | 10K achieved 99.76% at ef256. 100K high-effort point is 98.74%. |
| 50 distinct normal and 50 distinct controlled conflicts | PASS | 50 paired group IDs and 500 primary model runs |
| Normal success ≥95%, false positives ≤5% | PASS at observed point estimates | 50/50 correct and 0/50 false positives, intervals disclosed |
| Exposure reduction ≥80% | PASS at observed point estimate | A 50/50, E 0/50 |
| Recovery ≥90% | PASS at observed point estimate | 50/50 eligible retries correct |
| Protected p95 reduction ≥30% vs tuned D | FAIL | 11.7% and paired interval crosses zero |
| 100K evaluation, raw and reproducible | PASS | 500 distinct queries and 1,000 latency observations per setting |
| Optional 1M scale trial | BLOCKED within timebox | 100K build time and scope priority |
| Local automated and Linux parity verification | PASS | 13 backend tests, two Playwright tests, locked installs, lint, type checks, builds and real Docker inference |
| Hosted CI on Phase 9 | BLOCKED by external publication boundary | Verify Linux locally and retain exact distinction |
| Product, evidence and submission materials reconciled | PASS | Studio data, figures, claims and storyboard |

## 14. Recommendation

Use the Phase 9 branch as a **local release candidate for owner review**. The verified policy change and expanded evidence are ready to explain. Retain the existing stable MP4 as a Phase 8 record until the Phase 9 scenes are edited. Keep the missed latency and 100K stretch targets visible. Further speed work should compare the same authorization partition and quality before investing in a larger graph or concurrency. [Exact reproduction](handoffs/phase-9.md)
