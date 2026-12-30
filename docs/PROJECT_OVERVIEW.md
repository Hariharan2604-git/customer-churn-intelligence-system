# ChurnIQ — Product Overview

## Product purpose

ChurnIQ is an educational customer-retention intelligence prototype. It demonstrates how a historical customer dataset and a trained binary classifier can be integrated into a web workflow for single-customer scoring, explainability, cohort analytics, and CSV batch assessment.

It is intended for learning, demonstrations, and technical portfolio review. It is not an approved production decision system.

## Current capabilities

| Capability | Implemented behavior |
|---|---|
| Historical analytics | IBM Telco cohort counts, churn rate, and segment-level churn rates |
| Live analytics | Counts and trends from locally saved individual assessments |
| Single assessment | Validates 19 model features, predicts churn class/probability, and saves the result |
| Local explainability | TreeSHAP contributions for one saved assessment |
| Global explainability | Mean absolute TreeSHAP importance grouped to original input fields |
| Batch prediction | CSV upload, whole-file validation, bulk scoring, per-row SHAP, persistence, and CSV export |
| Prediction history | Paginated history for individual assessments |
| Persistence | SQLAlchemy with SQLite by default and optional MySQL |
| Engineering quality | pytest, Ruff, GitHub Actions, and CodeQL |

## User journeys

### Single-customer assessment

1. Open the analytics overview.
2. Open the assessment form and enter the customer reference and 19 input fields.
3. Flask validates the form and builds a DataFrame in canonical feature order.
4. The saved scikit-learn Pipeline produces a class and churn probability.
5. The app assigns a presentation risk band and creates human-review prompts.
6. The result is saved as a `Prediction`.
7. The result page obtains a local TreeSHAP explanation for the saved inputs.
8. The assessment can be revisited from prediction history.

### CSV batch assessment

1. Download the CSV template from `/batch/template`.
2. Provide one customer per row, with all 19 required model feature columns.
3. Upload a UTF-8 CSV (maximum 500 rows and 4 MB).
4. ChurnIQ validates headers and every row before inference.
5. The model scores the feature frame; TreeSHAP explanations are computed in bounded chunks.
6. A completed run and its per-row results are saved together as a `BatchRun`.
7. The batch result page presents outcomes, probabilities, risk bands, and the top three SHAP drivers.
8. Download the batch CSV report.

A batch upload is rejected as a whole if a row fails validation. Batch runs remain separate from individual `Prediction` history.

## Model and data

The project uses the IBM Telco Customer Churn sample. The model accepts 19 customer/service/contract/billing features; the customer identifier is not a model input and the target `Churn` is excluded at prediction time.

The training script uses a stratified 60/20/20 train/validation/test split with random state 42. Six candidate classifiers are compared by validation ROC-AUC. The current reproducible run selected Gradient Boosting and reported a holdout ROC-AUC of 0.8434. Full details are in the [model card](MODEL_CARD.md) and [evaluation notes](MODEL_EVALUATION.md).

Raw data and locally generated model artifacts are intentionally not committed.

## Main components

| Component | Responsibility |
|---|---|
| `app.py` | Flask factory, routes, validation, scoring, analytics, batch processing, and persistence |
| `feature_schema.py` | Canonical model input fields and accepted categories |
| `scripts/train_model.py` | Model comparison, fitting, holdout evaluation, and metadata generation |
| `explainability.py` | Local/global TreeSHAP, original-feature grouping, and multi-row explanations |
| `templates/` | Dashboard, assessment, result, history, and batch pages |
| `static/` | Responsive styles and browser interactions |
| `tests/` | Route, validation, persistence, batch, API, and TreeSHAP integration tests |

## Responsible-use boundaries

- A probability is a model estimate, not a fact about an individual.
- Low/Medium/High risk bands are display categories, not validated intervention thresholds.
- SHAP describes model behavior relative to a reference population; it is not causal evidence.
- The historical telco sample may not represent another business or current population.
- Human review is required before customer-facing or commercial action.
- Authentication and role-based authorization are not implemented.
