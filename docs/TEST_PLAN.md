# Test Plan

## Automated checks

Install the development requirements and run:

~~~bash
python -m compileall -q app.py feature_schema.py scripts tests
ruff check app.py feature_schema.py scripts tests
pytest -q
~~~

GitHub Actions runs these checks on pushes and pull requests.

## Automated coverage

- Dashboard, assessment form and prediction history routes render.
- Health status reflects database and model readiness.
- A deterministic test model verifies the full prediction and persistence flow.
- Missing customer reference, invalid tenure and unknown categories are rejected.
- A missing local model returns HTTP 503 rather than a fabricated prediction.
- Individual assessment details render and unknown IDs return 404.

## Manual smoke-test matrix

| Area | Scenario | Expected outcome |
|---|---|---|
| Model loading | Train a local artifact using scikit-learn 1.6.1 | Model becomes available |
| Health | Request GET /health | 200 with model_loaded true when database and model are ready |
| Dashboard | Request GET / | Overview renders historical cohort KPIs |
| Prediction form | Request GET /predict | Form renders all 19 features |
| Validation | Submit invalid numeric or category value | HTTP 400; no record stored |
| Prediction | Submit complete synthetic customer profile with model present | Class, probability, band and prompts render |
| Persistence | Open GET /predictions after scoring | New assessment appears in history |
| Detail | Open a saved prediction ID | Stored assessment details render |

## Data policy

Use synthetic or anonymized examples only. Do not place real customer names,
emails, or customer records in fixtures, screenshots or commits. Historical
training-cohort KPIs are static reference values and are not changed by local
assessment records.
