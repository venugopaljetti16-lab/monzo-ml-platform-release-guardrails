# Monzo ML Platform Release Guardrails

Small Python POC for ML platform release checks aligned to Monzo's Platform Engineer, Machine Learning role.

## Scope

- classify platform release candidates as `ship`, `retry`, or `manual_review`
- catch model-serving, feature-store, and deployment readiness issues before rollout
- support dry-run execution and stakeholder-readable markdown summaries

## Test

```bash
$env:PYTHONPATH='.'
python -m pytest --cov=src --cov-report=term-missing -q
```
