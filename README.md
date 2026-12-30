# ChurnIQ — Customer Churn Intelligence System

<p align="center"><strong>An end-to-end, explainable customer churn prediction and retention analytics application.</strong></p>

<p align="center">
<a href="https://github.com/Hariharan2604-git/customer-churn-intelligence-system/actions/workflows/ci.yml"><img src="https://github.com/Hariharan2604-git/customer-churn-intelligence-system/actions/workflows/ci.yml/badge.svg?branch=main" alt="Python CI"></a>
<a href="https://github.com/Hariharan2604-git/customer-churn-intelligence-system/actions/workflows/codeql.yml"><img src="https://github.com/Hariharan2604-git/customer-churn-intelligence-system/actions/workflows/codeql.yml/badge.svg?branch=main" alt="CodeQL"></a>
<img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
<img src="https://img.shields.io/badge/Flask-3.1.2-000000?logo=flask&logoColor=white" alt="Flask 3.1.2">
<img src="https://img.shields.io/badge/SHAP-0.50.0-6A5ACD" alt="SHAP 0.50.0">
<img src="https://img.shields.io/badge/Project-Educational%20Prototype-0F766E" alt="Educational prototype">
</p>

ChurnIQ demonstrates a complete machine-learning application lifecycle: local model training, single-customer scoring, cohort analytics, local and global SHAP explanations, and CSV batch prediction with downloadable results. It is built with Flask, pandas, scikit-learn, SQLAlchemy, and SHAP.

> **Scope:** ChurnIQ is an educational local-development decision-support prototype, not a production customer decision system. Probabilities are estimates, SHAP values are model attributions rather than causal explanations, and human review is required before customer-facing action.

## Highlights

- Interactive dashboard separating historical cohort statistics from live local assessments.
- Validated 19-feature single-customer assessment and prediction history.
- Local TreeSHAP explanations showing positive and negative feature contributions.
- Global feature importance using mean absolute grouped SHAP values.
- CSV batch prediction for up to **500 rows** and **4 MB** per upload.
- Per-customer batch predictions and SHAP explanations, separate batch persistence, and downloadable CSV reports.
- SQLite by default, with optional MySQL support.
- pytest, Ruff, GitHub Actions, and CodeQL.

## Architecture

```mermaid
flowchart TD
    U[Browser] --> W[Flask application]
    W --> V[Form and CSV validation]
    V --> M[Saved scikit-learn Pipeline]
    M --> P[Churn probability and outcome]
    M --> S[TreeSHAP explainability]
    P --> D[(SQLAlchemy database)]
    S --> D
    D --> A[Analytics and result pages]
    C[Local IBM Telco CSV] --> H[Historical cohort analytics]
    C --> S
    H --> A
    P --> X[Batch CSV export]
    S --> X
```

Individual `Prediction` records and batch `BatchRun` records are stored separately. A batch upload does not create one individual history record per uploaded row.

## Technology stack

| Layer | Technology |
|---|---|
| Application | Python 3.11 CI baseline, Flask 3.1.2 |
| Data processing | pandas 2.2.3, NumPy 2.3.5 |
| Machine learning | scikit-learn 1.8.0, joblib 1.5.3 |
| Explainability | SHAP 0.50.0, TreeExplainer |
| Persistence | Flask-SQLAlchemy 3.1.1, SQLite, optional PyMySQL |
| Frontend | HTML5, CSS3, vanilla JavaScript |
| Quality | pytest 8.3.4, Ruff 0.9.6, GitHub Actions, CodeQL |

Dependencies are pinned in `requirements.txt` and `requirements-dev.txt`. Keep scikit-learn and joblib aligned with the locally generated model artifact.

## Quick start

### 1. Clone and install

```bash
git clone https://github.com/Hariharan2604-git/customer-churn-intelligence-system.git
cd customer-churn-intelligence-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

### 2. Obtain the dataset and train the model

The raw dataset and generated model artifacts are intentionally excluded from Git. Obtain the IBM Telco Customer Churn CSV from the [Kaggle dataset page](https://www.kaggle.com/datasets/blastchar/telco-customer-churn), review its terms, and place it at:

```text
data/WA_Fn-UseC_-Telco-Customer-Churn.csv
```

Train from the repository root:

```bash
python -m scripts.train_model
```

The script validates feature and target columns, fits preprocessing inside each scikit-learn pipeline, uses a stratified 60/20/20 train/validation/test split (random state 42), compares six classifiers using validation ROC-AUC, refits the selected model on development data, and evaluates once on the untouched test partition.

Generated local files:
- `model/best_customer_churn_model.pkl`
- `model/model_metadata.json`

These artifacts are ignored by Git. Only load joblib/pickle files created from trusted code and data because deserialization can execute code.

### 3. Run the application

```bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
PORT=5050 python app.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050). The dashboard and history can render before a model is trained; prediction, batch scoring, and SHAP features require the local model artifact. The application reports when the model is unavailable rather than fabricating results.

SQLite is the default database. Set `DATABASE_URL` to use a configured MySQL connection.

## Batch prediction

Open **Batch prediction** from the navigation or visit `/batch`.

