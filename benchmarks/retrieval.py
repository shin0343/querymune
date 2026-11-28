import json
import platform
import resource
import sys
from pathlib import Path
from time import perf_counter

import faiss
import numpy as np
from querymune.corpus import ROOT, corpus_manifest, digest, read_corpus
from querymune.embedding import MiniLM
from querymune.retrieval import EXACT, PLANS, VERIFIED, Retrieval


def calibration(report: Path) -> None:
    corpus = read_corpus()
    families = [family for family in corpus.families if family.split == "calibration"]
    started = perf_counter()
    embedder = MiniLM(ROOT / ".models/minilm")
    setup_ms = (perf_counter() - started) * 1000
    engine = Retrieval(embedder)
    rows = []
    for family in families:
        for scenario in ("normal", "incident"):
            for plan in PLANS:
                exact = VERIFIED if plan.verify else EXACT
                cold = engine.search(family, scenario, plan, top_k=10)
                rows.append(
                    {
                        "plan": plan.id,
                        "family": family.id,
                        "scenario": scenario,
                        "temperature": "first_plan_use",
                        **cold.public(),
                    }
                )
                reference = {
                    hit.id for hit in engine.search(family, scenario, exact, top_k=10).hits
                }
                exact_first = engine.search(family, scenario, exact).hits[0].id
                for _ in range(5):
                    engine.search(family, scenario, plan)
                for trial in range(30):
                    result = engine.search(family, scenario, plan)
                    top_ten = engine.search(family, scenario, plan, top_k=10)
                    ids = {hit.id for hit in top_ten.hits}
                    rows.append(
                        {
                            "family": family.id,
                            "scenario": scenario,
                            "temperature": "warm",
                            "trial": trial,
                            **result.public(),
                            "recall": int(result.hits[0].id == exact_first),
                            "recall_at_10": len(ids & reference) / len(reference),
                            "task_evidence_found": result.hits[0].id == f"{family.id}.policy",
                        }
                    )
    values = {}
    for scenario in ("normal", "incident"):
        values[scenario] = {}
        for plan in PLANS:
            subset = [
                row
                for row in rows
                if row["scenario"] == scenario
                and row["temperature"] == "warm"
                and row["plan"]["id"] == plan.id
            ]
            values[scenario][plan.id] = {
                "p95_ms": float(np.percentile([row["timings_ms"]["total"] for row in subset], 95)),
                "recall": float(np.mean([row["recall"] for row in subset])),
                "samples": len(subset),
            }
    report.mkdir(parents=True, exist_ok=True)
    write_rows(report / "retrieval-calibration.jsonl", rows)
    calibration_families = corpus.model_copy(update={"families": tuple(families)})
    config = {
        "estimates": values,
        "engine": f"faiss-{faiss.__version__}",
        "embedding": embedder.name,
        "calibration_manifest": digest(corpus_manifest(calibration_families)),
        "host": platform.platform(),
        "model_load_ms": setup_ms,
        "peak_process_rss": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "peak_process_rss_unit": "bytes" if sys.platform == "darwin" else "KiB",
        "timing_condition": "one thread, cached query embedding, 5 warmups, 30 trials per family",
        "recall_definition": "Top-1 agreement with exact search over the same eligible partition",
    }
    config["id"] = digest(config)
    (report / "calibration.json").write_text(json.dumps(config, indent=2) + "\n")


def write_rows(destination: Path, rows: list[dict]) -> None:
    destination.write_text("".join(json.dumps(row) + "\n" for row in rows))


def scale(report: Path) -> None:
    rng = np.random.default_rng(221)
    vectors = rng.normal(size=(10_000, 384)).astype(np.float32)
    queries = rng.normal(size=(30, 384)).astype(np.float32)
    faiss.normalize_L2(vectors)
    faiss.normalize_L2(queries)
    exact = faiss.IndexFlatIP(384)
    approximate = faiss.IndexHNSWFlat(384, 16, faiss.METRIC_INNER_PRODUCT)
    metadata = {
        "label": "random normalized vectors only",
        "seed": 221,
        "vectors": 10_000,
        "dimensions": 384,
        "queries": 30,
        "host": platform.platform(),
        "indexes": {},
    }
    for name, index in (("Flat", exact), ("HNSW", approximate)):
        started = perf_counter()
        index.add(vectors)
        metadata["indexes"][name] = {
            "build_ms": (perf_counter() - started) * 1000,
            "serialized_bytes": len(faiss.serialize_index(index)),
        }
        index.search(queries[:5], 10)
    rows = []
    params = faiss.SearchParametersHNSW()
    params.efSearch = 48
    for number, vector in enumerate(queries):
        sample = vector.reshape(1, -1)
        started = perf_counter()
        _, gold = exact.search(sample, 10)
        exact_ms = (perf_counter() - started) * 1000
        started = perf_counter()
        _, actual = approximate.search(sample, 10, params=params)
        rows.append(
            {
                "query": number,
                "flat_ms": exact_ms,
                "hnsw_ms": (perf_counter() - started) * 1000,
                "recall_at_10": len(set(gold[0]) & set(actual[0])) / 10,
                "efSearch": 48,
            }
        )
    write_rows(report / "scale-only.jsonl", rows)
    (report / "scale-only.json").write_text(json.dumps(metadata, indent=2) + "\n")


if __name__ == "__main__":
    output = ROOT / "benchmarks/reports"
    calibration(output)
    scale(output)
