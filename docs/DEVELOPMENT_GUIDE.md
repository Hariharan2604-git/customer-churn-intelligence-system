# Developer Guide

## Requirements

- Python 3.11 is the GitHub Actions baseline; local development has also been exercised with Python 3.13.
- Install pinned dependencies with `python -m pip install -r requirements-dev.txt`.
- Load the local saved pipeline with scikit-learn 1.8.0 and joblib 1.5.3.
- SHAP TreeExplainer is pinned to 0.50.0.

## Setup

```bash
git clone https://github.com/Hariharan2604-git/customer-churn-intelligence-system.git
cd customer-churn-intelligence-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## Dataset and model training

The IBM Telco CSV and generated model binary are not committed. Download the dataset from the source linked in the README, place it at `data/WA_Fn-UseC_-Telco-Customer-Churn.csv`, and run:

```bash
python -m scripts.train_model
```

The script validates columns, compares six candidate classifiers using validation ROC-AUC on a stratified 60/20/20 split, refits the selected model on development data, and evaluates on the untouched test partition. It writes `model/best_customer_churn_model.pkl` and `model/model_metadata.json`.

Never load joblib/pickle files from untrusted sources because deserialization can execute code.

## Run the application

```bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
PORT=5050 python app.py
```

Open `http://127.0.0.1:5050`. Before the model is trained, the dashboard and history can render while prediction, batch, and SHAP features remain unavailable.

## Batch prediction

Visit `/batch` to upload a UTF-8 CSV containing the 19 exact model feature columns. Download the template from `/batch/template`. Optional reference fields are `customer_name`, `customerID`/`customer_id`, and `contact_email`; the IBM `Churn` label is ignored. The limit is 500 rows and 4 MB. The complete file is validated before inference. Predictions and TreeSHAP results are stored in a separate `BatchRun` record and exported at `/batch/{batch_id}/download`.

## Run quality checks

```bash
python -m compileall -q app.py feature_schema.py explainability.py scripts tests
ruff check app.py feature_schema.py explainability.py scripts tests
python -m pytest -q
```

## Engineering principles

- Keep preprocessing inside the fitted scikit-learn Pipeline.
- Preserve the 19 feature names and order in `feature_schema.py`.
- Select models with validation data; keep the final test partition untouched until final evaluation.
- Validate form and batch values before inference or persistence.
- Keep raw data, model binaries, secrets, databases, and exports out of Git.
- Treat probabilities as estimates and SHAP values as non-causal model attributions.
- Require human review before customer-facing or commercial action.
