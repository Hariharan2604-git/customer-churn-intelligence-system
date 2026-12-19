# Model Card — Customer Churn Classifier

## Intended use

Educational demonstration of a binary classification workflow that estimates whether a Telco sample customer is likely to churn. The application is a decision-support prototype for learning and experimentation.

## Training data

IBM Telco Customer Churn sample distributed through Kaggle. The commonly used CSV contains 7,043 rows and 21 columns. The notebook removes the customer identifier, converts `TotalCharges` to numeric, encodes the target, and prepares the customer attributes for classification.

## Target

`Churn`: 1 = Yes (customer churned), 0 = No (customer stayed).

## Model

A scikit-learn Pipeline that includes preprocessing and a Decision Tree Classifier. The serialized model was saved using scikit-learn 1.6.1. Keep that version when loading the included pickle.

## Evaluation setup

Stratified 80/20 train-test split with random state 42. Five classifiers were compared using accuracy, precision, recall, F1-score, ROC-AUC, classification reports, and confusion matrices.

## Reported test metrics

| Metric | Decision Tree |
|---|---:|
| Accuracy | 0.740 |
| Precision | 0.507 |
| Recall | 0.791 |
| F1-score | 0.618 |
| ROC-AUC | 0.828 |

These metrics are from the provided notebook run and are not a guarantee of performance on new populations.

## Limitations

- The model is trained on a historical telco sample; it may not generalize to other companies, products, markets, or time periods.
- The churn probability is model-estimated and may not be calibrated for operational decisions.
- The application’s risk bands (40% and 70%) are display thresholds, not validated intervention thresholds.
- The model does not establish why a customer churns or whether an intervention will prevent churn.

## Ethical considerations

Use customer data lawfully and minimize personal information. Predictions should support human review and should not independently determine access to service, pricing, or other consequential outcomes.
