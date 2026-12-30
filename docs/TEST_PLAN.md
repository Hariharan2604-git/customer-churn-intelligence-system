# Test Plan

## Automated checks

```bash
python -m compileall -q app.py feature_schema.py explainability.py scripts tests
ruff check app.py feature_schema.py explainability.py scripts tests
python -m pytest -q
```

GitHub Actions runs compilation, Ruff, and pytest on pushes and pull requests to `main`. CodeQL analyzes tracked Python source.

## Automated coverage

### Application and persistence
- Dashboard, assessment form, history, and batch upload pages render.
- Health status reflects model and database readiness.
- Valid single-customer submissions are scored and persisted.
- Missing customer reference, invalid tenure, and unknown categories are rejected.
- A missing local model returns HTTP 503 instead of a fabricated prediction.
- Individual result details render and unknown IDs return 404.

### Analytics and explainability
- Analytics API aggregates saved prediction records.
- Historical cohort analytics return aggregate-only segment values.
- Model metadata is read from the local training output.
- Local explanation API omits customer name and contact email.
- Global explanation API returns ranked grouped feature importance.
- Real TreeSHAP tests verify probability reconstruction/additivity.
- Multi-row TreeSHAP tests verify chunked explanations and original-feature grouping.

### Batch prediction
- Template route contains the complete required feature schema.
- Batch upload validates headers and row content before inference.
- Valid batch results are scored, explained, persisted, and rendered.
- Batch export includes predictions and top SHAP drivers.
- Invalid rows and missing required columns reject the whole batch without partial persistence.
- Batch processing does not create individual Prediction history records.

## Manual smoke-test matrix

| Area | Scenario | Expected outcome |
|---|---|---|
| Model loading | Train a local artifact with pinned dependencies | Model becomes available |
| Health | Request `GET /health` | Ready response when model and database are available |
| Dashboard | Request `GET /` | Historical and local analytics render distinctly |
| Single assessment | Submit a complete fictional customer | Class, probability, band, and prompts render |
| Local SHAP | Open a saved prediction | Baseline and feature attributions render |
| Global SHAP | Request `GET /api/explainability` | Ranked grouped feature importance is returned |
| Batch template | Request `GET /batch/template` | Synthetic CSV downloads |
| Batch validation | Upload a missing column or invalid row | HTTP 400; no batch is saved |
| Batch scoring | Upload a valid synthetic CSV | Each row receives prediction and SHAP output |
| Batch export | Download a saved batch | Spreadsheet-ready CSV downloads |
| History isolation | Compare history before and after batch upload | Individual Prediction records remain unchanged |

## Data policy

Use synthetic or anonymized examples only. Do not place real customer names,
emails, customer records, database exports, or model binaries in fixtures,
screenshots, issues, or commits. Historical cohort KPIs are static reference
values and are not changed by local assessment or batch records.
