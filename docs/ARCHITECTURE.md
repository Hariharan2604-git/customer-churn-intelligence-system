# Architecture

## Request flow

1. A user opens the dashboard or submits the customer assessment form in the browser.
2. Flask handles the route, validates required inputs, bounds, and numeric values.
3. The fields are assembled into a pandas DataFrame with the same 19 feature names and column order used at training time.
4. The saved scikit-learn Pipeline performs its own imputation, scaling, and categorical encoding, then the Decision Tree returns a class and probability.
5. The application maps the probability to a display band (Low < 40%, Medium 40–<70%, High >=70%), generates rule-based retention guidance, and stores the assessment through SQLAlchemy.
6. Dashboard counters, latest assessments, and history pages read from the database.

## Components

- `app.py`: Flask application factory, routes, validation, model invocation, persistence, and retention suggestions.
- `model/best_customer_churn_model.pkl`: trained end-to-end sklearn pipeline.
- `templates/`: dashboard, input, result, and history pages.
- `static/css/style.css`: responsive dark-theme visual system.
- `static/js/app.js`: small client-side interaction helpers.
- `database/schema.mysql.sql`: optional MySQL schema reference.
- `notebooks/`: executed model-training notebook.

## Design constraints

The serialized pipeline must be loaded with the scikit-learn version used when it was saved (1.6.1). Feature names and categorical option values must remain consistent with the training notebook. The application intentionally uses SQLite by default to keep local setup simple; MySQL is optional.
