"""Unit tests for weighted LLM rubric evaluator."""
import unittest

from src.evaluator import evaluate_batch, flag_ungrounded_numbers, render_eval_markdown, score_rubric


class TestEvaluator(unittest.TestCase):
    def test_weighted_rubric_score_and_bounds(self) -> None:
        score = score_rubric({"factuality": 5, "helpfulness": 4, "clarity": 4, "tone": 5})
        self.assertEqual(score, 4.5)
        with self.assertRaises(ValueError):
            score_rubric({"factuality": 6, "helpfulness": 4, "clarity": 4, "tone": 5})

    def test_flag_ungrounded_numbers(self) -> None:
        flags = flag_ungrounded_numbers("Retry 10 times after 429.", ["429", "3 attempts"])
        self.assertEqual(flags, ["10"])

    def test_evaluate_batch_and_markdown_output(self) -> None:
        cases = [{
            "case_id": "c1",
            "allowed_facts": ["429", "3"],
            "model_a": {
                "response": "Retry up to 3 times on 429.",
                "ratings": {"factuality": 5, "helpfulness": 5, "clarity": 5, "tone": 5},
            },
            "model_b": {
                "response": "Retry 99 times.",
                "ratings": {"factuality": 2, "helpfulness": 3, "clarity": 3, "tone": 4},
            },
        }]
        summary = evaluate_batch(cases)
        self.assertEqual(summary["model_a_wins"], 1)
        self.assertEqual(summary["cases"][0]["ungrounded_numbers_a"], [])
        self.assertEqual(summary["cases"][0]["ungrounded_numbers_b"], ["99"])
        md = render_eval_markdown(summary)
        self.assertIn("Model A Wins:** 1", md)


if __name__ == "__main__":
    unittest.main()
