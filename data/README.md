# Dataset setup

The application uses the IBM Telco Customer Churn sample dataset, commonly
distributed as WA_Fn-UseC_-Telco-Customer-Churn.csv.

1. Obtain the dataset from https://www.kaggle.com/datasets/blastchar/telco-customer-churn.
2. Follow the provider's terms and place the CSV in this directory.
3. Keep the raw CSV out of Git; CSV files are excluded by .gitignore.
4. From the repository root, run python -m scripts.train_model.

The training script validates all 19 model fields and the Churn target. It
converts blank TotalCharges values to missing numeric values and handles them
inside the fitted preprocessing pipeline. No customer-level data is included.
