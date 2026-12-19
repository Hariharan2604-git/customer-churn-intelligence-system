## Overview

ChurnIQ is a portfolio project demonstrating an end-to-end ML workflow for customer churn prediction and retention analysis.

- Flask web application with an analytics dashboard
- Customer assessment form and prediction history
- Scikit-learn Decision Tree pipeline trained on the IBM Telco churn sample
- SQLite by default; optional MySQL schema
- Executed notebook, model card, architecture notes, and screenshots

## Results

Decision Tree: accuracy 0.740, precision 0.507, recall 0.791, F1 0.618, ROC-AUC 0.828. Random Forest had the highest accuracy (0.784); Decision Tree was selected by F1-score.

## Run locally

Python 3.9–3.13 and scikit-learn 1.6.1 are required for the serialized model.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
PORT=5050 python app.py
```

Open http://127.0.0.1:5050. See `START_HERE.md` for details.

## Screenshots

See `docs/images/` for the dashboard and prediction form screenshots.

## Responsible use

Educational prototype only. Churn estimates are not guarantees or causal explanations. Do not use this demo as the sole basis for consequential customer decisions. Never commit credentials, `.env`, database files, or real customer information.
