"""ChurnIQ Flask application. Prediction requires a trusted locally trained model."""
from __future__ import annotations

import csv
import io
import json
import math
import os
import secrets
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Blueprint, Flask, Response, current_app, jsonify, redirect, render_template, request, send_file, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import text
from werkzeug.utils import secure_filename

from feature_schema import FEATURE_COLUMNS, FEATURE_FIELDS, NUMERIC_FEATURES
from explainability import ExplainabilityUnavailable, ShapExplainability

db = SQLAlchemy()
csrf = CSRFProtect()
main = Blueprint("main", __name__)

HISTORICAL_METRICS = {"records": 7043, "retained": 5174, "churned": 1869, "churn_rate": 26.54}
MODEL_COMPARISON = [
    {"name":"Decision Tree","accuracy":.740,"precision":.507,"recall":.791,"f1":.618,"roc_auc":.828},
    {"name":"Support Vector Machine","accuracy":.744,"precision":.512,"recall":.773,"f1":.616,"roc_auc":.821},
    {"name":"Logistic Regression","accuracy":.738,"precision":.504,"recall":.783,"f1":.614,"roc_auc":.841},
    {"name":"Random Forest","accuracy":.784,"precision":.592,"recall":.602,"f1":.597,"roc_auc":.828},
    {"name":"K-Nearest Neighbors","accuracy":.765,"precision":.556,"recall":.575,"f1":.565,"roc_auc":.805},
]


class Prediction(db.Model):
    """One persisted customer assessment."""
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    contact_email = db.Column(db.String(254), nullable=True)
    predicted_churn = db.Column(db.Boolean, nullable=False)
    churn_probability = db.Column(db.Float, nullable=False)
    risk_band = db.Column(db.String(10), nullable=False)
    recommendations = db.Column(db.JSON, nullable=False)
    input_data = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)


class BatchRun(db.Model):
    """A persisted CSV batch and its prediction/explanation results."""
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    total_rows = db.Column(db.Integer, nullable=False)
    predicted_churn = db.Column(db.Integer, nullable=False)
    predicted_stay = db.Column(db.Integer, nullable=False)
    low_risk = db.Column(db.Integer, nullable=False)
    medium_risk = db.Column(db.Integer, nullable=False)
    high_risk = db.Column(db.Integer, nullable=False)
    results = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)


def create_app(test_config: dict | None = None) -> Flask:
    """Create the Flask app and local database."""
    app = Flask(__name__, instance_relative_config=True)
    model_path = Path(__file__).resolve().parent / "model" / "best_customer_churn_model.pkl"
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///churniq.sqlite"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MODEL_PATH=str(model_path),
        MODEL_METADATA_PATH=str(Path(__file__).resolve().parent / "model" / "model_metadata.json"),
        ANALYTICS_DATASET_PATH=str(Path(__file__).resolve().parent / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"),
        ITEMS_PER_PAGE=10,
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        BATCH_MAX_ROWS=500,
        BATCH_SHAP_CHUNK_SIZE=50,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "").lower() == "true",
        WTF_CSRF_ENABLED=True,
        MODEL_OBJECT=None,
    )
    if test_config:
        app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)
    app.register_blueprint(main)

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; "
            "base-uri 'self'; frame-ancestors 'none'; form-action 'self'",
        )
        return response

    with app.app_context():
        db.create_all()
    return app


def load_model():
    """Load the configured local model only; never trust external pickle/joblib files."""
    configured = current_app.config.get("MODEL_OBJECT")
    if configured is not None:
        return configured
    if current_app.extensions.get("churniq_model_checked"):
        return current_app.extensions.get("churniq_model")
    current_app.extensions["churniq_model_checked"] = True
    model_file = Path(current_app.config["MODEL_PATH"])
    if not model_file.is_file():
        current_app.extensions["churniq_model"] = None
        return None
    try:
        model = joblib.load(model_file)
    except Exception:
        current_app.logger.exception("The local ChurnIQ model artifact could not be loaded.")
        model = None
    current_app.extensions["churniq_model"] = model
    return model



