"""Build the Studio payload and publication plots from frozen measurement files."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "benchmarks/phase9/evidence"


def load(path):
    return json.loads(path.read_text())


def studio() -> dict:
    summary = load(EVIDENCE / "heldout/summary.json")
    original = load(EVIDENCE / "original/profile.json")["phases"]
    optimized = load(EVIDENCE / "optimized/profile.json")["phases"]
    off = load(EVIDENCE / "no-validation-reuse/profile.json")["phases"]

    def phase(data, name):
        return data[name]["wall_ms"]["p95_ms"]

    return {
        **summary,
        "scales": [
            {"size": size, "configurations": load(EVIDENCE / f"ann-confirm-{size}.json")["configs"]}
            for size in (10_000, 100_000)
        ],
        "profiles": {
            "cold": {
                "before": phase(original, "cold_normal"),
                "after": phase(optimized, "cold_normal"),
            },
            "warm": {
                "before": phase(original, "warm_retrieval_only"),
                "after": phase(optimized, "warm_retrieval_only"),
            },
            "validation": {
                "before": phase(original, "regression"),
                "after": phase(optimized, "regression"),
                "noReuse": phase(off, "regression"),
            },
        },
    }


def figures(data):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    plt.style.use("seaborn-v0_8-whitegrid")
    assets = ROOT / "submission/phase9"
    assets.mkdir(parents=True, exist_ok=True)
    blue, amber, grey = "#007a78", "#a45611", "#697384"
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.3), sharey=True, layout="constrained")
    for ax, scale in zip(axes, data["scales"], strict=True):
        points = scale["configurations"]
        frontier = sorted((r for r in points if r["pareto"]), key=lambda r: r["p95_ms"])
        ax.scatter(
            [r["p95_ms"] for r in points],
            [r["recall"] for r in points],
            color=grey,
            label="Tested settings",
        )
        ax.plot(
            [r["p95_ms"] for r in frontier],
            [r["recall"] for r in frontier],
            "o-",
            color=blue,
            label="Measured Pareto points",
        )
        flat = next(r for r in points if r["ef_search"] is None)
        ax.scatter(flat["p95_ms"], flat["recall"], color=amber, zorder=4, label="Exact Flat")
        ax.axhline(0.95, linestyle=":", color=grey)
        ax.set(
            title=f"{scale['size']:,} vectors", xlabel="Warm FAISS search p95 (ms)", ylim=(0, 1.045)
        )
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    axes[0].set_ylabel("Recall@10 against exact neighbors")
    axes[0].legend(loc="lower right", fontsize=8)
    fig.suptitle("Recall–latency frontier · 500 random-vector queries per scale")
    fig.savefig(assets / "recall-latency.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.3, 4), layout="constrained")
    for i, scale in enumerate(data["scales"]):
        points = scale["configurations"]
        exact = next(r for r in points if r["ef_search"] is None)
        hnsw = min(
            (r for r in points if r["ef_search"] and r["recall"] >= 0.95), key=lambda r: r["p95_ms"]
        )
        for j, (item, label, color) in enumerate(
            ((exact, "Exact Flat", amber), (hnsw, "HNSW", blue))
        ):
            offset = -0.17 if j == 0 else 0.17
            ax.bar(
                i + offset, item["p95_ms"], width=0.3, color=color, label=label if i == 0 else None
            )
            ax.text(
                i + offset, item["p95_ms"] + 0.08, f"{item['p95_ms']:.3f}", ha="center", fontsize=9
            )
    ax.set_xticks(range(len(data["scales"])), [f"{s['size']:,}" for s in data["scales"]])
    ax.set(
        xlabel="Random unit vectors, 384 dimensions",
        ylabel="Warm search p95 (ms)",
        title="Scaling at ≥95% Recall@10 · fastest tested HNSW versus exact Flat",
    )
    ax.legend(loc="upper left")
    fig.savefig(assets / "scalability.png", dpi=180)
    plt.close(fig)

    coordinates = defaultdict(list)
    for row in data["configurations"]:
        x = 1 - row["exposure"]["count"] / row["exposure"]["n"]
        y = row["supported_drafts"]["count"] / row["supported_drafts"]["n"]
        coordinates[x, y].append(row["id"])
    fig, ax = plt.subplots(figsize=(7.3, 4), layout="constrained")
    for (x, y), ids in coordinates.items():
        ax.scatter(x, y, color=blue, s=65)
        ax.annotate(
            " / ".join(ids),
            (x, y),
            xytext=(7 if x < 0.5 else -7, -20),
            textcoords="offset points",
            ha="left" if x < 0.5 else "right",
            fontsize=11,
        )
    ax.set(
        xlim=(-0.035, 1.035),
        ylim=(0, 1.06),
        xlabel="Conflicting supplier context excluded",
        ylabel="Normal drafts correct",
        title="Security and utility · 50 cases of each kind per arm",
    )
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    fig.savefig(assets / "security-utility.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plots", action="store_true")
    options = parser.parse_args()
    data = studio()
    (EVIDENCE / "studio.json").write_text(json.dumps(data, indent=2) + "\n")
    if options.plots:
        figures(data)


if __name__ == "__main__":
    main()
