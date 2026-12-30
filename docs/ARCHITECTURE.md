# Architecture

## Runtime request flow

1. A user opens the dashboard or customer assessment form in a browser.
2. Flask validates required customer metadata and all 19 feature values.
3. The application creates a pandas DataFrame in the feature order defined by feature_schema.py.
4. The locally trained scikit-learn Pipeline performs imputation, scaling and categorical encoding, then the selected classifier estimates churn class and probability.
5. The application maps probability to a presentation band (Low below 40%, Medium 40% to below 70%, High 70% or above), creates rule-based review prompts, and stores the assessment using SQLAlchemy.
6. Dashboard counters and prediction history query the local database.
7. A CSV batch is fully validated, scored in one model call and explained in bounded TreeSHAP chunks before the separate BatchRun record is committed. Batch reports remain distinct from single-customer Prediction history.

## Components

- app.py: Flask application factory, routes, validation, inference, persistence, analytics and explanation endpoints.
- explainability.py: probability-scale TreeSHAP service that groups transformed contributions back to the original 19 input fields and supports bounded batch explanations.
- feature_schema.py: one canonical ordered feature list and accepted categorical values.
- scripts/train_model.py: reproducible multi-classifier model-selection training script.
- model/best_customer_churn_model.pkl: generated locally; deliberately not committed.
- model/model_metadata.json: selected algorithm, library versions, feature order, validation scores and test metrics.
- templates/: dashboard, input form, result and history pages.
- static/: responsive styles and minimal browser interaction.
- tests/test_app.py: route, validation, analytics API, explanation API and persistence tests.
- tests/test_explainability.py: real TreeSHAP additivity, global-importance and multi-row explanation tests.

## Model and data lifecycle

The raw IBM Telco Customer Churn CSV is obtained separately and is not committed.
The training script makes a stratified 60/20/20 train/validation/test split with
random state 42. Six candidate classifiers are compared only on the validation
partition by ROC-AUC. The selected pipeline is then refitted on the combined
training and validation data and evaluated once on the untouched test partition.
Imputation, scaling and encoding are fitted inside each pipeline. SHAP explains the
classifier in probability space after the fitted preprocessor; one-hot
contributions are grouped to their source input field. A deterministic local
cohort sample forms the interventional reference population.

The generated joblib artifact must be loaded with the pinned scikit-learn 1.8.0
and joblib 1.5.3 versions. Never load model artifacts from untrusted sources:
joblib/pickle deserialization can execute code.

## Design constraints

- Feature names, values and order must match the training pipeline.
- The local SQLite database is the default; MySQL is optional via DATABASE_URL. BatchRun is a separate table created by SQLAlchemy create_all, so existing Prediction rows are not altered.
- If the model artifact is absent, dashboard and history remain usable but model
  scoring is disabled and readiness returns HTTP 503.
- SHAP attributions are model explanations, not causal effects or intervention guarantees.
- The local/global explanation endpoints return attribution aggregates, not customer PII or raw cohort rows.
- This is a local educational prototype, not a production customer decision system.
