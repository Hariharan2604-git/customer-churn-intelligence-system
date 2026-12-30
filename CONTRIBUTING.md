# Contributing

Thank you for helping improve ChurnIQ. The project is an educational prototype focused on reproducible machine learning, explainability, and clear engineering documentation.

## Before opening an issue

- Search existing issues and pull requests to avoid duplicates.
- Use synthetic examples; never upload real customer records.
- Do not include credentials, API keys, `.env` files, database dumps, model binaries, or raw dataset files.

## Development environment

The GitHub Actions baseline is Python 3.11. The application has also been exercised locally with Python 3.13. Dependencies are pinned in `requirements.txt` and `requirements-dev.txt`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

The generated model must be loaded with the pinned scikit-learn 1.8.0 and joblib 1.5.3 versions. The dataset and model are not included in the repository; see the [Development Guide](docs/DEVELOPMENT_GUIDE.md).

## Before submitting a pull request

```bash
python -m compileall -q app.py feature_schema.py explainability.py scripts tests
ruff check app.py feature_schema.py explainability.py scripts tests
python -m pytest -q
```

Please update relevant documentation and include screenshots for user-interface changes when appropriate. Explain changes to model inputs, preprocessing, thresholds, evaluation, data handling, or retention prompts.

## Pull request expectations

- Keep changes focused and describe the engineering reason.
- Preserve the canonical feature schema expected by the fitted pipeline.
- Add or update tests for routes, validation, persistence, batch processing, and explainability when relevant.
- Keep model selection isolated from the final test partition.
- Document assumptions, limitations, and security implications.
- Never commit secrets, raw customer data, local databases, or generated serialized model artifacts.
