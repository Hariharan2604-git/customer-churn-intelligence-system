# Product Overview

## Problem

Customer churn can reduce recurring revenue and increase customer acquisition costs. A business may have customer profile, service, contract, and billing data but lack a consistent way to identify accounts that warrant proactive review.

## Project objective

ChurnIQ demonstrates an end-to-end workflow that estimates churn risk from customer attributes and presents the result in a lightweight web application.

## Intended users

- Students demonstrating an applied machine-learning project.
- Analysts exploring customer churn patterns.
- Reviewers evaluating an end-to-end ML-to-web workflow.

This is an educational prototype, not a production customer decision system.

## Core user journey

1. Open the analytics overview.
2. Review historical training-cohort statistics and model evaluation metrics.
3. Open the customer assessment form.
4. Enter the required customer, service, contract, and billing attributes.
5. Submit the form to the Flask backend.
6. The backend validates the fields and builds a one-row pandas DataFrame in the model's expected feature order.
7. The fitted scikit-learn Pipeline returns a predicted class and churn probability.
8. The app maps the probability to a display risk band and generates rule-based retention prompts.
9. The assessment is saved to the configured database.
10. Review the result and later find it in prediction history.

## Main modules

| Module | Responsibility |
|---|---|
| Analytics overview | Historical sample KPIs, model comparison, and app assessment counts |
| Customer assessment | Form input, validation, model inference |
| Prediction result | Predicted class, probability, risk band, and recommendations |
| Prediction history | Browse and reopen saved assessments |
| Model layer | Load the fitted preprocessing-plus-classifier pipeline |
| Persistence layer | Store assessments using SQLAlchemy and SQLite/MySQL |

## Success criteria

- The saved model loads with its training scikit-learn version.
- The dashboard clearly distinguishes training statistics from app-generated assessment data.
- Valid input produces a model prediction.
- Invalid or incomplete input is rejected with a useful message.
- Each successful assessment is stored and can be reopened from history.
- Model limitations and appropriate human oversight are documented.

## Out of scope

- Guaranteed prediction of individual customer behavior.
- Causal explanation of why a customer leaves.
- Automatic customer contact or discounts.
- Production-grade identity, authorization, audit, and compliance controls.
