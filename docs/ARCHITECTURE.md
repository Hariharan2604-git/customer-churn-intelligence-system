# Architecture

## Runtime request flow

1. A user opens the dashboard or customer assessment form in a browser.
2. Flask validates required customer metadata and all 19 feature values.
3. The application creates a pandas DataFrame in the feature order defined by feature_schema.py.
4. The locally trained scikit-learn Pipeline performs imputation, scaling and categorical encoding, then the Decision Tree estimates churn class and probability.
5. The application maps probability to a presentation band (Low below 40%, Medium 40% to below 70%, High 70% or above), creates rule-based review prompts, and stores the assessment using SQLAlchemy.
6. Dashboard counters and prediction history query the local database.

## Components

- app.py: Flask application factory, routes, validation, inference, persistence and retention prompts.
- feature_schema.py: one canonical ordered feature list and accepted categorical values.
- scripts/train_model.py: reproducible preprocessing-plus-Decision-Tree training script.
- model/best_customer_churn_model.pkl: generated locally; deliberately not committed.
- model/model_metadata.json: generated model version, feature order and holdout metrics.
- templates/: dashboard, input form, result and history pages.
- static/: responsive styles and minimal browser interaction.
- tests/test_app.py: route, validation, model availability and persistence tests.

## Model and data lifecycle

The raw IBM Telco Customer Churn CSV is obtained separately and is not committed.
The training script uses a stratified 80/20 split with random state 42 and writes a
joblib artifact. The saved model must be loaded with the pinned scikit-learn 1.6.1.
Never load a model artifact from an untrusted source: joblib/pickle deserialization
can execute code.

## Design constraints

- Feature names, values and order must match the training pipeline.
- The local SQLite database is the default; MySQL is optional via DATABASE_URL.
- If the model artifact is absent, dashboard and history remain usable but model
  scoring is disabled and readiness returns HTTP 503.
- This is a local educational prototype, not a production customer decision system.