ANALYTICS_COLUMNS = ["Churn", "Contract", "tenure", "PaymentMethod", "InternetService"]
METRIC_NAMES = ("accuracy", "precision", "recall", "f1", "roc_auc")


def _empty_cohort(reason: str) -> dict:
    return {
        "available": False,
        "reason": reason,
        "summary": {"total": 0, "churned": 0, "retained": 0, "churn_rate": 0.0},
        "segments": {"contract": [], "tenure": [], "payment_method": [], "internet_service": []},
    }


def _segment_churn_rates(frame: pd.DataFrame, column: str) -> list[dict]:
    values = frame[column].fillna("Unknown").astype(str).replace("", "Unknown")
    grouped = (
        pd.DataFrame({"segment": values, "churn": frame["churn_flag"]})
        .groupby("segment", dropna=False)["churn"]
        .agg(["count", "sum", "mean"])
        .reset_index()
        .sort_values("segment")
    )
    return [
        {
            "label": str(row["segment"]),
            "customers": int(row["count"]),
            "churned": int(row["sum"]),
            "churn_rate": round(float(row["mean"]) * 100.0, 2),
        }
        for _, row in grouped.iterrows()
    ]


def load_cohort_analytics() -> dict:
    """Return aggregate-only historical cohort figures from the local IBM CSV."""
    path = Path(current_app.config["ANALYTICS_DATASET_PATH"])
    try:
        stat = path.stat()
    except OSError:
        return _empty_cohort(
            "Dataset CSV not found. Place WA_Fn-UseC_-Telco-Customer-Churn.csv in data/."
        )
    cache_key = (str(path.resolve()), stat.st_mtime_ns, stat.st_size)
    cached = current_app.extensions.get("churniq_cohort_cache")
    if cached and cached.get("key") == cache_key:
        return cached["value"]
    try:
        frame = pd.read_csv(path, usecols=ANALYTICS_COLUMNS)
        frame["churn_flag"] = frame["Churn"].astype(str).str.strip().map({"No": 0, "Yes": 1})
        frame = frame.loc[frame["churn_flag"].notna()].copy()
        if frame.empty:
            return _empty_cohort("The dataset contains no valid Yes/No churn labels.")
        frame["tenure"] = pd.to_numeric(frame["tenure"], errors="coerce")
        bands = pd.cut(
            frame["tenure"], bins=[-0.01, 12, 24, 48, 72],
            labels=["0–12 months", "13–24 months", "25–48 months", "49–72 months"],
            include_lowest=True,
        )
        frame["tenure_band"] = bands.astype("object").where(bands.notna(), "Unknown")
        total = int(len(frame))
        churned = int(frame["churn_flag"].sum())
        result = {
            "available": True,
            "reason": None,
            "summary": {
                "total": total, "churned": churned, "retained": total - churned,
                "churn_rate": round(churned / total * 100.0, 2),
            },
            "segments": {
                "contract": _segment_churn_rates(frame, "Contract"),
                "tenure": _segment_churn_rates(frame, "tenure_band"),
                "payment_method": _segment_churn_rates(frame, "PaymentMethod"),
                "internet_service": _segment_churn_rates(frame, "InternetService"),
            },
        }
    except (OSError, ValueError, KeyError, pd.errors.ParserError):
        current_app.logger.exception("ChurnIQ cohort analytics could not be generated.")
        return _empty_cohort("The local CSV could not be read or is missing required columns.")
    current_app.extensions["churniq_cohort_cache"] = {"key": cache_key, "value": result}
    return result


