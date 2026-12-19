# Security Policy

## Scope

ChurnIQ is an educational prototype. It is not designed or approved for handling production customer data or public deployment.

## Reporting a vulnerability

Please do not disclose vulnerabilities, credentials, personal customer information, or exploit details in a public issue. Use GitHub's private vulnerability reporting feature where available, or contact the repository owner privately through GitHub.

Include a concise description, impact, reproduction steps, and affected version. Do not attach real customer records.

## Current security limitations

The prototype does not currently include authentication, role-based authorization, CSRF protection, or production deployment hardening. The Flask development server must not be exposed to the public internet.

## Safe handling

- Keep secrets in local environment variables and never commit `.env`.
- Do not commit real customer personal data or local database files.
- Use synthetic/anonymized records for demos and tests.
- Review the [Deployment Checklist](docs/DEPLOYMENT_CHECKLIST.md) before considering any public deployment.
