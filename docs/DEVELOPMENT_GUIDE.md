# Developer Guide

## Requirements

- Python 3.11 is the CI baseline.
- Install pinned dependencies with python -m pip install -r requirements-dev.txt.
- Load the saved pipeline with scikit-learn 1.8.0 and joblib 1.5.3.
- SHAP TreeExplainer is pinned to 0.50.0 and installed from requirements.txt.

## Setup

~~~bash
git clone https://github.com/Hariharan2604-git/customer-churn-intelligence-system.git
cd customer-churn-intelligence-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
~~~

## Dataset and model training

The raw IBM Telco CSV and generated model binary are not committed. Download the
dataset into data/ and run the module from the repository root:

~~~bash
python -m scripts.train_model
~~~

The script validates the required columns, compares six candidate classifiers
using a stratified validation partition, chooses by validation ROC-AUC, refits
the winner on development data, and evaluates on an untouched test partition.
It writes model/best_customer_churn_model.pkl and model/model_metadata.json.
Do not load joblib/pickle files from untrusted sources because deserialization
can execute code.

## CSV batch prediction

Visit /batch to upload a UTF-8 CSV containing the 19 exact model feature
columns. Download /batch/template for a working sample. Optional reference
columns are customer_name, customerID/customer_id and contact_email; an IBM
Telco Churn label column is ignored. Up to 500 rows and 4 MB are accepted.
All rows are validated before inference; any invalid row rejects the complete
batch. Predictions and TreeSHAP explanations are computed before the new
BatchRun database record is committed. Results are reviewed at /batch/id and
exported at /batch/id/download. Batch runs do not create single Prediction
history rows.

## Run and test

~~~bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
PORT=5050 python app.py
python -m compileall -q app.py feature_schema.py scripts tests
pytest -q
ruff check app.py feature_schema.py scripts tests
~~~

Open http://127.0.0.1:5050. Before the model is trained, dashboard and history
pages remain available while prediction submissions return HTTP 503.

## Principles

- Keep preprocessing inside the fitted sklearn Pipeline.
- Preserve the 19 feature names and order in feature_schema.py.
- Select models with validation data; keep the test partition untouched until final evaluation.
- Validate form data before prediction or persistence.
- Keep raw data, model binaries, .env, databases and credentials out of Git.
- Treat probabilities as estimates and require human review.