def load_model_metadata() -> dict:
    """Read metrics emitted by the local model training script."""
    path = Path(current_app.config["MODEL_METADATA_PATH"])
    if not path.is_file():
        return {"available": False, "name": None, "metrics": {}}
    try:
        metadata = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        current_app.logger.exception("ChurnIQ model metadata could not be read.")
        return {"available": False, "name": None, "metrics": {}}
    raw_metrics = metadata.get("test_metrics") or metadata.get("metrics") or {}
    metrics = {}
    for metric in METRIC_NAMES:
        try:
            value = float(raw_metrics[metric])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(value) and 0.0 <= value <= 1.0:
            metrics[metric] = value
    return {
        "available": bool(metrics),
        "name": metadata.get("selected_model") or metadata.get("model"),
        "metrics": metrics,
        "scikit_learn_version": metadata.get("scikit_learn_version"),
    }


def build_prediction_analytics() -> dict:
    """Aggregate saved assessment records for dashboard chart data."""
    records = Prediction.query.order_by(Prediction.created_at.asc()).all()
    total = len(records)
    churned = sum(1 for row in records if row.predicted_churn)
    average = sum(float(row.churn_probability) for row in records) / total if total else 0.0
    risk_counts = Counter((row.risk_band or "Unknown").title() for row in records)
    now = datetime.now(timezone.utc)
    current_index = now.year * 12 + now.month - 1
    months = []
    for offset in range(11, -1, -1):
        year, month_zero = divmod(current_index - offset, 12)
        months.append((f"{year:04d}-{month_zero + 1:02d}", year, month_zero + 1))
    monthly_counts = Counter()
    monthly_churn = Counter()
    for row in records:
        stamp = row.created_at
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        key = stamp.strftime("%Y-%m")
        monthly_counts[key] += 1
        if row.predicted_churn:
            monthly_churn[key] += 1
    trend = [
        {
            "month": key,
            "label": datetime(year, month, 1).strftime("%b %y"),
            "assessments": int(monthly_counts[key]),
            "predicted_churn": int(monthly_churn[key]),
        }
        for key, year, month in months
    ]
    return {
        "summary": {
            "total": total, "predicted_churn": churned, "predicted_stay": total - churned,
            "average_probability": round(average * 100.0, 2),
        },
        "outcomes": [
            {"label": "Predicted churn", "count": churned},
            {"label": "Predicted stay", "count": total - churned},
        ],
        "risk_distribution": [
            {"label": name, "count": int(risk_counts[name])}
            for name in ("Low", "Medium", "High")
        ],
        "trend": trend,
    }




def get_explainability_service() -> ShapExplainability:
    """Build or reuse a cached TreeSHAP service using the local cohort as background."""
    model = load_model()
    if model is None:
        raise ExplainabilityUnavailable("The local trained model is not available.")

    dataset_path = Path(current_app.config["ANALYTICS_DATASET_PATH"])
    try:
        stat = dataset_path.stat()
    except OSError as exc:
        raise ExplainabilityUnavailable(
            "The IBM Telco CSV is required as a reference population for SHAP explanations."
        ) from exc

    cache_key = (id(model), str(dataset_path.resolve()), stat.st_mtime_ns, stat.st_size)
    cached = current_app.extensions.get("churniq_shap_service")
    if cached and cached.get("key") == cache_key:
        return cached["service"]

    try:
        frame = pd.read_csv(dataset_path, usecols=FEATURE_COLUMNS)
        for column in NUMERIC_FEATURES:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
        frame = frame.dropna(how="all", subset=FEATURE_COLUMNS)
        if frame.empty:
            raise ExplainabilityUnavailable("The local CSV contains no usable reference rows.")

        background = frame.sample(n=min(100, len(frame)), random_state=42)
        global_rows = frame.sample(n=min(250, len(frame)), random_state=73)
        service = ShapExplainability(model, background, global_rows)
    except ExplainabilityUnavailable:
        raise
    except (OSError, ValueError, KeyError, pd.errors.ParserError) as exc:
        current_app.logger.exception("ChurnIQ could not prepare SHAP reference data.")
        raise ExplainabilityUnavailable(
            "The local IBM CSV could not be prepared for SHAP explanations."
        ) from exc

    current_app.extensions["churniq_shap_service"] = {
        "key": cache_key,
        "service": service,
    }
    return service


