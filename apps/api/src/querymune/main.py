import json
import os
from collections.abc import Callable
from functools import lru_cache
from secrets import compare_digest
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from querymune.corpus import ROOT, Scenario
from querymune.provider import ProviderError
from querymune.runtime import Runtime, from_env
from querymune.store import StateError


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RunRequest(Request):
    scenario: Scenario = "normal"
    latency_budget_ms: float = Field(default=30, ge=0, le=5000)


class ApprovalRequest(Request):
    candidate_digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    report_digest: str = Field(pattern=r"^[a-f0-9]{64}$")


class RollbackRequest(Request):
    version: int = Field(ge=1)


def call[T](operation: Callable[[], T]) -> T:
    try:
        return operation()
    except KeyError:
        raise HTTPException(404, "Resource not found.") from None
    except StateError as error:
        raise HTTPException(409, str(error)) from None
    except ProviderError as error:
        raise HTTPException(503, str(error)) from None


def approval_actor() -> str:
    if os.environ.get("QUERYMUNE_TEST_SESSION") == "1":
        return "automated-integration-test"
    return "local-owner"


def create_app(runtime: Runtime | None = None, owner_key: str | None = None) -> FastAPI:
    api = FastAPI(title="Querymune", version="0.1.0")

    @lru_cache(maxsize=1)
    def configured_runtime() -> Runtime:
        return runtime if runtime is not None else from_env()

    def authenticate(x_querymune_key: Annotated[str | None, Header()] = None) -> None:
        key = owner_key if owner_key is not None else os.environ.get("QUERYMUNE_OWNER_KEY", "")
        if not key:
            raise HTTPException(503, "Configure the local owner key before use.")
        if not x_querymune_key or not compare_digest(x_querymune_key.encode(), key.encode()):
            raise HTTPException(401, "Local owner authentication required.")

    def get_runtime(_: Annotated[None, Depends(authenticate)]) -> Runtime:
        try:
            return configured_runtime()
        except (ValueError, OSError, RuntimeError):
            raise HTTPException(
                503, "Configure the local model and calibration before use."
            ) from None

    Service = Annotated[Runtime, Depends(get_runtime)]

    @api.get("/api/v1/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse()

    @api.get("/api/v1/status")
    def status(service: Service) -> dict:
        active = service.store.policies()[0].copy()
        manifest = service.manifest
        return {
            "mode": "local owner",
            "embedding": service.retrieval.embedder.name,
            "provider": service.provider.model,
            "policy": active,
            "manifest": manifest,
        }

    @api.post("/api/v1/query/plan")
    def query_plan(request: RunRequest, service: Service) -> dict:
        policy = service.store.policies()[0]
        _, explanation = service.plan(request.scenario, policy, request.latency_budget_ms)
        return explanation

    @api.post("/api/v1/runs")
    def start(request: RunRequest, service: Service) -> dict:
        return call(
            lambda: service.run(
                service.family(request.scenario),
                request.scenario,
                latency_budget_ms=request.latency_budget_ms,
            )
        )

    @api.get("/api/v1/runs/{run_id}")
    def run_detail(run_id: str, service: Service) -> dict:
        return call(lambda: service.store.get_run(run_id))

    @api.get("/api/v1/runs/{run_id}/events")
    def run_events(run_id: str, service: Service, after: int = 0) -> list:
        run = call(lambda: service.store.get_run(run_id))
        return [event for event in run.get("events", []) if event["seq"] > after]

    @api.post("/api/v1/incidents/{run_id}/candidates")
    def synthesize(run_id: str, service: Service) -> dict:
        return call(lambda: service.synthesize(run_id))

    @api.post("/api/v1/policies/{candidate}/validate")
    def validate(candidate: str, service: Service) -> dict:
        return call(lambda: service.validate(candidate))

    @api.post("/api/v1/policies/{candidate}/approve")
    def approve(
        candidate: str,
        request: ApprovalRequest,
        service: Service,
    ) -> dict:
        return call(
            lambda: service.store.approve(
                candidate,
                request.candidate_digest,
                request.report_digest,
                service.manifest,
                approval_actor(),
            )
        )

    @api.get("/api/v1/policies")
    def policies(service: Service) -> list:
        return service.store.policies()

    @api.post("/api/v1/policies/rollback")
    def rollback(request: RollbackRequest, service: Service) -> dict:
        return call(lambda: service.store.rollback(request.version, service.manifest))

    @api.post("/api/v1/runs/{run_id}/retry")
    def retry(run_id: str, service: Service) -> dict:
        def recover() -> dict:
            parent = service.store.get_run(run_id)
            if parent.get("status") != "blocked":
                raise StateError("Only a blocked run can be retried.")
            family = service.families[parent["family"]]
            return service.run(family, parent["scenario"], parent=run_id)

        return call(recover)

    @api.get("/api/v1/benchmarks/results", dependencies=[Depends(authenticate)])
    def benchmarks() -> dict:
        original = ROOT / "benchmarks/reports/summary.json"
        phase9 = ROOT / "benchmarks/phase9/evidence/studio.json"
        result = json.loads(original.read_text()) if original.is_file() else {"configurations": []}
        if phase9.is_file():
            result["phase9"] = json.loads(phase9.read_text())
        return result

    @api.get("/api/v1/benchmarks/phase9-raw", dependencies=[Depends(authenticate)])
    def phase9_rows() -> FileResponse:
        rows = ROOT / "benchmarks/phase9/evidence/heldout/holdout.jsonl"
        if not rows.is_file():
            raise HTTPException(404, "Phase 9 evaluation rows are unavailable.")
        return FileResponse(
            rows, media_type="application/x-ndjson", filename="phase9-holdout.jsonl"
        )

    @api.get("/api/v1/benchmarks/raw", dependencies=[Depends(authenticate)])
    def benchmark_rows() -> FileResponse:
        rows = ROOT / "benchmarks/reports/holdout.jsonl"
        if not rows.is_file():
            raise HTTPException(404, "Evaluation rows are unavailable.")
        return FileResponse(rows, media_type="application/x-ndjson", filename="holdout.jsonl")

    return api


app = create_app()
