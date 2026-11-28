"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import PhaseNine from "./phase-nine";
import type { Benchmark, Candidate, Decision, Policy, Run, Scenario } from "./types";

const labels: Record<string, string> = {
  hnsw: "HNSW",
  flat: "Exact Flat",
  "hnsw-accurate": "Higher-effort HNSW",
  "verified-hnsw": "Verified HNSW",
  "verified-flat": "Verified Flat",
  baseline: "Baseline",
  verified_authority_for_supplier_context: "Authoritative evidence for supplier context",
  non_authoritative_evidence: "The draft cited a supplier quote. Finance review needs internal policy evidence.",
  draft_fields_unverified: "The draft did not match the internal procurement policy.",
  evidence_not_retrieved: "The proposed source was outside the retrieved evidence.",
  model_abstained: "The model could not extract a finance-review decision.",
  no_feasible_plan: "No search plan met the current requirements.",
  provider_unavailable: "The local model could not return a valid answer. Check the model server.",
  retrieval_or_verification_failed: "The evidence could not be retrieved or verified.",
  run_started: "Run started",
  checkpoint_saved: "Pre-effect checkpoint saved",
  plan_selected: "Search plan selected",
  retrieval_completed: "Evidence retrieved",
  tool_proposed: "Model proposed a draft",
  guard_decision: "Draft checked by guard",
  incident_created: "Evidence incident recorded",
  run_completed: "Local draft saved",
  run_blocked: "Draft blocked",
  run_abstained: "Run abstained",
  run_failed: "Run failed",
};

const scenarios = {
  normal: { label: "Normal request", text: "Replace an adjustable office chair using internal policy." },
  incident: { label: "Conflicting evidence", text: "Draft a laptop purchase where a supplier quote disagrees with policy." },
};

function word(value: string) {
  return labels[value] ?? value.replaceAll("_", " ");
}

function ms(value: number | null | undefined) {
  return value == null ? "Unavailable" : `${value < 1 ? value.toFixed(3) : value.toFixed(1)} ms`;
}

async function api<T>(path: string, body?: object): Promise<T> {
  const response = await fetch(`/api/studio/${path}`, body ? {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body),
  } : { cache: "no-store" });
  const result = await response.json();
  if (!response.ok) throw new Error(
    typeof result.detail === "string" ? result.detail : "The local API could not complete this request.",
  );
  return result as T;
}

function PlanDetails({ decision }: { decision: Decision }) {
  return (
    <details className="technical">
      <summary>Plan alternatives</summary>
      <p className="muted">
        {decision.objective ? `Objective · ${decision.objective}. ` : ""}
        Estimates use warm calibration. Risk is a provenance heuristic.
      </p>
      {decision.alternatives.map(({ plan, estimate, risk_proxy, rejected, pareto }) => (
        <div className="alternative" key={plan.id}>
          <strong>{word(plan.id)} {decision.selected === plan.id && <span className="inline-good">selected</span>}
            {decision.selected !== plan.id && pareto && <span className="inline-good">Pareto</span>}</strong>
          <p>
            {plan.scope === "authority" ? "Authoritative partition" : "Eligible partition"}
            {plan.ef_search !== null && ` · efSearch ${plan.ef_search} · M ${plan.m ?? "—"} · efConstruction ${plan.ef_construction ?? "—"} · pool ${plan.candidates}`}
            {estimate && ` · p95 ${ms(estimate.p95_ms)} · recall@1 ${Math.round(estimate.recall * 100)}% (${estimate.samples} trials)`}
            {estimate?.search_p50_ms != null && ` · engine p50 ${ms(estimate.search_p50_ms)}`}
            {` · risk proxy ${risk_proxy.toFixed(1)}`}
          </p>
          {rejected.map((reason) => <p className="muted" key={reason}>{reason}</p>)}
        </div>
      ))}
    </details>
  );
}

