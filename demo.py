from src.guardrails import evaluate_release_candidate, render_markdown_report


if __name__ == "__main__":
    candidate = {
        "feature_freshness_minutes": 12,
        "serving_error_rate": 0.004,
        "deployment_blocked": False,
        "canary_passed": True,
        "rollback_ready": True,
    }
    result = evaluate_release_candidate(candidate, dry_run=True)
    print(render_markdown_report("monzo-ml-platform", result))
