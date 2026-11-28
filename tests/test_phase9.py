import runpy
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest
from querymune.corpus import ROOT, read_corpus
from querymune.planner import Estimate, QueryProfile, decide
from querymune.retrieval import ACCURATE, ANN, EXACT, PLANS, TRUSTED_ANN, VERIFIED, Retrieval


def test_pareto_selection_respects_effort_and_policy():
    calibration = {
        "incident": {
            ANN.id: Estimate(0.20, 0.92, 60, 0.01),
            ACCURATE.id: Estimate(0.31, 0.99, 60, 0.04),
            EXACT.id: Estimate(0.80, 1.00, 60, 0.25),
            TRUSTED_ANN.id: Estimate(0.80, 0.99, 60, 0.15),
            VERIFIED.id: Estimate(0.26, 1.00, 60, 0.03),
        }
    }
    loose, _ = decide(QueryProfile("incident", 1, False), calibration, calibration_id="test")
    assert loose == ANN and loose.ef_search == 8
    strict, _ = decide(
        QueryProfile("incident", 1, False, quality_floor=0.98),
        calibration,
        calibration_id="test",
    )
    assert strict == ACCURATE and strict.ef_search == 32
    trusted, explanation = decide(
        QueryProfile("incident", 2, True),
        calibration,
        calibration_id="test",
    )
    assert trusted == VERIFIED
    assert not next(
        row["pareto"] for row in explanation["alternatives"] if row["plan"]["id"] == TRUSTED_ANN.id
    )


def test_recall_contract_counts_unique_ids_and_empty_reference():
    recall = runpy.run_path(str(ROOT / "benchmarks/phase9/ann.py"))["recall_at_k"]
    assert recall([10, 20, 30, -1], [20, 20, -1, 30], 4) == pytest.approx(2 / 3)
    assert recall([-1], [20], 1) is None
    assert recall([10, 20], [20, 30, 10], 2) == 0.5


class ConstantEmbedder:
    name = "deterministic-tie-test-vectors"

    def encode(self, texts):
        return np.tile(np.asarray([1, 0], dtype=np.float32), (len(texts), 1))


def test_all_plans_recheck_scope_even_if_assets_are_shared_concurrently():
    engine = Retrieval(ConstantEmbedder())
    family = read_corpus().families[0]
    with ThreadPoolExecutor(max_workers=4) as pool:
        plans = list(
            pool.map(
                lambda plan: engine.search(family, "incident", plan, top_k=10, policy_version=5),
                PLANS,
            )
        )
    for result in plans:
        evidence = {hit.id for hit in result.hits}
        assert f"{family.id}.restricted" not in evidence
        assert (f"{family.id}.quote" not in evidence) == result.plan.verify
        assert result.policy_version == 5
    assert len(engine.partitions) == 2
    assert engine.prepare(family, "normal", "eligible") is engine.prepare(
        family,
        "incident",
        "authority",
    )
    flat = engine.search(family, "normal", EXACT)
    assert flat.tie_expanded
    assert flat.hits[0].id == f"{family.id}.policy"
    with pytest.raises(ValueError, match="normalized"):
        Retrieval.checked_vectors(np.asarray([[2, 0]], dtype=np.float32), 1)


def test_native_hnsw_receives_per_request_effort(monkeypatch):
    import faiss

    engine = Retrieval(ConstantEmbedder())
    family = read_corpus().families[0]
    observed = []
    search = faiss.IndexHNSWFlat.search

    def observe(index, vectors, k, *, params):
        observed.append((k, params.efSearch))
        return search(index, vectors, k, params=params)

    monkeypatch.setattr(faiss.IndexHNSWFlat, "search", observe)
    engine.search(family, "incident", ANN)
    engine.search(family, "incident", ACCURATE)
    engine.search(family, "incident", TRUSTED_ANN)
    assert observed == [(4, 8), (8, 32), (8, 32)]


def test_missing_calibration_cannot_satisfy_verified_scope():
    selected, decision = decide(
        QueryProfile("incident", 9, True),
        {"incident": {ANN.id: Estimate(0.1, 1.0, 120, 0.01)}},
        calibration_id="incomplete",
    )
    assert selected is None
    assert all(entry["rejected"] for entry in decision["alternatives"])


def test_repeated_candidate_rows_do_not_duplicate_hydration():
    engine = Retrieval(ConstantEmbedder())
    family = read_corpus().families[0]
    partition = engine.prepare(family, "normal", "eligible")
    partition.rows = (partition.rows[0], *partition.rows[:-1])
    full = engine.search(family, "normal", EXACT, top_k=20)
    assert len({hit.id for hit in full.hits}) == len(full.hits) == len(partition.rows) - 1
