"""Flask route, validation, analytics and batch tests."""
import csv
import io
import json

import pytest

from app import BatchRun, Prediction, create_app, db


class StubModel:
    classes_ = [0, 1]

    def predict(self, frame):
        assert len(frame.columns) == 19
        return [1] * len(frame)

    def predict_proba(self, frame):
        return [[0.18, 0.82] for _ in range(len(frame))]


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
        "MODEL_METADATA_PATH":str(tmp_path / "missing-metadata.json"),
        "ANALYTICS_DATASET_PATH":str(tmp_path / "missing-dataset.csv"),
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
    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert b"Prediction trend" in dashboard.data
    assert b"refreshAnalytics" in dashboard.data
    assert client.get("/predict").status_code == 200
    assert client.get("/predictions").status_code == 200
    assert client.get("/batch").status_code == 200


def test_health_reports_model_and_database(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["model_loaded"] is True
    assert response.get_json()["database"] == "connected"


def test_valid_submission_is_scored_and_saved(client, app):
    response = client.post("/predict", data=VALID_FORM, follow_redirects=True)
    assert response.status_code == 200
    assert b"High" in response.data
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
        "MODEL_METADATA_PATH":str(tmp_path / "missing-metadata.json"),
        "ANALYTICS_DATASET_PATH":str(tmp_path / "missing-dataset.csv"),
    })
    client = application.test_client()
    response = client.post("/predict", data=VALID_FORM)
    assert response.status_code == 503
    assert b"model artifact is unavailable" in response.data
    health = client.get("/health")
    assert health.status_code == 503
    assert health.get_json()["model_loaded"] is False


def test_analytics_api_aggregates_actual_saved_assessments(client):
    response = client.post("/predict", data=VALID_FORM)
    assert response.status_code == 302
    payload = client.get("/api/analytics").get_json()
    summary = payload["assessments"]["summary"]
    assert summary["total"] == 1
    assert summary["predicted_churn"] == 1
    assert summary["predicted_stay"] == 0
    assert summary["average_probability"] == 82.0
    assert payload["assessments"]["risk_distribution"] == [
        {"label":"Low","count":0},
        {"label":"Medium","count":0},
        {"label":"High","count":1},
    ]


def test_cohort_analytics_aggregates_csv_without_customer_details(tmp_path, app, client):
    dataset = tmp_path / "cohort.csv"
    dataset.write_text(
        "Churn,Contract,tenure,PaymentMethod,InternetService\n"
        "Yes,Month-to-month,2,Electronic check,Fiber optic\n"
        "No,Two year,60,Credit card (automatic),DSL\n"
        "Yes,Month-to-month,8,Electronic check,Fiber optic\n",
        encoding="utf-8",
    )
    app.config["ANALYTICS_DATASET_PATH"] = str(dataset)
    payload = client.get("/api/analytics").get_json()
    cohort = payload["cohort"]
    assert cohort["available"] is True
    assert cohort["summary"] == {
        "total":3,"churned":2,"retained":1,"churn_rate":66.67
    }
    contracts = {item["label"]: item for item in cohort["segments"]["contract"]}
    assert contracts["Month-to-month"]["customers"] == 2
    assert contracts["Month-to-month"]["churn_rate"] == 100.0
    assert "customerID" not in json.dumps(cohort)
    assert "Synthetic customer" not in json.dumps(cohort)


def test_model_metrics_are_read_from_local_metadata(tmp_path, app, client):
    metadata_path = tmp_path / "model_metadata.json"
    metadata_path.write_text(json.dumps({
        "selected_model":"Gradient Boosting",
        "scikit_learn_version":"1.8.0",
        "test_metrics":{
            "accuracy":0.8062,"precision":0.6735,"recall":0.5241,
            "f1":0.5895,"roc_auc":0.8434
        }
    }), encoding="utf-8")
    app.config["MODEL_METADATA_PATH"] = str(metadata_path)
    payload = client.get("/api/analytics").get_json()
    assert payload["model"]["available"] is True
    assert payload["model"]["name"] == "Gradient Boosting"
    assert payload["model"]["metrics"]["roc_auc"] == 0.8434


def test_local_explanation_api_returns_feature_attributions_without_customer_pii(client, app, monkeypatch):
    import app as app_module

    response = client.post("/predict", data=VALID_FORM)
    assert response.status_code == 302
    with app.app_context():
        record_id = Prediction.query.one().id

    class FakeService:
        def explain(self, frame):
            assert list(frame.columns) == list(app_module.FEATURE_COLUMNS)
            return {
                "method":"TreeSHAP","output":"churn probability",
                "base_probability_percent":25.0,"predicted_probability_percent":82.0,
                "reconstructed_probability_percent":82.0,
                "additivity_error_percentage_points":0.0,
                "contributions":[{
                    "key":"Contract","feature":"Contract","value":"Month-to-month",
                    "impact_percentage_points":35.0,"direction":"increases"
                }],
                "interpretation":"Positive contributions push toward churn; negative contributions push away.",
            }

    monkeypatch.setattr(app_module, "get_explainability_service", lambda: FakeService())
    payload = client.get(f"/api/explanations/{record_id}").get_json()
    assert payload["available"] is True
    assert payload["prediction_id"] == record_id
    assert payload["stored_probability_percent"] == 82.0
    assert payload["contributions"][0]["feature"] == "Contract"
    assert "customer_name" not in json.dumps(payload)
    assert "contact_email" not in json.dumps(payload)
    assert client.get("/api/explanations/99999").status_code == 404


