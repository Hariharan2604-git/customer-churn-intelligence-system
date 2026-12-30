# ChurnIQ Roadmap

This roadmap distinguishes implemented capabilities from planned work. A checked item refers to functionality present in the repository; it does not imply production approval.

## Delivered

- [x] Flask application with single-customer assessment and saved history.
- [x] Reproducible model-training script with train/validation/test separation.
- [x] Interactive dashboard with historical cohort and local assessment analytics.
- [x] Segmentation by contract, tenure, payment method, and internet service.
- [x] Local TreeSHAP explanations for individual saved assessments.
- [x] Global TreeSHAP feature importance.
- [x] CSV batch workflow with whole-file validation, prediction, and per-row explanations.
- [x] Separate batch persistence and downloadable prediction/SHAP report.
- [x] pytest coverage, Ruff checks, GitHub Actions CI, and CodeQL.
- [x] Architecture, API, model, setup, security, demo, and presentation documentation.

## Next product improvements

- [ ] Batch portfolio analytics across multiple uploaded runs.
- [ ] Batch comparison by cohort, date, model version, and risk band.
- [ ] Model and dataset version identifiers attached to every assessment and batch.
- [ ] Exportable PDF management summary in addition to CSV.
- [ ] More detailed calibration and threshold analysis.
- [ ] Prediction drift and input-distribution monitoring.

## Production-readiness work

- [ ] Authentication, authorization, and ownership checks for assessments and batch exports.
- [ ] Database migrations, backup/restore, and retention/deletion workflows.
- [ ] Managed secrets, HTTPS, production WSGI server, and deployment configuration.
- [ ] Rate limiting, structured logs, metrics, and error monitoring.
- [ ] Representative external validation and probability calibration.
- [ ] Model approval, retraining, and rollback process.
- [ ] Privacy review for uploaded data and exported reports.

## Research and learning

- [ ] Add a reproducible exploratory-analysis notebook.
- [ ] Add model comparison visualizations and error analysis.
- [ ] Evaluate additional explainability and fairness diagnostics.

The raw training dataset, local database, and generated model binaries remain excluded from Git. Obtain or generate them locally before scoring is available.
