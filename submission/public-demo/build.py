"""Render the public Cloudflare Pages demo from frozen Querymune evidence."""

import argparse
import hashlib
import json
import shutil
import subprocess
from html import escape
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PHASE = ROOT / "submission/phase10"
BENCHMARK = ROOT / "benchmarks/phase9/evidence/heldout/summary.json"


def read_json(path):
    return json.loads(path.read_text())


def pick(record, *fields):
    return {field: record[field] for field in fields}


def public_run(run):
    retrieval = run["retrieval"]
    return {
        **pick(run, "id", "parent", "status", "reason", "draft"),
        "retrieval": {
            **pick(retrieval, "plan_sha256", "indexed_count", "policy_version"),
            "plan": pick(retrieval["plan"], "id", "algorithm", "scope", "verify"),
            "evidence": [pick(item, "id", "source", "sha256") for item in retrieval["evidence"]],
        },
    }


def fraction(count):
    return f"{count['count']}/{count['n']}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for the public assets")
    output = parser.parse_args().output.resolve()
    manifest = read_json(PHASE / "manifest.json")
    for name in ("browser-run.json", "cover.png", "querymune-demo.mp4"):
        if hashlib.sha256((PHASE / name).read_bytes()).hexdigest() != manifest[name]:
            raise ValueError(f"{name} does not match the release manifest")

    run = read_json(PHASE / "browser-run.json")
    before = public_run(run["before"])
    after = public_run(run["after"])
    approval = run["approval"]
    counts = approval["report"]["counts"]
    evidence = {
        "mode": run["mode"],
        "before": before,
        "approval": {
            **pick(approval, "id", "activated", "digest", "report_digest"),
            "rule": approval["proposal"]["rule"],
            "validation": pick(counts, "correct", "scenarios", "provider_faults"),
        },
        "after": after,
    }

    benchmark = read_json(BENCHMARK)
    arms = [
        pick(arm, "id", "name", "exposure", "supported_drafts")
        for arm in benchmark["configurations"]
    ]
    interval = benchmark["p95_reduction_e_vs_d_paired95"]
    summary = {
        **pick(benchmark, "experiment_id", "revision", "groups", "runs", "repeated_runs"),
        "configurations": arms,
        "recovery": pick(benchmark["recovery"], "eligible", "attempted", "success"),
        "p95_reduction_e_vs_d_paired95": interval,
    }
    rows = "\n".join(
        f'<tr><th scope="row">{escape(arm["name"])}</th>'
        f"<td>{fraction(arm['exposure'])}</td><td>{fraction(arm['supported_drafts'])}</td></tr>"
        for arm in arms
    )
    page = Template((HERE / "index.html").read_text()).substitute(
        before_count=before["retrieval"]["indexed_count"],
        before_citation=escape(before["retrieval"]["evidence"][0]["id"]),
        before_version=before["retrieval"]["policy_version"],
        after_count=after["retrieval"]["indexed_count"],
        after_citation=escape(after["draft"]["evidence_id"]),
        after_version=approval["activated"],
        validation=f"{counts['correct']}/{counts['scenarios']}",
        runs=benchmark["runs"],
        families=benchmark["groups"],
        rows=rows,
        recovery=fraction(summary["recovery"]["success"]),
        interval=" to ".join(f"{value:+.1%}".replace("-", "−") for value in interval),
    )

    output.mkdir(parents=True)
    (output / "index.html").write_text(page)
    (output / "recorded-run.json").write_text(json.dumps(evidence, indent=2) + "\n")
    (output / "evaluation.json").write_text(json.dumps(summary, indent=2) + "\n")
    for filename in ("styles.css", "_headers", "404.html", "_worker.js", "_routes.json"):
        shutil.copyfile(HERE / filename, output / filename)
    shutil.copyfile(PHASE / "querymune-demo.mp4", output / "querymune-demo.mp4")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(PHASE / "cover.png"),
            "-vf",
            "scale=1280:-1",
            "-q:v",
            "3",
            str(output / "cover.jpg"),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
