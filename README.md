# ChurnIQ — Customer Churn Intelligence System

<p align="center"><strong>End-to-end customer churn prediction, risk assessment, and retention analytics.</strong></p>

ChurnIQ is an educational customer-retention prototype built with Flask, pandas,
scikit-learn, and SQLAlchemy. It provides an analytics dashboard, a 19-feature
customer assessment form, prediction history, and human-review prompts.

> **Model availability:** application source and a reproducible model-selection
> training script are included. The raw dataset and generated joblib model are
> intentionally not stored in Git. Obtain the dataset and train the local model
> before making predictions. Dashboard and history pages work without the model;
> the app does not fabricate predictions.

## Features

- Interactive analytics dashboard backed by saved assessment records and the local IBM CSV.
- Churn-versus-stay, risk distribution, monthly activity, and cohort segmentation charts.
- Refreshable dashboard data and interactive trend-window and segment controls.
- Model performance cards populated from the training metadata JSON.
- Local and global SHAP explanations for individual predictions and cohort-level feature drivers.
- CSV batch prediction for up to 500 customer rows, with per-customer TreeSHAP explanations.
- Persisted batch summaries and downloadable prediction/explanation CSV reports.
- Validated 19-feature customer assessment form.
- Local scikit-learn pipeline inference with estimated probability and risk band.
- Rule-based retention prompts for human review.
- SQLite by default, optional MySQL.
- Paginated prediction history and detail pages.
- Database/model readiness endpoint.
- CSRF protection, request-size limit, basic security headers and HTTP-only cookies.
- GitHub Actions tests and CodeQL analysis.

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask 3.1.2 |
| Model | pandas 2.2.3, NumPy 2.3.5, scikit-learn 1.8.0, joblib 1.5.3, SHAP 0.50.0 |
| Database | Flask-SQLAlchemy, SQLite or MySQL |
| Frontend | HTML5, CSS3, JavaScript |
| Quality | pytest, Ruff, GitHub Actions, CodeQL |

## Quick start

~~~bash
git clone https://github.com/Hariharan2604-git/customer-churn-intelligence-system.git
cd customer-churn-intelligence-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
PORT=5050 python app.py
~~~

Open http://127.0.0.1:5050. On Windows PowerShell, activate with
.venv\Scripts\Activate.ps1 and set environment variables with $env:NAME="value".

SQLite is created under Flask's instance directory. Set DATABASE_URL for MySQL,
for example mysql+pymysql://user:password@host/database.

## Train the model

1. Obtain the IBM Telco Customer Churn dataset from
   https://www.kaggle.com/datasets/blastchar/telco-customer-churn and review its terms.
2. Place WA_Fn-UseC_-Telco-Customer-Churn.csv in the data directory.
3. Run the module command from the repository root:

~~~bash
python -m scripts.train_model
~~~

The training script validates the required columns, converts TotalCharges to
numeric, compares six classifiers on a validation split, selects the best model
by validation ROC-AUC, refits it on the combined development data, and evaluates
it once on a separate test holdout. Preprocessing remains inside each fitted
scikit-learn Pipeline to prevent imputation/scaling/encoding leakage.

The script writes:
- model/best_customer_churn_model.pkl
- model/model_metadata.json

Generated files are ignored by Git. The model artifact must be loaded with the
pinned scikit-learn and joblib versions in requirements.txt. Only load model
files created locally from trusted data and code: joblib/pickle deserialization
can execute code.

## CSV batch prediction

