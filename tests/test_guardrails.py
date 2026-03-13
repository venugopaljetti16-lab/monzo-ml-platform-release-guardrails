import unittest

from src.guardrails import (
    evaluate_release_candidate,
    render_markdown_report,
    summarize_decisions,
)


class GuardrailTests(unittest.TestCase):
    def test_manual_review_when_deployment_is_blocked(self):
        candidate = {
            "feature_freshness_minutes": 9,
            "serving_error_rate": 0.003,
            "deployment_blocked": True,
            "canary_passed": True,
            "rollback_ready": True,
        }

        result = evaluate_release_candidate(candidate, dry_run=False)

        self.assertEqual(result["decision"], "manual_review")
        self.assertIn("deployment", " ".join(result["reasons"]).lower())

    def test_retry_when_canary_fails_but_rollback_is_ready(self):
        candidate = {
            "feature_freshness_minutes": 18,
            "serving_error_rate": 0.009,
            "deployment_blocked": False,
            "canary_passed": False,
            "rollback_ready": True,
        }

        result = evaluate_release_candidate(candidate, dry_run=True)

        self.assertEqual(result["decision"], "retry")
        self.assertTrue(result["dry_run"])
        self.assertIn("canary", " ".join(result["reasons"]).lower())

    def test_summary_counts_release_outcomes(self):
        rows = [
            {"decision": "ship"},
            {"decision": "retry"},
            {"decision": "manual_review"},
            {"decision": "ship"},
        ]

        self.assertEqual(
            summarize_decisions(rows),
            {"ship": 2, "retry": 1, "manual_review": 1},
        )

    def test_markdown_report_includes_decision_and_metrics(self):
        result = {
            "decision": "ship",
            "dry_run": True,
            "reasons": ["ML platform release guardrails passed."],
            "metrics": {
                "feature_freshness_minutes": 10,
                "serving_error_rate": 0.002,
                "rollback_ready": True,
            },
        }

        report = render_markdown_report("monzo-ml-platform", result)

        self.assertIn("# Monzo ML Platform Report: monzo-ml-platform", report)
        self.assertIn("`ship`", report)
        self.assertIn("serving_error_rate", report)
        self.assertIn("ML platform release guardrails passed.", report)


if __name__ == "__main__":
    unittest.main()
