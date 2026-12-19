# Data Dictionary

The model uses 19 customer attributes from the IBM Telco Customer Churn sample after removing the customer identifier and separating the target `Churn`.

| Feature | Type | Expected values / unit | Description |
|---|---|---|---|
| `gender` | Categorical | Female, Male | Customer gender category in the sample |
| `SeniorCitizen` | Binary numeric | 0, 1 | Senior-citizen indicator |
| `Partner` | Categorical | Yes, No | Whether the customer has a partner |
| `Dependents` | Categorical | Yes, No | Whether the customer has dependents |
| `tenure` | Integer | 0–72 months | Length of customer relationship |
| `PhoneService` | Categorical | Yes, No | Whether phone service is subscribed |
| `MultipleLines` | Categorical | Yes, No, No phone service | Multiple-line service status |
| `InternetService` | Categorical | DSL, Fiber optic, No | Internet service type |
| `OnlineSecurity` | Categorical | Yes, No, No internet service | Online security add-on status |
| `OnlineBackup` | Categorical | Yes, No, No internet service | Online backup add-on status |
| `DeviceProtection` | Categorical | Yes, No, No internet service | Device protection add-on status |
| `TechSupport` | Categorical | Yes, No, No internet service | Technical support add-on status |
| `StreamingTV` | Categorical | Yes, No, No internet service | Streaming TV service status |
| `StreamingMovies` | Categorical | Yes, No, No internet service | Streaming movies service status |
| `Contract` | Categorical | Month-to-month, One year, Two year | Contract term |
| `PaperlessBilling` | Categorical | Yes, No | Paperless billing preference |
| `PaymentMethod` | Categorical | Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic) | Payment method |
| `MonthlyCharges` | Numeric | USD | Current monthly charges |
| `TotalCharges` | Numeric | USD | Total charges accumulated |

## Target

The training target is `Churn`:

- `1` = Yes, customer churned.
- `0` = No, customer stayed.

The target is not an input field at prediction time.

## Data handling notes

- `customerID` is an identifier and is not passed to the model.
- `TotalCharges` is converted to numeric during notebook preprocessing; blank values are treated as missing.
- The fitted preprocessing steps are bundled into the serialized scikit-learn Pipeline.
- Categorical values and feature names must stay consistent with the training pipeline.
- The application validates basic numeric ranges but is not a substitute for a comprehensive production data-quality layer.

Use fictional or appropriately anonymized examples when demonstrating the application. Do not commit real customer records.
