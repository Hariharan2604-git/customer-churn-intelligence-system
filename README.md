# ChurnIQ — Customer Churn Intelligence System

<p align="center">
  <strong>End-to-end customer churn prediction, risk assessment, and retention analytics.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.9%20%E2%80%93%203.13-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.1.2-000000?logo=flask">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white">
  <img alt="Database" src="https://img.shields.io/badge/Database-SQLite%20%7C%20MySQL-4479A1?logo=mysql&logoColor=white">
  <img alt="Project status" src="https://img.shields.io/badge/Project-Educational%20Prototype-16A085">
</p>

ChurnIQ is a portfolio and learning project that takes a customer churn classification model beyond a notebook and places it inside a web-based customer intelligence workflow. It combines a Flask application, an interactive analytics dashboard, a customer assessment form, saved prediction history, and rule-based retention guidance.

> **Current repository status:** The project documentation and repository standards are being organized here. The complete runnable application bundle is available in the accompanying GitHub-ready project archive; source, model, notebook, and screenshot assets should be pushed together before treating a fresh clone as runnable.

## Highlights

- **Analytics dashboard:** training-cohort KPIs, retained/churned distribution, five-model F1 comparison, and live assessment counters.
- **Customer assessment:** structured profile, service, contract, and billing inputs.
- **Model inference:** uses the fitted scikit-learn Pipeline, including its original preprocessing steps.
- **Risk communication:** predicted class, estimated churn probability, and Low / Medium / High presentation band.
- **Retention guidance:** transparent rule-based suggestions based on entered customer attributes.
- **Prediction history:** database-backed assessment log and individual result pages.
- **Data layer:** SQLite by default; optional MySQL connection.
- **Reproducibility:** executed notebook, model card, architecture notes, and model-comparison record.

## Dashboard preview

The application dashboard is designed to answer four operational questions:

1. What does the historical training cohort look like?
2. How did the five evaluated classifiers compare?
3. How many customers have been assessed in this application?
4. Which recent assessments may need human review?

The dashboard separates **training-set statistics** from **new app assessments**. The historical churn rate is a property of the IBM sample; live counters are populated by predictions saved in the local application database.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Chart.js |
| Backend | Python, Flask |
| Machine learning | scikit-learn, pandas, NumPy |
| Model persistence | Pickle |
| ORM | Flask-SQLAlchemy |
| Local database | SQLite |
| Optional database | MySQL / PyMySQL |
| Notebook | Google Colab / Jupyter |
| Quality | pytest, GitHub Actions |

## Model and evaluation

The application uses the **Decision Tree pipeline** selected in the executed notebook by test-set F1-score.

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Decision Tree | 0.740 | 0.507 | **0.791** | **0.618** | 0.828 |
| Support Vector Machine | 0.744 | 0.512 | 0.773 | 0.616 | 0.821 |
| Logistic Regression | 0.738 | 0.504 | 0.783 | 0.614 | **0.841** |
| Random Forest | **0.784** | **0.592** | 0.602 | 0.597 | 0.828 |
| K-Nearest Neighbors | 0.765 | 0.556 | 0.575 | 0.565 | 0.805 |

**How to read this:** Random Forest had the highest accuracy, while Decision Tree had the highest F1-score and recall in this run. Decision Tree was selected because the notebook used F1-score as its selection criterion. The right metric depends on the relative business cost of missed churners and false alarms.

### Dataset snapshot

| Measure | Value |
|---|---:|
| Records | 7,043 |
| Retained | 5,174 |
| Churned | 1,869 |
| Historical churn rate | 26.54% |
| Model input features | 19 |

Dataset: [IBM Telco Customer Churn on Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn). The dataset is not redistributed here; obtain it from the provider and follow its terms.

For methodology and metric notes, see [Model Evaluation](docs/MODEL_EVALUATION.md) and the [Model Card](docs/MODEL_CARD.md).

## Run locally

### Requirements

- Python 3.9–3.13.
- Internet access for initial dependency installation.
- **scikit-learn 1.6.1** to load the included serialized pipeline safely and consistently with its training environment.

### Setup

```bash
git clone https://github.com/Hariharan2604-git/customer-churn-intelligence-system.git
cd customer-churn-intelligence-system

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env

PORT=5050 python app.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050). Port 5050 avoids a common macOS conflict with AirPlay Receiver on port 5000.

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` and copy the environment file with `copy .env.example .env`.

See [Start Here](START_HERE.md) and the [Development Guide](docs/DEVELOPMENT_GUIDE.md) for detailed instructions.

## Application routes

| Route | Purpose |
|---|---|
| `GET /` | Analytics overview |
| `GET /predict` | Customer assessment form |
| `POST /predict` | Score and save a customer assessment |
| `GET /predictions` | Paginated assessment history |
| `GET /predictions/<id>` | Previously saved assessment |
| `GET /health` | Service and model health response |

See the [API Reference](docs/API_REFERENCE.md) for request and response details.

## Documentation

| Document | Description |
|---|---|
| [Product Overview](docs/PROJECT_OVERVIEW.md) | Problem, objectives, scope, and user workflow |
| [Architecture](docs/ARCHITECTURE.md) | Application components and request flow |
| [Model Card](docs/MODEL_CARD.md) | Intended use, evaluation, limitations, and responsible use |
| [Model Evaluation](docs/MODEL_EVALUATION.md) | Metric definitions and comparison interpretation |
| [Data Dictionary](docs/DATA_DICTIONARY.md) | Meaning and expected values of the 19 model features |
| [API Reference](docs/API_REFERENCE.md) | Flask routes and health endpoint |
| [Demo Walkthrough](docs/DEMO_WALKTHROUGH.md) | A repeatable presentation flow using fictional data |
| [Deployment Checklist](docs/DEPLOYMENT_CHECKLIST.md) | Security and operational work required before production |
| [Roadmap](docs/ROADMAP.md) | Planned improvements |
| [Contributing](CONTRIBUTING.md) | Contribution workflow |
| [Security](SECURITY.md) | Responsible vulnerability reporting |

## Quality checks

Install development requirements and run the tests:

```bash
python -m pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions is configured to run the test suite on pushes and pull requests once the runnable source bundle is present in the repository.

## Responsible use and limitations

Churn estimates are **risk signals, not certainties**. The model was trained on a historical telco sample and may not generalize to different companies, products, customer populations, or time periods. Its displayed probabilities should not be assumed calibrated for a new production population.

The Low / Medium / High bands use presentation thresholds of 40% and 70%; these are not validated intervention cutoffs. Retention suggestions are rules-based prompts, not causal explanations or guarantees that an offer will prevent churn.

Use data lawfully, minimize personal information, and require human review before acting on a prediction. Do not use this educational prototype as the sole basis for pricing, eligibility, service denial, or other consequential decisions.

## Roadmap

- Authentication and role-based access control.
- CSV batch scoring with validation and downloadable results.
- Model monitoring, drift checks, and versioned model metadata.
- Explainability with feature-level contributions.
- Business-specific thresholds based on intervention costs.
- Production deployment behind a WSGI server, HTTPS, and managed secrets.

---

<p align="center"><strong>ChurnIQ — Turn customer signals into better retention conversations.</strong></p>
