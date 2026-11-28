"""Pair small retrieval and SQLite operating costs on identical warmed local assets."""

import argparse
import json
import platform
import subprocess
import sys
from pathlib import Path
from time import perf_counter_ns
from types import ModuleType

import numpy as np
from querymune.corpus import ROOT, read_corpus
from querymune.embedding import MiniLM
from querymune.retrieval import TRUSTED_ANN, VERIFIED, Retrieval
from querymune.store import Store

BASE = "09243c2c0ee49278da05e30138f910861e484e6c"


def load_legacy():
    relative = "apps/api/src/querymune/retrieval.py"
    source = subprocess.check_output(["git", "show", f"{BASE}:{relative}"], cwd=ROOT, text=True)
    module = ModuleType("querymune_legacy_retrieval")
    sys.modules[module.__name__] = module
    exec(compile(source, f"{BASE}:{relative}", "exec"), module.__dict__)
    return module


def profile(output: Path, db: Path, pairs: int):
    old = load_legacy()
    embedder = MiniLM(ROOT / ".models/minilm")
    family = next(f for f in read_corpus().families if f.id == "laptop")
    previous, current = old.Retrieval(embedder), Retrieval(embedder)
    previous.search(family, "incident", old.VERIFIED)
    current.search(family, "incident", VERIFIED)
    store = Store(db)
    outcome = []
    with store.connection() as connection:
        active = store.active(connection)
        candidate = active["candidate"]
        if not candidate:
            raise ValueError("Use a completed Phase 9 profiling database.")

        def emit(name, before, after, trial):
            order = ((False, before), (True, after))
            for optimized, run in order[:: (-1 if trial % 2 else 1)]:
                start = perf_counter_ns()
                observed = run()
                elapsed = (perf_counter_ns() - start) / 1e6
                outcome.append(
                    {
                        "measure": name,
                        "pair": trial,
                        "optimized": optimized,
                        "ms": elapsed,
                    }
                )
                yield observed

        for trial in range(pairs):
            no_share = Retrieval(embedder)
            shared = Retrieval(embedder)
            shared.prepare(family, "normal", "eligible")
            assets = list(
                emit(
                    "same_authoritative_membership",
                    lambda engine=no_share: engine.prepare(family, "incident", "authority"),
                    lambda engine=shared: engine.prepare(family, "incident", "authority"),
                    trial,
                )
            )
            assert assets[0].rows == assets[1].rows

            both = Retrieval(embedder)
            one = Retrieval(embedder)
            p1 = both.prepare(family, "incident", "authority")
            p2 = one.prepare(family, "incident", "authority")

            def two(engine=both, partition=p1):
                engine.index(partition, VERIFIED)
                return engine.index(partition, TRUSTED_ANN)

            list(
                emit(
                    "cold_kernel_construction",
                    two,
                    lambda engine=one, partition=p2: engine.index(partition, VERIFIED),
                    trial,
                )
            )
            hits = list(
                emit(
                    "identical_warm_verified_scope",
                    lambda: previous.search(family, "incident", old.VERIFIED),
                    lambda: current.search(family, "incident", VERIFIED),
                    trial,
                )
            )
            assert hits[0].hits[0].id == hits[1].hits[0].id
            scopes = list(
                emit(
                    "active_candidate_manifest_read",
                    lambda: store.get_candidate(candidate, connection)["manifest"],
                    lambda: connection.execute(
                        "SELECT manifest FROM candidates WHERE id = ?", (candidate,)
                    ).fetchone()["manifest"],
                    trial,
                )
            )
            assert scopes[0] == scopes[1]

    measures = {}
    for measure in {r["measure"] for r in outcome}:
        measures[measure] = {}
        for flag in (False, True):
            timings = [
                r["ms"] for r in outcome if r["measure"] == measure and r["optimized"] == flag
            ]
            measures[measure]["optimized" if flag else "control"] = {
                "n": len(timings),
                "p50_ms": float(np.percentile(timings, 50)),
                "p95_ms": float(np.percentile(timings, 95)),
            }
    output.write_text(
        json.dumps(
            {
                "host": platform.platform(),
                "stable": BASE,
                "measures": dict(sorted(measures.items())),
                "rows": outcome,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--pairs", type=int, default=200)
    args = parser.parse_args()
    profile(args.output, args.db, args.pairs)