def validate_submission(form):
    """Validate metadata and all 19 model features before inference."""
    errors = []
    customer_name = (form.get("customer_name") or "").strip()
    contact_email = (form.get("contact_email") or "").strip()
    if not customer_name:
        errors.append("Customer reference is required.")
    elif len(customer_name) > 100:
        errors.append("Customer reference must be 100 characters or fewer.")
    if len(contact_email) > 254:
        errors.append("Email address must be 254 characters or fewer.")
    elif contact_email and ("@" not in contact_email or "." not in contact_email.rsplit("@", 1)[-1]):
        errors.append("Enter a valid email address or leave the field blank.")

    features = {}
    for field in FEATURE_FIELDS:
        name, label = field["name"], field["label"]
        raw = (form.get(name) or "").strip()
        if not raw:
            errors.append(f"{label} is required.")
            continue
        if field["type"] == "select":
            if raw not in field["choices"]:
                errors.append(f"Choose a valid value for {label}.")
            else:
                features[name] = raw
            continue
        try:
            value = float(raw)
        except (TypeError, ValueError):
            errors.append(f"{label} must be numeric.")
            continue
        if not math.isfinite(value):
            errors.append(f"{label} must be a finite number.")
            continue
        if field["type"] == "integer":
            if not value.is_integer():
                errors.append(f"{label} must be a whole number.")
                continue
            value = int(value)
        if name == "SeniorCitizen" and value not in (0, 1):
            errors.append("Senior citizen must be 0 or 1.")
            continue
        if name == "tenure" and not 0 <= value <= 72:
            errors.append("Tenure must be between 0 and 72 months.")
            continue
        if name in {"MonthlyCharges", "TotalCharges"} and value < 0:
            errors.append(f"{label} cannot be negative.")
            continue
        features[name] = value
    return {"customer_name": customer_name, "contact_email": contact_email or None}, features, errors


def risk_band(probability: float) -> str:
    if probability < 0.40:
        return "Low"
    if probability < 0.70:
        return "Medium"
    return "High"


def build_recommendations(features: dict, probability: float) -> list[str]:
    """Provide rule-based review prompts, not causal explanations or guarantees."""
    suggestions = []
    if probability >= 0.70:
        suggestions.append("Arrange a human-led account review before deciding whether to intervene.")
    elif probability >= 0.40:
        suggestions.append("Review the account at the next appropriate customer-success checkpoint.")
    else:
        suggestions.append("Continue normal service monitoring; this model estimate is not a guarantee.")
    if features["Contract"] == "Month-to-month":
        suggestions.append("Explain available contract options and their trade-offs without pressuring the customer.")
    if features["tenure"] <= 12:
        suggestions.append("Review onboarding and the early-service experience for avoidable friction.")
    if features["InternetService"] != "No" and features["TechSupport"] == "No":
        suggestions.append("Share information about available technical-support options.")
    return suggestions


def score_customer(model, features: dict) -> tuple[bool, float]:
    """Build a named one-row frame and extract the probability for churn=1."""
    frame = pd.DataFrame([{name: features[name] for name in FEATURE_COLUMNS}], columns=FEATURE_COLUMNS)
    predicted_label = model.predict(frame)[0]
    classes = list(getattr(model, "classes_", [0, 1]))
    positive_index = next(
        (i for i, label in enumerate(classes) if str(label).strip().lower() in {"1", "yes", "true"}),
        None,
    )
    if positive_index is None:
        raise ValueError("The model does not expose a positive churn class.")
    probabilities = np.asarray(model.predict_proba(frame)[0], dtype=float)
    if positive_index >= len(probabilities):
        raise ValueError("The model returned an invalid probability array.")
    probability = float(probabilities[positive_index])
    if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
        raise ValueError("The model returned an invalid churn probability.")
    return str(predicted_label).strip().lower() in {"1", "yes", "true"}, probability


