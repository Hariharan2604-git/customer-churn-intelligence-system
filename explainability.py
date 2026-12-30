"""SHAP explanations for ChurnIQ's fitted scikit-learn tree pipeline."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from feature_schema import FEATURE_COLUMNS, FEATURE_FIELDS


class ExplainabilityUnavailable(RuntimeError):
    """Raised when a reliable SHAP explanation cannot be constructed."""


class ShapExplainability:
    """Probability-scale TreeSHAP explanations mapped back to input features."""

    def __init__(self, model, background_frame: pd.DataFrame, global_frame: pd.DataFrame):
        try:
            import shap
        except ImportError as exc:
            raise ExplainabilityUnavailable(
                "SHAP is not installed. Run python -m pip install -r requirements-dev.txt."
            ) from exc

        if not hasattr(model, "named_steps"):
            raise ExplainabilityUnavailable("The saved model is not a supported fitted pipeline.")
        self.preprocessor = model.named_steps.get("preprocessor")
        self.classifier = model.named_steps.get("classifier")
        if self.preprocessor is None or self.classifier is None:
            raise ExplainabilityUnavailable(
                "The model pipeline must contain preprocessor and classifier steps."
            )

        classes = list(getattr(self.classifier, "classes_", []))
        self.positive_class_index = next(
            (index for index, value in enumerate(classes) if str(value).strip() in {"1", "True", "true"}),
            None,
        )
        if self.positive_class_index is None:
            raise ExplainabilityUnavailable("The classifier does not expose a churn-positive class.")

        self.feature_names = list(self.preprocessor.get_feature_names_out())
        self.source_feature_indices = self._map_transformed_features()
        self.background_frame = background_frame.loc[:, FEATURE_COLUMNS].copy()
        self.global_frame = global_frame.loc[:, FEATURE_COLUMNS].copy()

        transformed_background = self._transform(self.background_frame)
        if transformed_background.shape[0] == 0:
            raise ExplainabilityUnavailable("No background rows are available for SHAP.")

        try:
            self.explainer = shap.TreeExplainer(
                self.classifier,
                data=transformed_background,
                model_output="probability",
                feature_perturbation="interventional",
            )
        except Exception as exc:
            raise ExplainabilityUnavailable(
                "SHAP TreeExplainer could not initialize for the saved model."
            ) from exc

    @staticmethod
    def _dense(values):
        return values.toarray() if hasattr(values, "toarray") else np.asarray(values)

    def _transform(self, frame: pd.DataFrame) -> np.ndarray:
        ordered = frame.loc[:, FEATURE_COLUMNS]
        transformed = self.preprocessor.transform(ordered)
        return self._dense(transformed)

    def _map_transformed_features(self) -> dict[str, list[int]]:
        mapping = {name: [] for name in FEATURE_COLUMNS}
        for index, transformed_name in enumerate(self.feature_names):
            clean_name = str(transformed_name).split("__", 1)[-1]
            matches = [
                feature for feature in FEATURE_COLUMNS
                if clean_name == feature or clean_name.startswith(feature + "_")
            ]
            if not matches:
                raise ExplainabilityUnavailable(
                    f"Could not map transformed model feature {transformed_name!r} to an input field."
                )
            mapping[max(matches, key=len)].append(index)

        missing = [name for name, indices in mapping.items() if not indices]
        if missing:
            raise ExplainabilityUnavailable(
                "The fitted pipeline is missing input features: " + ", ".join(missing)
            )
        return mapping

    def _positive_shap_output(self, rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        try:
            explanation = self.explainer(rows)
        except Exception as exc:
            raise ExplainabilityUnavailable("SHAP could not explain this model input.") from exc

        values = np.asarray(explanation.values, dtype=float)
        base_values = np.asarray(explanation.base_values, dtype=float)

        if values.ndim == 3:
            values = values[:, :, self.positive_class_index]
        if values.ndim != 2:
            raise ExplainabilityUnavailable("SHAP returned an unsupported value shape.")

        if base_values.ndim == 2:
            base_values = base_values[:, self.positive_class_index]
        base_values = np.asarray(base_values, dtype=float).reshape(-1)
        if base_values.size == 1 and values.shape[0] > 1:
            base_values = np.repeat(base_values, values.shape[0])
        if base_values.size != values.shape[0]:
            raise ExplainabilityUnavailable("SHAP returned an invalid baseline shape.")
        if values.shape[1] != len(self.feature_names):
            raise ExplainabilityUnavailable("SHAP output does not match the transformed feature schema.")
        if not np.isfinite(values).all() or not np.isfinite(base_values).all():
            raise ExplainabilityUnavailable("SHAP returned non-finite feature contributions.")
        return values, base_values

    def _group_contributions(self, values: np.ndarray) -> np.ndarray:
        grouped = np.zeros((values.shape[0], len(FEATURE_COLUMNS)), dtype=float)
        for position, feature in enumerate(FEATURE_COLUMNS):
            grouped[:, position] = values[:, self.source_feature_indices[feature]].sum(axis=1)
        return grouped

    def _probabilities(self, transformed_rows: np.ndarray) -> np.ndarray:
        probabilities = np.asarray(self.classifier.predict_proba(transformed_rows), dtype=float)
        result = probabilities[:, self.positive_class_index]
        if not np.isfinite(result).all() or ((result < 0) | (result > 1)).any():
            raise ExplainabilityUnavailable("The classifier returned invalid probabilities.")
        return result

    def explain(self, input_frame: pd.DataFrame) -> dict:
        """Explain one customer row in churn-probability percentage points."""
        if len(input_frame) != 1:
            raise ValueError("A local explanation requires exactly one customer row.")
        return self.explain_many(input_frame, chunk_size=1)[0]

    def explain_many(
        self,
        input_frame: pd.DataFrame,
        chunk_size: int = 50,
    ) -> list[dict]:
        """Explain multiple rows in bounded chunks to control memory use."""
        ordered = input_frame.loc[:, FEATURE_COLUMNS].copy()
        if ordered.empty:
            return []
        if chunk_size < 1:
            raise ValueError("chunk_size must be at least one.")

        labels = {field["name"]: field["label"] for field in FEATURE_FIELDS}
        results = []
        for start in range(0, len(ordered), chunk_size):
            chunk = ordered.iloc[start:start + chunk_size]
            transformed = self._transform(chunk)
            shap_values, base_values = self._positive_shap_output(transformed)
            grouped = self._group_contributions(shap_values)
            probabilities = self._probabilities(transformed)

            for row_index in range(len(chunk)):
                contributions = []
                raw_values = chunk.iloc[row_index].to_dict()
                for feature_index, name in enumerate(FEATURE_COLUMNS):
                    impact = float(grouped[row_index, feature_index] * 100.0)
                    value = raw_values[name]
                    if isinstance(value, (float, np.floating)) and math.isfinite(float(value)):
                        value = round(float(value), 3)
                    contributions.append({
                        "key": name,
                        "feature": labels.get(name, name),
                        "value": str(value),
                        "impact_percentage_points": round(impact, 4),
                        "direction": "increases" if impact >= 0 else "decreases",
                    })

                contributions.sort(
                    key=lambda item: abs(item["impact_percentage_points"]),
                    reverse=True,
                )
                base_probability = float(base_values[row_index])
                probability = float(probabilities[row_index])
                reconstructed = base_probability + float(grouped[row_index].sum())
                error = abs(reconstructed - probability) * 100.0
                results.append({
                    "method": "TreeSHAP",
                    "output": "churn probability",
                    "base_probability_percent": round(base_probability * 100.0, 4),
                    "predicted_probability_percent": round(probability * 100.0, 4),
                    "reconstructed_probability_percent": round(reconstructed * 100.0, 4),
                    "additivity_error_percentage_points": round(error, 6),
                    "contributions": contributions,
                    "interpretation": (
                        "Positive contributions push the model estimate toward churn; "
                        "negative contributions push it away from churn. Contributions "
                        "are associations in this model, not causal explanations."
                    ),
                })
        return results

    def global_importance(self, limit: int = 10) -> list[dict]:
        """Rank original input fields by mean absolute grouped SHAP contribution."""
        if self.global_frame.empty:
            return []
        transformed = self._transform(self.global_frame)
        shap_values, _ = self._positive_shap_output(transformed)
        grouped = self._group_contributions(shap_values)
        mean_absolute = np.mean(np.abs(grouped), axis=0) * 100.0
        labels = {field["name"]: field["label"] for field in FEATURE_FIELDS}
        rows = [
            {
                "key": name,
                "feature": labels.get(name, name),
                "mean_absolute_impact_percentage_points": round(float(mean_absolute[index]), 4),
            }
            for index, name in enumerate(FEATURE_COLUMNS)
        ]
        rows.sort(
            key=lambda item: item["mean_absolute_impact_percentage_points"],
            reverse=True,
        )
        return rows[:max(1, min(int(limit), len(rows)))]
