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
    search_p50_ms: float | None = None


def dominates(a: tuple, b: tuple) -> bool:
    return a != b and all(x <= y for x, y in zip(a, b, strict=True))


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
        # Heuristic residual exposure, never a permission or a probability.
        risk = 0.7 if profile.scenario == "incident" and plan.scope == "eligible" else 0.0
        reasons = []
        if profile.must_verify and (not plan.verify or plan.scope != "authority"):
            reasons.append("Active policy requires verified authoritative evidence.")
        if estimate is None or estimate.samples < 10 or estimate.search_p50_ms is None:
            reasons.append("No supported calibration for this plan and corpus.")
        elif estimate.recall < profile.quality_floor:
            reasons.append("Observed same-scope recall is below the quality floor.")
        elif estimate.p95_ms > profile.latency_budget_ms:
            reasons.append("Estimated warm p95 exceeds the latency budget.")
        if risk > profile.risk_limit:
            reasons.append("Provenance risk proxy exceeds the configured ceiling.")
        entry = {
            "plan": asdict(plan),
            "estimate": asdict(estimate) if estimate else None,
            "risk_proxy": risk,
            "score": None,
            "pareto": False,
            "rejected": reasons,
        }
        if not reasons:
            # Do not let a latency advantage trade away the provenance of different partitions.
            objective = (estimate.p95_ms, estimate.search_p50_ms, 1.0 - estimate.recall)
            feasible.append((plan, entry, objective))
        alternatives.append(entry)
    front = []
    for plan, entry, values in feasible:
        dominated = any(
            other.scope == plan.scope and dominates(options, values)
            for other, _, options in feasible
        )
        if not dominated:
            entry["pareto"] = True
            entry["score"] = values[0] + values[1]
            front.append((entry["score"], plan.id, plan))
        else:
            entry["rejected"].append(
                "Dominated by a same-scope plan on measured cost and fidelity."
            )
    # Verification is activated by policy, while unverified operation uses its normal authorized
    # corpus. An active policy must never be silently selected or widened by the cost model.
    scoped = [
        item
        for item in front
        if (item[2].scope == "authority") == profile.must_verify or fixed is not None
    ]
    if not scoped and not profile.must_verify and profile.risk_limit < 0.7:
        scoped = front
    selected = min(scoped)[-1] if scoped else None
    for _, _, plan in front:
        if plan == selected:
            continue
        entry = next(option for option in alternatives if option["plan"]["id"] == plan.id)
        if all(plan != candidate for _, _, candidate in scoped):
            entry["rejected"].append("Outside the current request's retrieval scope.")
        else:
            entry["rejected"].append("Another eligible plan won on cost or the plan-ID tie-break.")
    return selected, {
        "profile": asdict(profile),
        "calibration": calibration_id,
        "alternatives": alternatives,
        "selected": selected.id if selected else None,
        "objective": "warm retrieval p95 + engine search p50 in milliseconds",
    }
