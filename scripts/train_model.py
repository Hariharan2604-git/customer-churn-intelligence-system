"""Train and select a ChurnIQ model with separate train/validation/test data."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from feature_schema import CATEGORICAL_FEATURES, FEATURE_COLUMNS, NUMERIC_FEATURES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = PROJECT_ROOT / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "model" / "best_customer_churn_model.pkl"
RANDOM_STATE = 42


def build_preprocessor() -> ColumnTransformer:
    """Create preprocessing fitted only on the relevant training fold."""
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("numeric", numeric, NUMERIC_FEATURES),
        ("categorical", categorical, CATEGORICAL_FEATURES),
    ])


def candidate_models() -> dict:
    """Return deterministic candidate classifiers for validation comparison."""
    return {
        "Decision Tree": DecisionTreeClassifier(
            max_depth=5,
            min_samples_leaf=20,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=350,
            min_samples_leaf=3,
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
        "Extra Trees": ExtraTreesClassifier(
            n_estimators=350,
            min_samples_leaf=3,
            class_weight="balanced",
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
        "Gradient Boosting": GradientBoostingClassifier(random_state=RANDOM_STATE),
        "Support Vector Machine": SVC(
            C=2.0,
            kernel="rbf",
            probability=True,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
    }


def positive_class_probabilities(model, features: pd.DataFrame):
    """Return predicted probabilities for the churn (1) class."""
    positive_index = list(model.classes_).index(1)
    return model.predict_proba(features)[:, positive_index]


def calculate_metrics(actual, predicted, probabilities) -> dict:
    return {
        "accuracy": float(accuracy_score(actual, predicted)),
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(actual, probabilities)),
    }


def train(dataset_path: Path, output_path: Path) -> dict:
    """Select by validation ROC-AUC, refit on development data, and test once."""
    if not dataset_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}. Download the IBM Telco CSV first."
        )

    dataset = pd.read_csv(dataset_path)
    required = set(FEATURE_COLUMNS) | {"Churn"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")

    features = dataset.loc[:, FEATURE_COLUMNS].copy()
    for column in NUMERIC_FEATURES:
        features[column] = pd.to_numeric(features[column], errors="coerce")

    target = dataset["Churn"].astype(str).str.strip().map({"No": 0, "Yes": 1})
    valid_rows = target.notna()
    features = features.loc[valid_rows].reset_index(drop=True)
    target = target.loc[valid_rows].astype(int).reset_index(drop=True)
    if target.nunique() != 2:
        raise ValueError("The dataset must contain both Churn classes: Yes and No.")

    x_development, x_test, y_development, y_test = train_test_split(
        features,
        target,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=target,
    )
    x_train, x_validation, y_train, y_validation = train_test_split(
        x_development,
        y_development,
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=y_development,
    )

    validation_scores = {}
    fitted_candidates = {}
    for name, estimator in candidate_models().items():
        pipeline = Pipeline([
            ("preprocessor", build_preprocessor()),
            ("classifier", estimator),
        ])
        pipeline.fit(x_train, y_train)
        probabilities = positive_class_probabilities(pipeline, x_validation)
        validation_scores[name] = float(roc_auc_score(y_validation, probabilities))
        fitted_candidates[name] = estimator

    selected_name = max(validation_scores, key=validation_scores.get)
    selected_estimator = fitted_candidates[selected_name]
    final_model = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", selected_estimator),
    ])
    final_model.fit(x_development, y_development)

    test_predictions = final_model.predict(x_test)
    test_probabilities = positive_class_probabilities(final_model, x_test)
    test_metrics = calculate_metrics(y_test, test_predictions, test_probabilities)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_model, output_path)
    metadata = {
        "selected_model": selected_name,
        "selection_metric": "validation ROC-AUC",
        "validation_roc_auc_by_model": validation_scores,
        "scikit_learn_version": sklearn.__version__,
        "joblib_version": joblib.__version__,
        "dataset_filename": dataset_path.name,
        "dataset_rows": int(len(dataset)),
        "random_state": RANDOM_STATE,
        "split": {
            "train_rows": int(len(x_train)),
            "validation_rows": int(len(x_validation)),
            "test_rows": int(len(x_test)),
            "strategy": "stratified 60/20/20 train/validation/test",
        },
        "feature_columns": FEATURE_COLUMNS,
        "test_metrics": test_metrics,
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
    print(f"Selected model: {result['selected_model']}")
    print("Validation ROC-AUC:")
    for model_name, score in sorted(
        result["validation_roc_auc_by_model"].items(), key=lambda item: item[1], reverse=True
    ):
        print(f"  {model_name}: {score:.4f}")
    print("Untouched test metrics:")
    for metric, value in result["test_metrics"].items():
        print(f"  {metric}: {value:.4f}")
    print(f"Saved model: {result['model_path']}")
    print(f"Saved metadata: {result['metadata_path']}")


if __name__ == "__main__":
    main()
