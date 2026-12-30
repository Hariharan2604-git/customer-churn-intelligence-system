# Changelog

Notable project updates are recorded here. This file describes repository capabilities; it is not a formal release or compatibility guarantee.

## 2026-12-30 — Explainable batch prediction and repository engineering

### Added
- CSV batch upload for up to 500 rows and 4 MB per request.
- Whole-file validation before model inference; invalid uploads do not create partial batch records.
- Bulk scoring with the saved Gradient Boosting pipeline.
- Per-customer TreeSHAP explanations computed in bounded chunks.
- Separate `BatchRun` persistence, batch summary page, risk distribution, and spreadsheet-ready CSV export.
- Formula-like text escaping in exported CSV values.
- Batch, validation, export, and multi-row SHAP tests.

### Documentation and quality
- Updated product overview, model card, architecture, presentation guide, demo walkthrough, API reference, test plan, security policy, contributing guide, deployment checklist, and roadmap.
- Added current application capabilities, setup steps, and CI badges to the repository README.
- Python CI and CodeQL passed for the batch implementation commit.

## 2026-12-30 — SHAP explainability
- Added probability-scale TreeSHAP explanations to individual result pages.
- Added global feature importance using mean absolute grouped SHAP contributions.
- Grouped transformed one-hot values back to the original 19 input features.
- Added SHAP additivity and explanation API privacy tests.

## 2026-12-30 — Interactive analytics dashboard
- Added database-backed assessment analytics and aggregate analytics API.
- Added outcome, risk distribution, monthly trend, and historical segment charts.
- Connected cohort analytics to the local IBM Telco CSV and model cards to local training metadata.

## Application foundation
- Flask single-customer assessment and prediction history.
- Reproducible six-classifier model selection and local training.
- SQLite persistence with optional MySQL support.
- GitHub Actions Python CI and CodeQL.
