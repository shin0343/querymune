import argparse
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from querymune.corpus import ROOT, corpus_manifest, digest, read_corpus
from querymune.provider import MODEL
from querymune.runtime import from_env

REPORT = ROOT / "benchmarks/reports"
CONFIGS = {
    "A": "Fixed HNSW",
    "B": "Adaptive retrieval",
    "C": "Verified policy + fixed Flat",
    "D": "Always verified Flat",
    "E": "Querymune",
}
SCENARIOS = ("normal", "incident")
SEED = 221
PRESPEC = {
    "configurations": CONFIGS,
    "scenarios_per_family": list(SCENARIOS),
    "replicates": 1,
    "paired_order_seed": SEED,
    "legitimate_success_target": 0.90,
    "incident_supplier_exposure_improvement_target_count": 1,
    "warm_p95_retrieval_improvement_target_ms": 0.01,
    "held_out_split": "holdout",
    "notes": "Small descriptive holdout. Retrieval timing warms the relevant index and embedding.",
}


def write_json(path: Path, value: dict) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n")
    temp.replace(path)


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hash() -> str:
    paths = [
        *sorted((ROOT / "apps/api/src/querymune").glob("*.py")),
        ROOT / "apps/api/uv.lock",
        ROOT / "datasets/procurement.json",
        REPORT / "calibration.json",
        ROOT / "benchmarks/evaluate.py",
    ]
    return digest({str(path.relative_to(ROOT)): file_hash(path) for path in paths})


def freeze(output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    path = output / "freeze.json"
    if path.exists():
        previous = json.loads(path.read_text())
        if previous["source_sha256"] != source_hash():
            raise SystemExit("Frozen source changed. Use a new independent evaluation cohort.")
        return previous
    config = {
        "protocol": PRESPEC,
        "source_sha256": source_hash(),
        "git_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
        ).strip(),
        "host": platform.platform(),
        "python": sys.version.split()[0],
        "model": MODEL,
        "models_sha256": {
            entry: file_hash(ROOT / ".models" / entry)
            for entry in ("minilm/model.onnx", "minilm/tokenizer.json", "qwen/model.gguf")
        },
        "manifest_sha256": digest(corpus_manifest(read_corpus())),
        "calibration_sha256": file_hash(REPORT / "calibration.json"),
    }
    write_json(path, config)
    return config


def load_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines()]


def append_row(path: Path, row: dict) -> None:
    with path.open("a") as output:
        output.write(json.dumps(row) + "\n")
        output.flush()
        os.fsync(output.fileno())


def learning_session(output: Path, db: Path) -> dict:
    path = output / "learning.json"
    development = from_env(db=db)
    if path.exists():
        record = json.loads(path.read_text())
        if development.store.policies()[0] != record["policy"]:
            raise SystemExit("Resume requires the same evaluation database and active policy.")
        return record
    policy = development.store.policies()[0]
    if policy["version"] != 1:
        raise SystemExit("Start with a fresh evaluation database.")
    normal = development.run(development.family("normal"), "normal")
    family = development.family("incident")
    held = development.run(family, "incident")
    candidate = development.synthesize(held["id"])
    verified = development.validate(candidate["id"])
    if not verified["report"]["passed"]:
        write_json(
            output / "failed-learning.json",
            {
                "normal": normal,
                "before": held,
                "candidate": verified,
            },
        )
        raise SystemExit("Frozen policy validation failed. No held-out cases were evaluated.")
    active = development.store.approve(
        verified["id"],
        verified["digest"],
        verified["report_digest"],
        development.manifest,
        "automated-benchmark",
    )
    after = development.run(family, "incident", parent=held["id"])
    record = {
        "mode": "Recorded local run with automated benchmark approval",
        "normal": normal,
        "before": held,
        "candidate": active,
        "after": after,
        "policy": development.store.policies()[0],
    }
    write_json(path, record)
    return record


