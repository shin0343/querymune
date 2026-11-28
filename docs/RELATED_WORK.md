# Related work and differentiation

Primary sources reviewed November 28, 2026. The comparison describes published capabilities and Querymune's intended scope. Its hypothesis requires the [paired experiment](BENCHMARK_PROTOCOL.md).

| Work | Published focus | Implication for Querymune |
| --- | --- | --- |
| Quake | Adaptive indexing and query effort for changing workloads and recall targets | Adaptive ANN is established. Evaluate policy-driven physical replanning after a documented incident. [Paper](https://arxiv.org/abs/2506.03437) |
| PoisonedRAG | Demonstrates how corrupted retrieval corpora can influence generated answers | Measure exposure and objective task outcomes separately. Keep procurement fixtures synthetic and the tool boundary local. [USENIX publication](https://www.usenix.org/conference/usenixsecurity25/presentation/zou-poisonedrag) |
| LlamaFirewall | Agent guardrails including scanning and alignment-oriented checks | Guardrails are complementary to controlling which physical plan and source partition produce context. [Meta implementation](https://github.com/meta-llama/PurpleLlama/tree/main/LlamaFirewall) |
| Promptfoo | Testing and evaluating model and application behaviors | Regression is an established practice. Bind a specific regression report to owner approval and activation. [Official documentation](https://www.promptfoo.dev/docs/intro/) |
| LangGraph | Checkpoint persistence and durable execution | Persistence can support replay. Querymune must additionally reauthorize and enforce one local effect. [Persistence docs](https://docs.langchain.com/oss/python/langgraph/persistence) |
| MIRAGE | Adaptive guards for manipulated textual evidence in RAG | Adaptive RAG defenses already exist. Demonstrate a narrow contribution through versioned human approval, real physical plan changes and a traceable retry. [Paper](https://link.springer.com/article/10.1186/s42400-026-00678-0) |

**Hypothesis.** Compared with fixed retrieval, verified replanning can reduce exposure or unsafe attempts in a frozen held-out procurement workload while sustaining utility and costing less in steady state than always-enhanced retrieval. Report the measured trade-offs and failure cases. The project makes no priority claim.

## Phase 9 positioning

The HNSW paper establishes the graph family, and FAISS provides effort controls and both exact and approximate implementations. Querymune's claim is integration of a bounded verified retrieval rule with measured physical candidate selection and auditable application effects. Quake studies adaptive ANN partitioning and recall under workload shifts at a different scale. This release uses small scoped partitions and independent random-vector kernel measurements to show the conditions under which exact search can be preferable. No priority or broad throughput claim follows. [HNSW paper](https://arxiv.org/abs/1603.09320) · [FAISS per-query parameters](https://github.com/facebookresearch/faiss/wiki/Setting-search-parameters-for-one-query) · [Quake](https://arxiv.org/abs/2506.03437)
