# Phase 2. Optimizer

**Gate: PASS.** The [planner](../../apps/api/src/querymune/planner.py) evaluates three physical plans, constrains by measured top-1 fidelity and warm p95, and uses an explicit heuristic score. Plans carry rejected reasons and the calibration digest. A zero latency budget abstains in the backend test. The authoritative plan uses a narrower index and a verifier rather than relying solely on exact search.

`make test` covers authorized candidate mapping, absent feasible plans and the effect of the approved rule on physical operators. The [calibration](../../benchmarks/reports/calibration.json) has two independent cases per bucket and repeats for timing precision. There is no cross-host calibration guarantee and no learned risk model.
