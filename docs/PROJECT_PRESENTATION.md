# Project Presentation Guide

## Suggested 5-minute structure

### 1. Problem and objective — 30 seconds

Explain why customer churn matters and how classification can help prioritize customer accounts for human review.

### 2. Dataset and analysis — 60 seconds

Introduce the IBM Telco Customer Churn sample: 7,043 records, 1,869 churned customers, and a 26.54% historical churn rate. Mention that the customer ID is excluded from model inputs and the target is `Churn`.

### 3. Model experimentation — 60 seconds

Describe the stratified 80/20 split and the five algorithms evaluated: Logistic Regression, Decision Tree, Random Forest, KNN, and SVM. Explain why Decision Tree was selected using F1-score, despite Random Forest having the highest accuracy.

### 4. Application demonstration — 90 seconds

Show the analytics dashboard, customer assessment form, prediction result, rule-based recommendations, and saved prediction history. Explain that the app passes the form data to the original fitted scikit-learn Pipeline.

### 5. Limitations and future work — 60 seconds

State that probabilities are estimates, risk bands are presentation thresholds, and the dataset may not generalize to other populations. Mention authentication, batch scoring, explainability, monitoring, and production deployment as future improvements.

## Questions to prepare for

- Why did you compare multiple classifiers?
- Why select Decision Tree instead of the highest-accuracy Random Forest?
- What do precision, recall, F1-score, and ROC-AUC mean?
- Why use a stratified train-test split?
- Why keep preprocessing inside the saved Pipeline?
- What is the difference between historical dataset churn rate and an app-generated risk estimate?
- Why is human review required before retention action?
- What would you change before deploying this to a real business?

Base your responses on the actual notebook run and the limitations documented in the model card.
