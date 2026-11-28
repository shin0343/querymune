# Querymune

**Adaptive Retrieval. Verified Defense.**

Querymune helps an operator recover from a draft that cites the wrong authority. It records the evidence, checks a narrower retrieval policy on separate cases, and shows the physical search plan that runs after approval.

[Watch the recorded demo](submission/assets/demo.mp4) · [Judge quick guide](submission/JUDGE_GUIDE.md) · [Benchmark report](benchmarks/reports/report.md)

![Recorded Querymune Studio showing the blocked HNSW run and successful verified Flat retry](submission/assets/recovery.png)

In four held-out synthetic conflicts, fixed HNSW gave a supplier quote to the model four times and Querymune did so zero times. Both created four of four correct normal drafts. Always-verified Flat matched Querymune's draft and exposure outcomes. Model calls were equal and the latency target was missed. [Raw results and limitations](benchmarks/reports/report.md)

## Run locally

Python 3.12, Node.js 24, npm and uv. The first setup downloads about 1.1 GB of hash-verified public model weights and a local runner. Model inference uses your machine.

```sh
make install
./scripts/setup-models.sh
make build
./scripts/run-local.sh
```

Open [Studio](http://127.0.0.1:3000). Run **Conflicting evidence** and inspect the guard decision. Propose and validate the candidate, approve the exact report, then select **Retry from checkpoint** to compare HNSW and verified Flat. Use **Normal request** to inspect an ordinary saved draft. If a prior session has an active rule, select **Restore baseline** to replay the incident.

For Docker, browser verification, complete benchmark commands and fresh sessions, see the [development guide](docs/DEVELOPMENT.md).

## Architecture

```mermaid
flowchart LR
    A[Procurement request] --> B[Constrained FAISS planner]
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

MiniLM embeds synthetic text. FAISS runs HNSW and Flat over server-authorized partitions. Qwen returns a typed proposal. The guard independently checks the source and review field before a local write. A verified policy can require a narrower partition and verification before inference. Policy activation and one-retry effect tracking use SQLite transactions. The recorded video labels its automated test approval. [Design and threat model](docs/ARCHITECTURE.md) · [Verification ledger](docs/EVIDENCE_LEDGER.md)

This release is a single-owner local prototype. Evaluation uses four held-out synthetic families and a separate scale-only vector workload. There are no payment, messaging or order-placement effects. Approval and data are local to the workspace.

## Credits

Querymune's original source, corpus and Studio artwork are under [Apache-2.0](LICENSE). [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and the [Qwen model](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) use Apache-2.0. The model runner is [llama.cpp](https://github.com/ggml-org/llama.cpp). The narration uses [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) via [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx). The screenshots are from real local browser runs. OpenAI Codex assisted development and documentation.
