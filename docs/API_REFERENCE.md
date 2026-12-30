# API and Route Reference

Base URL for local development: http://127.0.0.1:5050.

## Routes

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | / | Render analytics overview | 200 HTML |
| GET | /predict | Render customer assessment form | 200 HTML |
| POST | /predict | Validate, score, persist and redirect to result | 302 redirect |
| GET | /predictions | Render paginated saved history | 200 HTML |
| GET | /predictions/id | Render one saved assessment | 200 HTML or 404 |
| GET | /health | Return database and model readiness | 200 ready or 503 degraded |

## POST /predict

The form requires a customer reference and all 19 input features:

gender, SeniorCitizen, Partner, Dependents, tenure, PhoneService, MultipleLines,
InternetService, OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport,
StreamingTV, StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
MonthlyCharges, TotalCharges.

The accepted categorical values are defined in the Data Dictionary and
feature_schema.py. Customer reference is required (maximum 100 characters);
contact email is optional (maximum 254 characters).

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
- This is not a versioned public REST API.
- Authentication and authorization are not implemented.
- Do not expose the Flask development server publicly.
