# Deployment and Security Checklist

ChurnIQ is an educational local-development prototype. The built-in Flask development server is not suitable for public production exposure.

## Implemented prototype safeguards

- [x] CSRF protection on state-changing form submissions.
- [x] Server-side validation of single-customer fields and batch CSV rows.
- [x] Request-size limit (4 MB) and batch row limit (500).
- [x] Full batch validation before inference and persistence.
- [x] Formula-like text is escaped in CSV export.
- [x] HTTP-only and SameSite session-cookie defaults.
- [x] Basic content-type, frame, and referrer security headers.
- [x] Raw CSVs, local database, environment file, and model binaries excluded from Git.
- [x] Batch runs stored separately from individual assessment history.

## Required before any public deployment

- [ ] Add authentication and role-based authorization.
- [ ] Add ownership checks to assessment details, batch results, and CSV downloads.
- [ ] Set a unique strong SECRET_KEY using a managed secret store.
- [ ] Disable debug mode and use a production WSGI server behind a reverse proxy.
- [ ] Enforce HTTPS and secure cookies.
- [ ] Add rate limits, structured logging, monitoring, and error reporting.
- [ ] Define data-retention, export, correction, and deletion policies.
- [ ] Use a managed database with least-privilege credentials and backups.
- [ ] Add schema migrations and disaster-recovery procedures.
- [ ] Review upload storage, file lifecycle, and export access controls.

## Model governance

- [ ] Validate performance on representative and recent holdout data.
- [ ] Check probability calibration before operational interpretation.
- [ ] Choose intervention thresholds using business costs and validation data.
- [ ] Monitor drift, false positives, and missed churners.
- [ ] Track model and dataset versions for every saved prediction and batch.
- [ ] Establish retraining, approval, and rollback procedures.
- [ ] Require human review before customer outreach or commercial action.

The serialized model must be generated from trusted code and data. joblib/pickle
deserialization can execute code; never load a model file from an untrusted source.
