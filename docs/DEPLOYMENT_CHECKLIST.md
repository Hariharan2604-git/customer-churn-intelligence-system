# Deployment and Security Checklist

ChurnIQ is an educational local-development prototype. The built-in Flask
development server is not suitable for public production exposure.

## Implemented prototype safeguards

- [x] CSRF protection on state-changing form submissions.
- [x] Request body size limit.
- [x] HTTP-only and SameSite session-cookie defaults.
- [x] Basic content-type, frame and referrer security headers.
- [x] Input validation before model inference and persistence.
- [x] Raw CSVs, local database, environment file and model binaries excluded from Git.

## Before any public deployment

- [ ] Add authentication and role-based authorization.
- [ ] Set a strong, unique SECRET_KEY using a managed secret store.
- [ ] Set debug mode off and run behind a production WSGI server and reverse proxy.
- [ ] Enforce HTTPS and secure cookies.
- [ ] Add rate limits, structured logging, monitoring and error reporting.
- [ ] Define data retention, export and deletion policies.
- [ ] Use a managed database with least-privilege credentials and backups.
- [ ] Add schema migrations and disaster-recovery procedures.

## Model governance

- [ ] Validate performance on representative and recent holdout data.
- [ ] Check probability calibration before operational interpretation.
- [ ] Choose intervention thresholds using business costs and validation data.
- [ ] Monitor drift, false positives and missed churners.
- [ ] Require human review before customer outreach or commercial action.

The serialized model must be generated from trusted code and data. joblib/pickle
deserialization can execute code; never load a model file from an untrusted source.
