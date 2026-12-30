# ChurnIQ Architecture

## Runtime request flow

### Single-customer assessment

1. The browser submits a form to Flask.
2. Flask validates the customer reference and all 19 values defined by `feature_schema.py`.
3. The application builds a pandas DataFrame in canonical feature order.
4. The saved scikit-learn Pipeline performs preprocessing and classification.
5. The application extracts churn-positive probability, maps it to a presentation band, and creates review prompts.
6. SQLAlchemy persists a `Prediction` record.
7. The result page requests a probability-scale TreeSHAP explanation for the saved inputs.

### Batch assessment

1. Flask accepts a UTF-8 CSV upload (maximum 4 MB and 500 rows).
2. The CSV parser checks exact required headers and validates every row.
3. Any validation error rejects the complete file before inference.
4. The model scores the ordered feature frame.
5. TreeSHAP computes row explanations in bounded chunks.
6. The application assembles customer-level outputs and commits one `BatchRun` record.
7. The batch page presents outcomes and top SHAP drivers; the export route builds a spreadsheet-ready CSV.

Batch records remain separate from the individual `Prediction` table. The batch flow does not write one Prediction row per uploaded customer.

## Components

- `app.py`: Flask factory, routes, configuration, validation, scoring, analytics, batch processing, and persistence.
- `feature_schema.py`: canonical ordered 19-feature schema, field labels, and accepted categories.
- `scripts/train_model.py`: reproducible train/validation/test split, six-model comparison, final refit, holdout metrics, and metadata.
- `explainability.py`: probability-scale TreeSHAP, transformed-to-original feature grouping, and bounded multi-row explanation.
- `templates/`: dashboard, assessment, result, history, and batch pages.
- `static/`: styles and browser-side dashboard/SHAP interactions.
- `tests/`: application, validation, persistence, batch, API, and TreeSHAP integration tests.

## Data lifecycle

The raw IBM Telco CSV is obtained separately. The training script excludes the identifier from model inputs, separates the `Churn` target, and fits preprocessing inside each candidate pipeline. It compares six classifiers using validation ROC-AUC, refits the winner on development data, and evaluates on the untouched test partition.

The generated model and metadata are local-only artifacts. The app uses a deterministic cohort sample for SHAP reference data. The explanation service groups one-hot contributions back to the original model inputs.

## Persistence

- `Prediction`: individual form-based assessment, probability, band, prompts, and 19 input values.
- `BatchRun`: batch source filename, aggregate outcome/risk counts, and row-level predictions/SHAP drivers.

SQLite is the default database. MySQL is optional through `DATABASE_URL`. SQLAlchemy creates missing tables; this prototype does not include a schema migration framework.

## Design and safety constraints

- Feature names, types, accepted values, and order must match the trained pipeline.
- Dashboard cohort statistics and local assessment counts are separate populations.
- Analytics endpoints return aggregates; individual explanation responses omit customer name and contact email.
- Batch results and exports are intended for local use; authentication and per-user ownership checks are not implemented.
- Risk bands are presentation thresholds, not validated intervention policies.
- SHAP attributions are model explanations, not causal effects.
- This is an educational prototype, not a production customer decision system.
