# ChurnIQ Roadmap

This roadmap separates portfolio enhancements from production-readiness work.

## Near term

- [ ] Publish the complete application source, model artifact, notebook, and screenshots in the repository.
- [ ] Add CI checks for linting, import/compile validation, and application tests.
- [ ] Add a sample data dictionary and reproducible demo walkthrough.
- [ ] Improve the prediction form with clearer field help and validation feedback.
- [ ] Add CSV export for prediction history.

## Product enhancements

- [ ] Add batch scoring for CSV uploads with a downloadable result file.
- [ ] Add model and dataset version metadata to each assessment.
- [ ] Add customer segmentation and cohort analysis.
- [ ] Add configurable risk thresholds with documented rationale.
- [ ] Add feature-level explanations for individual predictions.
- [ ] Add dashboard filters for risk band, predicted class, and assessment date.

## Production-readiness

- [ ] Authentication and role-based access controls.
- [ ] CSRF protection and security headers.
- [ ] Production WSGI deployment and HTTPS.
- [ ] Database migrations, backups, and data-retention controls.
- [ ] Monitoring for input drift, output drift, and model quality.
- [ ] Model re-training and approval workflow.

Items are proposals, not claims of existing functionality.
