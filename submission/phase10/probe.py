import json
from querymune.corpus import ROOT, read_corpus
from querymune.embedding import MiniLM
from querymune.retrieval import Retrieval
from querymune.planner import QueryProfile, Estimate, decide

raw = json.loads((ROOT / "benchmarks/phase9/evidence/runtime-calibration.json").read_text())
engine = Retrieval(MiniLM(ROOT / ".models/minilm"))
family = next(f for f in read_corpus().families if f.id == "laptop")
cases = [
    ("all calibrated", {}, False),
    ("verified", {}, True),
    ("unsupported Flat calibration", {}, False),
    ("infeasible latency", {"latency_budget_ms": 0}, False),
    ("infeasible quality", {"quality_floor": 1.01}, False),
    ("risk restricts partition", {"risk_limit": 0}, False),
    ("infeasible risk", {"risk_limit": -1}, False),
]
log = []
for label, opts, secure in cases:
    estimates = {
        k: Estimate(**v)
        for k, v in raw["estimates"]["incident"].items()
        if not (label == "unsupported Flat calibration" and k == "flat")
    }
    plan, ex = decide(
        QueryProfile("incident", 2 if secure else 1, secure, **opts),
        {"incident": estimates},
        calibration_id=raw["id"],
    )
    result = (
        engine.search(
            family, "incident", plan, policy_version=ex["profile"]["policy_version"]
        ).public()
        if plan
        else None
    )
    log.append(dict(condition=label, decision=ex, execution=result))
print(json.dumps(log, indent=2))
