"""Weighted rubric evaluation, hallucination flagging, and side-by-side reporting."""
from __future__ import annotations

import re
from typing import Any

DEFAULT_WEIGHTS: dict[str, float] = {
    "factuality": 0.40,
    "helpfulness": 0.30,
    "clarity": 0.20,
    "tone": 0.10,
}


def score_rubric(ratings: dict[str, int | float], weights: dict[str, float] | None = None) -> float:
    """Compute weighted rubric score on a 1.0 - 5.0 scale."""
    w = weights if weights is not None else DEFAULT_WEIGHTS
    weight_sum = sum(w.values())
    if abs(weight_sum - 1.0) > 1e-6:
        raise ValueError(f"Rubric weights must sum to 1.0, got {weight_sum:.4f}")
    total = 0.0
    for dim, weight in w.items():
        if dim not in ratings:
            raise ValueError(f"Missing rating dimension: {dim!r}")
        val = float(ratings[dim])
        if not (1.0 <= val <= 5.0):
            raise ValueError(f"Rating for {dim!r} must be in [1, 5], got {val}")
        total += val * weight
    return round(total, 3)


def flag_ungrounded_numbers(response_text: str, allowed_facts: list[str]) -> list[str]:
    """Flag numeric tokens in response_text not present in allowed_facts."""
    allowed_blob = " ".join(allowed_facts).lower()
    allowed_nums = set(re.findall(r"\b\d+(?:\.\d+)?\b", allowed_blob))
    response_nums = re.findall(r"\b\d+(?:\.\d+)?\b", response_text)
    return [num for num in response_nums if num not in allowed_nums]


def evaluate_batch(cases: list[dict[str, Any]], weights: dict[str, float] | None = None) -> dict[str, Any]:
    """Evaluate side-by-side Model A vs Model B cases and aggregate win stats."""
    a_wins = 0
    b_wins = 0
    ties = 0
    case_results: list[dict[str, Any]] = []

    for case in cases:
        a = case["model_a"]
        b = case["model_b"]
        facts = case.get("allowed_facts") or []
        score_a = score_rubric(a["ratings"], weights=weights)
        score_b = score_rubric(b["ratings"], weights=weights)
        ungrounded_a = flag_ungrounded_numbers(a.get("response", ""), facts) if facts else []
        ungrounded_b = flag_ungrounded_numbers(b.get("response", ""), facts) if facts else []

        if score_a > score_b:
            winner = "model_a"
            a_wins += 1
        elif score_b > score_a:
            winner = "model_b"
            b_wins += 1
        else:
            winner = "tie"
            ties += 1

        case_results.append({
            "case_id": case["case_id"],
            "score_a": score_a,
            "score_b": score_b,
            "winner": winner,
            "ungrounded_numbers_a": ungrounded_a,
            "ungrounded_numbers_b": ungrounded_b,
        })

    return {
        "total_cases": len(cases),
        "model_a_wins": a_wins,
        "model_b_wins": b_wins,
        "ties": ties,
        "cases": case_results,
    }


def render_eval_markdown(summary: dict[str, Any]) -> str:
    """Format aggregated evaluation summary as Markdown."""
    lines = [
        "# Side-by-Side LLM Evaluation Report",
        f"- **Total Cases:** {summary['total_cases']}",
        f"- **Model A Wins:** {summary['model_a_wins']} | **Model B Wins:** {summary['model_b_wins']} | **Ties:** {summary['ties']}",
        "",
        "| Case ID | Score A | Score B | Winner | Ungrounded Numbers (A / B) |",
        "|---|---:|---:|---|---|",
    ]
    for c in summary["cases"]:
        lines.append(
            f"| {c['case_id']} | {c['score_a']} | {c['score_b']} | {c['winner']} | {c['ungrounded_numbers_a']} / {c['ungrounded_numbers_b']} |"
        )
    return "\n".join(lines)
