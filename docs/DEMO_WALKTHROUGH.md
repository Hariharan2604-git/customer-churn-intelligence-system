# ChurnIQ Demo Walkthrough

This walkthrough is designed for a portfolio review or technical demonstration. Use fictional or anonymized customer data only.

## 1. Start the application

Follow the [Development Guide](DEVELOPMENT_GUIDE.md). Confirm that the local model is trained and available before demonstrating predictions, SHAP, or batch scoring.

Open `http://127.0.0.1:5050`.

## 2. Analytics overview

Show the dashboard and identify the separate data sources:

- Historical IBM Telco cohort: 7,043 rows, 1,869 churned, 5,174 retained, and 26.54% churn rate.
- Local assessment database: counts and trends from individually saved app assessments.
- Model metrics: values from locally generated `model/model_metadata.json`.
- Global SHAP: mean absolute contributions over a deterministic historical-cohort sample.

Clarify that historical training labels are not live customer outcomes.

## 3. Single-customer assessment

Open **New assessment** and enter a fictional profile. The application validates the customer reference and all 19 required model features before scoring.

Show the result page: predicted class, estimated probability, presentation risk band, human-review prompts, and submitted feature snapshot. Do not pre-state an expected score; outputs depend on the local trained model.

## 4. Individual SHAP explanation

Show the reference baseline, positive contributions that move the estimate toward churn, negative contributions that move it away, and the reconstructed probability/additivity diagnostic.

TreeSHAP attributes the fitted model's estimate. It does not prove causation or identify a customer's actual reason for leaving.

## 5. CSV batch prediction

Open **Batch prediction** from the navigation or visit `/batch`.

1. Download the template from `/batch/template`.
2. Keep the synthetic example row or add a few fictional profiles.
3. Upload the UTF-8 CSV.
4. Review the batch summary, churn/stay counts, risk distribution, and each customer's top three SHAP drivers.
5. Download the CSV report.

The batch accepts up to 500 rows and 4 MB. All rows are validated before inference; one invalid row rejects the entire upload. Completed runs are stored separately from single-customer prediction history.

## 6. Close with responsible use

Predictions are estimates, risk bands are display thresholds, and SHAP attributions are not causal explanations. Do not use the prototype for automatic customer contact or commercial decisions. Authentication and role-based authorization are not implemented.
