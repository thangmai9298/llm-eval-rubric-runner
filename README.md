# LLM Evaluation & Side-by-Side Rubric Runner

Lightweight Python evaluation harness for scoring **multi-turn AI conversations and side-by-side Model A vs Model B comparisons** across weighted rubrics (**factuality, helpfulness, clarity, tone**), flagging unsupported/hallucinated claims, and exporting Markdown & JSON evaluation summaries.

## Capabilities
- **Weighted Rubric Scorer:** Normalizes multi-dimension ratings (`1..5`) against configurable dimension weights.
- **Hallucination / Unsupported-Claim Flagger:** Detects fabricated citations or ungrounded numeric claims against provided source context.
- **Side-by-Side Aggregator:** Tallies Model A vs Model B win rates, ties, and dimension averages across evaluation batches.
- **Zero External Dependencies:** Runs cleanly on Python 3 standard library.

## Quickstart & Testing

```bash
python3 -m unittest discover -s tests -v
python3 -m src.cli evaluate --input examples/sample_eval_batch.json
```
