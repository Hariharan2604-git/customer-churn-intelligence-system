# Model Card — ChurnIQ Customer Churn Classifier

## Summary

ChurnIQ estimates whether a customer profile resembles churn-positive cases in the IBM Telco Customer Churn sample. It supports an educational decision-support workflow, not production decisions.

## Intended use

- Demonstrating a reproducible tabular machine-learning workflow.
- Exploring churn patterns in the IBM Telco reference dataset.
- Showing single-customer and CSV batch model inference.
- Demonstrating local and global SHAP explanations.

Not intended for automatic customer contact, pricing, eligibility, service access, or other consequential decisions.

## Training data

The IBM Telco Customer Churn sample distributed through Kaggle contains 7,043 rows and 21 original columns. The model uses 19 customer/service/contract/billing features. `customerID` is excluded and `Churn` is the target. `TotalCharges` is converted to numeric and preprocessing is fitted inside the scikit-learn Pipeline.

The raw CSV is obtained separately and is not committed to Git.

## Model and selection

The training script evaluates six candidate classifiers on a stratified validation partition using ROC-AUC: Decision Tree, Logistic Regression, Random Forest, Extra Trees, Gradient Boosting, and Support Vector Machine.

For the current reproducible run, Gradient Boosting achieved validation ROC-AUC 0.8406. It was refitted on the combined development partition and evaluated once on the untouched test partition. The local pipeline was generated with scikit-learn 1.8.0 and joblib 1.5.3.

## Holdout evaluation

| Metric | Result |
|---|---:|
| Accuracy | 0.8062 |
| Precision | 0.6735 |
| Recall | 0.5241 |
| F1-score | 0.5895 |
| ROC-AUC | 0.8434 |

These metrics describe one reproducible split, not guaranteed performance on new populations. Recall of 0.5241 means a substantial portion of actual churn cases were not identified in this holdout.

## Explainability

SHAP TreeExplainer is applied to the Gradient Boosting classifier in probability-output mode after preprocessing. One-hot encoded contributions are grouped into their original source features.

- **Local:** feature contributions for one saved prediction, in churn-probability percentage points.
- **Global:** mean absolute grouped contributions across a deterministic sample of up to 250 cohort rows.
- **Background:** up to 100 deterministic rows form the interventional TreeSHAP reference population.

Positive local contributions move an estimate toward churn; negative values move it away. Global absolute importance does not show direction. SHAP describes model behavior relative to a reference population; it is not causal evidence.

## Batch scoring

The application accepts UTF-8 CSV files with the same 19 model features, up to 500 rows and 4 MB per request. It validates the complete file before inference, computes predictions and SHAP explanations in bounded chunks, and saves completed results in a separate BatchRun table. Batch processing does not create individual Prediction history rows.

## Limitations and risks

- The historical telco sample may not generalize to other companies, products, populations, or time periods.
- Probabilities have not been established as calibrated for operational decisions.
- Low/Medium/High bands (below 40%, 40% to below 70%, and 70% or above) are presentation thresholds, not validated intervention policies.
- Model outputs can reflect historical data patterns and biases.
- SHAP attributions do not establish causality or the effect of changing a feature.
- Retention prompts are rule-based review suggestions, not experimentally validated interventions.

## Ethical considerations

Use customer data lawfully and minimize personal information. Use synthetic or anonymized profiles for demonstrations. Predictions must support—not replace—human review and must not independently determine access to service, pricing, or other consequential outcomes.
