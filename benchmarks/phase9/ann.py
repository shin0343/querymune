"""Isolated, single-thread FAISS evaluation on random unit vectors."""

import argparse
import csv
import gc
import json
import platform
from pathlib import Path
from time import perf_counter_ns

import faiss
import numpy as np

EFFORTS = (16, 32, 64, 128, 256)
KS = (5, 10, 20)
BASE = (16, 32)
FINALISTS = ((32, 200), (64, 200))
DIMS = 384


def recall_at_k(expected, found, k: int) -> float | None:
    gold = {int(i) for i in expected[:k] if i >= 0}
    actual = {int(i) for i in found[:k] if i >= 0}
    return len(actual & gold) / len(gold) if gold else None


def generate(count, seed):
    rng = np.random.default_rng(seed)
    vectors = rng.standard_normal((count, DIMS), dtype=np.float32)
    faiss.normalize_L2(vectors)
    return vectors


def oracle(index, queries):
    # Use a bounded exact lookup in the normal case and explicitly resolve a tie at the boundary.
    scores, ids = index.search(queries, max(KS) + 1)
    for count in KS:
        for i in np.flatnonzero(scores[:, count - 1] == scores[:, count]):
            exact_scores, exact_ids = index.search(queries[i : i + 1], index.ntotal)
            order = np.lexsort((exact_ids[0], -exact_scores[0]))
            ids[i, :count] = exact_ids[0][order[:count]]
    return ids


def index_build(vectors, graph):
    started = perf_counter_ns()
    if graph:
        m, construction = graph
        index = faiss.IndexHNSWFlat(DIMS, m, faiss.METRIC_INNER_PRODUCT)
        index.hnsw.efConstruction = construction
    else:
        index = faiss.IndexFlatIP(DIMS)
    index.add(vectors)
    build_ms = (perf_counter_ns() - started) / 1e6
    return index, build_ms, faiss.serialize_index(index).nbytes


def candidates(phase, size):
    if phase == "tune":
        graphs = [(m, 100) for m in (16, 32, 48, 64)]
        graphs += [(m, c) for m in (32, 64) for c in (200, 400)]
        return [(graph, [(e, 10) for e in EFFORTS]) for graph in graphs]
    graphs = [(None, [(0, 10)]), (BASE, [(48, 10), (256, 10)])]
    if size == 10_000:
        graphs += [(FINALISTS[0], [(32, 10), (128, 10), (256, 10)])]
    # Higher effort is included as a diagnostic above the requested sweep.
    graphs += [(FINALISTS[1], [(32, 10), (128, 10), (256, 10), (512, 10), (1024, 10)])]
    if size == 10_000:
        graphs[-1][1].extend((128, pool) for pool in (20, 40, 80))
    return graphs


def run(phase: str, size: int, output: Path) -> None:
    faiss.omp_set_num_threads(1)
    vectors = generate(size, 92101 + size)
    n = 120 if phase == "tune" else 500
    queries = generate(n, 92102 if phase == "tune" else 92103)
    exact, _, _ = index_build(vectors, None)
    gold = oracle(exact, queries)
    del exact
    rows = []
    configs = []
    replicates = 1 if phase == "tune" else 2
    for graph, searches in candidates(phase, size):
        index, build_ms, index_bytes = index_build(vectors, graph)
        for effort, pool in searches:
            params = None
            if graph:
                params = faiss.SearchParametersHNSW()
                params.efSearch = effort
            graph_name = f"m{graph[0]}-c{graph[1]}" if graph else "flat"
            name = f"{graph_name}-e{effort}-p{pool}"
            current = []
            print(f"{phase} {size}: {name} build {build_ms:.1f}ms", flush=True)
            for top_k in KS if phase == "tune" else (10,):
                k = max(top_k, pool)
                for vector in queries[:5]:
                    index.search(vector.reshape(1, -1), k, params=params)
                for trial in range(replicates):
                    order = np.random.default_rng(92104 + trial).permutation(n)
                    for qid in order:
                        vector = queries[qid : qid + 1]
                        started = perf_counter_ns()
                        scores, ids = index.search(vector, k, params=params)
                        elapsed = (perf_counter_ns() - started) / 1e6
                        rank = np.lexsort((ids[0], -scores[0]))
                        found = ids[0][rank]
                        col = recall_at_k(gold[qid], found, top_k)
                        current.append(
                            {
                                "config": name,
                                "query": int(qid),
                                "trial": trial,
                                "top_k": top_k,
                                "recall": col,
                                "ms": elapsed,
                            }
                        )
            rows.extend(current)
            for top_k in sorted({r["top_k"] for r in current}):
                selected = [r for r in current if r["top_k"] == top_k]
                timings = np.array([r["ms"] for r in selected])
                recalls = [r["recall"] for r in selected if r["trial"] == 0]
                lo = hi = None
                if phase == "confirm":
                    rng = np.random.default_rng(92105)
                    bootstrap = rng.choice(recalls, size=(2000, len(recalls))).mean(axis=1)
                    lo, hi = [float(x) for x in np.percentile(bootstrap, [2.5, 97.5])]
                configs.append(
                    {
                        "config": name,
                        "size": size,
                        "top_k": top_k,
                        "m": graph[0] if graph else None,
                        "ef_construction": graph[1] if graph else None,
                        "ef_search": effort if graph else None,
                        "candidate_pool": max(top_k, pool),
                        "queries": n,
                        "observations": len(timings),
                        "recall": float(np.mean(recalls)),
                        "recall_bootstrap95": [lo, hi] if lo is not None else None,
                        "p50_ms": float(np.percentile(timings, 50)),
                        "p95_ms": float(np.percentile(timings, 95)),
                        "p99_ms": float(np.percentile(timings, 99))
                        if len(timings) >= 1000
                        else None,
                        "index_bytes": index_bytes,
                        "build_ms": build_ms,
                    }
                )
        del index
        gc.collect()
    for row in configs:
        row["pareto"] = not any(
            other["top_k"] == row["top_k"]
            and other["recall"] >= row["recall"]
            and other["p95_ms"] <= row["p95_ms"]
            and (other["recall"] > row["recall"] or other["p95_ms"] < row["p95_ms"])
            for other in configs
        )
    output.mkdir(parents=True, exist_ok=True)
    stem = f"ann-{phase}-{size}"
    (output / f"{stem}.json").write_text(
        json.dumps(
            {
                "host": platform.platform(),
                "faiss": faiss.__version__,
                "threads": 1,
                "dimensions": DIMS,
                "size": size,
                "distinct_queries": n,
                "query_seed": 92102 if phase == "tune" else 92103,
                "trials": replicates,
                "configs": configs,
            },
            indent=2,
        )
        + "\n"
    )
    with (output / f"{stem}.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["tune", "confirm"])
    parser.add_argument("--size", type=int, choices=[10_000, 100_000], default=10_000)
    parser.add_argument("--output", type=Path, default=Path("benchmarks/phase9/evidence"))
    args = parser.parse_args()
    run(args.phase, args.size, args.output)