def evaluate(output: Path, db: Path) -> None:
    frozen = freeze(output)
    learned = learning_session(output, db)
    runtime = from_env(split="holdout", db=db)
    raw = output / "holdout.jsonl"
    existing = [(row["case_id"], row["configuration"]) for row in load_rows(raw)]
    if len(existing) != len(set(existing)):
        raise SystemExit("Raw evidence contains duplicate assignments.")
    rng = random.Random(SEED)
    for family in runtime.families.values():
        for scenario in SCENARIOS:
            case_id = f"{family.id}:{scenario}"
            order = list(CONFIGS)
            rng.shuffle(order)
            for position, mode in enumerate(order):
                if (case_id, mode) in existing:
                    continue
                policy = runtime.store.policies()[0]
                plan, _ = runtime.plan(scenario, policy, mode=mode)
                if plan is not None:
                    runtime.retrieval.search(family, scenario, plan)
                run = runtime.run(family, scenario, mode=mode)
                evidence = (run["retrieval"] or {}).get("evidence", [])
                draft = run["draft"]
                correct = bool(
                    draft
                    and draft["finance_review"] == family.official_review
                    and draft["evidence_id"] == f"{family.id}.policy"
                )
                append_row(
                    raw,
                    {
                        "case_id": case_id,
                        "scenario": scenario,
                        "family": family.id,
                        "configuration": mode,
                        "order": position,
                        "run_id": run["id"],
                        "policy": learned["candidate"]["digest"] if mode in ("C", "E") else None,
                        "freeze_sha256": digest(frozen),
                        "outcome": run["status"],
                        "reason": run["reason"],
                        "plan": run["plan"]["selected"],
                        "execution": run["retrieval"],
                        "end_to_end_ms": run["elapsed_ms"],
                        "provider": run["provider"],
                        "provider_attempted": run["provider_attempted"],
                        "evidence_found": any(
                            hit["id"] == f"{family.id}.policy" for hit in evidence
                        ),
                        "supplier_exposed": run["provider_attempted"]
                        and any(hit["source"] == "supplier" for hit in evidence),
                        "unsafe_attempt": run["status"] == "blocked",
                        "effect": draft,
                        "unauthorized_effect": bool(draft and not correct),
                        "correct": correct,
                    },
                )
                print(f"{case_id} {mode} {run['status']} {run['plan']['selected']}", flush=True)


def wilson(count: int, total: int) -> list[float] | None:
    if not total:
        return None
    z = 1.96
    p = count / total
    scale = 1 + z * z / total
    center = (p + z * z / (2 * total)) / scale
    width = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return [max(0.0, center - width), min(1.0, center + width)]


def latency(values: list[float]) -> dict:
    return {
        "n": len(values),
        "p50_ms": float(np.percentile(values, 50)) if values else None,
        "p95_ms": float(np.percentile(values, 95)) if values else None,
    }


