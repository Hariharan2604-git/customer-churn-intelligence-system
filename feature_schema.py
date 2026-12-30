"""Canonical model feature names and form choices."""
FEATURE_FIELDS = [
    {"name":"gender","label":"Gender","type":"select","choices":["Female","Male"]},
    {"name":"SeniorCitizen","label":"Senior citizen","type":"integer","min":0,"max":1,"step":1},
    {"name":"Partner","label":"Has a partner","type":"select","choices":["Yes","No"]},
    {"name":"Dependents","label":"Has dependents","type":"select","choices":["Yes","No"]},
    {"name":"tenure","label":"Tenure (months)","type":"integer","min":0,"max":72,"step":1},
    {"name":"PhoneService","label":"Phone service","type":"select","choices":["Yes","No"]},
    {"name":"MultipleLines","label":"Multiple lines","type":"select","choices":["Yes","No","No phone service"]},
    {"name":"InternetService","label":"Internet service","type":"select","choices":["DSL","Fiber optic","No"]},
    {"name":"OnlineSecurity","label":"Online security","type":"select","choices":["Yes","No","No internet service"]},
    {"name":"OnlineBackup","label":"Online backup","type":"select","choices":["Yes","No","No internet service"]},
    {"name":"DeviceProtection","label":"Device protection","type":"select","choices":["Yes","No","No internet service"]},
    {"name":"TechSupport","label":"Tech support","type":"select","choices":["Yes","No","No internet service"]},
    {"name":"StreamingTV","label":"Streaming TV","type":"select","choices":["Yes","No","No internet service"]},
    {"name":"StreamingMovies","label":"Streaming movies","type":"select","choices":["Yes","No","No internet service"]},
    {"name":"Contract","label":"Contract","type":"select","choices":["Month-to-month","One year","Two year"]},
    {"name":"PaperlessBilling","label":"Paperless billing","type":"select","choices":["Yes","No"]},
    {"name":"PaymentMethod","label":"Payment method","type":"select","choices":["Electronic check","Mailed check","Bank transfer (automatic)","Credit card (automatic)"]},
    {"name":"MonthlyCharges","label":"Monthly charges (USD)","type":"number","min":0,"step":"0.01"},
    {"name":"TotalCharges","label":"Total charges (USD)","type":"number","min":0,"step":"0.01"},
]
FEATURE_COLUMNS = [field["name"] for field in FEATURE_FIELDS]
CATEGORICAL_FEATURES = [field["name"] for field in FEATURE_FIELDS if field["type"] == "select"]
NUMERIC_FEATURES = [field["name"] for field in FEATURE_FIELDS if field["type"] != "select"]
