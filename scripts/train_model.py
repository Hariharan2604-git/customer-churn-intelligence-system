"""Train ChurnIQ's Decision Tree pipeline from a local IBM Telco CSV."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from feature_schema import CATEGORICAL_FEATURES, FEATURE_COLUMNS, NUMERIC_FEATURES

DEFAULT_DATASET = PROJECT_ROOT / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "model" / "best_customer_churn_model.pkl"


def build_pipeline() -> Pipeline:
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    processor = ColumnTransformer([
        ("numeric", numeric, NUMERIC_FEATURES),
        ("categorical", categorical, CATEGORICAL_FEATURES),
    ])
    return Pipeline([
        ("preprocessor", processor),
        ("classifier", DecisionTreeClassifier(random_state=42)),
    ])


def train(dataset_path: Path, output_path: Path) -> dict:
    if not dataset_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}. Download the IBM Telco CSV first.")
    dataset = pd.read_csv(dataset_path)
    missing = sorted((set(FEATURE_COLUMNS) | {"Churn"}).difference(dataset.columns))
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")
    features = dataset.loc[:, FEATURE_COLUMNS].copy()
    for column in NUMERIC_FEATURES:
        features[column] = pd.to_numeric(features[column], errors="coerce")
    target = dataset["Churn"].astype(str).str.strip().map({"No": 0, "Yes": 1})
    valid = target.notna()
    features = features.loc[valid].reset_index(drop=True)
    target = target.loc[valid].astype(int).reset_index(drop=True)
    if target.nunique() != 2:
        raise ValueError("The dataset must contain both Churn classes: Yes and No.")
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.20, random_state=42, stratify=target
    )
    model = build_pipeline()
    model.fit(x_train, y_train)
    predicted = model.predict(x_test)
    probabilities = model.predict_proba(x_test)[:, list(model.classes_).index(1)]
    metrics = {
        "accuracy": float(accuracy_score(y_test, predicted)),
        "precision": float(precision_score(y_test, predicted, zero_division=0)),
        "recall": float(recall_score(y_test, predicted, zero_division=0)),
        "f1": float(f1_score(y_test, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)
    metadata = {
        "model": "DecisionTreeClassifier with preprocessing Pipeline",
        "scikit_learn_version": sklearn.__version__,
        "dataset_filename": dataset_path.name,
        "random_state": 42,
        "training_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "feature_columns": FEATURE_COLUMNS,
        "metrics": metrics,
    }
    metadata_path = output_path.parent / "model_metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return {"model_path": str(output_path), "metadata_path": str(metadata_path), **metadata}


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the ChurnIQ customer churn model.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATASET, help="Path to the IBM Telco CSV.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Path for the joblib model.")
    args = parser.parse_args()
    result = train(args.data, args.output)
    print(f"Saved model: {result['model_path']}")
    print(f"Saved metadata: {result['metadata_path']}")
    for metric, value in result["metrics"].items():
        print(f"{metric}: {value:.4f}")


if __name__ == "__main__":
    main()
