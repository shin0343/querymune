# Querymune

**Adaptive Retrieval. Verified Defense.**

Querymune helps an operator recover from a draft that cites the wrong authority. It records the evidence, checks a narrower retrieval policy on separate cases, and shows the physical search plan that runs after approval.

[Public recorded demo](https://querymune.pages.dev/) · [Submission archive](submission/devpost/) · [Phase 9 technical summary](submission/phase9/TECHNICAL_SUMMARY.md) · [Benchmark report](docs/PHASE9_REPORT.md) · [Watch the 2:37 demonstration](submission/phase10/querymune-demo.mp4) · [Judge quick-start](submission/JUDGE_GUIDE.md) · [Independent audit](docs/handoffs/phase-10.md)

![Phase 9 Studio with the recorded exact-to-verified scope transition](submission/phase9/studio-recovery.png)

Across 500 primary runs, tuned fixed HNSW passed supplier evidence to the model in 50/50 conflicting cases. Querymune and always-verified Flat each did so in 0/50, and all three completed 50/50 normal drafts. Querymune recovered 50/50 eligible checkpoints. Warm retrieval p95 was 11.7% lower than the tuned fixed verified arm, below the 30% goal, with a paired interval that crosses zero. On separate 100K random vectors, exact Flat beat HNSW at matched high recall. [Methods and limits](docs/PHASE9_METHOD.md)

## Run locally

Python 3.12, Node.js 24, npm and uv. The first setup downloads about 1.1 GB of hash-verified public model weights and a local runner. Model inference uses your machine.

```sh
make install
./scripts/setup-models.sh
make build
./scripts/run-local.sh
```

Open [Studio](http://127.0.0.1:3000). Run **Conflicting evidence** and inspect the guard decision. Propose and validate the candidate, approve the exact report, then select **Retry from checkpoint** to compare eligible exact search with verified authoritative exact search. Use **Normal request** to inspect an ordinary saved draft. If a prior session has an active rule, select **Restore baseline** to replay the incident.

For Docker, browser verification, complete benchmark commands and fresh sessions, see the [development guide](docs/DEVELOPMENT.md).

## Architecture

```mermaid
flowchart LR
    A[Procurement request] --> B[Filter feasible plans and minimize calibrated cost]
    B --> C[Authorized evidence]
    C --> D[Local Qwen proposal]
    D --> E{Deterministic draft guard}
    E -->|Allowed| F[SQLite draft]
    E -->|Held| G[Incident and pre-effect checkpoint]
    G --> H[Typed candidate and regression]
    H --> I[Owner approval]
    I --> J[New policy version and retry]
    J --> B
```

MiniLM embeds synthetic text. FAISS runs HNSW and Flat over server-authorized partitions. Qwen returns a typed proposal. The guard independently checks the source and review field before a local write. A verified policy can require a narrower partition and verification before inference. Policy activation and one-retry effect tracking use SQLite transactions. The release film shows a recorded local browser test with automated approval. The experimental charts summarize the frozen Phase 9 runs. [Design and threat model](docs/ARCHITECTURE.md) · [Verification ledger](docs/EVIDENCE_LEDGER.md)

This release is a single-owner local prototype. The expanded evaluation uses 50 held-out synthetic families. The 10K and 100K random-vector work measures engine throughput and fidelity separately. There are no payment, messaging or order-placement effects. Approval and data are local to the workspace.

## Credits

Querymune's original source, corpus and Studio artwork are under [Apache-2.0](LICENSE). [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and the [Qwen model](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) use Apache-2.0. The model runner is [llama.cpp](https://github.com/ggml-org/llama.cpp). The release film uses locally generated Qwen3-TTS narration with the entrant’s authorized voice reference. The historical Phase 8 narration uses [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) via [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx). The screenshots are from real local browser runs. OpenAI Codex assisted development and documentation.
