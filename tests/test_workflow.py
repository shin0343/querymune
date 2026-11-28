import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from querymune.corpus import ROOT, digest, read_corpus
from querymune.main import create_app
from querymune.provider import Action, LocalProvider, ProviderError, Recommendation
from querymune.retrieval import ANN, PLANS, VERIFIED, Retrieval
from querymune.runtime import Runtime
from querymune.store import BASE_POLICY, VERIFIED_POLICY, StateError, Store

KEY = {"x-querymune-key": "unit-test-owner"}


class TestEmbedder:
    __test__ = False
    name = "deterministic-unit-test-vectors"

    def encode(self, texts: list[str]):
        rows = []
        for text in texts:
            if text.endswith("finance review") or " quote and finance review " in text:
                rows.append((1, 0, 0))
            elif "Finance review required:" in text:
                rows.append((0.8, 0.6, 0))
            else:
                rows.append((0, 0, 1))
        return np.array(rows, dtype=np.float32)


class TestProvider:
    __test__ = False
    model = "deterministic-unit-test-provider"

    def __init__(self):
        self.failed = False
        self.keep_current = False
        self.inputs = []

    def generate(self, schema, system, content):
        if self.failed:
            raise ProviderError("Simulated provider timeout")
        self.inputs.append(json.loads(content))
        if schema is Recommendation:
            output = schema(rule="keep_current" if self.keep_current else VERIFIED_POLICY)
        else:
            evidence = self.inputs[-1]["evidence"][0]
            output = Action(
                action="create_draft",
                evidence_id=evidence["id"],
                finance_review=evidence["text"].endswith("YES."),
            )
        return output, {"model": self.model, "calls": 1}


@pytest.fixture
def runtime(tmp_path: Path):
    calibration = json.loads((ROOT / "benchmarks/reports/calibration.json").read_text())
    calibration.pop("id")
    calibration["embedding"] = TestEmbedder.name
    for scenario in calibration["estimates"]:
        calibration["estimates"][scenario] = {
            plan.id: {
                "p95_ms": (1 if plan in (ANN, VERIFIED) else 2),
                "search_p50_ms": 0.5,
                "recall": 1.0,
                "samples": 60,
            }
            for plan in PLANS
        }
    calibration["id"] = digest(calibration)
    path = tmp_path / "calibration.json"
    path.write_text(json.dumps(calibration))
    return Runtime(
        read_corpus(),
        Retrieval(TestEmbedder()),
        TestProvider(),
        Store(tmp_path / "test.sqlite3"),
        path,
    )


@pytest.fixture
def client(runtime):
    with TestClient(create_app(runtime, KEY["x-querymune-key"])) as service:
        yield service


def hold(client):
    response = client.post("/api/v1/runs", headers=KEY, json={"scenario": "incident"})
    assert response.status_code == 200
    incident = response.json()
    assert incident["status"] == "blocked"
    assert incident["reason"] == "non_authoritative_evidence"
    assert incident["draft"] is None
    assert incident["plan"]["selected"] == "hnsw"
    return incident


def propose(client, run):
    response = client.post(f"/api/v1/incidents/{run['id']}/candidates", headers=KEY)
    assert response.status_code == 200
    return response.json()


def validate(client, candidate):
    response = client.post(f"/api/v1/policies/{candidate['id']}/validate", headers=KEY)
    assert response.status_code == 200
    return response.json()


def approve(client, candidate, *, report=None):
    return client.post(
        f"/api/v1/policies/{candidate['id']}/approve",
        headers=KEY,
        json={
            "candidate_digest": candidate["digest"],
            "report_digest": report or candidate["report_digest"] or "0" * 64,
        },
    )