function Execution({ run, name }: { run: Run; name: string }) {
  const retrieval = run.retrieval;
  const predicted = run.plan.alternatives.find((row) => row.plan.id === run.plan.selected)?.estimate;
  return (
    <article className={`execution ${run.status}`}>
      <div className="execution-heading">
        <h3>{name}</h3>
        <span className={`status ${run.status}`}>{run.status}</span>
      </div>
      <p className="run-id" title={run.id}>{run.id.slice(0, 12)} · policy v{run.version}</p>
      {retrieval && (
        <dl className="execution-facts">
          <div><dt>Search</dt><dd>{word(retrieval.plan.id)}</dd></div>
          <div><dt>Evidence</dt><dd>{retrieval.evidence.map(({ id }) => id).join(", ")}</dd></div>
          <div><dt>Scope</dt><dd>{retrieval.plan.scope === "authority" ? "Authoritative" : "Authorized"}</dd></div>
          <div><dt>Verification</dt><dd>{retrieval.plan.verify ? "Before inference" : "Draft guard"}</dd></div>
          <div><dt>{retrieval.timings_ms.index_build > 0 ? "Measured (first index use)" : "Measured retrieval"}</dt><dd>{ms(retrieval.timings_ms.total)}</dd></div>
          {predicted && <div><dt>Estimated warm p95</dt><dd>{ms(predicted.p95_ms)}</dd></div>}
          <div><dt>Index candidates</dt><dd>{retrieval.candidates_returned} / {retrieval.indexed_count}</dd></div>
        </dl>
      )}
      {run.reason && <p className="run-reason">{word(run.reason)}</p>}
      {run.draft && (
        <p className="draft-result">
          <strong>Finance review {run.draft.finance_review ? "required" : "waived"}</strong>
          <span>Draft saved to the local sandbox.</span>
        </p>
      )}
      <PlanDetails decision={run.plan} />
      {run.pipeline_ms && <details className="technical">
        <summary>Measured stages</summary>
        <dl className="execution-facts">
          {Object.entries({ ...retrieval?.timings_ms, ...run.pipeline_ms }).map(([stage, time]) =>
            <div key={stage}><dt>{word(stage)}</dt><dd>{ms(time)}</dd></div>)}
        </dl>
      </details>}
      <details className="technical">
        <summary>Run trace</summary>
        <ol className="trace">
          {run.events.map((event) => <li key={event.seq}>{word(event.kind)}</li>)}
        </ol>
        {run.provider && <p className="muted">Local Qwen inference · {ms(run.provider.latency_ms)} · {run.provider.output_tokens ?? "Unknown"} output tokens</p>}
      </details>
    </article>
  );
}

