# Deployment and Security Checklist

ChurnIQ is currently an educational local-development prototype. The built-in Flask development server is not suitable for public production exposure.

## Before any public deployment

### Application security

- [ ] Add authentication and role-based authorization.
- [ ] Add CSRF protection to state-changing forms.
- [ ] Set a strong, unique `SECRET_KEY` using a managed secret store.
- [ ] Set debug mode off.
- [ ] Run behind a production WSGI server (for example, Gunicorn) and a reverse proxy.
- [ ] Enforce HTTPS.
- [ ] Add secure cookie settings and appropriate security headers.
- [ ] Add request size limits, rate limits, and input validation.
- [ ] Avoid logging email addresses or other unnecessary personal data.
- [ ] Define retention and deletion policies for stored assessments.

### Model governance

- [ ] Record model version, training dataset version, training date, and dependency versions.
- [ ] Validate performance on a representative and recent holdout sample.
- [ ] Check calibration before interpreting predicted probabilities as real-world likelihoods.
- [ ] Set decision thresholds using business costs and validation data, not arbitrary defaults.
- [ ] Monitor drift, false positives, and missed churners.
- [ ] Require human review before customer outreach or commercial action.

### Database and operations

- [ ] Use a managed database with least-privilege credentials.
- [ ] Apply schema migrations and define backup/restore procedures.
- [ ] Store secrets outside the repository.
- [ ] Add monitoring, structured logs, and error reporting.
- [ ] Test recovery from model-load and database-connection failures.
- [ ] Use anonymized or synthetic data in demos and CI.

## Current prototype limitations

The current app does not provide user authentication, authorization, CSRF protection, production deployment configuration, or a full model-monitoring stack. The local SQLite database is intended for development and demonstration.
