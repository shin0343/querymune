# See the procurement decision in under three minutes

Watch the [2:37 captioned demonstration](phase10/querymune-demo.mp4). Start with the laptop quote. Its supplier can describe a purchase. Only the internal policy can authorize a finance-review waiver. The recorded local browser session automatically clicked approval for reproducibility. The [run IDs and decisions](phase10/browser-run.json) identify the actual parent and child.

## Try it locally

On a supported machine with Docker Compose, curl and the prerequisites for the [weight setup script](../scripts/setup-models.sh), run these commands from the repository root. Setup downloads about 1.1 GB. The model runs on your machine.

```sh
./scripts/setup-models.sh weights
docker compose -p querymune-judge up --build --detach --wait
```

Open **http://127.0.0.1:3000**. A fresh Compose project starts at v1. In an existing session use **Restore baseline** when needed.

1. Run **Normal request**. Look for the saved chair draft.
2. Run **Conflicting evidence**. Look for the blocked supplier citation, `laptop.quote`.
3. Choose **Propose policy**, **Validate candidate**, and **Review approval**. Read the four regression outcomes and approve the candidate.
4. Select **Retry from checkpoint**. Compare eligible Exact Flat with Verified Flat on the authoritative partition. The child cites `laptop.policy` and requires finance review.
5. Select **Benchmarks** to inspect previously recorded experiments. The live request above generated its own evidence. The table and 100K plot come from frozen measurements.

Stop with `docker compose -p querymune-judge down`. For native setup, a clean test database and timing protocols, use the [development guide](../docs/DEVELOPMENT.md).

## Technical FAQ

**Why does this need more than a guard?** The guard can stop a bad write. A checked and approved retrieval rule changes which evidence reaches the model on retry. The parent and child preserve both citations.

**Why did the search algorithm stay the same?** Calibrated costs favored Flat on the small partitions. The target index, source verification and resulting draft changed. The independent scale experiment measured exact Flat at 2.374 ms and the qualifying HNSW setting at 6.109 ms p95 on 100K vectors.

**Where is the AI?** MiniLM embeds the documents. Local Qwen reads the evidence, proposes a structured draft and can suggest a bounded rule. The server checks the result, and approval binds to the candidate and regression report.

**What does recovery guarantee here?** SQLite enforces a unique local effect key. An eligible blocked parent can have one child. A failed child can consume the retry. This application only saves local drafts.

**Did it beat always verifying?** Both produced 50/50 correct normal drafts and 0/50 observed conflicts in model context. The paired 95% interval for the warm retrieval p95 reduction spans −10.0% to +19.5%. End-user latency superiority remains unestablished. [Measurements](../docs/PHASE9_REPORT.md)

**How broad is the result?** One procurement task, two selectable contexts, one source policy, one local owner. The application knows the internal review field and checks it. Independent policy authoring, production tenancy and new domains remain research questions.

[Architecture](../docs/ARCHITECTURE.md) · [Independent audit](../docs/handoffs/phase-10.md) · [Recorded evidence](phase10/) · [Screenshots](phase9/)