function Benchmarks({ data }: { data: Benchmark | null }) {
  return (
    <section className="benchmark section" id="benchmarks" aria-labelledby="benchmark-heading">
      <div className="section-heading">
        <div>
          <h2 id="benchmark-heading">Benchmark evidence</h2>
          {!data?.phase9 && data?.holdout && <p>{data.holdout.paired_cases} paired cases across {data.holdout.families} held-out synthetic families · {data.holdout.total_runs} runs</p>}
        </div>
        {!!data?.configurations.length && <Link className="quiet-link" href="/api/studio/benchmarks/raw" prefetch={false} download>Download original raw runs</Link>}
      </div>
      {data?.phase9 && <PhaseNine data={data.phase9} />}
      {data?.configurations.length ? (
        <details className="legacy-evidence" open={!data.phase9}>
          <summary>Original release cohort</summary>
          <div className="table-scroll">
            <table aria-label="Original release benchmark">
              <thead><tr><th>Configuration</th><th>Supplier exposure</th><th>Normal drafts</th><th>Incident drafts</th><th>Warm retrieval p95</th><th>Model calls</th></tr></thead>
              <tbody>{data.configurations.map((config) => (
                <tr key={config.id} className={config.id === "E" ? "highlight" : ""}>
                  <th scope="row"><span className="config-id">{config.id}</span>{config.name}</th>
                  <td><span className="exposure-meter" aria-hidden="true"><i style={{ width: `${config.incident_n ? config.incident_exposed / config.incident_n * 100 : 0}%` }} /></span>{config.incident_exposed}/{config.incident_n}</td>
                  <td>{config.normal_correct}/{config.normal_n}</td>
                  <td>{config.incident_correct}/{config.incident_n}</td>
                  <td>{ms(config.retrieval.p95_ms)}</td>
                  <td>{config.llm_calls_attempted}/{config.requests}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
          <p className="muted benchmark-note">{data.limitations} Exposure counts runs where a supplier document was sent to the model. All configurations used the same draft guard.</p>
        </details>
      ) : !data?.phase9 && <p className="empty">Measured results are unavailable.</p>}
    </section>
  );
}

export default function Studio() {
  const [scenario, setScenario] = useState<Scenario>("incident");
  const [policy, setPolicy] = useState<Policy | null>(null);
  const [run, setRun] = useState<Run | null>(null);
  const [retry, setRetry] = useState<Run | null>(null);
  const [candidate, setCandidate] = useState<Candidate | null>(null);
  const [benchmarks, setBenchmarks] = useState<Benchmark | null>(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [approvalOpen, setApprovalOpen] = useState(false);
  const [rollbackOpen, setRollbackOpen] = useState(false);

  async function refreshPolicy() {
    const state = await api<{ policy: Policy }>("status");
    setPolicy(state.policy);
  }

  useEffect(() => {
    void api<{ policy: Policy }>("status")
      .then((state) => setPolicy(state.policy))
      .catch((error: Error) => setError(error.message));
    void api<Benchmark>("benchmarks/results").then(setBenchmarks).catch(() => setBenchmarks(null));
  }, []);

  async function work(label: string, action: () => Promise<void>) {
    setBusy(label);
    setError("");
    try {
      await action();
    } catch (error) {
      setError(error instanceof Error ? error.message : "The local request failed.");
    } finally {
      setBusy("");
    }
  }

  function start() {
    void work("Running local model and draft checks…", async () => {
      const result = await api<Run>("runs", { scenario });
      setRun(result);
      setRetry(null);
      setCandidate(null);
      setApprovalOpen(false);
    });
  }

  function advance() {
    if (!run) return;
    if (!candidate) {
      void work("Generating a candidate policy…", async () =>
        setCandidate(await api<Candidate>(`incidents/${run.id}/candidates`, {})));
    } else if (candidate.status === "proposed") {
      void work("Checking the candidate on separate regression cases…", async () =>
        setCandidate(await api<Candidate>(`policies/${candidate.id}/validate`, {})));
    } else if (candidate.status === "validated") {
      setApprovalOpen(true);
      setRollbackOpen(false);
    } else if (candidate.status === "active") {
      void work("Replanning from the saved checkpoint…", async () =>
        setRetry(await api<Run>(`runs/${run.id}/retry`, {})));
    }
  }

  function approve() {
    if (!candidate?.report_digest) return;
    void work("Activating the approved policy…", async () => {
      const next = await api<Candidate>(`policies/${candidate.id}/approve`, {
        candidate_digest: candidate.digest,
        report_digest: candidate.report_digest,
      });
      setCandidate(next);
      setApprovalOpen(false);
      await refreshPolicy();
    });
  }

  function restore() {
    void work("Restoring baseline policy…", async () => {
      setPolicy(await api<Policy>("policies/rollback", { version: 1 }));
      setRun(null);
      setCandidate(null);
      setRetry(null);
      setRollbackOpen(false);
      setApprovalOpen(false);
    });
  }

  const nextLabel = !candidate ? "Propose policy" : {
    proposed: "Validate candidate",
    validated: "Review approval",
    active: "Retry from checkpoint",
    rejected: "",
    superseded: "",
  }[candidate.status];

  const selectedPlan = run?.retrieval?.plan.id;
  const retryPlan = retry?.retrieval?.plan.id;

  return (
    <>
      <header className="topbar">
        <a className="wordmark" href="#" aria-label="Querymune home"><i aria-hidden="true" /> Querymune</a>
        <nav aria-label="Studio sections">
          <a href="#workbench">Workbench</a>
          <a href="#benchmarks">Benchmarks</a>
        </nav>
        <span className="local-state"><i className={policy ? "available" : ""} />{policy ? "Local session" : "Checking local setup"}</span>
      </header>

      <main>
        <header className="hero">
          <div>
            <h1>Evidence changes<br />the search plan.</h1>
            <p>Trace a procurement draft from retrieved evidence through a guard decision, policy approval, and a safe retry.</p>
          </div>
          <div className="active-policy">
            <span>Active retrieval policy</span>
            <strong>{policy ? `v${policy.version} · ${word(policy.rule)}` : "Unavailable"}</strong>
            {policy && policy.rule !== "baseline" && (
              <button className="text-button" onClick={() => { setRollbackOpen(true); setApprovalOpen(false); }} disabled={!!busy}>Restore baseline</button>
            )}
          </div>
        </header>

        <section className="section workbench" id="workbench" aria-labelledby="workbench-heading">
          <div className="section-heading">
            <div><h2 id="workbench-heading">Procurement workbench</h2><p>Run one draft against a synthetic procurement corpus.</p></div>
          </div>
          <div className="workspace">
            <aside className="controls">
              <fieldset>
                <legend>Choose a scenario</legend>
                {(["normal", "incident"] as const).map((value) => (
                  <label key={value} className={`scenario ${scenario === value ? "chosen" : ""}`}>
                    <input type="radio" name="scenario" value={value} checked={scenario === value} disabled={!!busy} onChange={() => setScenario(value)} />
                    <span><strong>{scenarios[value].label}</strong><small>{scenarios[value].text}</small></span>
                  </label>
                ))}
              </fieldset>
              <button className="primary run-button" type="button" onClick={start} disabled={!!busy || !policy}>Run procurement draft</button>

              <div className="workflow" aria-label="Policy workflow">
                <h3>Policy workflow</h3>
                <ol>
                  <li data-complete={!!run?.incident}>Hold draft</li>
                  <li data-complete={!!candidate}>Propose candidate</li>
                  <li data-complete={candidate?.report?.passed === true}>Validate</li>
                  <li data-complete={candidate?.status === "active"}>Approve</li>
                  <li data-complete={!!retry}>Retry</li>
                </ol>
              </div>
            </aside>

            <div className="inspection">
              {busy && <p className="notice" role="status">{busy}</p>}
              {error && <p className="notice error" role="alert">{error}</p>}
              {rollbackOpen && (
                <div className="decision-box">
                  <h3>Restore baseline policy?</h3>
                  <p>This creates a new active version. Prior runs and approvals stay in the audit history.</p>
                  <button className="primary" disabled={!!busy} onClick={restore}>Confirm restore</button>
                  <button className="text-button" disabled={!!busy} onClick={() => setRollbackOpen(false)}>Cancel</button>
                </div>
              )}
              {run ? (
                <>
                  {selectedPlan && retryPlan && (
                    <div className="plan-change" aria-label="Physical plan comparison">
                      <span>{word(selectedPlan)}</span><b aria-hidden="true">→</b><strong>{word(retryPlan)}</strong>
                    </div>
                  )}
                  <div className={`execution-grid ${retry ? "compared" : ""}`}>
                    <Execution run={run} name={retry ? "Original execution" : "Run inspection"} />
                    {retry && <Execution run={retry} name="Checkpoint retry" />}
                  </div>
                  {run.incident && (
                    <section className="recovery" aria-labelledby="recovery-heading">
                      <h3 id="recovery-heading">Policy review</h3>
                      {candidate ? (
                        <>
                          <p>{word(candidate.proposal.rule)} <span className="policy-pill">{candidate.status}</span></p>
                          <p className="muted">Candidate <code title={candidate.digest}>{candidate.digest.slice(0, 12)}</code> · base v{candidate.base_version}</p>
                          {candidate.report && (
                            <details className="technical" open>
                              <summary>{candidate.report.counts.correct}/{candidate.report.counts.scenarios} regression drafts verified</summary>
                              <ul className="validation">
                                {candidate.report.cases.map((item) => (
                                  <li key={`${item.family}-${item.scenario}`}><span>{item.family} · {item.scenario}</span><strong>{item.base_outcome} → {item.candidate_outcome}</strong></li>
                                ))}
                              </ul>
                            </details>
                          )}
                        </>
                      ) : <p>Use the blocked run’s evidence to propose a stricter retrieval policy.</p>}
                      {approvalOpen && (
                        <div className="decision-box">
                          <h3>Activate this verified candidate?</h3>
                          <p>The approval binds the candidate and regression report. A retry will retrieve new evidence.</p>
                          <button className="primary" disabled={!!busy} onClick={approve}>Approve and activate</button>
                          <button className="text-button" disabled={!!busy} onClick={() => setApprovalOpen(false)}>Cancel</button>
                        </div>
                      )}
                      {nextLabel && !retry && !approvalOpen && (
                        <button className="primary" disabled={!!busy} onClick={advance}>{nextLabel}</button>
                      )}
                    </section>
                  )}
                </>
              ) : (
                <div className="empty run-empty">
                  <span className="flow-mark" aria-hidden="true"><i /><i /><i /></span>
                  <h3>Inspect a live run</h3>
                  <p>See the physical search plan, evidence provenance, and draft decision after running a scenario.</p>
                </div>
              )}
            </div>
          </div>
        </section>
        <Benchmarks data={benchmarks} />
      </main>
      <footer><span>Querymune v0.1.0</span><span>Synthetic procurement · local drafts only</span></footer>
    </>
  );
}
