# FinFlow — Personal Finance Tracker

![FinFlow tests](https://github.com/Viraj25789/FinFlow/actions/workflows/finflow-tests.yml/badge.svg)

FinFlow is a Flask application for recording personal income and expenses, monitoring budgets, and tracking savings goals. It uses a per-user SQLite database model so each account sees its own financial records.

## Features

- User registration, login, logout, and profile/password updates.
- Expense records with categories, notes, dates, and recurring flags.
- Rule-based expense category suggestions from descriptions.
- Income tracking by source.
- Monthly dashboard with income, expenses, net balance, trends, and category summaries.
- Category budgets and savings goals with deposits.
- CSV and PDF report exports.
- Admin overview and user management.
- Authenticated JSON endpoints for expense, income, and summary data.

## Technology

Python, Flask, Flask-SQLAlchemy, SQLite for local development or PostgreSQL for hosting, Flask-Login, Matplotlib, WeasyPrint, Jinja templates, and Tailwind CSS (CDN).

## Project structure

```text
FinFlow/
├── app.py
├── instance/             # SQLite database is created here at runtime
├── templates/            # Jinja HTML templates
├── tests/                # Automated application tests
├── .github/workflows/    # GitHub Actions test workflow
└── requirements.txt
```

## Run locally

Python 3.10+ is recommended.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install Python dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Set a private session signing key before starting the application.

Windows PowerShell:

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-secret"
python app.py
```

macOS / Linux:

```bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python app.py
```

Open http://127.0.0.1:5000 in your browser. The SQLite database and missing tables are created automatically in `instance/expenses.db`. Set `DATABASE_URL` to a PostgreSQL connection URL to use a managed database instead. FinFlow creates missing tables at startup; it does not currently run schema migrations.

The first registered account is assigned the administrator role. Register that account first in a fresh local database. Administrative access is checked using this stored role, not the account's username.

## Automated tests

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs these tests when application, template, test, dependency, or README files change.

## Public deployment status

This repository is currently documented for local use and automated tests. It is not ready for a reliable public demo yet: the application uses a local SQLite file, and the remaining security checklist (including authentication rate limits, database migration and backup strategy, HTTPS configuration, and privacy review) must be addressed before inviting public users. CSRF tokens are now checked for every POST request, including logout. A hosted SQLite file may be temporary on common free web-hosting plans. Do not enter real financial information into a public demo.

## PDF export dependency

WeasyPrint may require operating-system libraries in addition to the Python package. Follow the official WeasyPrint installation instructions for your operating system if PDF export cannot initialize.

## Configuration

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Flask session signing key. Set a stable, private value for each deployment. |
| `DATABASE_URL` | Optional PostgreSQL connection URL for persistent hosting. When absent, FinFlow uses the local SQLite file. |
| `SESSION_COOKIE_SECURE` | Set to `true` when serving over HTTPS. Defaults to `false` for local development. |
| `FLASK_DEBUG` | Set to `true` only for local debugging. Defaults to `false`. |

## Important limitations

- SQLite is intended for local demonstration. Public hosting should use a managed PostgreSQL database, backups, and a tested restore process. Set `DATABASE_URL` to the provider's private connection string.
- Expense categorization is keyword-based, not a trained AI model.
- Monthly spending projection is a simple average-based estimate.
- This is a portfolio project, not a regulated financial service.
- CSRF protection is implemented for all POST requests. Before public deployment, rate-limit authentication routes, configure HTTPS, and review privacy, backup, and production database settings.

## License

No license file is currently included. Contact the repository owner before reusing or redistributing the code.