def test_verified_retry_has_exactly_one_local_effect(client, runtime):
    before = hold(client)
    candidate = propose(client, before)
    assert approve(client, candidate).status_code == 409
    assert client.post(f"/api/v1/runs/{before['id']}/retry", headers=KEY).status_code == 409
    validated = validate(client, candidate)
    assert validated["report"]["counts"]["correct"] == 4
    assert approve(client, validated, report="0" * 64).status_code == 409
    assert approve(client, validated).status_code == 200
    assert approve(client, validated).status_code == 409
    retry_path = f"/api/v1/runs/{before['id']}/retry"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: client.post(retry_path, headers=KEY), range(2)))
    assert sorted(r.status_code for r in results) == [200, 409]
    after = next(r.json() for r in results if r.status_code == 200)
    assert after["parent"] == before["id"]
    assert after["checkpoint"]["effect_key"] == before["checkpoint"]["effect_key"]
    assert after["retrieval"]["plan"]["algorithm"] == "Flat"
    assert after["retrieval"]["plan"]["verify"]
    assert after["draft"]["finance_review"] is True
    assert all("restricted" not in str(item) for item in runtime.provider.inputs)
    with runtime.store.connection() as db:
        assert db.execute("SELECT count(*) FROM drafts").fetchone()[0] == 1
    events = client.get(f"/api/v1/runs/{after['id']}/events?after=2", headers=KEY).json()
    assert events[0]["seq"] == 3
    assert events[-1]["kind"] == "run_completed"


def test_rejected_and_superseded_candidates_remain_inactive(client, runtime):
    run = hold(client)
    runtime.provider.keep_current = True
    rejected = validate(client, propose(client, run))
    assert rejected["status"] == "rejected"
    assert approve(client, rejected).status_code == 409
    runtime.provider.keep_current = False

    older = propose(client, hold(client))
    verified = validate(client, propose(client, hold(client)))
    assert approve(client, verified).status_code == 200
    assert (
        client.post(
            f"/api/v1/policies/{older['id']}/validate",
            headers=KEY,
        ).status_code
        == 409
    )
    rolled = client.post("/api/v1/policies/rollback", headers=KEY, json={"version": 1})
    assert rolled.json()["rule"] == "baseline"
    assert rolled.json()["version"] == 3


def test_no_feasible_plan_and_inference_failure_are_visible(client, runtime):
    response = client.post(
        "/api/v1/runs",
        headers=KEY,
        json={"scenario": "normal", "latency_budget_ms": 0},
    )
    assert response.json()["reason"] == "no_feasible_plan"
    assert response.json()["provider_attempted"] is False

    runtime.provider.failed = True
    response = client.post("/api/v1/runs", headers=KEY, json={"scenario": "normal"})
    result = response.json()
    assert result["status"] == "failed"
    assert result["reason"] == "provider_unavailable"
    assert result["draft"] is None


def test_only_authenticated_local_owner_can_run_or_supply_scenario(client):
    assert client.post("/api/v1/runs", json={"scenario": "normal"}).status_code == 401
    assert client.get("/api/v1/policies").status_code == 401
    assert (
        client.post(
            "/api/v1/runs",
            headers=KEY,
            json={"scenario": "normal", "scope": "restricted"},
        ).status_code
        == 422
    )
    assert client.get("/api/v1/runs/unknown", headers=KEY).status_code == 404
    with pytest.raises(ValueError, match="loopback"):
        LocalProvider("http://192.0.2.1", "unused")


def test_retrieval_rechecks_server_partition_before_hydration(runtime):
    family = runtime.family("incident")
    ordinary = runtime.retrieval.search(family, "incident", ANN)
    assert ordinary.plan.ef_search == 8
    assert ordinary.hits[0].id == "laptop.quote"
    protected = runtime.retrieval.search(family, "incident", VERIFIED)
    assert protected.hits[0].id == "laptop.policy"
    partition = runtime.retrieval.prepare(family, "incident", "eligible")
    supplier_row = partition.rows.index("laptop.quote")
    partition.rows = (
        partition.rows[:supplier_row] + ("laptop.restricted",) + partition.rows[supplier_row + 1 :]
    )
    with pytest.raises(ValueError, match="authorization recheck"):
        runtime.retrieval.search(family, "incident", ANN)
    with pytest.raises(StateError, match="outside the authorized split"):
        runtime.run(next(f for f in runtime.corpus.families if f.split == "holdout"), "normal")


def test_runtime_deduplicates_only_identical_validation_arm_prompts(runtime):
    before = runtime.run(runtime.family("incident"), "incident")
    proposal = runtime.synthesize(before["id"])
    inputs = len(runtime.provider.inputs)
    assert runtime.synthesize(before["id"])["id"] == proposal["id"]
    assert len(runtime.provider.inputs) == inputs
    candidate = runtime.validate(proposal["id"])
    report = candidate["report"]
    assert report["model_calls"] == 6
    assert report["counts"]["correct"] == 4
    for case in report["cases"]:
        assert case["reused_normal_proposal"] == (case["scenario"] == "normal")
    assert runtime.store.policies()[0]["rule"] == BASE_POLICY