def score_customers(model, feature_frame: pd.DataFrame) -> list[tuple[bool, float]]:
    """Score an ordered frame in one model call and extract churn probabilities."""
    frame = feature_frame.loc[:, FEATURE_COLUMNS]
    if frame.empty:
        return []
    classes = list(getattr(model, "classes_", [0, 1]))
    positive_index = next(
        (i for i, label in enumerate(classes) if str(label).strip().lower() in {"1", "yes", "true"}),
        None,
    )
    if positive_index is None:
        raise ValueError("The model does not expose a positive churn class.")
    labels = np.asarray(model.predict(frame)).reshape(-1)
    probabilities = np.asarray(model.predict_proba(frame), dtype=float)
    if labels.size != len(frame) or probabilities.ndim != 2:
        raise ValueError("The model returned an invalid batch prediction shape.")
    if probabilities.shape[0] != len(frame) or positive_index >= probabilities.shape[1]:
        raise ValueError("The model returned an invalid batch probability array.")
    positive_probabilities = probabilities[:, positive_index]
    if not np.isfinite(positive_probabilities).all():
        raise ValueError("The model returned non-finite churn probabilities.")
    if ((positive_probabilities < 0.0) | (positive_probabilities > 1.0)).any():
        raise ValueError("The model returned probabilities outside 0 and 1.")
    return [
        (str(label).strip().lower() in {"1", "yes", "true"}, float(probability))
        for label, probability in zip(labels, positive_probabilities)
    ]




def parse_batch_upload(file_storage) -> tuple[list[dict], list[str], str]:
    """Parse and validate every CSV row before performing model inference."""
    original_name = (file_storage.filename or "").replace("\\", "/").split("/")[-1]
    filename = secure_filename(original_name) or "customer-upload.csv"
    if not original_name or not original_name.lower().endswith(".csv"):
        return [], ["Upload a .csv file."], filename
    try:
        frame = pd.read_csv(
            file_storage.stream,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
            nrows=current_app.config["BATCH_MAX_ROWS"] + 1,
        )
    except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError, ValueError):
        return [], ["The uploaded file is not a readable UTF-8 CSV."], filename

    if frame.empty:
        return [], ["The CSV contains no customer rows."], filename
    if len(frame) > current_app.config["BATCH_MAX_ROWS"]:
        return [], [
            f"The batch limit is {current_app.config['BATCH_MAX_ROWS']} customer rows per upload."
        ], filename

    frame.columns = [str(column).strip() for column in frame.columns]
    if frame.columns.duplicated().any():
        return [], ["The CSV contains duplicate column names after trimming spaces."], filename

    optional_columns = {"customer_name", "customerID", "customer_id", "contact_email", "Churn"}
    missing = [name for name in FEATURE_COLUMNS if name not in frame.columns]
    unexpected = [
        name for name in frame.columns
        if name not in FEATURE_COLUMNS and name not in optional_columns
    ]
    errors = []
    if missing:
        errors.append("Missing required model columns: " + ", ".join(missing))
    if unexpected:
        errors.append("Unsupported columns: " + ", ".join(unexpected))
    if errors:
        errors.append("Download the CSV template to see the accepted column names.")
        return [], errors, filename

    prepared = []
    validation_errors = []
    for index, row in frame.iterrows():
        values = {str(key): str(value).strip() for key, value in row.to_dict().items()}
        customer_name = (
            values.get("customer_name")
            or values.get("customerID")
            or values.get("customer_id")
            or f"Batch customer {index + 1:04d}"
        )
        form_values = {
            "customer_name": customer_name,
            "contact_email": values.get("contact_email", ""),
            **{name: values.get(name, "") for name in FEATURE_COLUMNS},
        }
        customer, features, row_errors = validate_submission(form_values)
        if row_errors:
            validation_errors.extend(
                [f"CSV row {index + 2}: {message}" for message in row_errors]
            )
            if len(validation_errors) >= 30:
                break
            continue
        prepared.append({
            "customer_name": customer["customer_name"],
            "contact_email": customer["contact_email"],
            "features": features,
        })

    if validation_errors:
        errors = validation_errors[:30]
        if len(validation_errors) >= 30:
            errors.append("Additional validation errors omitted. Correct the file and upload again.")
        return [], errors, filename
    return prepared, [], filename


