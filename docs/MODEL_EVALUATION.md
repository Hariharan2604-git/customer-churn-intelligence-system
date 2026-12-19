# Model Evaluation Notes

## Experimental setup

- Dataset: IBM Telco Customer Churn sample.
- Records: 7,043.
- Model inputs: 19 features after removing `customerID` and separating `Churn`.
- Split: stratified 80/20 train-test split.
- Random state: 42.
- Training rows: 5,634.
- Test rows: 1,409.

The notebook uses preprocessing Pipelines so imputers, scaling, and categorical encoding are fitted on training data and then applied to the test data.

## Results

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Decision Tree | 0.740 | 0.507 | 0.791 | 0.618 | 0.828 |
| Support Vector Machine | 0.744 | 0.512 | 0.773 | 0.616 | 0.821 |
| Logistic Regression | 0.738 | 0.504 | 0.783 | 0.614 | 0.841 |
| Random Forest | 0.784 | 0.592 | 0.602 | 0.597 | 0.828 |
| K-Nearest Neighbors | 0.765 | 0.556 | 0.575 | 0.565 | 0.805 |

Values are rounded from the executed notebook output.

## Metric interpretation

- **Accuracy:** fraction of all test examples classified correctly.
- **Precision:** among customers predicted to churn, the fraction that actually churned.
- **Recall:** among customers who actually churned, the fraction identified by the model.
- **F1-score:** harmonic mean of precision and recall.
- **ROC-AUC:** ranking ability across classification thresholds.

## Selection rationale

The notebook selected the Decision Tree because it had the highest F1-score (0.618) and recall (0.791) in this run. Random Forest had the highest accuracy (0.784) and precision (0.592), while Logistic Regression had the highest ROC-AUC (0.841).

There is no universally best metric. If failing to identify a churner is more costly than contacting a customer who would have stayed, recall may be prioritized. If retention interventions are expensive, precision and expected business value may matter more. Thresholds should be tuned using validation data and explicit cost assumptions.

## Limitations

- A single holdout split is not a complete estimate of future performance.
- The class distribution is imbalanced.
- The reported probability may not be calibrated.
- The dataset is a historical telco sample and can contain population and time-period bias.
- Model performance does not demonstrate that suggested retention actions cause churn reduction.
