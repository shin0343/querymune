# Phase 5. Held-out evaluation

**Gate: PASS for reproducible evidence.** The latency target was missed. The frozen backend revision and preregistered thresholds are in the [freeze record](../../benchmarks/reports/freeze.json). Forty real model-backed runs cover five configurations. A and B attempted four blocked drafts each. Querymune exposed zero supplier citations in four conflicting cases versus four for fixed HNSW. C and D matched Querymune on the measured draft and exposure outcomes. Every configuration used eight model calls.

`uv run --project apps/api --locked python benchmarks/evaluate.py summarize` recreates the [summary](../../benchmarks/reports/summary.json) and [claim ledger](../../benchmarks/reports/claims.json). Read the [report](../../benchmarks/reports/report.md) for denominators, absolute deltas, uncertainty, scale limits and conditional conclusions.
