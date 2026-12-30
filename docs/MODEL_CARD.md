# Model Card — Customer Churn Classifier

## Intended use

Educational demonstration of a binary classification workflow that estimates
whether a Telco sample customer is likely to churn. The application is a
decision-support prototype for learning and experimentation.

## Training data

IBM Telco Customer Churn sample distributed through Kaggle. The CSV contains
7,043 rows and 21 columns. The training script removes customerID, converts
TotalCharges to numeric, and processes the customer attributes inside a
scikit-learn preprocessing Pipeline.

## Target

Churn: 1 = Yes (customer churned), 0 = No (customer stayed).

## Model

The training script compares six candidate classifiers on a validation
partition using ROC-AUC. For the current reproducible run, Gradient Boosting
was selected and refitted on the combined development partition. The serialized
pipeline was generated using scikit-learn 1.8.0 and joblib 1.5.3. Keep these
versions when loading this artifact.

## Evaluation setup

Stratified 60/20/20 train/validation/test split with random state 42. Model
selection is performed on validation data; the test partition is held out until
final evaluation.

## Current holdout metrics

| Metric | Gradient Boosting |
|---|---:|
| Accuracy | 0.8062 |
| Precision | 0.6735 |
| Recall | 0.5241 |
| F1-score | 0.5895 |
| ROC-AUC | 0.8434 |

These metrics are from the reproducible training run and are not a guarantee of
performance on new populations.

## Limitations

- The model is trained on a historical telco sample; it may not generalize to
  other companies, products, markets, or time periods.
- The churn probability is model-estimated and may not be calibrated for
  operational decisions.
- The application's risk bands (40% and 70%) are display thresholds, not
  validated intervention thresholds.
- The model does not establish why a customer churns or whether an intervention
  will prevent churn.
- Recall is 0.5241 on this holdout, so many actual churn cases were not flagged.

## Ethical considerations

Use customer data lawfully and minimize personal information. Predictions should
support human review and should not independently determine access to service,
pricing, or other consequential outcomes.
