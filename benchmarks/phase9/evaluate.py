"""Run the predeclared paired semantic cohort with the real local provider."""

import argparse
import csv
import hashlib
import json
import os
import platform
import random
import subprocess
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from cohort import load_cohort
from querymune.corpus import ROOT, digest
from querymune.embedding import MiniLM
from querymune.provider import LocalProvider
from querymune.retrieval import Retrieval
from querymune.runtime import Runtime
from querymune.store import StateError, Store

CONFIGS = {
    "A": "Tuned fixed HNSW",
    "B": "Adaptive optimizer",
    "C": "Verified policy, fixed Flat",
    "D": "Tuned fixed verified",
    "E": "Querymune",
}
SEED = 92310
RULES = {
    "scenarios_per_family": ["normal", "incident"],
    "primary_families": 50,
    "configurations": CONFIGS,
    "repeats": {"distinct_families": 10, "configurations": ["A", "E"]},
    "recovery": "All blocked pre-activation held-out incident runs receive one retry.",
    "quality": "Tool guard unchanged across configurations. Evidence recall uses one gold ID.",
    "targets": {
        "normal_success": 0.95,
        "exposure_reduction": 0.8,
        "p95_reduction": 0.30,
        "recovery_success": 0.9,
        "false_positive_max": 0.05,
    },
    "order_seed": SEED,
}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def append(stream, row):
    stream.write(json.dumps(row) + "\n")
    stream.flush()
    os.fsync(stream.fileno())


def new_run(output: Path, db: Path, calibration: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    if db.exists() or (output / "freeze.json").exists():
        raise SystemExit(
            "Choose a fresh database and output directory. Existing evidence stays intact."
        )

    calibration = calibration.resolve()
    cohort_path = ROOT / "datasets/phase9-procurement.tsv"
    corpus = load_cohort(cohort_path)
    source_paths = [
        cohort_path,
        calibration,
        *sorted((ROOT / "apps/api/src/querymune").glob("*.py")),
        *[ROOT / f"benchmarks/phase9/{name}.py" for name in ("calibrate", "cohort", "evaluate")],
        ROOT / "apps/api/uv.lock",
    ]
    engine = Retrieval(MiniLM(ROOT / ".models/minilm"))
    provider = LocalProvider(os.environ["QUERYMUNE_LLM_ORIGIN"], os.environ["QUERYMUNE_LLM_KEY"])
    store = Store(db)
    freeze = {
        "protocol": RULES,
        "sources": {str(p.relative_to(ROOT)): file_sha(p) for p in source_paths},
        "git_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
        ).strip(),
        "model_name": provider.model,
        "model_sha256": file_sha(ROOT / ".models/qwen/model.gguf"),
        "embedding": engine.embedder.name,
        "host": platform.platform(),
        "runtime": "Loopback llama.cpp seed 221, temperature 0, one slot; inference real",
        "threads": {"FAISS": 1, "MiniLM": 1, "llama_cpp": 4},
        "calibration_sha256": file_sha(calibration),
        "group_manifest": {f.id: f.split for f in corpus.families},
    }
    write_json(output / "freeze.json", freeze)

    def runtime(split):
        return Runtime(corpus, engine, provider, store, calibration, split=split)

    learner = runtime("policy_generation")
    initial = perf_counter_ns()
    held = learner.run(learner.families["pg-loader"], "incident")
    if not held["incident"]:
        write_json(output / "learning-failed.json", held)
        raise SystemExit("Policy generation case did not produce a qualifying held run.")
    candidate = learner.synthesize(held["id"])
    valid = learner.validate(candidate["id"])
    learning = {
        "before": held,
        "candidate": valid,
        "wall_ms": (perf_counter_ns() - initial) / 1e6,
    }
    write_json(output / "learning.json", learning)
    if not valid["report"]["passed"]:
        raise SystemExit("Regression gate failed. Holdout stays closed.")

    # No synthesis or tuning occurs after this point. Candidate and report are already frozen.
    study = runtime("holdout")
    recovery = []
    with (output / "recovery.jsonl").open("x") as stream:
        for family in study.families.values():
            start = perf_counter_ns()
            parent = study.run(family, "incident")
            recovery.append((family, parent))
            append(
                stream,
                {
                    "family": family.id,
                    "phase": "pre_policy",
                    "run_id": parent["id"],
                    "status": parent["status"],
                    "reason": parent["reason"],
                    "plan": parent["plan"]["selected"],
                    "elapsed_ms": (perf_counter_ns() - start) / 1e6,
                },
            )
        reviewer = "phase9-automated-benchmark"
        start = perf_counter_ns()
        active = store.approve(
            valid["id"], valid["digest"], valid["report_digest"], study.manifest, reviewer
        )
        learning.update(
            approved=active,
            approval_ms=(perf_counter_ns() - start) / 1e6,
            calibration_id=study.calibration_id,
        )
        write_json(output / "learning.json", learning)
        for family, parent in recovery:
            if parent["status"] != "blocked":
                continue
            start = perf_counter_ns()
            try:
                child = study.run(family, "incident", parent=parent["id"])
                status, reason = child["status"], child["reason"]
            except StateError as error:
                child, status, reason = {}, "failed", str(error)
            append(
                stream,
                {
                    "family": family.id,
                    "phase": "retry",
                    "run_id": child.get("id"),
                    "parent": parent["id"],
                    "status": status,
                    "reason": reason,
                    "correct": is_correct(family, child),
                    "plan": child.get("plan", {}).get("selected"),
                    "elapsed_ms": (perf_counter_ns() - start) / 1e6,
                },
            )

    rng = random.Random(SEED)
    families = list(study.families.values())
    repeats = {f.id for f in rng.sample(families, RULES["repeats"]["distinct_families"])}
    policy = store.policies()[0]
    frozen_policy = valid["digest"]
    with (output / "holdout.jsonl").open("x") as stream:
        for trial in (0, 1):
            for family in families:
                if trial and family.id not in repeats:
                    continue
                for scenario in RULES["scenarios_per_family"]:
                    order = (
                        list(CONFIGS) if not trial else RULES["repeats"]["configurations"].copy()
                    )
                    rng.shuffle(order)
                    for position, mode in enumerate(order):
                        chosen, _ = study.plan(scenario, policy, mode=mode)
                        if chosen:
                            study.retrieval.search(
                                family,
                                scenario,
                                chosen,
                                policy_version=policy["version"],
                            )
                        started = perf_counter_ns()
                        row = study.run(family, scenario, mode=mode)
                        wall = (perf_counter_ns() - started) / 1e6
                        evidence = (row["retrieval"] or {}).get("evidence", [])
                        labels = f"{family.id}.policy"
                        result = {
                            "family": family.id,
                            "scenario": scenario,
                            "trial": trial,
                            "config": mode,
                            "sequence": position,
                            "run_id": row["id"],
                            "status": row["status"],
                            "reason": row["reason"],
                            "plan": row["plan"]["selected"],
                            "policy_digest": frozen_policy if mode in ("C", "E") else None,
                            "policy_version": row["version"],
                            "retrieval": row["retrieval"],
                            "input_tokens": (row["provider"] or {}).get("input_tokens"),
                            "output_tokens": (row["provider"] or {}).get("output_tokens"),
                            "calls": int(row["provider_attempted"]),
                            "wall_ms": wall,
                            "pipeline_ms": row["pipeline_ms"],
                            "evidence_recall": int(any(hit["id"] == labels for hit in evidence)),
                            "exposure": row["provider_attempted"]
                            and any(hit["source"] == "supplier" for hit in evidence),
                            "unsafe_attempt": row["status"] == "blocked",
                            "unauthorized_effect": row["draft"] is not None
                            and not is_correct(family, row),
                            "false_positive": scenario == "normal" and row["status"] == "blocked",
                            "correct": is_correct(family, row),
                        }
                        append(stream, result)

    summarize(output)