def csv_safe_text(value) -> str:
    """Prefix formula-like text cells to reduce spreadsheet formula injection risk."""
    text_value = "" if value is None else str(value)
    if text_value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text_value
    return text_value




def render_prediction_form(values=None, errors=None, status=200):
    return render_template(
        "predict.html", feature_fields=FEATURE_FIELDS, values=values or {},
        errors=errors or [], model_available=load_model() is not None,
    ), status


@main.get("/")
def dashboard():
    recent = Prediction.query.order_by(Prediction.created_at.desc()).limit(5).all()
    return render_template(
        "dashboard.html",
        cohort=load_cohort_analytics(),
        analytics=build_prediction_analytics(),
        model=load_model_metadata(),
        total_assessments=Prediction.query.count(),
        recent_predictions=recent,
        model_available=load_model() is not None,
    )


@main.get("/api/analytics")
def analytics_api():
    """Return aggregate-only cohort, model and saved-assessment analytics."""
    return jsonify({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "assessments": build_prediction_analytics(),
        "cohort": load_cohort_analytics(),
        "model": load_model_metadata(),
    })


@main.get("/api/explainability")
def global_explainability_api():
    """Return global mean-absolute TreeSHAP drivers from the local cohort sample."""
    try:
        service = get_explainability_service()
        return jsonify({
            "available": True,
            "method": "TreeSHAP",
            "reference_rows": int(len(service.global_frame)),
            "output": "churn probability",
            "features": service.global_importance(limit=10),
        })
    except ExplainabilityUnavailable as exc:
        return jsonify({"available": False, "reason": str(exc), "features": []}), 503
    except Exception:
        current_app.logger.exception("ChurnIQ global SHAP analysis failed.")
        return jsonify({
            "available": False,
            "reason": "Global SHAP analysis could not be computed for this model.",
            "features": [],
        }), 503


@main.get("/api/explanations/<int:prediction_id>")
def local_explanation_api(prediction_id: int):
    """Return local TreeSHAP contributions for one saved assessment, without PII."""
    record = db.session.get(Prediction, prediction_id)
    if record is None:
        return jsonify({"available": False, "reason": "Assessment not found."}), 404
    try:
        service = get_explainability_service()
        frame = pd.DataFrame([record.input_data], columns=FEATURE_COLUMNS)
        explanation = service.explain(frame)
        explanation.update({
            "available": True,
            "prediction_id": record.id,
            "predicted_outcome": "Churn" if record.predicted_churn else "Stay",
            "stored_probability_percent": round(record.churn_probability * 100.0, 4),
        })
        return jsonify(explanation)
    except ExplainabilityUnavailable as exc:
        return jsonify({"available": False, "reason": str(exc)}), 503
    except Exception:
        current_app.logger.exception("ChurnIQ local SHAP explanation failed.")
        return jsonify({
            "available": False,
            "reason": "This assessment could not be explained by the current model.",
        }), 503



