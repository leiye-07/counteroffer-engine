from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

from .data import generate_case
from .policy import evaluate
from .strategies import deny_only, exhaustive_optimizer, fixed_heuristic, greedy_repair

STRATEGIES = (deny_only, fixed_heuristic, greedy_repair, exhaustive_optimizer)
RUNTIME_DEADLINE_MS = 100.0


def classify_reliability(*, recoverable: bool, found: bool, policy_valid: bool) -> dict[str, int]:
    valid_counteroffer = found and policy_valid
    unsafe_counteroffer = found and not policy_valid
    false_terminal_denial = recoverable and not valid_counteroffer
    correct_terminal_denial = (not recoverable) and (not found)
    reliable_outcome = valid_counteroffer or correct_terminal_denial
    return {
        "valid_counteroffer": int(valid_counteroffer),
        "unsafe_counteroffer": int(unsafe_counteroffer),
        "false_terminal_denial": int(false_terminal_denial),
        "correct_terminal_denial": int(correct_terminal_denial),
        "reliable_outcome": int(reliable_outcome),
    }


def run(cases: int, seed: int):
    rng = random.Random(seed)
    rows = []
    recoverable_denials = 0
    denied_cases = 0

    for i in range(cases):
        applicant, requested = generate_case(rng, i)
        requested_result = evaluate(applicant, requested)
        if requested_result.approved:
            continue

        denied_cases += 1
        oracle = exhaustive_optimizer(applicant, requested)
        recoverable = oracle.found and oracle.policy_valid
        recoverable_denials += int(recoverable)
        oracle_distortion = oracle.distortion if recoverable else None

        for strategy in STRATEGIES:
            result = oracle if strategy is exhaustive_optimizer else strategy(applicant, requested)
            found_valid = result.found and result.policy_valid
            gap = None
            if recoverable and found_valid and result.distortion is not None and oracle_distortion is not None:
                gap = max(0.0, result.distortion - oracle_distortion)

            reliability = classify_reliability(
                recoverable=recoverable,
                found=result.found,
                policy_valid=result.policy_valid,
            )
            rows.append({
                "applicant_id": applicant.applicant_id,
                "strategy": result.strategy,
                "recoverable": int(recoverable),
                "found": int(result.found),
                "policy_valid": int(result.policy_valid),
                "found_valid": int(found_valid),
                **reliability,
                "distortion": result.distortion,
                "optimality_gap": gap,
                "runtime_ms": result.runtime_ms,
                "completed_within_deadline": int(result.runtime_ms <= RUNTIME_DEADLINE_MS),
            })

    return rows, denied_cases, recoverable_denials


def summarize(rows, denied_cases, recoverable_denials):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["strategy"]].append(row)

    summary = []
    for strategy, items in sorted(grouped.items()):
        recoverable_items = [x for x in items if x["recoverable"]]
        unrecoverable_items = [x for x in items if not x["recoverable"]]
        valid_recoveries = [x for x in recoverable_items if x["valid_counteroffer"]]
        proposed = [x for x in items if x["found"]]
        distortions = [x["distortion"] for x in valid_recoveries if x["distortion"] is not None]
        gaps = [x["optimality_gap"] for x in valid_recoveries if x["optimality_gap"] is not None]

        summary.append({
            "strategy": strategy,
            "denied_cases": denied_cases,
            "recoverable_denials": recoverable_denials,
            "recoverable_denial_rate": recoverable_denials / denied_cases if denied_cases else 0.0,
            "false_terminal_denial_rate": sum(x["false_terminal_denial"] for x in recoverable_items) / len(recoverable_items) if recoverable_items else 0.0,
            "opportunity_recovery_reliability": len(valid_recoveries) / len(recoverable_items) if recoverable_items else 0.0,
            "counteroffer_validity": sum(x["valid_counteroffer"] for x in proposed) / len(proposed) if proposed else 1.0,
            "unsafe_outcome_rate": sum(x["unsafe_counteroffer"] for x in items) / len(items) if items else 0.0,
            "correct_terminal_denial_rate": sum(x["correct_terminal_denial"] for x in unrecoverable_items) / len(unrecoverable_items) if unrecoverable_items else 0.0,
            "overall_decision_reliability": sum(x["reliable_outcome"] for x in items) / len(items) if items else 0.0,
            "mean_distortion": mean(distortions) if distortions else None,
            "mean_optimality_gap": mean(gaps) if gaps else None,
            "deadline_completion_rate": sum(x["completed_within_deadline"] for x in items) / len(items) if items else 0.0,
            "mean_runtime_ms": mean(x["runtime_ms"] for x in items),
        })
    return summary


def write(rows, summary, output: Path, cases: int, seed: int):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "trials.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    with (output / "summary.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary[0].keys())
        writer.writeheader()
        writer.writerows(summary)

    manifest = {
        "cases": cases,
        "seed": seed,
        "runtime_deadline_ms": RUNTIME_DEADLINE_MS,
        "primary_failure": "false_terminal_denial",
        "primary_success": "reliable_outcome",
    }
    (output / "summary.json").write_text(json.dumps({"manifest": manifest, "summary": summary}, indent=2))

    lines = [
        "# Reliability Analysis of Counteroffer Generation",
        "",
        f"- Generated applications: {cases}",
        f"- Seed: {seed}",
        f"- Operational runtime deadline: {RUNTIME_DEADLINE_MS:.0f} ms",
        "- Reliability failure: a terminal denial when a policy-compliant alternative exists, or an invalid proposed counteroffer",
        "",
        "| Strategy | False terminal denial | Opportunity recovery reliability | Counteroffer validity | Unsafe outcome | Correct terminal denial | Overall decision reliability | Mean distortion | Optimality gap | Deadline completion | Runtime ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in summary:
        def fmt(v):
            return "—" if v is None else f"{v:.4f}"

        lines.append(
            f"| {x['strategy']} | {x['false_terminal_denial_rate']:.1%} | "
            f"{x['opportunity_recovery_reliability']:.1%} | {x['counteroffer_validity']:.1%} | "
            f"{x['unsafe_outcome_rate']:.1%} | {x['correct_terminal_denial_rate']:.1%} | "
            f"{x['overall_decision_reliability']:.1%} | {fmt(x['mean_distortion'])} | "
            f"{fmt(x['mean_optimality_gap'])} | {x['deadline_completion_rate']:.1%} | "
            f"{x['mean_runtime_ms']:.3f} |"
        )
    (output / "RESULTS.md").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    args = parser.parse_args()

    rows, denied, recoverable = run(args.cases, args.seed)
    summary = summarize(rows, denied, recoverable)
    write(rows, summary, args.output, args.cases, args.seed)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