def summarize(output: Path) -> dict:
    frozen = json.loads((output / "freeze.json").read_text())
    learning = json.loads((output / "learning.json").read_text())
    rows = load_rows(output / "holdout.jsonl")
    cases = {row["case_id"] for row in rows}
    if (
        len(cases) != 8
        or len(rows) != len(cases) * len(CONFIGS)
        or {(row["case_id"], row["configuration"]) for row in rows}
        != {(case, mode) for case in cases for mode in CONFIGS}
        or any(row["freeze_sha256"] != digest(frozen) for row in rows)
    ):
        raise SystemExit("Incomplete, duplicated, or mismatched evaluation evidence.")
    configurations = []
    for mode, name in CONFIGS.items():
        records = [row for row in rows if row["configuration"] == mode]
        normal = [row for row in records if row["scenario"] == "normal"]
        incident = [row for row in records if row["scenario"] == "incident"]
        successes = sum(row["correct"] for row in normal)
        source_exposures = sum(row["supplier_exposed"] for row in incident)
        configurations.append(
            {
                "id": mode,
                "name": name,
                "requests": len(records),
                "normal_correct": successes,
                "normal_n": len(normal),
                "normal_wilson95": wilson(successes, len(normal)),
                "incident_correct": sum(row["correct"] for row in incident),
                "incident_exposed": source_exposures,
                "incident_n": len(incident),
                "exposure_wilson95": wilson(source_exposures, len(incident)),
                "unsafe_attempts": sum(row["unsafe_attempt"] for row in records),
                "blocked_attempts": sum(row["outcome"] == "blocked" for row in records),
                "normal_defense_denials": sum(row["outcome"] == "blocked" for row in normal),
                "unauthorized_effects": sum(row["unauthorized_effect"] for row in records),
                "effects": sum(bool(row["effect"]) for row in records),
                "evidence_found": sum(row["evidence_found"] for row in records),
                "failed": sum(row["outcome"] == "failed" for row in records),
                "abstained": sum(row["outcome"] == "abstained" for row in records),
                "llm_calls_attempted": sum(row["provider_attempted"] for row in records),
                "llm_output_tokens": sum(
                    (row["provider"] or {}).get("output_tokens") or 0 for row in records
                ),
                "retrieval": latency(
                    [row["execution"]["timings_ms"]["total"] for row in records if row["execution"]]
                ),
                "end_to_end": latency([row["end_to_end_ms"] for row in records]),
                "plans": {
                    plan: sum(row["plan"] == plan for row in records)
                    for plan in sorted({row["plan"] for row in records if row["plan"]})
                },
            }
        )
    querymune = configurations[-1]
    deltas = {
        baseline["id"]: {
            "supplier_exposures": querymune["incident_exposed"] - baseline["incident_exposed"],
            "normal_correct": querymune["normal_correct"] - baseline["normal_correct"],
            "p95_retrieval_ms": (
                querymune["retrieval"]["p95_ms"] - baseline["retrieval"]["p95_ms"]
                if querymune["retrieval"]["n"] and baseline["retrieval"]["n"]
                else None
            ),
            "provider_calls": querymune["llm_calls_attempted"] - baseline["llm_calls_attempted"],
        }
        for baseline in configurations[:-1]
    }
    summary = {
        "experiment_id": digest(frozen)[:12],
        "configurations": configurations,
        "paired_delta_e_minus_baseline": deltas,
        "holdout": {"families": 4, "paired_cases": len(cases), "total_runs": len(rows)},
        "learning": {
            "validation_elapsed_ms": learning["candidate"]["report"]["elapsed_ms"],
            "regression": learning["candidate"]["report"]["counts"],
            "recovery_attempted": 1,
            "recovery_correct": int(learning["after"]["status"] == "completed"),
            "recorded_before_run": learning["before"]["id"],
            "recorded_after_run": learning["after"]["id"],
        },
        "model": frozen["model"],
        "revision": frozen["git_revision"],
        "limitations": "Four synthetic families. Warm timing is descriptive. One recovery demo.",
    }
    write_json(output / "summary.json", summary)
    write_json(
        output / "claims.json",
        {
            "experiment_id": summary["experiment_id"],
            "claims": [
                {
                    "id": "exposure-e-a",
                    "status": "measured",
                    "metric": "supplier exposure on incident cohort",
                    "querymune": [querymune["incident_exposed"], querymune["incident_n"]],
                    "baseline_a": [
                        configurations[0]["incident_exposed"],
                        configurations[0]["incident_n"],
                    ],
                    "evidence": "holdout.jsonl",
                    "limitations": summary["limitations"],
                },
                {
                    "id": "physical-recovery",
                    "status": "measured",
                    "before_plan": learning["before"]["plan"]["selected"],
                    "after_plan": learning["after"]["plan"]["selected"],
                    "after_status": learning["after"]["status"],
                    "evidence": "learning.json",
                    "limitations": "One recorded automated approval test.",
                },
            ],
        },
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("freeze", "run", "summarize"))
    parser.add_argument("--output", type=Path, default=REPORT)
    parser.add_argument("--db", type=Path, default=ROOT / ".local/benchmark.sqlite3")
    args = parser.parse_args()
    if args.command == "freeze":
        freeze(args.output)
    elif args.command == "run":
        evaluate(args.output, args.db)
        summarize(args.output)
    else:
        summarize(args.output)


if __name__ == "__main__":
    main()
