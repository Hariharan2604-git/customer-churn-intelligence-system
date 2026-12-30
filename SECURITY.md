# Security Policy

## Scope

ChurnIQ is an educational local-development prototype. It is not approved for production customer data, public access, or automated consequential decisions.

## Reporting a vulnerability

Do not disclose credentials, customer information, exploit details, or sensitive logs in a public issue. Use GitHub's private vulnerability reporting feature where available, or contact the repository owner privately through GitHub.

Include a concise description, potential impact, reproduction steps, and affected commit or version. Use synthetic data in reproduction steps.

## Implemented prototype safeguards

- Flask-WTF CSRF protection on state-changing form submissions.
- Server-side validation of single-customer inputs and every uploaded batch row.
- A 4 MB request-size limit and 500-row batch limit.
- Full batch validation before inference; invalid uploads are not persisted.
- Formula-like text is escaped in downloaded CSV output.
- Basic security response headers and HTTP-only/SameSite session-cookie defaults.
- `.env`, local databases, raw dataset files, and generated model binaries are excluded from Git.
- Analytics endpoints return aggregates; individual explanation responses omit customer name and contact email.

## Known limitations

- Authentication and role-based authorization are not implemented.
- Batch results and CSV downloads are intended for local use; per-user ownership checks are not implemented.
- No rate limiting, production monitoring, or managed-secret integration is included.
- Data-retention, deletion, backup, and audit workflows are not implemented.
- The Flask development server is not a production WSGI server.
- Uploaded batch data and optional contact details are stored in the configured database; do not use real personal data in demonstrations.

## Safe handling

- Keep secrets in environment variables or a local untracked `.env`; never commit them.
- Do not commit raw customer CSVs, model binaries, database files, exports, or real customer details.
- Use synthetic or anonymized data for demonstrations, tests, and screenshots.
- Generate serialized model files from trusted code and data only. joblib/pickle deserialization can execute code.
- Review the [Deployment Checklist](docs/DEPLOYMENT_CHECKLIST.md) before any deployment.
