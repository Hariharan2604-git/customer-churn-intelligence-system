# Developer Guide

## Local setup

Use Python 3.9–3.13 and install the pinned dependencies with `python -m pip install -r requirements.txt`. The serialized scikit-learn pipeline must be loaded with scikit-learn 1.6.1.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
PORT=5050 python app.py
```

## Quality checks

```bash
python -m pip install -r requirements-dev.txt
pytest -q
```

## Project principles

- Keep preprocessing inside the serialized sklearn Pipeline.
- Validate form data before prediction.
- Keep local databases, `.env`, and credentials out of Git.
- Treat churn probability as a model estimate, not certainty.
