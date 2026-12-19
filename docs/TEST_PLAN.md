# Test Plan

## Automated checks

Run the following from the repository root:

```bash
python -m compileall -q app.py tests
pytest -q
```

The CI workflow should run the same checks on pushes and pull requests.

## Smoke test matrix

| Area | Scenario | Expected outcome |
|---|---|---|
| Model loading | Start app with scikit-learn 1.6.1 and the bundled pipeline | Model status is ready |
| Health | Request `GET /health` | HTTP 200 JSON with `model_loaded: true` |
| Dashboard | Request `GET /` | Overview renders with training cohort KPIs |
| Prediction form | Request `GET /predict` | Customer assessment form renders |
| Validation | Submit an empty customer reference | Form returns a validation message |
| Validation | Submit invalid numeric values | Request is rejected without persisting a record |
| Prediction | Submit a complete synthetic customer profile | Result page shows class, probability, risk band, recommendations |
| Persistence | Open `GET /predictions` after successful scoring | New assessment appears in history |
| Detail | Open a saved prediction ID | Stored assessment details render |

## Manual browser checks

- Confirm the dashboard is readable at desktop and mobile widths.
- Confirm the prediction form labels and dropdowns match the model schema.
- Submit a fictional customer profile.
- Confirm the result page displays the predicted class and probability.
- Confirm the record appears in prediction history.
- Confirm that the historical dataset KPIs do not change when a new assessment is saved.

## Test data policy

Use synthetic or anonymized examples only. Never place real names, email addresses, or other customer identifiers in screenshots, logs, fixtures, or commits.

## Model compatibility

The bundled serialized pipeline was produced with scikit-learn 1.6.1. Automated tests should use the pinned version rather than an arbitrary newer version.