Open **Batch prediction** in the navigation or visit \`/batch\`. Download the
provided template from \`/batch/template\`, fill one customer per row, then
upload the CSV. The batch limit is 500 rows and 4 MB per request.

Required headers are the exact 19 feature names from feature_schema.py:
\`gender\`, \`SeniorCitizen\`, \`Partner\`, \`Dependents\`, \`tenure\`,
\`PhoneService\`, \`MultipleLines\`, \`InternetService\`, \`OnlineSecurity\`,
\`OnlineBackup\`, \`DeviceProtection\`, \`TechSupport\`, \`StreamingTV\`,
\`StreamingMovies\`, \`Contract\`, \`PaperlessBilling\`, \`PaymentMethod\`,
\`MonthlyCharges\`, and \`TotalCharges\`.

Optional reference columns are \`customer_name\`, \`customerID\` or
\`customer_id\`, and \`contact_email\`. If no reference column is provided,
ChurnIQ assigns a batch row reference. The IBM dataset's optional \`Churn\`
target column is ignored. Use the exact accepted category spellings from the
single-customer assessment form.

The whole file is validated before prediction. If any row is invalid, no batch
is scored or saved; the page identifies the CSV row and validation issue.
Accepted rows are scored with one model prediction call and SHAP values are
computed in bounded chunks. A completed batch is stored in the separate
\`batch_runs\` table; it does not create individual Prediction history records
or alter prior single-customer assessments. The batch result page can export
probability, presentation risk band, all 19 inputs and the top three SHAP
drivers for each row.

The export is intended for spreadsheet review. Formula-like text cells are
escaped before CSV output. Uploaded content is stored locally in the configured
database; use synthetic or appropriately anonymized customer references and
contact details for demonstrations.

## Model explainability

ChurnIQ uses SHAP TreeExplainer against the fitted Gradient Boosting classifier
inside the saved preprocessing pipeline. Explanations are computed in churn
probability space, then one-hot encoded contributions are grouped back into the
original 19 customer input fields.

- **Local explanations:** each saved assessment detail page shows the reference
  baseline, the assessment's estimated churn probability, and the strongest
  positive/negative feature contributions in percentage points.
- **Global explanations:** the dashboard ranks input fields by mean absolute
  grouped SHAP contribution across a deterministic sample of the historical
  IBM cohort.
- **Reference population:** 100 deterministic CSV rows are used as the
  interventional TreeSHAP background; up to 250 separate rows are used for the
  global importance summary. The reference sample contains feature columns
  only; customer identifiers and churn labels are not sent to the browser.
- **API privacy:** explanation endpoints return feature labels, feature values
  for the selected saved assessment, attribution values and aggregate feature
  importance. They do not return customer names, contact emails or raw CSV rows.

Positive SHAP contributions move the model estimate toward churn; negative
contributions move it away. SHAP explanations describe how this fitted model
uses the supplied features. They do not prove causation, establish why a person
will churn, or show that changing a feature will change the outcome. Human
review remains required.

## Application routes

| Method | Path | Purpose |
|---|---|---|
| GET | / | Interactive analytics overview |
| GET | /api/analytics | Aggregate dashboard analytics JSON |
| GET | /api/explainability | Global mean-absolute TreeSHAP feature importance |
| GET | /api/explanations/id | Local TreeSHAP explanation for a saved assessment |
| GET | /batch | Batch CSV upload page |
| POST | /batch | Validate, score, explain and save a batch |
| GET | /batch/template | Download the CSV upload template |
| GET | /batch/id | View saved batch results |
| GET | /batch/id/download | Download batch predictions and SHAP drivers |
| GET | /predict | Assessment form |
| POST | /predict | Validate, score and save an assessment |
| GET | /predictions | Paginated history |
| GET | /predictions/id | Individual assessment or 404 |
| GET | /health | Database and model readiness |

Until the model artifact exists, /health returns HTTP 503 with model_loaded=false
and a valid /predict submission returns HTTP 503 with setup guidance. Once the
model is trained locally, the health endpoint reports readiness.

## Quality checks

~~~bash
python -m compileall -q app.py feature_schema.py scripts tests
pytest -q
ruff check app.py feature_schema.py scripts tests
~~~

GitHub Actions runs compilation, linting and tests. CodeQL analyzes tracked
Python source files when present.

## Reproducible training run

On the IBM Telco sample CSV with random state 42, the validation comparison
selected Gradient Boosting (validation ROC-AUC 0.8406). After refitting on the
development partition, the untouched test set returned accuracy 0.8062,
precision 0.6735, recall 0.5241, F1-score 0.5895, and ROC-AUC 0.8434.
These are one reproducible split's results, not a guarantee of performance on
new populations.

The documented cohort contains 7,043 records: 5,174 retained and 1,869 churned.
New local assessment records do not change those historical figures.

## Documentation

Product overview, architecture, data dictionary, API reference, model card,
model evaluation, test plan, deployment checklist, roadmap and developer guide
are maintained under docs/.

## Responsible use and limitations

Churn estimates are risk signals, not certainties. Probabilities should not be
assumed calibrated for new populations. Low/Medium/High are presentation bands,
not validated intervention thresholds. Require human review before customer-
facing action.

This is an educational local-development prototype. It does not include
authentication, role-based authorization, production monitoring, database
migrations or production deployment configuration. Do not expose the Flask
development server publicly. Use lawful, minimized, synthetic or anonymized data.
