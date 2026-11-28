"""Verify the frozen measurements without new inference. Run with the API venv."""

import csv
import hashlib
import json
import runpy
import subprocess
from collections import Counter
from pathlib import Path
from statistics import mean, median

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "benchmarks/phase9/evidence"


def read(path):
    return json.loads(path.read_text())


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


freeze = read(DATA / "heldout/freeze.json")
for path, checksum in freeze["sources"].items():
    original = subprocess.check_output(
        ["git", "show", f"{freeze['git_revision']}:{path}"], cwd=ROOT
    )
    assert hashlib.sha256(original).hexdigest() == checksum, path
rows = records(DATA / "heldout/holdout.jsonl")
assert len({row["run_id"] for row in rows}) == len(rows)
primary = [row for row in rows if row["trial"] == 0]
assignments = Counter((row["family"], row["scenario"], row["config"]) for row in primary)
assert len(assignments) == 500 and set(assignments.values()) == {1}
families = {row["family"] for row in primary}
assert families == {f for f, s in freeze["group_manifest"].items() if s == "holdout"}
print(
    "Primary families, assignments and repeats:",
    len(families),
    len(primary),
    len(rows) - len(primary),
)
for arm in "ABCDE":
    group = [row for row in primary if row["config"] == arm]
    print(
        arm,
        Counter(row["status"] for row in group),
        "exposures, blocked proposals, incorrect writes:",
        *(
            sum(row[key] for row in group)
            for key in ("exposure", "unsafe_attempt", "unauthorized_effect")
        ),
    )
    assert sum(row["correct"] for row in group if row["scenario"] == "normal") == 50
for size in (10000, 100000):
    with (DATA / f"ann-confirm-{size}.csv").open() as stream:
        trials = list(csv.DictReader(stream))
    for config in read(DATA / f"ann-confirm-{size}.json")["configs"]:
        subset = [row for row in trials if row["config"] == config["config"]]
        assert len({(r["trial"], r["query"]) for r in subset}) == len(subset) == 1000
        np.testing.assert_allclose(
            mean(float(r["recall"]) for r in subset if r["trial"] == "0"), config["recall"]
        )
        np.testing.assert_allclose(
            np.percentile([float(r["ms"]) for r in subset], 95), config["p95_ms"]
        )
for revision in ("original", "optimized"):
    group = [
        r["elapsed_ms"]
        for r in records(DATA / revision / "profile.jsonl")
        if r["phase"] == "warm_retrieval_only"
    ]
    assert len(group) == 1000
    print(revision, "protected retrieval p95", np.percentile(group, 95))
pairs = read(DATA / "validation-ablation.json")["rows"]
for reuse in (False, True):
    group = [r for r in pairs if r["reuse"] == reuse]
    assert len({r["pair"] for r in group}) == 10 and all(r["passed"] for r in group)
    print(
        "Validation reuse",
        reuse,
        median(r["elapsed_ms"] for r in group),
        {r["model_calls"] for r in group},
    )
assert runpy.run_path(str(ROOT / "benchmarks/phase9/export.py"))["studio"]() == read(
    DATA / "studio.json"
)
print("Studio payload matches the measurement export.")
