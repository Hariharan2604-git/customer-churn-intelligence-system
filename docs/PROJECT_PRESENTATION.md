# ChurnIQ — Project Presentation Guide

This outline is designed for a 5–7 minute technical demonstration. Use fictional or anonymized customer data only.

## Suggested presentation flow

### 1. Problem and objective — 30 seconds

Introduce customer churn as a retention analytics problem. Explain that ChurnIQ demonstrates an end-to-end workflow that estimates churn risk and provides model explanations to support human review.

### 2. Dataset and preparation — 60 seconds

Introduce the IBM Telco Customer Churn sample:

- 7,043 rows and 21 original columns.
- 19 model features after excluding `customerID` and separating the `Churn` target.
- 1,869 churned and 5,174 retained records in the historical sample.
- Historical churn rate: 26.54%.

Mention that the raw CSV is obtained separately and is not stored in Git.

### 3. Model experimentation — 60 seconds

Describe the stratified 60/20/20 train/validation/test split with random state 42. The script compares six classifiers: Decision Tree, Logistic Regression, Random Forest, Extra Trees, Gradient Boosting, and Support Vector Machine.

Model selection uses validation ROC-AUC. In the reproducible run, Gradient Boosting achieved validation ROC-AUC 0.8406 and was refitted on the combined development partition before evaluation on the untouched test set.

### 4. Evaluation and explainability — 60–90 seconds

| Holdout metric | Result |
|---|---:|
| Accuracy | 0.8062 |
| Precision | 0.6735 |
| Recall | 0.5241 |
| F1-score | 0.5895 |
| ROC-AUC | 0.8434 |

Explain the meaning of precision, recall, F1-score, and ROC-AUC. Demonstrate local TreeSHAP: the reference baseline plus grouped feature contributions reconstructs the model estimate. Show global mean-absolute SHAP importance and clarify that it indicates attribution strength, not direction or causality.

### 5. Application demonstration — 90–120 seconds

1. Analytics dashboard: distinguish static historical cohort values from live saved assessment metrics.
2. Single-customer form and saved prediction result.
3. Individual SHAP explanation with positive and negative contributions.
4. Global SHAP feature-importance chart.
5. Batch prediction: download the CSV template, upload a small synthetic file, and review each row's prediction and top three SHAP drivers.
6. Download the batch results CSV.

Explain that batch uploads accept up to 500 rows and 4 MB, validate the complete file before inference, and are stored separately from individual assessment history.

### 6. Limitations and future work — 45–60 seconds

Probabilities may not be calibrated for operational decisions; risk bands are presentation thresholds; SHAP values are not causal explanations; and historical telco performance may not generalize. Authentication, authorization, monitoring, data-retention controls, and production deployment remain future work.

## Questions to prepare for

- Why use a validation partition for model selection and keep a separate final test partition?
- Why is preprocessing fitted inside the scikit-learn Pipeline?
- Why was Gradient Boosting selected?
- What does ROC-AUC measure?
- What is the difference between global and local SHAP?
- Why are SHAP contributions not causal explanations?
- Why are batch runs stored separately from individual assessments?
- What safeguards are needed before handling real customer data?
