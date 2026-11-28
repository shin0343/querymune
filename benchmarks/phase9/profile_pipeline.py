"""Time production methods without substituting the model, retriever or database."""

import argparse
import json
import os
import platform
import subprocess
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
from time import perf_counter_ns
from unittest.mock import patch

import faiss
import numpy as np
from querymune.embedding import MiniLM
from querymune.provider import LocalProvider, Recommendation
from querymune.retrieval import Retrieval
from querymune.runtime import Runtime, from_env
from querymune.store import Store


def stats(values: list[float]) -> dict:
    percentiles = np.percentile(values, [50, 95, 99])
    return {
        "n": len(values),
        "p50_ms": float(percentiles[0]),
        "p95_ms": float(percentiles[1]),
        "p99_ms": float(percentiles[2]) if len(values) >= 1000 else None,
    }


def profile(output: Path, repeats: int, db: Path, *, validation_reuse=True) -> None:
    samples = defaultdict(list)
    rows = []

    def measure(obj, method, label):
        original = getattr(obj, method)

        def wrapped(*args, **kwargs):
            name = label(*args, **kwargs) if callable(label) else label
            start = perf_counter_ns()
            try:
                return original(*args, **kwargs)
            finally:
                samples[name].append((perf_counter_ns() - start) / 1e6)

        return patch.object(obj, method, wrapped)

    def observe(phase, operation):
        samples.clear()
        start = perf_counter_ns()
        result = operation()
        elapsed = (perf_counter_ns() - start) / 1e6
        outcome = result if isinstance(result, dict) else {}
        retrieval = (outcome.get("retrieval") or {}).get("timings_ms", {})
        runtime = outcome.get("pipeline_ms", {})
        rows.append(
            {
                "phase": phase,
                "elapsed_ms": elapsed,
                "status": outcome.get("status"),
                "run_id": outcome.get("id"),
                "retrieval_ms": retrieval,
                "runtime_ms": runtime,
                "calls": {name: list(values) for name, values in samples.items()},
            }
        )
        return result

    with ExitStack() as hooks:
        for obj, method, label in (
            (MiniLM, "__init__", "embedding_model_load"),
            (
                MiniLM,
                "encode",
                lambda self, texts: "encode_query" if len(texts) == 1 else "encode_documents",
            ),
            (Retrieval, "prepare", "partition_prepare"),
            (faiss.IndexFlatIP, "add", "flat_add"),
            (faiss.IndexHNSWFlat, "add", "hnsw_add"),
            (Runtime, "plan", "profile_and_plan"),
            (
                LocalProvider,
                "generate",
                lambda self, schema, *_: (
                    "synthesis_inference" if schema is Recommendation else "action_inference"
                ),
            ),
            (json, "dumps", "json_serialize"),
        ):
            hooks.enter_context(measure(obj, method, label))
        for method in (
            "start",
            "save_checkpoint",
            "finish",
            "get_run",
            "create_candidate",
            "get_candidate",
            "save_report",
            "approve",
        ):
            hooks.enter_context(measure(Store, method, f"db_{method}"))
        runtime = observe("runtime_start", lambda: from_env(db=db))
        runtime.validation_reuse = validation_reuse
        normal = runtime.family("normal")
        incident = runtime.family("incident")
        observe("cold_normal", lambda: runtime.run(normal, "normal"))
        before = observe("first_incident", lambda: runtime.run(incident, "incident"))
        candidate = observe("synthesis", lambda: runtime.synthesize(before["id"]))
        validated = observe("regression", lambda: runtime.validate(candidate["id"]))
        if validated["report"]["passed"]:
            observe(
                "approval",
                lambda: runtime.store.approve(
                    validated["id"],
                    validated["digest"],
                    validated["report_digest"],
                    runtime.manifest,
                    "phase9-automated-profile",
                ),
            )
            observe("retry", lambda: runtime.run(incident, "incident", parent=before["id"]))
        for _ in range(repeats):
            observe("warm_normal", lambda: runtime.run(normal, "normal"))
            observe("warm_protected", lambda: runtime.run(incident, "incident"))
        for _ in range(1000):
            policy = runtime.store.policies()[0]
            plan, _ = runtime.plan("incident", policy)
            observe(
                "warm_retrieval_only",
                lambda plan=plan: runtime.retrieval.search(
                    incident,
                    "incident",
                    plan,
                ).public(),
            )

    def grouped():
        by_phase = defaultdict(lambda: defaultdict(list))
        for row in rows:
            group = by_phase[row["phase"]]
            group["wall_ms"].append(row["elapsed_ms"])
            for kind, val in row["retrieval_ms"].items():
                group[f"retrieval_{kind}"].append(val)
            for name, values in row["calls"].items():
                group[f"{name}_per_sample"].append(sum(values))
            if row["phase"] == "regression":
                group["action_calls"].append(len(row["calls"].get("action_inference", [])))
        return {
            phase: {key: stats(values) for key, values in group.items()}
            for phase, group in by_phase.items()
        }

    sources = {
        "host": platform.platform(),
        "machine": platform.machine(),
        "processor": subprocess.getoutput("sysctl -n machdep.cpu.brand_string"),
        "cores": os.cpu_count(),
        "faiss": faiss.__version__,
        "faiss_threads": faiss.omp_get_max_threads(),
        "llm": runtime.provider.model,
        "embedding": runtime.retrieval.embedder.name,
        "model_threads": 4,
        "validation_reuse": validation_reuse,
        "model_parallel": 1,
        "model_context": 2048,
        "concurrency": 1,
        "note": "Wall-clock hooks add instrumentation overhead. Nested stages overlap.",
        "phases": grouped(),
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "profile.json").write_text(json.dumps(sources, indent=2) + "\n")
    (output / "profile.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--repeats", type=int, default=12)
    parser.add_argument("--no-validation-reuse", action="store_true")
    options = parser.parse_args()
    profile(
        options.output,
        options.repeats,
        options.db,
        validation_reuse=not options.no_validation_reuse,
    )
