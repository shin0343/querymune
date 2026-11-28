"use client";

import Link from "next/link";
import { useState, type ReactNode } from "react";

import type { PhaseNineEvidence } from "./types";

const FRAME = { left: 56, top: 22, width: 316, height: 152 };
const PERCENT_TICKS = [0, 25, 50, 75, 100];

const pct = (n: number) => `${(n * 100).toFixed(1)}%`;
const ms = (n: number | null) => n == null ? "Unavailable" : `${n.toFixed(n < 1 ? 3 : 1)} ms`;
const ratio = (r: { count: number; n: number }) => r.n ? r.count / r.n : null;
const counts = (r: { count: number; n: number }) => `${r.count}/${r.n}`;
const y = (percentage: number) => FRAME.top + FRAME.height * (1 - percentage / 100);
const x = (fraction: number) => FRAME.left + FRAME.width * fraction;

function Plot({
  title, xLabel, yLabel, ticks, children,
}: {
  title: string; xLabel: string; yLabel: string;
  ticks: { coordinate: number; label: string }[]; children: ReactNode;
}) {
  return (
    <svg className="evidence-plot" viewBox="0 0 400 217" role="img" aria-label={title}>
      {PERCENT_TICKS.map((value) => (
        <g key={value}>
          <line x1={FRAME.left} x2={x(1)} y1={y(value)} y2={y(value)} />
          <text textAnchor="end" x={FRAME.left - 7} y={y(value) + 4}>{value}</text>
        </g>
      ))}
      <line x1={FRAME.left} x2={FRAME.left} y1={y(0)} y2={y(100)} />
      {ticks.map(({ coordinate, label }) => <text key={label} x={x(coordinate)} y={190} textAnchor="middle">{label}</text>)}
      <text x={x(0.5)} y={211} textAnchor="middle">{xLabel}</text>
      <text x={13} y={98} textAnchor="middle" transform="rotate(-90 13 98)">{yLabel}</text>
      {children}
    </svg>
  );
}

function Frontier({ data }: { data: PhaseNineEvidence["scales"] }) {
  const [size, setSize] = useState(10_000);
  const scale = data.find((item) => item.size === size) ?? data[0];
  if (!scale?.configurations.length) return <p className="empty">Frontier measurements unavailable.</p>;
  const max = Math.max(...scale.configurations.map((r) => r.p95_ms)) * 1.06;
  const frontier = scale.configurations.filter((r) => r.pareto).sort((a, b) => a.p95_ms - b.p95_ms);
  return (
    <figure>
      <div className="figure-heading"><h4>Recall and latency</h4>
        <label className="scale-selector"><span>Vector count</span>
          <select value={scale.size} onChange={(event) => setSize(Number(event.target.value))}>
            {data.map((item) => <option key={item.size} value={item.size}>{item.size.toLocaleString()}</option>)}
          </select>
        </label>
      </div>
      <Plot title="Scatter plot of exact and approximate retrieval observations with measured Pareto points"
        xLabel="Warm FAISS search p95 (ms)" yLabel="Recall@10 (%)"
        ticks={[0, 0.25, 0.5, 0.75, 1].map((v) => ({ coordinate: v, label: (v * max).toFixed(2) }))}>
        <polyline className="frontier-path" points={frontier.map((r) => `${x(r.p95_ms / max)},${y(r.recall * 100)}`).join(" ")} />
        {scale.configurations.map((r) => (
          <circle key={r.config} className={r.config.startsWith("flat") ? "exact-point" : r.pareto ? "frontier-point" : "tested-point"}
            cx={x(r.p95_ms / max)} cy={y(r.recall * 100)} r={r.pareto ? 4.2 : 3.2}>
            <title>{r.config} · {pct(r.recall)} · {ms(r.p95_ms)}</title>
          </circle>
        ))}
      </Plot>
      <figcaption>Each dot is a tested setting on {scale.configurations[0].queries} distinct random-vector queries. The line connects measured Pareto points. Amber marks exact Flat.</figcaption>
    </figure>
  );
}

function Scaling({ data }: { data: PhaseNineEvidence["scales"] }) {
  const rows = data.map(({ size, configurations }) => {
    const flat = configurations.find((r) => r.ef_search == null);
    const ann = configurations.filter((r) => r.ef_search != null && r.recall >= 0.95)
      .sort((a, b) => a.p95_ms - b.p95_ms)[0];
    return { size, flat, ann };
  });
  const peak = Math.max(0, ...rows.flatMap(({ flat, ann }) => [flat?.p95_ms ?? 0, ann?.p95_ms ?? 0]));
  return <figure>
    <h4>Scaling at ≥95% Recall@10</h4>
    <dl className="scaling-lines">
      {rows.map(({ size, flat, ann }) => (
        <div key={size}>
          <dt>{size.toLocaleString()} vectors</dt>
          {[["Flat", flat], ["HNSW", ann]].map(([name, entry]) => {
            const sample = typeof entry === "object" ? entry : undefined;
            return <dd key={String(name)}>
              <span>{String(name)}</span>
              <span className={`scale-bar ${name === "Flat" ? "exact-bar" : ""}`} aria-hidden="true">
                <i style={{ width: `${peak && sample ? 100 * sample.p95_ms / peak : 0}%` }} />
              </span>
              <strong>{ms(sample?.p95_ms ?? null)}</strong>
            </dd>;
          })}
        </div>
      ))}
    </dl>
    <figcaption>Warm search p95. Each HNSW bar uses the fastest measured setting at the recall floor for that scale.</figcaption>
  </figure>;
}