def test_global_explainability_api_returns_aggregated_feature_importance(client, monkeypatch):
    import app as app_module

    class FakeService:
        global_frame = [1, 2, 3]

        def global_importance(self, limit=10):
            return [{
                "key":"tenure","feature":"Tenure (months)",
                "mean_absolute_impact_percentage_points":4.5,
            }]

    monkeypatch.setattr(app_module, "get_explainability_service", lambda: FakeService())
    response = client.get("/api/explainability")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["available"] is True
    assert payload["method"] == "TreeSHAP"
    assert payload["reference_rows"] == 3
    assert payload["features"][0]["feature"] == "Tenure (months)"


def make_batch_csv(customer_names=("Batch customer A", "Batch customer B")):
    output = io.StringIO()
    columns = ["customer_name", "contact_email"] + [
        name for name in VALID_FORM if name not in {"customer_name", "contact_email"}
    ]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    for name in customer_names:
        row = dict(VALID_FORM)
        row["customer_name"] = name
        writer.writerow(row)
    return output.getvalue()


def fake_batch_explainer(frame):
    return [
        {
            "base_probability_percent":25.0,
            "predicted_probability_percent":82.0,
            "additivity_error_percentage_points":0.0,
            "contributions":[
                {
                    "key":"Contract","feature":"Contract","value":str(row["Contract"]),
                    "impact_percentage_points":35.0,"direction":"increases"
                },
                {
                    "key":"tenure","feature":"Tenure (months)","value":str(row["tenure"]),
                    "impact_percentage_points":20.0,"direction":"increases"
                },
                {
                    "key":"MonthlyCharges","feature":"Monthly charges (USD)",
                    "value":str(row["MonthlyCharges"]),
                    "impact_percentage_points":10.0,"direction":"increases"
                },
            ],
        }
        for _, row in frame.iterrows()
    ]


def test_batch_upload_scores_explains_saves_and_exports_csv(client, app, monkeypatch):
    import app as app_module

    class FakeBatchService:
        def explain_many(self, frame, chunk_size=50):
            assert len(frame) == 2
            return fake_batch_explainer(frame)

    monkeypatch.setattr(app_module, "get_explainability_service", lambda: FakeBatchService())
    response = client.post(
        "/batch",
        data={"file": (io.BytesIO(make_batch_csv().encode("utf-8")), "customers.csv")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 302
    assert "/batch/" in response.headers["Location"]

    with app.app_context():
        batch = BatchRun.query.one()
        batch_id = batch.id
        assert batch.total_rows == 2
        assert batch.predicted_churn == 2
        assert batch.predicted_stay == 0
        assert batch.medium_risk == 2
        assert len(batch.results) == 2
        assert batch.results[0]["top_features"][0]["feature"] == "Contract"
        assert Prediction.query.count() == 0

    detail = client.get(f"/batch/{batch_id}")
    assert detail.status_code == 200
    assert b"Batch customer A" in detail.data
    assert b"Contract" in detail.data

    download = client.get(f"/batch/{batch_id}/download")
    assert download.status_code == 200
    assert "text/csv" in download.content_type
    assert b"customer_reference" in download.data
    assert b"top_1_feature" in download.data
    assert b"Batch customer A" in download.data


def test_batch_rejects_missing_feature_columns_without_saving(client, app):
    content = "customer_name,gender,Contract\nDemo customer,Female,Month-to-month\n"
    response = client.post(
        "/batch",
        data={"file": (io.BytesIO(content.encode("utf-8")), "incomplete.csv")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    assert b"Missing required model columns" in response.data
    with app.app_context():
        assert BatchRun.query.count() == 0


def test_batch_rejects_invalid_customer_rows_atomically(client, app):
    columns = ["customer_name", "contact_email"] + [
        name for name in VALID_FORM if name not in {"customer_name", "contact_email"}
    ]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    invalid = dict(VALID_FORM)
    invalid["customer_name"] = "Invalid batch customer"
    invalid["tenure"] = "73"
    writer.writerow(invalid)
    response = client.post(
        "/batch",
        data={"file": (io.BytesIO(output.getvalue().encode("utf-8")), "invalid.csv")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    assert b"CSV row 2" in response.data
    assert b"Tenure must be between 0 and 72 months" in response.data
    with app.app_context():
        assert BatchRun.query.count() == 0


def test_batch_template_contains_all_required_model_columns(client):
    response = client.get("/batch/template")
    assert response.status_code == 200
    text = response.data.decode("utf-8")
    assert "customer_name,contact_email" in text
    for column in (
        "gender", "SeniorCitizen", "Partner", "Dependents", "tenure",
        "PhoneService", "MultipleLines", "InternetService", "OnlineSecurity",
        "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV",
        "StreamingMovies", "Contract", "PaperlessBilling", "PaymentMethod",
        "MonthlyCharges", "TotalCharges",
    ):
        assert column in text


def test_batch_upload_page_is_available(client):
    response = client.get("/batch")
    assert response.status_code == 200
    assert b"Upload a customer CSV" in response.data
    assert b"Download CSV template" in response.data
