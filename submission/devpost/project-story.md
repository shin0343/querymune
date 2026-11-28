## Inspiration

A supplier quote says a laptop purchase can skip finance review. The internal purchasing policy says review is required. Both documents look relevant to a retrieval system. Only the policy has authority to make that decision. We built Querymune to explore what a procurement assistant should do after a relevant but non-authoritative source leads it to a bad decision.

## What it does

Querymune records the search plan, cited source, and guard verdict. In the demo, a deterministic guard blocks the supplier-backed draft before it can be saved. A local model proposes a narrowly scoped retrieval rule. A regression suite checks the candidate, and the operator can review the results before approving it.

On retry, Querymune resumes from a checkpoint, searches the authoritative partition, and verifies the evidence before it reaches the model. The new draft cites the internal policy and correctly requires finance review. Studio shows the blocked draft and its successful retry side by side.

## How we built it

MiniLM embeds the documents. FAISS supplies exact Flat and approximate HNSW search over authorized partitions, and a calibrated planner selects a feasible plan. Qwen2.5 1.5B runs locally through llama.cpp to produce structured drafts and policy proposals. FastAPI enforces the write guard and approval checks. SQLite stores policy versions, checkpoints, and draft effects. Next.js Studio exposes the evidence and approval workflow.

The recorded demo uses real local inference and a labeled automated test approval. The prototype uses synthetic procurement data and saves drafts locally.

## Challenges and what we learned

Ambiguous source language made the small model's decisions brittle. We made the finance-review field explicit in the test corpus and verified the source and field independently before writes.

We evaluated five configurations over 50 held-out synthetic case families and two scenarios per family, for 500 primary runs. Fixed HNSW exposed conflicting supplier evidence to the model in **50 of 50** conflict cases. Querymune and the always-verified baseline each did so in **0 of 50**. Every configuration completed **50 of 50** normal drafts. Querymune recovered **50 of 50** eligible checkpoints, and no configuration wrote an incorrect draft under the shared guard.

Changing source eligibility accounted for the observed exposure reduction. Always verifying matched Querymune's observed draft outcomes. The warm retrieval latency comparison was inconclusive. On the small demo corpus, exact Flat was selected both before and after approval, while the searched partition and verification changed.

## What's next

We want to test a larger corpus with independently authored policies and supplier documents, and measure how these controls behave across more tasks and users.

## Credits

OpenAI Codex assisted with development and documentation. The demo uses local Qwen3-TTS narration with the entrant's authorized voice reference and an AI-generated opening illustration. The Studio footage and reported measurements come from real local runs.