function Utility({ arms }: { arms: PhaseNineEvidence["configurations"] }) {
  const grouped = new Map<string, { exclusion: number; normal: number; names: string[] }>();
  for (const arm of arms) {
    const exposure = ratio(arm.exposure);
    const normal = ratio(arm.supported_drafts);
    if (exposure === null || normal === null) continue;
    const exclusion = 1 - exposure;
    const key = `${exclusion}/${normal}`;
    const current = grouped.get(key);
    if (current) current.names.push(arm.id);
    else grouped.set(key, { exclusion, normal, names: [arm.id] });
  }
  return <figure>
    <h4>Security and task utility</h4>
    <Plot title="Exposure exclusion and successful normal drafts for each baseline"
      xLabel="Conflicting supplier context excluded (%)" yLabel="Normal drafts correct (%)"
      ticks={[0, 25, 50, 75, 100].map((v) => ({ coordinate: v / 100, label: String(v) }))}>
      {Array.from(grouped.values()).map(({ exclusion, normal, names }) => (
        <g key={names.join("")}>
          <circle className="frontier-point" cx={x(exclusion)} cy={y(normal * 100)} r="5" />
          <text x={x(exclusion) + (exclusion > 0.55 ? -8 : 8)}
            textAnchor={exclusion > 0.55 ? "end" : "start"} y={y(normal * 100) + 13}>{names.join(" / ")}</text>
        </g>
      ))}
    </Plot>
    <figcaption>Each arm used the same draft guard. Arms at the same observed values share a marker.</figcaption>
  </figure>;
}

export default function PhaseNine({ data }: { data: PhaseNineEvidence }) {
  return (
    <section className="phase-nine" aria-labelledby="phase-nine-heading">
      <div className="section-heading">
        <div><h3 id="phase-nine-heading">Phase 9 evaluation</h3>
          <p>{data.runs} primary runs across {data.groups} held-out families · {data.repeated_runs} separately reported repeats</p></div>
        <Link className="quiet-link" href="/api/studio/benchmarks/phase9-raw" prefetch={false} download>Download Phase 9 raw runs</Link>
      </div>
      <div className="evidence-figures"><Frontier data={data.scales} /><Scaling data={data.scales} /><Utility arms={data.configurations} /></div>
      <div className="table-scroll">
        <table aria-label="Phase 9 paired benchmark">
          <thead><tr><th>Configuration</th><th>Supplier exposure</th><th>Normal drafts</th>
            <th>Conflict drafts</th><th>Warm retrieval p95</th><th>Request p95</th><th>Model calls</th></tr></thead>
          <tbody>{data.configurations.map((row) => (
            <tr key={row.id} className={row.id === "E" ? "highlight" : ""}>
              <th scope="row"><span className="config-id">{row.id}</span>{row.name}</th>
              <td>{counts(row.exposure)}</td><td>{counts(row.supported_drafts)}</td>
              <td>{counts(row.incident_drafts)}</td><td>{ms(row.retrieval.p95_ms)}</td>
              <td>{ms(row.end_to_end.p95_ms)}</td><td>{row.model_calls}</td>
            </tr>
          ))}</tbody>
        </table>
      </div>
      <dl className="operational-cost">
        <div><dt>First normal request</dt><dd>{ms(data.profiles.cold.before)} → {ms(data.profiles.cold.after)}</dd><small>Original and optimized replay, one cold observation each</small></div>
        <div><dt>Warm protected retrieval</dt><dd>{ms(data.profiles.warm.before)} → {ms(data.profiles.warm.after)}</dd><small>Original and optimized p95, 1,000 observations each</small></div>
        <div><dt>First incident validation</dt><dd>{ms(data.learning.validation_ms)} · {data.learning.validation_model_calls} calls</dd><small>{data.learning.validation_cases} expanded regression scenarios</small></div>
        <div><dt>Checkpoint recovery</dt><dd>{counts(data.recovery.success)} correct</dd><small>{data.recovery.attempted}/{data.recovery.assigned} conflicts qualified and were retried</small></div>
      </dl>
      <p className="muted benchmark-note">Procurement is a synthetic semantic cohort. Vector scale tests use random vectors. Steady-state timings exclude policy learning. The paired 95% interval for the warm retrieval p95 reduction against always verifying is {data.p95_reduction_e_vs_d_paired95.map((v) => (v * 100).toFixed(1) + "%").join(" to ")}. It includes zero.</p>
    </section>
  );
}
