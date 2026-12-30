"""Flask route and validation tests use a deterministic synthetic model."""
import pytest

from app import Prediction, create_app, db


class StubModel:
    classes_ = [0, 1]

    def predict(self, frame):
        assert len(frame.columns) == 19
        return [1]

    def predict_proba(self, frame):
        return [[0.18, 0.82]]


VALID_FORM = {
    "customer_name":"Synthetic customer A","contact_email":"","gender":"Female",
    "SeniorCitizen":"0","Partner":"Yes","Dependents":"No","tenure":"8",
    "PhoneService":"Yes","MultipleLines":"No","InternetService":"Fiber optic",
    "OnlineSecurity":"No","OnlineBackup":"Yes","DeviceProtection":"No",
    "TechSupport":"No","StreamingTV":"Yes","StreamingMovies":"Yes",
    "Contract":"Month-to-month","PaperlessBilling":"Yes","PaymentMethod":"Electronic check",
    "MonthlyCharges":"89.90","TotalCharges":"719.20",
}


@pytest.fixture()
def app(tmp_path):
    application = create_app({
        "TESTING":True,"WTF_CSRF_ENABLED":False,"SECRET_KEY":"test-only-secret",
        "SQLALCHEMY_DATABASE_URI":f"sqlite:///{tmp_path / 'test.sqlite'}",
        "MODEL_PATH":str(tmp_path / "missing-model.pkl"),"MODEL_OBJECT":StubModel(),
        "ITEMS_PER_PAGE":2,
    })
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def test_dashboard_and_form_render(client):
    assert client.get("/").status_code == 200
    assert client.get("/predict").status_code == 200
    assert client.get("/predictions").status_code == 200


def test_health_reports_model_and_database(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["model_loaded"] is True
    assert response.get_json()["database"] == "connected"


def test_valid_submission_is_scored_and_saved(client, app):
    response = client.post("/predict", data=VALID_FORM, follow_redirects=True)
    assert response.status_code == 200
    assert b"High" in response.data
    # The percent sign is deliberately a separate small HTML element.
    assert b"82.0" in response.data
    assert b"<small>%</small>" in response.data
    with app.app_context():
        saved = Prediction.query.one()
        assert saved.customer_name == "Synthetic customer A"
        assert saved.predicted_churn is True
        assert saved.risk_band == "High"
        assert len(saved.input_data) == 19


def test_missing_customer_reference_is_rejected(client):
    invalid = dict(VALID_FORM)
    invalid["customer_name"] = ""
    response = client.post("/predict", data=invalid)
    assert response.status_code == 400
    assert b"Customer reference is required" in response.data


def test_invalid_tenure_is_rejected(client):
    invalid = dict(VALID_FORM)
    invalid["tenure"] = "73"
    response = client.post("/predict", data=invalid)
    assert response.status_code == 400
    assert b"Tenure must be between 0 and 72 months" in response.data


def test_unknown_category_is_rejected(client):
    invalid = dict(VALID_FORM)
    invalid["Contract"] = "Lifetime"
    response = client.post("/predict", data=invalid)
    assert response.status_code == 400
    assert b"Choose a valid value for Contract" in response.data


def test_prediction_detail_and_missing_record(client, app):
    client.post("/predict", data=VALID_FORM)
    with app.app_context():
        record_id = Prediction.query.one().id
    assert client.get(f"/predictions/{record_id}").status_code == 200
    assert client.get("/predictions/99999").status_code == 404


def test_prediction_is_unavailable_without_model(tmp_path):
    application = create_app({
        "TESTING":True,"WTF_CSRF_ENABLED":False,"SECRET_KEY":"test-only-secret",
        "SQLALCHEMY_DATABASE_URI":f"sqlite:///{tmp_path / 'no-model.sqlite'}",
        "MODEL_PATH":str(tmp_path / "missing-model.pkl"),"MODEL_OBJECT":None,
    })
    client = application.test_client()
    response = client.post("/predict", data=VALID_FORM)
    assert response.status_code == 503
    assert b"model artifact is unavailable" in response.data
    health = client.get("/health")
    assert health.status_code == 503
    assert health.get_json()["model_loaded"] is False
