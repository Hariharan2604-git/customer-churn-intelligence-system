"""Integration tests for probability-scale TreeSHAP on a fitted sklearn pipeline."""
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline

from explainability import ShapExplainability
from feature_schema import FEATURE_COLUMNS, FEATURE_FIELDS
from scripts.train_model import build_preprocessor


def synthetic_customers(rows=80, seed=42):
    random = np.random.default_rng(seed)
    columns = {}
    for field in FEATURE_FIELDS:
        name = field["name"]
        if field["type"] == "select":
            columns[name] = random.choice(field["choices"], size=rows)
        elif name == "SeniorCitizen":
            columns[name] = random.integers(0, 2, size=rows)
        elif name == "tenure":
            columns[name] = random.integers(0, 73, size=rows)
        elif name == "MonthlyCharges":
            columns[name] = random.uniform(20, 120, size=rows)
        elif name == "TotalCharges":
            columns[name] = random.uniform(20, 8000, size=rows)
        else:
            columns[name] = random.normal(10, 3, size=rows)
    return pd.DataFrame(columns, columns=FEATURE_COLUMNS)


def test_tree_shap_local_attributions_reconstruct_positive_class_probability():
    features = synthetic_customers()
    target = (
        (features["Contract"] == "Month-to-month")
        | (features["tenure"] < 18)
        | (features["MonthlyCharges"] > 85)
    ).astype(int)
    pipeline = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", GradientBoostingClassifier(
            n_estimators=8, max_depth=2, random_state=42
        )),
    ])
    pipeline.fit(features.iloc[:60], target.iloc[:60])

    service = ShapExplainability(
        pipeline,
        background_frame=features.iloc[:30],
        global_frame=features.iloc[30:60],
    )
    result = service.explain(features.iloc[[61]])

    assert result["method"] == "TreeSHAP"
    assert result["output"] == "churn probability"
    assert len(result["contributions"]) == len(FEATURE_COLUMNS)
    assert result["additivity_error_percentage_points"] < 0.01
    assert 0.0 <= result["predicted_probability_percent"] <= 100.0
    assert all("impact_percentage_points" in item for item in result["contributions"])


def test_global_tree_shap_importance_is_sorted_and_uses_original_fields():
    features = synthetic_customers()
    target = (
        (features["Contract"] == "Month-to-month")
        | (features["tenure"] < 18)
        | (features["MonthlyCharges"] > 85)
    ).astype(int)
    pipeline = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", GradientBoostingClassifier(
            n_estimators=8, max_depth=2, random_state=42
        )),
    ])
    pipeline.fit(features.iloc[:60], target.iloc[:60])

    service = ShapExplainability(
        pipeline,
        background_frame=features.iloc[:30],
        global_frame=features.iloc[30:60],
    )
    results = service.global_importance(limit=10)

    assert 1 <= len(results) <= 10
    scores = [item["mean_absolute_impact_percentage_points"] for item in results]
    assert scores == sorted(scores, reverse=True)
    assert all(item["key"] in FEATURE_COLUMNS for item in results)


def test_tree_shap_explain_many_reconstructs_probability_for_each_row():
    features = synthetic_customers()
    target = (
        (features["Contract"] == "Month-to-month")
        | (features["tenure"] < 18)
        | (features["MonthlyCharges"] > 85)
    ).astype(int)
    pipeline = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", GradientBoostingClassifier(
            n_estimators=8, max_depth=2, random_state=42
        )),
    ])
    pipeline.fit(features.iloc[:60], target.iloc[:60])

    service = ShapExplainability(
        pipeline,
        background_frame=features.iloc[:30],
        global_frame=features.iloc[30:60],
    )
    results = service.explain_many(features.iloc[60:65], chunk_size=2)

    assert len(results) == 5
    assert all(result["method"] == "TreeSHAP" for result in results)
    assert all(result["additivity_error_percentage_points"] < 0.01 for result in results)
    assert all(len(result["contributions"]) == len(FEATURE_COLUMNS) for result in results)
    assert all(
        abs(result["predicted_probability_percent"] - result["reconstructed_probability_percent"]) < 0.01
        for result in results
    )
