# API and Route Reference

Base URL for local development: http://127.0.0.1:5050.

## Routes

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | / | Render interactive analytics overview | 200 HTML |
| GET | /api/analytics | Return aggregate dashboard analytics | 200 JSON |
| GET | /api/explainability | Return global TreeSHAP feature importance | 200 JSON or 503 |
| GET | /api/explanations/id | Return one saved assessment's local TreeSHAP values | 200 JSON, 404 or 503 |
| GET | /predict | Render customer assessment form | 200 HTML |
| POST | /predict | Validate, score, persist and redirect to result | 302 redirect |
| GET | /predictions | Render paginated saved history | 200 HTML |
| GET | /predictions/id | Render one saved assessment | 200 HTML or 404 |
| GET | /health | Return database and model readiness | 200 ready or 503 degraded |

## GET /api/analytics

Returns aggregate-only data for the interactive dashboard:

- \`assessments.summary\`: number of saved assessments, predicted churn/stay
  counts, and mean predicted churn probability.
- \`assessments.outcomes\`: predicted churn versus predicted stay counts.
- \`assessments.risk_distribution\`: counts in Low, Medium and High presentation bands.
- \`assessments.trend\`: monthly saved assessment and predicted-churn counts.
- \`cohort.summary\`: aggregate IBM Telco cohort counts and churn rate.
- \`cohort.segments\`: churn rate and cohort size by contract, tenure band,
  payment method and internet service.
- \`model\`: selected algorithm, scikit-learn version and held-out test metrics
  from the locally generated model metadata file.

The endpoint does not return customer names, email addresses, raw customer
rows, or per-customer model inputs. The dashboard refresh button re-requests
the endpoint. Trend and segment controls update charts client-side.

If the local CSV is missing, \`cohort.available\` is false and the dashboard
explains how to restore the dataset. If model metadata is absent, performance
cards show an unavailable state instead of placeholder scores.


## GET /api/explainability

Computes global TreeSHAP feature importance over a deterministic sample of up
to 250 historical cohort rows. Returns original input feature names ranked by
mean absolute grouped contribution, in churn-probability percentage points.
The response contains no customer-level rows. If the model, SHAP dependency, or
local reference CSV is unavailable, the endpoint returns HTTP 503 with an
availability reason.

## GET /api/explanations/id

Returns a local TreeSHAP explanation for the saved assessment with the given ID.
The response includes:
- reference baseline churn probability;
- stored/model churn probability and reconstructed probability;
- grouped contributions for the original 19 input fields;
- each field's saved value, direction and contribution in percentage points;
- an additivity difference as a diagnostic.

The local explanation endpoint does not return customer name or contact email.
A missing assessment returns HTTP 404. If SHAP cannot initialize or compute a
valid explanation, the endpoint returns HTTP 503. The implementation uses
probability-scale interventional TreeSHAP and groups one-hot encoded values
back to their original source field.

Positive contributions push the estimate toward churn; negative contributions
push it away. These values are model attributions, not causal effects.

## POST /predict

The form requires a customer reference and all 19 input features:

gender, SeniorCitizen, Partner, Dependents, tenure, PhoneService, MultipleLines,
InternetService, OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport,
StreamingTV, StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
MonthlyCharges, TotalCharges.

The accepted categorical values are defined in feature_schema.py. Customer
reference is required (maximum 100 characters); contact email is optional
(maximum 254 characters).

Validation checks:
- tenure is a whole number from 0 through 72 months;
- SeniorCitizen is either 0 or 1;
- monthly and total charges are finite, non-negative numbers;
- all categorical inputs match an allowed value;
- the customer reference is present.

Validation errors return HTTP 400 without scoring or saving. If the trusted local
model is absent or cannot be loaded, the valid form returns HTTP 503. Successful
scoring stores the assessment and redirects to its detail page.

## GET /health

Ready response when the database and model are available:

~~~json
{
  "status": "ok",
  "model_loaded": true,
  "database": "connected"
}
~~~

If either the database or model is unavailable, the endpoint returns HTTP 503
with status degraded and the corresponding readiness field.

## Security and scope

- State-changing form submissions use Flask-WTF CSRF protection.
- Request bodies are size-limited and responses include basic security headers.
- The analytics API returns aggregate values only and does not expose saved
  customer PII or raw training-dataset rows.
- This is not a versioned public REST API.
- Authentication and authorization are not implemented.
- Do not expose the Flask development server publicly.
