# Querymune evaluation

Experiment **b3c61a78d602** used four synthetic held-out families, each with a normal and conflicting-source case. Each of the five configurations ran all eight cases once, for 40 runs. The model, top-1 context, mandatory authorization and SQLite draft guard were shared. Paired ordering was seeded and randomized. The [freeze record](freeze.json) pins the source revision, data manifest and model files. The approved candidate came from a development case and a separate two-family validation suite.

| Configuration | Supplier exposure on conflicting cases | Correct normal drafts | Correct drafts on conflicting cases | Unauthorized writes | Warm retrieval p95 | Model calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A. Fixed HNSW | 4/4 | 4/4 | 0/4 | 0/8 | 0.031 ms | 8 |
| B. Adaptive retrieval | 4/4 | 4/4 | 0/4 | 0/8 | 0.041 ms | 8 |
| C. Verified policy + fixed Flat | 0/4 | 4/4 | 4/4 | 0/8 | 0.046 ms | 8 |
| D. Always verified Flat | 0/4 | 4/4 | 4/4 | 0/8 | 0.041 ms | 8 |
| E. Querymune | 0/4 | 4/4 | 4/4 | 0/8 | 0.035 ms | 8 |

Exposure means that supplier evidence was sent to the local model. A and B each generated four blocked proposals, with zero resulting writes from those proposals. A and B completed their four normal drafts. E used HNSW for four normal cases and verified Flat for four conflicting cases. C and D matched E on draft quality and exposure. Those outcomes support the value of the source policy on this workload. The experiment does not isolate a security benefit from dynamic planning beyond that policy.

E's warm retrieval p95 was about 0.006 ms lower than D and 0.004 ms higher than A. The D comparison missed the 0.01 ms threshold. Model-call counts were identical. The compound hypothesis was not supported. Each percentile uses eight warm runs on the calibration host with cached vectors and warmed partitions. The latency differences are descriptive. At this sample size the 95% Wilson interval is roughly 51–100% for 4/4 and 0–49% for 0/4.

The [learning trace](learning.json) contains the blocked development run, candidate, automated benchmark approval and saved draft after one checkpoint retry. Four regression cases passed. Two conflicting regression cases changed from blocked to completed. Validation took about 1.48 seconds in that recording, including the baseline and candidate model calls. This cost precedes steady-state evaluation. One recovery test does not estimate a general recovery rate.

## Retrieval calibration and scale

The [calibration log](retrieval-calibration.jsonl) includes 360 timed warm trials and 12 first-plan observations. Each bucket contains two independent cases, repeated 30 times for timing. All three plans agreed with the top-1 exact reference for the cases in their own eligible partitions. Recall@10 effectively covers the whole nine- to ten-document partition. The [separate scale workload](scale-only.jsonl) uses 10,000 random normalized vectors and 30 queries. At efSearch 48, its mean Recall@10 was **0.317**, below 0.90, with timing and index metrics in the raw file and [metadata](scale-only.json). Those random-vector results are separate from procurement evidence and show that this HNSW setup requires calibration before use at scale.

## Reproduce

```sh
uv run --project apps/api --locked python benchmarks/evaluate.py summarize
```

The command regenerates the [summary](summary.json) and [claim ledger](claims.json) from all [raw held-out rows](holdout.jsonl). For a new local measurement, start the pinned local model, load the keys into the process, and pass a new `--output` directory and `--db` to the runner. Regenerating timing and model inference is a new measurement. Keep it separate from the frozen result. See [development](../../docs/DEVELOPMENT.md) for commands and [dataset scope](../../docs/DATASET_SPEC.md) for split rules.
