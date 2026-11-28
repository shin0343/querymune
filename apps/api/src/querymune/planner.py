from dataclasses import asdict, dataclass

from querymune.corpus import Scenario
from querymune.retrieval import PLANS, PhysicalPlan


@dataclass(frozen=True)
class QueryProfile:
    scenario: Scenario
    policy_version: int
    must_verify: bool
    latency_budget_ms: float = 30
    quality_floor: float = 0.9
    risk_limit: float = 1.0


@dataclass(frozen=True)
class Estimate:
    p95_ms: float
    recall: float
    samples: int


def decide(
    profile: QueryProfile,
    calibration: dict[Scenario, dict[str, Estimate]],
    *,
    calibration_id: str,
    fixed: PhysicalPlan | None = None,
) -> tuple[PhysicalPlan | None, dict]:
    alternatives = []
    feasible = []
    variants = (fixed,) if fixed else PLANS
    for plan in variants:
        estimate = calibration.get(profile.scenario, {}).get(plan.id)
        risk = 0.0 if plan.verify or profile.scenario == "normal" else 0.7
        work = 4 if plan.verify else 1 if plan.algorithm == "HNSW" else 2
        reasons = []
        if profile.must_verify and (not plan.verify or plan.scope != "authority"):
            reasons.append("Active policy requires verified authoritative evidence.")
        if estimate is None or estimate.samples < 10:
            reasons.append("No supported calibration for this plan and corpus.")
        elif estimate.recall < profile.quality_floor:
            reasons.append("Observed same-scope recall is below the quality floor.")
        elif estimate.p95_ms > profile.latency_budget_ms:
            reasons.append("Estimated warm p95 exceeds the latency budget.")
        if risk > profile.risk_limit:
            reasons.append("Provenance risk proxy exceeds the configured ceiling.")
        score = None
        if not reasons and estimate is not None:
            score = estimate.p95_ms / 10 + work / 4 + risk * 0.15
            feasible.append((score, plan.id, plan))
        alternatives.append(
            {
                "plan": asdict(plan),
                "estimate": asdict(estimate) if estimate else None,
                "risk_proxy": risk,
                "work_proxy": work,
                "score": score,
                "rejected": reasons,
            }
        )
    selected = min(feasible)[-1] if feasible else None
    return selected, {
        "profile": asdict(profile),
        "calibration": calibration_id,
        "alternatives": alternatives,
        "selected": selected.id if selected else None,
    }
