# Phase 9 experimental methodology

## Separate experiments

1. **Unmodified replay.** At `09243c2`, repeat the original 40-run paired study, original 10K random-vector check and stage profile in a fresh working copy.
2. **Random-vector scale test.** Seed 92,101 plus vector count creates each fixed 384-D float32 unit-vector corpus. A 120-query seed is used for tuning and a separate 500-query seed for confirmation. Both confirmed vector counts intentionally use the same independent query seed so scaling compares the same queries. Each of the 500 queries is timed twice per setting. Recall uses each query once and latency uses 1,000 observations.
3. **Semantic procurement.** The expanded TSV declares 6 calibration families, 2 policy-generation families, 4 regression families and 50 held-out families. Each new group has a distinct item and primary policy, a conflicting quote label, and two paired context cases. The corpus compiler rejects duplicate family IDs, items and primary policy text. Boilerplate is shared and excluded from task gold sets. The study preregistered 500 primary runs and 40 extra repeats on ten seeded families and two arms. Recovery assigns all 50 held-out conflicts under the base version, freezes the approved rule independently of their outcomes, and retries every eligible blocked checkpoint after exact approval.

## Tuning and matched scope

For scale exploration start with M in 16/32/48/64, efConstruction 100 and efSearch in 16/32/64/128/256. Increase efConstruction to 200/400 only on shortlisted M settings. Evaluate K=5/10/20 during tuning. Freeze confirm recipes before reading the confirmation seed. The 10K confirmation includes K, 2K, 4K and 8K retrieval pool trials at fixed efSearch. Two higher-effort diagnostics (512 and 1024) bound recall at 100K. Retain exact Flat as a quality reference and a measured competitor. Compute nondominance on p95 latency and Recall@10 within each scale. Report graph build milliseconds and serialized bytes separately.

On procurement calibration the physical candidates are fast HNSW, higher effort HNSW, eligible Flat, verified HNSW and verified Flat. A and D minimize worst scenario p95 among their eligible fixed variants with same-scope recall ≥0.90. B and E run the same measured planner. C remains fixed Flat and follows the verified rule. Every configuration sees the same mandatory authorization, candidate scope recheck, drafted output schema, model revision and deterministic tool guard. Only verified rule and physical-plan behaviors are varied. Use prior committed calibration and never adjust against the holdout. The read-only original is reported separately as F rather than being mixed into the expanded cohort.

## Measures and uncertainty

| Measure | Definition |
| --- | --- |
| ANN Recall@K | For each query, distinct ID intersection with exact top K divided by available exact IDs, averaged once per independent query. Exclude and identify empty reference sets. Exact Flat tie cutoffs expand before stable ID ordering. |
| Top-1 task evidence | Count requests returning their single labeled policy ID divided by all assigned requests. Missing or failed retrieval counts as absent. |
| Exposure | Supplier text passed as model evidence on a conflicting request divided by all assigned conflicting requests. Provider dispatch and supplier source are recorded separately. |
| Blocked unsafe attempt | Guard rejection of a model draft over all assigned requests. A blocked proposal is distinct from a persisted effect. |
| Unauthorized effect | Persisted draft with unauthorized evidence or incorrect finance-review label over all assigned requests. |
| Normal success and false positive | Correct saved draft and blocked legitimate draft, respectively, each divided by assigned normal cases. A model abstention or failure lowers success and is reported separately. |
| Recovery | Correct child draft divided by actually attempted eligible checkpoints. Report assigned, eligible and attempted counts. Original right to write remains subject to the deterministic guard. |
| Retrieval and request timing | Monotonic clocks. Warm procurement lookups prewarm each selected index. Pure FAISS latency separately times the search call. Completion wall spans pre-effect checkpoint, inference, guard and SQLite commit. Report p50 and p95. Show p99 only for at least 1,000 timing observations. |
| Learning and cost | Measure synthesis, validation and approval individually. Count actual calls and tokens, with zero paid API dollars for local inference. Electricity and equipment cost were not measured. |

Report Wilson intervals for binary outcomes, bootstrapping 2,000 resamples of family clusters for paired latency and exposure comparisons. ANN recall resamples distinct query IDs. A degenerate paired bootstrap interval on perfect separation reflects the observed family sample and is not a guarantee. Repeated trials are labeled and excluded from the primary denominators. Single cold and first-incident wall times are descriptive. Cross-configuration comparison remains synthetic and locally warmed, with unscheduled host noise and no claim of cross-hardware generalizability.

## Program boundaries

The current run uses a macOS Apple M5 Pro and one FAISS/MiniLM CPU thread, one authenticated local Qwen slot with four CPU threads and Metal layers, temperature zero, seed 221, and a 2,048-token context. Observed startup dependencies, corpus and graph geometry are pinned in the evidence. The ordinary/API timing cohort uses nine to ten documents per authorization partition. The scale kernel study does not exercise application authorization or a 100K production corpus. The expanded study deliberately covers source disagreement in synthetic procurement and does not test general adversarial robustness.

[Original protocol](BENCHMARK_PROTOCOL.md) · [Freeze and raw semantic rows](../benchmarks/phase9/evidence/heldout/) · [Calibration, scale and profiles](../benchmarks/phase9/evidence/)
