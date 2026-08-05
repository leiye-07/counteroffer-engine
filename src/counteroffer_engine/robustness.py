from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, pstdev

from .experiment import run, summarize


def execute(seeds: list[int], cases_per_seed: int):
    rows = []
    for seed in seeds:
        trials, denied, recoverable = run(cases_per_seed, seed)
        for result in summarize(trials, denied, recoverable):
            rows.append({"seed": seed, **result})
    return rows


def aggregate(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["strategy"]].append(row)

    metrics = (
        "recoverable_denial_rate",
        "false_terminal_denial_rate",
        "opportunity_recovery_reliability",
        "counteroffer_validity",
        "unsafe_outcome_rate",
        "correct_terminal_denial_rate",
        "overall_decision_reliability",
        "mean_distortion",
        "mean_optimality_gap",
        "deadline_completion_rate",
        "mean_runtime_ms",
    )
    output = []
    for strategy, items in sorted(grouped.items()):
        record = {"strategy": strategy, "seeds": len(items)}
        for metric in metrics:
            values = [x[metric] for x in items if x[metric] is not None]
            record[f"{metric}_mean"] = mean(values) if values else None
            record[f"{metric}_std"] = pstdev(values) if len(values) > 1 else 0.0 if values else None
        output.append(record)
    return output


def write(rows, aggregate_rows, output: Path, cases_per_seed: int, seeds: list[int]):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "robustness.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (output / "robustness_summary.json").write_text(json.dumps({
        "manifest": {"cases_per_seed": cases_per_seed, "seeds": seeds},
        "summary": aggregate_rows,
    }, indent=2))

    lines = [
        "# Reliability Robustness Results",
        "",
        f"- Seeds: {len(seeds)}",
        f"- Cases per seed: {cases_per_seed}",
        "",
        "| Strategy | Recoverable denials | False terminal denial | Recovery reliability | Counteroffer validity | Unsafe outcome | Correct terminal denial | Overall reliability | Deadline completion |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in aggregate_rows:
        lines.append(
            f"| {x['strategy']} | {x['recoverable_denial_rate_mean']:.1%} ± {x['recoverable_denial_rate_std']:.1%} | "
            f"{x['false_terminal_denial_rate_mean']:.1%} ± {x['false_terminal_denial_rate_std']:.1%} | "
            f"{x['opportunity_recovery_reliability_mean']:.1%} ± {x['opportunity_recovery_reliability_std']:.1%} | "
            f"{x['counteroffer_validity_mean']:.1%} ± {x['counteroffer_validity_std']:.1%} | "
            f"{x['unsafe_outcome_rate_mean']:.1%} ± {x['unsafe_outcome_rate_std']:.1%} | "
            f"{x['correct_terminal_denial_rate_mean']:.1%} ± {x['correct_terminal_denial_rate_std']:.1%} | "
            f"{x['overall_decision_reliability_mean']:.1%} ± {x['overall_decision_reliability_std']:.1%} | "
            f"{x['deadline_completion_rate_mean']:.1%} ± {x['deadline_completion_rate_std']:.1%} |"
        )
    (output / "ROBUSTNESS.md").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases-per-seed", type=int, default=2000)
    parser.add_argument("--seeds", type=int, default=10)
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    seeds = list(range(args.seeds))
    rows = execute(seeds, args.cases_per_seed)
    aggregate_rows = aggregate(rows)
    write(rows, aggregate_rows, args.output, args.cases_per_seed, seeds)
    print(json.dumps(aggregate_rows, indent=2))


if __name__ == "__main__":
    main()