1. Download the sample file from `/batch/template`.
2. Add one customer profile per CSV row.
3. Upload the UTF-8 CSV.
4. ChurnIQ validates the complete file before inference.
5. Every valid row receives a churn outcome, probability, presentation risk band, and TreeSHAP explanation.
6. Review the saved batch and download the report.

**Limits:** 500 customer rows and 4 MB per upload. If any row is invalid, the complete upload is rejected and no partial batch is saved.

Required headers are the exact 19 fields defined in `feature_schema.py`:

`gender`, `SeniorCitizen`, `Partner`, `Dependents`, `tenure`, `PhoneService`, `MultipleLines`, `InternetService`, `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies`, `Contract`, `PaperlessBilling`, `PaymentMethod`, `MonthlyCharges`, and `TotalCharges`.

Optional reference columns are `customer_name`, `customerID` or `customer_id`, and `contact_email`. The IBM `Churn` target column is ignored if supplied. If no reference is present, ChurnIQ assigns a row reference.

Completed batches are stored in the separate `batch_runs` table. The downloadable CSV contains predictions, all 19 inputs, SHAP baseline/additivity diagnostics, and the top three feature contributions. Formula-like text is escaped for spreadsheet safety. Use synthetic or anonymized data for demonstrations.

## SHAP explainability

ChurnIQ applies probability-output TreeSHAP to the Gradient Boosting classifier inside the saved preprocessing pipeline.

- **Local explanations:** the individual result page shows a reference baseline and positive/negative feature contributions in churn-probability percentage points.
- **Global explanations:** the dashboard ranks original input fields by mean absolute grouped SHAP contributions.
- **Reference data:** up to 100 deterministic cohort rows are used as the interventional background; global importance uses a separate deterministic sample of up to 250 rows.
- **Feature mapping:** one-hot contributions are grouped back into the original 19 input features.

Positive contributions push an estimate toward churn; negative contributions push it away. Global absolute importance indicates strength, not direction. SHAP does not establish causality or a customer's true reason for leaving.

## Model evaluation

The current reproducible run selected **Gradient Boosting** by validation ROC-AUC.

| Holdout metric | Result |
|---|---:|
| Accuracy | 0.8062 |
| Precision | 0.6735 |
| Recall | 0.5241 |
| F1-score | 0.5895 |
| ROC-AUC | 0.8434 |

The IBM Telco reference cohort contains 7,043 rows: 5,174 retained and 1,869 churned (26.54% historical churn). These are results from one split, not a guarantee of performance on new populations.

Low/Medium/High bands (<40%, 40% to <70%, and ≥70%) are presentation categories, not validated intervention thresholds.

## Routes and API

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Interactive analytics dashboard |
| GET | `/api/analytics` | Aggregate cohort, model, and assessment analytics |
| GET | `/api/explainability` | Global TreeSHAP feature importance |
| GET | `/api/explanations/{prediction_id}` | Local TreeSHAP explanation |
| GET / POST | `/batch` | CSV batch workflow |
| GET | `/batch/template` | Download CSV template |
| GET | `/batch/{batch_id}` | View saved batch results |
| GET | `/batch/{batch_id}/download` | Download batch results CSV |
| GET / POST | `/predict` | Single-customer assessment |
| GET | `/predictions` | Paginated prediction history |
| GET | `/predictions/{prediction_id}` | Assessment result |
| GET | `/health` | Database and model readiness |

See [API Reference](docs/API_REFERENCE.md) for response details and status codes.

## Quality checks

```bash
python -m compileall -q app.py feature_schema.py explainability.py scripts tests
ruff check app.py feature_schema.py explainability.py scripts tests
python -m pytest -q
```

GitHub Actions runs Python CI and CodeQL on updates to `main`. The verified batch implementation passed the repository's 21-test suite, Ruff, compilation, and CodeQL. The badges above show the current branch status.

## Documentation

- [Project overview](docs/PROJECT_OVERVIEW.md) · [Architecture](docs/ARCHITECTURE.md) · [Data dictionary](docs/DATA_DICTIONARY.md)
- [Model card](docs/MODEL_CARD.md) · [Model evaluation](docs/MODEL_EVALUATION.md) · [API reference](docs/API_REFERENCE.md)
- [Demo walkthrough](docs/DEMO_WALKTHROUGH.md) · [Presentation guide](docs/PROJECT_PRESENTATION.md)
- [Development guide](docs/DEVELOPMENT_GUIDE.md) · [Test plan](docs/TEST_PLAN.md) · [Deployment checklist](docs/DEPLOYMENT_CHECKLIST.md)
- [Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md)

## Security and responsible use

The prototype includes CSRF protection on form submissions, server-side validation, a request-size limit, basic security headers, and local-data exclusions in `.gitignore`. It does **not** include authentication or role-based authorization. Do not expose the Flask development server or batch download routes to the public internet.

Do not commit raw customer data, local databases, model binaries, secrets, exports, or real customer details in screenshots. Churn probabilities and SHAP attributions are decision-support signals only; require human review before customer-facing action.

## License

No open-source license is currently declared in this repository. Contact the repository owner before redistributing or reusing the project.
