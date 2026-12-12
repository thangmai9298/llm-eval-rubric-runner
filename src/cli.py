"""CLI entrypoint for evaluating side-by-side LLM rubric batches."""
from __future__ import annotations

import argparse
import json

from src.evaluator import evaluate_batch, render_eval_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run weighted rubric evaluation on an LLM batch.")
    sub = parser.add_subparsers(dest="command", required=True)
    ev = sub.add_parser("evaluate", help="Score a JSON batch and print summary.")
    ev.add_argument("--input", required=True)
    ev.add_argument("--format", choices=["json", "md"], default="json")
    args = parser.parse_args(argv)

    with open(args.input, "r", encoding="utf-8") as f:
        cases = json.load(f)
    summary = evaluate_batch(cases)
    if args.format == "md":
        print(render_eval_markdown(summary))
    else:
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
