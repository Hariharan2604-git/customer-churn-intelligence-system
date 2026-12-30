# API and Route Reference

Base URL for local development: `http://127.0.0.1:5050`. Route placeholders in braces represent integer IDs.

## Routes

| Method | Path | Purpose | Responses |
|---|---|---|---|
| GET | `/` | Render analytics overview | 200 HTML |
| GET | `/api/analytics` | Aggregate dashboard analytics | 200 JSON |
| GET | `/api/explainability` | Global TreeSHAP feature importance | 200 JSON or 503 |
| GET | `/api/explanations/{prediction_id}` | Local TreeSHAP explanation | 200 JSON, 404, or 503 |
| GET | `/batch` | Render batch upload page | 200 HTML |
| POST | `/batch` | Validate, score, explain, and save batch | 302, 400, 503, or 500 |
| GET | `/batch/template` | Download synthetic CSV template | 200 CSV |
| GET | `/batch/{batch_id}` | View saved batch results | 200 HTML or 404 |
| GET | `/batch/{batch_id}/download` | Download batch results CSV | 200 CSV or 404 |
| GET | `/predict` | Render single-customer form | 200 HTML |
| POST | `/predict` | Validate, score, and save assessment | 302, 400, or 503 |
| GET | `/predictions` | Paginated assessment history | 200 HTML |
| GET | `/predictions/{prediction_id}` | Individual assessment result | 200 HTML or 404 |
| GET | `/health` | Database/model readiness | 200 or 503 JSON |

## GET /api/analytics

Returns aggregate-only dashboard data: saved assessment counts, churn/stay outcomes, presentation risk-band counts, monthly activity, IBM Telco cohort totals and segment rates, and model metadata.

The endpoint does not return customer names, contact emails, raw customer rows, or per-customer model inputs.

## CSV batch prediction

### GET /batch/template

Downloads a one-row synthetic CSV template. Required headers are the exact 19 fields from `feature_schema.py`. Optional columns are `customer_name`, `customerID`, `customer_id`, and `contact_email`. The IBM `Churn` target column is ignored if supplied.

### POST /batch

Accepts multipart form data with a `file` field. The file must be a UTF-8 CSV no larger than 4 MB and contain at most 500 customer rows.

Processing stages: parse and validate headers; validate every row; reject the entire file if any row is invalid; score the feature frame; compute probability-scale TreeSHAP explanations in bounded chunks; and persist the completed run in the separate `batch_runs` table.

A missing model or SHAP reference data returns HTTP 503. A database persistence failure returns HTTP 500. Batch scoring does not create individual `Prediction` rows.

### GET /batch/{batch_id}

Renders the batch summary and customer-level results: outcome, probability, presentation risk band, and top three SHAP drivers.

### GET /batch/{batch_id}/download

Exports a spreadsheet-ready CSV containing customer reference, optional contact email, predicted outcome, probability, risk band, the 19 input features, SHAP baseline/additivity diagnostic, and the top three feature contributions. Formula-like text values are escaped.

## GET /api/explainability

Computes global TreeSHAP importance over a deterministic sample of up to 250 historical cohort rows. Returns original input feature names ranked by mean absolute grouped contribution in churn-probability percentage points. It does not return customer-level rows.

## GET /api/explanations/{prediction_id}

Returns one saved assessment's local TreeSHAP explanation: reference baseline probability, predicted and reconstructed probability, grouped contributions for the original 19 input fields, submitted feature values, contribution direction, and additivity difference.

The response omits customer name and contact email. A missing prediction returns HTTP 404. If SHAP cannot initialize or produce a valid explanation, the endpoint returns HTTP 503.

Positive contributions push the estimate toward churn; negative contributions push it away. These values are model attributions, not causal effects.

## POST /predict

The form requires a customer reference and all 19 input features. Accepted field names and categories are defined in `feature_schema.py`. Customer reference is required (maximum 100 characters); contact email is optional (maximum 254 characters).

Validation errors return HTTP 400 without scoring or saving. If the trusted local model is absent or cannot be loaded, a valid submission returns HTTP 503. Successful scoring stores the assessment and redirects to its result page.

## GET /health

When database and model are available, the endpoint returns status `ok`, `model_loaded: true`, and database `connected`. If either is unavailable, it returns HTTP 503 and status `degraded`.

## Security and scope

- State-changing forms use Flask-WTF CSRF protection.
- Request bodies are limited to 4 MB; batch uploads are limited to 500 rows.
- Analytics and explanation APIs omit customer names/contact emails; batch export includes optional contact email if present in the source CSV.
- Authentication and authorization are not implemented. Batch pages and downloads are for local development only.
- This is not a versioned public REST API. Do not expose the Flask development server publicly.
