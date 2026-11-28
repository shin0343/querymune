"""Alternate validation reuse arms on fresh development databases."""

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
from querymune.runtime import from_env


def run(output: Path, pairs: int):
    rows = []
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        for trial in range(pairs):
            for enabled in [False, True] if trial % 2 == 0 else [True, False]:
                db = Path(directory) / f"{trial}-{enabled}.sqlite3"
                runtime = from_env(db=db)
                runtime.validation_reuse = enabled
                before = runtime.run(runtime.family("incident"), "incident")
                candidate = runtime.synthesize(before["id"])
                report = runtime.validate(candidate["id"])["report"]
                rows.append(
                    {
                        "pair": trial,
                        "reuse": enabled,
                        "elapsed_ms": report["elapsed_ms"],
                        "model_calls": report["model_calls"],
                        "passed": report["passed"],
                    }
                )
                print(rows[-1], flush=True)
    summary = {
        str(enabled).lower(): {
            "p50_ms": float(np.median([r["elapsed_ms"] for r in rows if r["reuse"] == enabled])),
            "model_calls": [r["model_calls"] for r in rows if r["reuse"] == enabled],
        }
        for enabled in (False, True)
    }
    output.write_text(
        json.dumps({"pairs": pairs, "summary": summary, "rows": rows}, indent=2) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pairs", type=int, default=10)
    args = parser.parse_args()
    run(args.output, args.pairs)