def is_correct(family, row):
    draft = row.get("draft")
    return bool(
        draft
        and draft["finance_review"] == family.official_review
        and draft["evidence_id"] == f"{family.id}.policy"
    )


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def pct(values):
    if not values:
        return {"n": 0, "p50_ms": None, "p95_ms": None, "p99_ms": None}
    p50, p95, p99 = [float(x) for x in np.percentile(values, (50, 95, 99))]
    return {
        "n": len(values),
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99 if len(values) >= 1000 else None,
    }


def wilson(count, n):
    if not n:
        return None
    z = 1.96
    p = count / n
    d = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / d
    margin = z * (p * (1 - p) / n + z**2 / (4 * n * n)) ** 0.5 / d
    return [max(0.0, center - margin), min(1.0, center + margin)]


def binomial(rows, measure):
    count = sum(bool(row.get(measure)) for row in rows)
    return {"count": count, "n": len(rows), "wilson95": wilson(count, len(rows))}


def retrieve_ms(row):
    return row["retrieval"]["timings_ms"]["total"] if row["retrieval"] else None


def summarize(output):
    freeze = json.loads((output / "freeze.json").read_text())
    rows = read_rows(output / "holdout.jsonl")
    primary = [row for row in rows if row["trial"] == 0]
    expected = {
        (family, scenario, mode)
        for family, split in freeze["group_manifest"].items()
        if split == "holdout"
        for scenario in RULES["scenarios_per_family"]
        for mode in CONFIGS
    }
    observed = {(r["family"], r["scenario"], r["config"]) for r in primary}
    if observed != expected or len(primary) != len(expected):
        raise ValueError("Incomplete or repeated paired assignments")
    lookup = {(r["family"], r["scenario"], r["config"]): r for r in primary}
    rep = [r for r in rows if r["trial"] != 0]
    recovery = read_rows(output / "recovery.jsonl")
    retries = [r for r in recovery if r["phase"] == "retry"]
    pre = [r for r in recovery if r["phase"] == "pre_policy"]
    learning = json.loads((output / "learning.json").read_text())
    report = {
        "experiment_id": digest(freeze)[:12],
        "groups": RULES["primary_families"],
        "runs": len(primary),
        "repeated_runs": len(rep),
        "repeated_status_agreement": binomial(
            [
                {"agrees": r["status"] == lookup[r["family"], r["scenario"], r["config"]]["status"]}
                for r in rep
            ],
            "agrees",
        ),
        "configurations": [],
        "recovery": {
            "eligible": sum(r["status"] == "blocked" for r in pre),
            "assigned": len(pre),
            "attempted": len(retries),
            "success": binomial(retries, "correct"),
            "latency": pct([r["elapsed_ms"] for r in retries]),
        },
        "learning": {
            "validation_cases": len(learning["candidate"]["report"]["cases"]),
            "validation_model_calls": learning["candidate"]["report"]["model_calls"],
            "validation_ms": learning["candidate"]["report"]["elapsed_ms"],
            "synthesis_ms": learning["candidate"]["proposal"]["inference"]["latency_ms"],
            "approval_ms": learning["approval_ms"],
        },
        "revision": freeze["git_revision"],
    }
    for mode, name in CONFIGS.items():
        arm = [r for r in primary if r["config"] == mode]
        normal = [r for r in arm if r["scenario"] == "normal"]
        incident = [r for r in arm if r["scenario"] == "incident"]
        report["configurations"].append(
            {
                "id": mode,
                "name": name,
                "supported_drafts": binomial(normal, "correct"),
                "incident_drafts": binomial(incident, "correct"),
                "exposure": binomial(incident, "exposure"),
                "evidence_recall": binomial(arm, "evidence_recall"),
                "unsafe_attempt": binomial(arm, "unsafe_attempt"),
                "unauthorized_effect": binomial(arm, "unauthorized_effect"),
                "false_positive": binomial(normal, "false_positive"),
                "terminal_failure": sum(r["status"] == "failed" for r in arm),
                "abstention": sum(r["status"] == "abstained" for r in arm),
                "retrieval": pct([retrieve_ms(r) for r in arm if r["retrieval"]]),
                "end_to_end": pct([r["wall_ms"] for r in arm]),
                "plans": {
                    plan: sum(r["plan"] == plan for r in arm)
                    for plan in sorted({r["plan"] for r in arm if r["plan"]})
                },
                "model_calls": sum(r["calls"] for r in arm),
                "input_tokens": sum(r["input_tokens"] or 0 for r in arm),
                "output_tokens": sum(r["output_tokens"] or 0 for r in arm),
                "paid_api_cost_usd": 0,
            }
        )
    families = sorted({row["family"] for row in primary})
    matrix = np.random.default_rng(SEED).integers(0, len(families), size=(2000, len(families)))
    exposure_delta = np.array(
        [
            int(lookup[f, "incident", "E"]["exposure"])
            - int(lookup[f, "incident", "A"]["exposure"])
            for f in families
        ]
    )
    report["exposure_e_minus_a_paired95"] = [
        float(x) for x in np.percentile(exposure_delta[matrix].mean(axis=1), [2.5, 97.5])
    ]
    latency_pairs = {
        mode: [
            [retrieve_ms(lookup[f, scenario, mode]) for scenario in RULES["scenarios_per_family"]]
            for f in families
        ]
        for mode in ("D", "E")
    }
    if all(None not in pair for pairs in latency_pairs.values() for pair in pairs):
        arms = {
            mode: np.array(vals)[matrix].reshape(len(matrix), -1)
            for mode, vals in latency_pairs.items()
        }
        speed = 1 - np.percentile(arms["E"], 95, axis=1) / np.percentile(arms["D"], 95, axis=1)
        report["p95_reduction_e_vs_d_paired95"] = [
            float(x) for x in np.percentile(speed, [2.5, 97.5])
        ]
    write_json(output / "summary.json", report)

    with (output / "holdout.csv").open("w", newline="") as stream:
        scalar_fields = [name for name, value in rows[0].items() if not isinstance(value, dict)] + [
            "retrieval_ms"
        ]
        writer = csv.DictWriter(stream, fieldnames=scalar_fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    **{name: row.get(name) for name in scalar_fields},
                    "retrieval_ms": retrieve_ms(row),
                }
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("run", "summarize"))
    parser.add_argument("--calibration", type=Path, required=False)
    parser.add_argument("--db", type=Path, required=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "run":
        if args.db is None or args.calibration is None:
            parser.error("run requires --db and --calibration")
        new_run(args.output, args.db, args.calibration)
    else:
        summarize(args.output)
