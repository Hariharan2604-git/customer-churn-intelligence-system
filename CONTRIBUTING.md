# Contributing

Thank you for helping improve ChurnIQ.

## Before opening an issue

- Search existing issues to avoid duplicates.
- Use synthetic examples; never upload real customer records.
- Do not include credentials, API keys, `.env` files, or database dumps.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Keep scikit-learn at 1.6.1 when using the bundled serialized model.

## Before submitting a pull request

```bash
python -m compileall -q app.py tests
pytest -q
```

Please update relevant documentation and include screenshots for user-interface changes. Explain any changes to model inputs, preprocessing, thresholds, evaluation, or retention recommendations.

## Pull request expectations

- Keep changes focused and explain the reason.
- Preserve the feature schema expected by the trained pipeline.
- Add or update tests for changed behavior.
- Document limitations and assumptions.
