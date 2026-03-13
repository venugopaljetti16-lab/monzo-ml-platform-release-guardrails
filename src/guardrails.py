def evaluate_release_candidate(candidate, dry_run=False):
    reasons = []

    if candidate.get("deployment_blocked"):
        reasons.append("Deployment is blocked pending platform review.")

    if candidate.get("feature_freshness_minutes", 0) > 30:
        reasons.append("Feature freshness threshold exceeded for rollout.")

    if candidate.get("serving_error_rate", 0) >= 0.01:
        reasons.append("Serving error rate exceeded the release threshold.")

    if not candidate.get("canary_passed", True):
        reasons.append("Canary checks failed during release validation.")

    if candidate.get("deployment_blocked") or candidate.get("serving_error_rate", 0) >= 0.01:
        decision = "manual_review"
    elif reasons and candidate.get("rollback_ready", False):
        decision = "retry"
    elif reasons:
        decision = "manual_review"
    else:
        decision = "ship"
        reasons.append("ML platform release guardrails passed.")

    return {
        "decision": decision,
        "dry_run": dry_run,
        "reasons": reasons,
        "metrics": {
            "feature_freshness_minutes": candidate.get("feature_freshness_minutes", 0),
            "serving_error_rate": candidate.get("serving_error_rate", 0),
            "rollback_ready": candidate.get("rollback_ready", False),
        },
    }


def summarize_decisions(rows):
    summary = {"ship": 0, "retry": 0, "manual_review": 0}
    for row in rows:
        decision = row.get("decision")
        if decision in summary:
            summary[decision] += 1
    return summary


def render_markdown_report(pipeline_name, result):
    lines = [
        f"# Monzo ML Platform Report: {pipeline_name}",
        "",
        f"- Decision: `{result['decision']}`",
        f"- Dry run: `{result['dry_run']}`",
        "- Metrics:",
    ]
    for key, value in result.get("metrics", {}).items():
        lines.append(f"  - {key}: `{value}`")
    lines.append("- Reasons:")
    for reason in result["reasons"]:
        lines.append(f"  - {reason}")
    return "\n".join(lines)
