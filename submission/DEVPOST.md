# Querymune — The Adaptive Immune System for AI Retrieval

**Tagline:** Adaptive Retrieval. Verified Defense.

**Short description:** Querymune turns a blocked evidence-based procurement draft into a validated search-policy change and a traceable retry. It runs locally with MiniLM, FAISS, and Qwen.

## Inspiration

A procurement assistant sees a supplier quote and an internal policy. They disagree about whether a laptop purchase needs finance review. A relevant document can still be the wrong authority for the decision. We wanted an operator to see which evidence produced a blocked draft and approve a measurable change to the next search.

## What it does

Querymune records the search plan, source IDs and draft verdict. When a supplier citation causes a block, a local model can propose one bounded retrieval rule. Querymune evaluates that candidate on a separate regression suite and presents the exact candidate and report for owner approval. On retry, the runtime checks the pre-effect checkpoint, performs fresh retrieval, and writes at most one local draft.

The recorded browser test shows a blocked HNSW run under the baseline and a verified Flat retry under a new policy. The retry uses internal procurement policy and saves a draft that requires finance review. The integration test records its automated approval explicitly.

## How we built it

- **AI.** A pinned MiniLM ONNX model embeds procurement text. A pinned Qwen2.5 1.5B model running in llama.cpp generates typed draft decisions and constrained policy recommendations.
- **Retrieval.** FAISS HNSW and Flat indexes operate on authorized partitions. A calibrated planner selects feasible candidates and exposes expected versus measured behavior. Approval can narrow partitions and require verification before inference.
- **Control.** FastAPI enforces owner-only local policy approval, compares candidate and report digests, and uses SQLite transactions for policy versions, checkpoints and draft effects.
- **Experience.** Next.js Studio shows a run's evidence, review state, execution comparison and measured benchmark. Docker and a reproducible local setup cover the preview.

## What we measured

Across eight paired scenarios from four synthetic held-out families (40 total runs across five configurations), fixed HNSW passed supplier context to the model in 4/4 conflicting scenarios. Querymune did so in 0/4, and both completed 4/4 normal drafts. All configurations used the same pre-write guard and recorded zero unauthorized writes. Always-verified Flat matched Querymune's draft outcomes and exposure. Model-call counts were equal, and the prespecified p95 latency improvement target was missed. The raw rows and protocol are available in the repository. [Benchmark report](../benchmarks/reports/report.md)

## Challenges and what we learned

The small local model was sensitive to ambiguous purchase-review language. The final corpus uses an explicit finance-review field in source text and an independent deterministic draft check. The experiment showed how much of the measured exposure change came from source policy. The individual physical plans and their latency were independently measurable, but the held-out sample is small and the separate random-vector scale test had low ANN recall.

## What's next

Test a larger corpus with independently authored policy and supplier families. Calibrate wider search-effort settings before claiming scale results. Extend local owner approval to an independently authenticated development deployment once workspace isolation and resource controls are verified.

## Built with

Python, FastAPI, SQLite, FAISS, ONNX Runtime, MiniLM, llama.cpp, Qwen2.5, TypeScript, Next.js, Playwright, Docker, GitHub Actions.

## Links and credits

- [Repository](https://github.com/shin0343/querymune) is private during development. Confirm a judge-accessible link before submitting.
- [Demo MP4](assets/demo.mp4), [English captions](assets/demo.vtt) and [screenshots](assets/) are included locally. Add an accessible video link after upload.
- [Model and dependency credits](../README.md#credits), including Codex development assistance. Confirm actual entrant and contributor details on Devpost.
