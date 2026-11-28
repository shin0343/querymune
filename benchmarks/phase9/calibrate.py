"""Calibrate small semantic partitions using only the declared calibration split."""

import argparse
import csv
import json
import platform
from pathlib import Path

import faiss
import numpy as np
from cohort import load_cohort
from querymune.corpus import ROOT, Corpus, corpus_manifest, digest, read_corpus
from querymune.embedding import MiniLM
from querymune.retrieval import EXACT, PLANS, VERIFIED, Retrieval

SCENARIOS = ("normal", "incident")


def calibrate(corpus: Corpus, path: Path) -> None:
    families = tuple(family for family in corpus.families if family.split == "calibration")
    if not families:
        raise ValueError("Missing calibration families")
    engine = Retrieval(MiniLM(ROOT / ".models/minilm"))
    rows = []
    for family in families:
        for scenario in SCENARIOS:
            for plan in PLANS:
                oracle = engine.search(family, scenario, VERIFIED if plan.verify else EXACT)
                expected = oracle.hits[0].id
                for _ in range(5):
                    engine.search(family, scenario, plan)
                for trial in range(60):
                    result = engine.search(family, scenario, plan)
                    rows.append(
                        {
                            "family": family.id,
                            "scenario": scenario,
                            "plan": plan.id,
                            "trial": trial,
                            "recall": int(result.hits[0].id == expected),
                            "evidence_labeled": result.hits[0].id == f"{family.id}.policy",
                            "search_ms": result.timings_ms["index"],
                            "retrieval_ms": result.timings_ms["total"],
                        }
                    )
    estimates = {}
    for scenario in SCENARIOS:
        estimates[scenario] = {}
        for plan in PLANS:
            subset = [r for r in rows if r["scenario"] == scenario and r["plan"] == plan.id]
            estimates[scenario][plan.id] = {
                "p95_ms": float(np.percentile([r["retrieval_ms"] for r in subset], 95)),
                "search_p50_ms": float(np.percentile([r["search_ms"] for r in subset], 50)),
                "recall": float(np.mean([r["recall"] for r in subset])),
                "samples": len(subset),
            }

    def fixed(choices):
        return min(
            (max(estimates[s][plan]["p95_ms"] for s in SCENARIOS), plan)
            for plan in choices
            if min(estimates[s][plan]["recall"] for s in SCENARIOS) >= 0.9
        )[-1]

    record = {
        "estimates": estimates,
        "engine": f"faiss-{faiss.__version__}",
        "embedding": engine.embedder.name,
        "host": platform.platform(),
        "calibration_manifest": digest(
            corpus_manifest(corpus.model_copy(update={"families": families}))
        ),
        "baseline_plans": {
            "A": fixed(("hnsw", "hnsw-accurate")),
            "D": fixed(("verified-flat", "verified-hnsw")),
        },
        "baseline_selection": "Minimum worst scenario warm p95 subject to same-scope recall >= 0.9",
        "timing_condition": "60 warm timing repetitions per family, 5 warmups; one FAISS thread",
    }
    record["id"] = digest(record)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n")
    with path.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, default=ROOT / "datasets/procurement.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    corpus = load_cohort(args.corpus) if args.corpus.suffix == ".tsv" else read_corpus(args.corpus)
    calibrate(corpus, args.output)