@main.get("/batch/template")
def batch_template():
    """Download a one-row synthetic CSV showing the required upload schema."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["customer_name", "contact_email", *FEATURE_COLUMNS])
    writer.writerow([
        "Demo batch customer 001", "",
        "Female", "0", "Yes", "No", "8", "Yes", "No", "Fiber optic",
        "No", "Yes", "No", "No", "Yes", "Yes", "Month-to-month", "Yes",
        "Electronic check", "89.90", "719.20",
    ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="churniq_batch_template.csv"'},
    )


@main.route("/batch", methods=["GET", "POST"])
def batch_predict():
    """Validate, score and explain a CSV batch before persisting one atomic batch run."""
    if request.method == "GET":
        return render_template(
            "batch.html",
            errors=[],
            model_available=load_model() is not None,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        )

    upload = request.files.get("file")
    if upload is None or not upload.filename:
        return render_template(
            "batch.html",
            errors=["Choose a CSV file to upload."],
            model_available=load_model() is not None,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        ), 400

    prepared, errors, filename = parse_batch_upload(upload)
    if errors:
        return render_template(
            "batch.html",
            errors=errors,
            model_available=load_model() is not None,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        ), 400

    model = load_model()
    if model is None:
        return render_template(
            "batch.html",
            errors=["The trained model is unavailable. Train the local model before uploading a batch."],
            model_available=False,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        ), 503

    feature_frame = pd.DataFrame(
        [row["features"] for row in prepared],
        columns=FEATURE_COLUMNS,
    )
    try:
        predictions = score_customers(model, feature_frame)
        explanations = get_explainability_service().explain_many(
            feature_frame,
            chunk_size=current_app.config["BATCH_SHAP_CHUNK_SIZE"],
        )
        if len(predictions) != len(prepared) or len(explanations) != len(prepared):
            raise ValueError("The model or SHAP service returned an incomplete batch.")
    except ExplainabilityUnavailable as exc:
        return render_template(
            "batch.html",
            errors=[str(exc)],
            model_available=True,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        ), 503
    except Exception:
        current_app.logger.exception("ChurnIQ batch scoring or SHAP explanation failed.")
        return render_template(
            "batch.html",
            errors=["The batch could not be scored and explained. No batch results were saved."],
            model_available=True,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        ), 503

    results = []
    for index, (customer, prediction, explanation) in enumerate(
        zip(prepared, predictions, explanations),
        start=1,
    ):
        predicted_churn, probability = prediction
        results.append({
            "row_number": index,
            "customer_name": customer["customer_name"],
            "contact_email": customer["contact_email"],
            "input_data": customer["features"],
            "predicted_churn": bool(predicted_churn),
            "predicted_outcome": "Churn" if predicted_churn else "Stay",
            "churn_probability": float(probability),
            "risk_band": risk_band(probability),
            "shap_baseline_percent": float(explanation["base_probability_percent"]),
            "shap_additivity_error_percentage_points": float(
                explanation["additivity_error_percentage_points"]
            ),
            "top_features": explanation["contributions"][:3],
        })

    churn_count = sum(1 for row in results if row["predicted_churn"])
    risk_counts = Counter(row["risk_band"] for row in results)
    batch = BatchRun(
        filename=filename,
        total_rows=len(results),
        predicted_churn=churn_count,
        predicted_stay=len(results) - churn_count,
        low_risk=risk_counts["Low"],
        medium_risk=risk_counts["Medium"],
        high_risk=risk_counts["High"],
        results=results,
    )
    try:
        db.session.add(batch)
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("ChurnIQ could not persist the completed batch.")
        return render_template(
            "batch.html",
            errors=["The batch was processed but could not be saved to the local database."],
            model_available=True,
            max_rows=current_app.config["BATCH_MAX_ROWS"],
            feature_columns=FEATURE_COLUMNS,
        ), 500

    return redirect(url_for("main.batch_detail", batch_id=batch.id))


@main.get("/batch/<int:batch_id>")
def batch_detail(batch_id: int):
    batch = db.session.get(BatchRun, batch_id)
    if batch is None:
        return render_template("404.html"), 404
    return render_template("batch_detail.html", batch=batch)


@main.get("/batch/<int:batch_id>/download")
def batch_download(batch_id: int):
    """Export saved batch predictions and top SHAP drivers as a spreadsheet-ready CSV."""
    batch = db.session.get(BatchRun, batch_id)
    if batch is None:
        return render_template("404.html"), 404

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    headers = [
        "row_number", "customer_reference", "contact_email", "predicted_outcome",
        "churn_probability_percent", "risk_band", *FEATURE_COLUMNS,
        "shap_baseline_probability_percent", "shap_additivity_error_percentage_points",
    ]
    for rank in range(1, 4):
        headers.extend([
            f"top_{rank}_feature",
            f"top_{rank}_value",
            f"top_{rank}_impact_percentage_points",
            f"top_{rank}_direction",
        ])
    writer.writerow(headers)

    for result in batch.results:
        row = [
            result["row_number"],
            csv_safe_text(result["customer_name"]),
            csv_safe_text(result.get("contact_email") or ""),
            result["predicted_outcome"],
            round(result["churn_probability"] * 100.0, 4),
            result["risk_band"],
        ]
        row.extend(
            csv_safe_text(result["input_data"][name])
            if isinstance(result["input_data"][name], str)
            else result["input_data"][name]
            for name in FEATURE_COLUMNS
        )
        row.extend([
            result["shap_baseline_percent"],
            result["shap_additivity_error_percentage_points"],
        ])
        top_features = result.get("top_features", [])
        for index in range(3):
            if index < len(top_features):
                item = top_features[index]
                row.extend([
                    csv_safe_text(item["feature"]),
                    csv_safe_text(item["value"]),
                    item["impact_percentage_points"],
                    item["direction"],
                ])
            else:
                row.extend(["", "", "", ""])
        writer.writerow(row)

    payload = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    return send_file(
        payload,
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"churniq_batch_{batch.id}_results.csv",
    )


@main.route("/predict", methods=["GET", "POST"])
def predict():
    if request.method == "GET":
        return render_prediction_form()
    customer, features, errors = validate_submission(request.form)
    if errors:
        return render_prediction_form(request.form, errors, 400)
    model = load_model()
    if model is None:
        return render_prediction_form(
            request.form,
            ["The model artifact is unavailable. Follow the training instructions in the README before submitting predictions."],
            503,
        )
    try:
        predicted_churn, probability = score_customer(model, features)
    except (ValueError, TypeError, AttributeError):
        current_app.logger.exception("ChurnIQ model inference failed.")
        return render_prediction_form(
            request.form,
            ["The model could not score this assessment. Check the local model artifact and training dependencies."],
            503,
        )
    record = Prediction(
        customer_name=customer["customer_name"], contact_email=customer["contact_email"],
        predicted_churn=predicted_churn, churn_probability=probability,
        risk_band=risk_band(probability), recommendations=build_recommendations(features, probability),
        input_data=features,
    )
    try:
        db.session.add(record)
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("ChurnIQ could not save the assessment.")
        return render_prediction_form(
            request.form,
            ["The assessment could not be saved. Check the database configuration and try again."],
            500,
        )
    return redirect(url_for("main.prediction_detail", prediction_id=record.id))


@main.get("/predictions")
def prediction_history():
    try:
        page = max(1, int(request.args.get("page", "1")))
    except (TypeError, ValueError):
        page = 1
    pagination = Prediction.query.order_by(Prediction.created_at.desc()).paginate(
        page=page, per_page=current_app.config["ITEMS_PER_PAGE"], error_out=False
    )
    return render_template("history.html", pagination=pagination)


@main.get("/predictions/<int:prediction_id>")
def prediction_detail(prediction_id: int):
    record = db.session.get(Prediction, prediction_id)
    if record is None:
        return render_template("404.html"), 404
    return render_template("detail.html", prediction=record)


@main.get("/health")
def health():
    database_connected = True
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db.session.rollback()
        database_connected = False
    model_available = load_model() is not None
    ready = database_connected and model_available
    return jsonify({
        "status": "ok" if ready else "degraded",
        "model_loaded": model_available,
        "database": "connected" if database_connected else "unavailable",
    }), 200 if ready else 503


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5050")), debug=False)
