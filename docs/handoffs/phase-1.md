# Phase 1. Retrieval

**Gate: PASS for the synthetic semantic workload.** The expanded corpus has ten families and author-assigned source metadata. MiniLM ONNX generated real vectors. FAISS Flat and HNSW queried the same eligible set, and the authorized candidate recheck ran before the content was returned. Index effort was supplied through a per-request FAISS parameter. Unit coverage tests an inconsistent candidate mapping and preserves the boundary.

Run `uv run --project apps/api --locked python benchmarks/retrieval.py` in a separate copy to regenerate calibration and scale measurements. The [calibration log](../../benchmarks/reports/retrieval-calibration.jsonl) contains 360 warm measurements and 12 first-plan observations. The [scale-only log](../../benchmarks/reports/scale-only.jsonl) fell short of the recall target at efSearch 48. No paid calls. The planner uses calibration top-1 fidelity with separate source and verification constraints.
