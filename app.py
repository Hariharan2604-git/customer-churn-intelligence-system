"""ChurnIQ Flask application. Prediction requires a trusted locally trained model."""
from __future__ import annotations

import math
import os
import secrets
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Blueprint, Flask, current_app, jsonify, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import text

from feature_schema import FEATURE_COLUMNS, FEATURE_FIELDS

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


def create_app(test_config: dict | None = None) -> Flask:
    """Create the Flask app and local database."""
    app = Flask(__name__, instance_relative_config=True)
    model_path = Path(__file__).resolve().parent / "model" / "best_customer_churn_model.pkl"
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///churniq.sqlite"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MODEL_PATH=str(model_path),
        ITEMS_PER_PAGE=10,
        MAX_CONTENT_LENGTH=16 * 1024,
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


def render_prediction_form(values=None, errors=None, status=200):
    return render_template(
        "predict.html", feature_fields=FEATURE_FIELDS, values=values or {},
        errors=errors or [], model_available=load_model() is not None,
    ), status


@main.get("/")
def dashboard():
    recent = Prediction.query.order_by(Prediction.created_at.desc()).limit(5).all()
    return render_template(
        "dashboard.html", historical=HISTORICAL_METRICS, model_comparison=MODEL_COMPARISON,
        total_assessments=Prediction.query.count(), recent_predictions=recent,
        model_available=load_model() is not None,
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
