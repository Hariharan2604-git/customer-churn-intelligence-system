# ChurnIQ — Customer Churn Intelligence System

<p align="center"><strong>End-to-end customer churn prediction, risk assessment, and retention analytics.</strong></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.1.2-000000?logo=flask">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="Database" src="https://img.shields.io/badge/Database-SQLite%20%7C%20MySQL-4479A1?logo=mysql&logoColor=white">
  <img alt="Project status" src="https://img.shields.io/badge/Project-Educational%20Prototype-16A085">
</p>

ChurnIQ is an educational customer-retention prototype built with Flask, pandas,
scikit-learn, and SQLAlchemy. It provides an analytics dashboard, a 19-feature
customer assessment form, prediction history, and transparent human-review prompts.

> **Model availability:** the application source and reproducible training script are
> included. The raw dataset and generated joblib model are intentionally not stored in
> Git. Obtain the dataset and train the local model before making predictions.
> Dashboard and history pages work without the model artifact; the app does not
> fabricate predictions.

## Features

- Historical training-cohort KPIs and classifier-comparison dashboard.
- Assessment form covering the 19 documented IBM Telco features.
- Input validation before inference or persistence.
- Local scikit-learn Pipeline loading and probability-based risk presentation.
- Rule-based retention prompts for human review, not causal explanations.
- SQLite by default, with an optional MySQL connection string.
- Paginated assessment history and individual result pages.
- Health endpoint reporting database and model readiness.
- CSRF protection, request-size limit, security headers, and HTTP-only session cookies.
- GitHub Actions test/lint workflow and CodeQL analysis.

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask 3.1.2 |
| Data and model | pandas, NumPy, scikit-learn 1.6.1 |
| Model persistence | joblib |
| Database | Flask-SQLAlchemy, SQLite or optional MySQL |
| Frontend | HTML5, CSS3, JavaScript |
| Quality | pytest, Ruff, GitHub Actions, CodeQL |

## Repository structure

~~~text
.
├── app.py
├── feature_schema.py
├── scripts/
│   └── train_model.py
├── templates/
├── static/
├── tests/
│   └── test_app.py
├── docs/
├── data/
│   └── README.md
├── requirements.txt
└── requirements-dev.txt
~~~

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

The application creates a local SQLite database under Flask's instance directory.
Set DATABASE_URL for MySQL, for example:
mysql+pymysql://user:password@host/database.

## Train the model

1. Obtain the IBM Telco Customer Churn dataset from
   https://www.kaggle.com/datasets/blastchar/telco-customer-churn and review its terms.
2. Place WA_Fn-UseC_-Telco-Customer-Churn.csv in the data directory.
3. Run:

~~~bash
python scripts/train_model.py
~~~

The script validates required columns, converts TotalCharges to numeric,
performs a stratified 80/20 split with random state 42, fits an imputation,
scaling, categorical-encoding and Decision Tree pipeline, evaluates holdout
metrics, and writes:

- model/best_customer_churn_model.pkl
- model/model_metadata.json

Generated files are ignored by Git. Only load model files generated locally from
trusted data and code: joblib/pickle deserialization can execute code.

## Application routes

| Method | Path | Purpose |
|---|---|---|
| GET | / | Analytics overview |
| GET | /predict | Customer assessment form |
| POST | /predict | Validate, score, and save an assessment |
| GET | /predictions | Paginated saved history |
| GET | /predictions/id | One saved assessment or 404 |
| GET | /health | JSON readiness for database and model |

Until the model artifact exists, /health reports HTTP 503 with model_loaded=false
and a valid /predict submission returns HTTP 503 with setup guidance. Once the
model is trained locally, the health endpoint reports readiness.

## Quality checks

~~~bash
python -m compileall -q app.py feature_schema.py scripts tests
pytest -q
ruff check app.py feature_schema.py scripts tests
~~~

GitHub Actions runs compilation, linting, and tests. CodeQL analyzes tracked
Python source files when present.

## Model and evaluation context

The project documentation records an earlier Decision Tree experiment on the
IBM Telco sample: accuracy 0.740, precision 0.507, recall 0.791, F1-score 0.618,
and ROC-AUC 0.828. These are historical reference values, not a claim that a
newly generated local model will reproduce them exactly. Use metrics printed by
your own training run.

The documented training cohort contains 7,043 records: 5,174 retained and 1,869
churned customers. New local assessments do not modify those historical figures.

## Documentation

- Product overview: docs/PROJECT_OVERVIEW.md
- Architecture: docs/ARCHITECTURE.md
- Data dictionary: docs/DATA_DICTIONARY.md
- API reference: docs/API_REFERENCE.md
- Model card: docs/MODEL_CARD.md
- Model evaluation: docs/MODEL_EVALUATION.md
- Test plan: docs/TEST_PLAN.md
- Deployment checklist: docs/DEPLOYMENT_CHECKLIST.md
- Roadmap: docs/ROADMAP.md
- Developer guide: docs/DEVELOPMENT_GUIDE.md

## Responsible use and limitations

Churn estimates are risk signals, not certainties. The model was trained on a
historical telco sample and may not generalize to other companies, products,
customers, or time periods. Probabilities should not be assumed calibrated for
a new population. Low/Medium/High are presentation bands, not validated
intervention thresholds.

This is an educational local-development prototype. It does not include
authentication, role-based authorization, production monitoring, database
migrations, or a production deployment configuration. Do not expose the Flask
development server publicly. Use lawful, minimized, synthetic or anonymized data
for demonstrations and require human review before customer-facing action.

---

<p align="center"><strong>ChurnIQ — Turn customer signals into better retention conversations.</strong></p>
