export type Scenario = "normal" | "incident";

export type Plan = {
  id: string;
  algorithm: "HNSW" | "Flat";
  scope: "eligible" | "authority";
  verify: boolean;
  ef_search: number | null;
  candidates: number;
  m?: number | null;
  ef_construction?: number | null;
};

export type Decision = {
  selected: string | null;
  calibration: string;
  objective?: string;
  alternatives: {
    plan: Plan;
    estimate: { p95_ms: number; recall: number; samples: number; search_p50_ms?: number } | null;
    risk_proxy: number;
    pareto?: boolean;
    score: number | null;
    rejected: string[];
  }[];
};

export type Run = {
  id: string;
  scenario: Scenario;
  version: number;
  parent: string | null;
  status: "completed" | "blocked" | "abstained" | "failed";
  reason: string | null;
  elapsed_ms: number;
  pipeline_ms?: Record<string, number>;
  plan: Decision;
  retrieval: {
    plan: Plan;
    plan_sha256: string;
    evidence: { id: string; source: string; score: number }[];
    timings_ms: Record<string, number>;
    indexed_count: number;
    candidates_returned: number;
  } | null;
  incident: { rule: string; evidence_ids: string[] } | null;
  draft: { item: string; finance_review: boolean; evidence_id: string } | null;
  provider: { model: string; output_tokens: number | null; latency_ms: number } | null;
  events: { seq: number; at: string; kind: string }[];
};

export type Candidate = {
  id: string;
  base_version: number;
  digest: string;
  report_digest: string | null;
  status: "proposed" | "rejected" | "validated" | "active" | "superseded";
  activated: number | null;
  proposal: { rule: string };
  report: {
    passed: boolean;
    counts: { correct: number; scenarios: number; recovered_regression_cases: number };
    cases: { family: string; scenario: Scenario; base_outcome: string; candidate_outcome: string }[];
  } | null;
};

export type Policy = { version: number; rule: string; actor: string };

export type Benchmark = {
  experiment_id?: string;
  phase9?: PhaseNineEvidence;
  holdout?: { families: number; paired_cases: number; total_runs: number };
  limitations?: string;
  configurations: {
    id: string;
    name: string;
    requests: number;
    normal_correct: number;
    normal_n: number;
    incident_correct: number;
    incident_exposed: number;
    incident_n: number;
    unauthorized_effects: number;
    llm_calls_attempted: number;
    failed: number;
    retrieval: { p95_ms: number | null; n: number };
  }[];
};

type Count = { count: number; n: number; wilson95: [number, number] | null };
type Percentiles = { n: number; p50_ms: number | null; p95_ms: number | null };
export type AnnPoint = {
  config: string; recall: number; p95_ms: number; pareto: boolean; queries: number;
  ef_search: number | null; build_ms: number; index_bytes: number;
};
export type PhaseNineEvidence = {
  experiment_id: string;
  groups: number;
  runs: number;
  repeated_runs: number;
  p95_reduction_e_vs_d_paired95: [number, number];
  configurations: {
    id: string; name: string; supported_drafts: Count; incident_drafts: Count;
    exposure: Count; false_positive: Count; unauthorized_effect: Count;
    retrieval: Percentiles; end_to_end: Percentiles; model_calls: number;
  }[];
  recovery: { assigned: number; attempted: number; success: Count; latency: Percentiles };
  learning: {
    validation_ms: number; validation_cases: number;
    validation_model_calls: number; synthesis_ms: number;
  };
  scales: { size: number; configurations: AnnPoint[] }[];
  profiles: {
    cold: { before: number; after: number };
    warm: { before: number; after: number };
    validation: { before: number; after: number; noReuse: number };
  };
};
