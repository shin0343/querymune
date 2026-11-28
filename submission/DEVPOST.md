# Querymune — The Adaptive Immune System for AI Retrieval

**Tagline:** When an AI cites the wrong source, change what it searches next.

**Short description:** Querymune turns a blocked evidence-based procurement draft into a validated search-policy change and a traceable retry. It runs locally with MiniLM, FAISS, and Qwen.

## Inspiration

A procurement assistant sees a supplier quote and an internal policy. They disagree about whether a laptop purchase needs finance review. A relevant document can still be the wrong authority for the decision. We wanted an operator to see which evidence produced a blocked draft and approve a measurable change to the next search.

## What it does

Querymune records the search plan, source IDs and draft verdict. When a supplier citation causes a block, a local model can propose one bounded retrieval rule. Querymune evaluates that candidate on a separate regression suite and presents the exact candidate and report for owner approval. On retry, the runtime checks the pre-effect checkpoint, performs fresh retrieval, and writes at most one local draft.

In the recorded Studio workflow, the calibrated planner picks eligible exact search for the initial run. The guard blocks the supplier-backed draft. The validated policy changes the target index to the authoritative partition and adds a pre-inference verifier. The checkpoint retry cites internal policy and saves the correct local draft. The demo captures come from a real browser test with logged automated approval.

## How we built it

- **AI.** A pinned MiniLM ONNX model embeds procurement text. A pinned Qwen2.5 1.5B model running in llama.cpp generates typed draft decisions and constrained policy recommendations.
- **Retrieval.** FAISS HNSW and Flat indexes operate on authorized partitions. A calibrated planner selects feasible candidates and exposes expected versus measured behavior. Approval can narrow partitions and require verification before inference.
- **Control.** FastAPI enforces owner-only local policy approval, compares candidate and report digests, and uses SQLite transactions for policy versions, checkpoints and draft effects.
- **Experience.** Next.js Studio shows a run's evidence, review state, execution comparison and measured benchmark. Docker and a reproducible local setup cover the preview.

## What we measured

Across 500 primary runs on 50 held-out synthetic families, tuned fixed HNSW passed supplier context to the model in 50/50 conflicting cases. Querymune and the tuned always-verified arm each did so in 0/50. All arms produced 50/50 correct normal drafts. Querymune recovered 50/50 eligible checkpoints. The deterministic draft guard was identical across arms, and no arm wrote an unauthorized draft. The optimizer-only arm still exposed supplier context in 50/50 conflicts. Source policy explains the observed security improvement.

The measured p95 reduction versus the fixed verified arm was 11.7%, below the 30% target, with an interval crossing zero. All arms made the same number of model calls. In separate random-vector tests, high-effort HNSW reached 98.74% Recall@10 at 100K, and exact Flat was faster at the measured quality floor. These results motivate selecting physical operators with measured evidence. [Phase 9 report](../docs/PHASE9_REPORT.md)

## Challenges and what we learned

The small local model was sensitive to ambiguous purchase-review language. The final corpus uses an explicit finance-review field in source text and an independent deterministic draft check. The experiment showed how much of the measured exposure change came from source policy. The individual physical plans and their latency were independently measurable, but the corpus remains synthetic, the 100K stretch recall target was missed, and the measured latency differences are small.

## What's next

Test a larger corpus with independently authored policy and supplier families. Calibrate wider search-effort settings before claiming scale results. Extend local owner approval to an independently authenticated development deployment once workspace isolation and resource controls are verified.

## Built with

Python, FastAPI, SQLite, FAISS, ONNX Runtime, MiniLM, llama.cpp, Qwen2.5, TypeScript, Next.js, Playwright, Docker, GitHub Actions.

## Links and credits

- [Repository](https://github.com/shin0343/querymune) is private during development. Confirm a judge-accessible link before submitting.
- [Final narrated demo](phase10/querymune-demo.mp4), [English captions](phase10/demo.vtt), [captured run IDs](phase10/browser-run.json) and [measured charts](phase9/). Local Qwen3-TTS uses the entrant’s authorized voice reference. The opening laptop illustration is AI-generated. Studio footage and reported measurements come from the local runs. Add the judge-accessible video link after upload.
- [Model and dependency credits](../README.md#credits), including Codex development assistance. Confirm actual entrant and contributor details on Devpost.
