# API and Route Reference

ChurnIQ currently exposes browser-oriented Flask routes plus a JSON health endpoint.

Base URL for local development: `http://127.0.0.1:5050`.

## Routes

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | `/` | Render analytics overview | `200 HTML` |
| GET | `/predict` | Render customer assessment form | `200 HTML` |
| POST | `/predict` | Validate input, predict, persist assessment, render result | `200 HTML` |
| GET | `/predictions` | Render paginated saved history | `200 HTML` |
| GET | `/predictions/<prediction_id>` | Render one saved assessment | `200 HTML` or `404` |
| GET | `/health` | Return service/model health metadata | `200 JSON` |

## POST /predict

The form expects the customer reference plus all 19 features used by the training pipeline.

### Customer metadata

| Field | Required | Notes |
|---|---|---|
| `customer_name` | Yes | Display/reference name; maximum length is controlled by the database model |
| `contact_email` | No | Optional contact field |

### Model input fields

- `gender`
- `SeniorCitizen`
- `Partner`
- `Dependents`
- `tenure`
- `PhoneService`
- `MultipleLines`
- `InternetService`
- `OnlineSecurity`
- `OnlineBackup`
- `DeviceProtection`
- `TechSupport`
- `StreamingTV`
- `StreamingMovies`
- `Contract`
- `PaperlessBilling`
- `PaymentMethod`
- `MonthlyCharges`
- `TotalCharges`

Allowed categorical values should match the choices in the application form and the values used during model training. See [Data Dictionary](DATA_DICTIONARY.md).

### Validation

The backend requires every model feature. It also checks that:

- tenure is an integer from 0 through 72 months;
- monthly and total charges are non-negative numbers;
- SeniorCitizen is either 0 or 1;
- a customer reference is provided.

On successful scoring, the assessment is committed to the configured SQL database and the result page is rendered. Validation errors are returned to the form with HTTP 400. An unavailable model results in HTTP 503.

## GET /health

Example response:

```json
{
  "status": "ok",
  "model_loaded": true,
  "database": "connected"
}
```

Use this endpoint as a local smoke check. The current implementation reports database status based on application configuration/initialization; it is not a comprehensive database readiness probe or production monitoring endpoint.

## Notes

- This is not a versioned public REST API.
- The prediction form uses standard HTML form submission.
- No authentication or authorization layer is currently included.
- Do not expose the development server publicly.
