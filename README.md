# FinFlow — Personal Finance Tracker

![FinFlow tests](https://github.com/Viraj25789/FinFlow/actions/workflows/finflow-tests.yml/badge.svg)

FinFlow is a Flask-based personal finance tracker for recording income and expenses, setting category budgets, tracking savings goals, and reviewing monthly financial activity.

**Live demo:** https://finflow-rtk1.onrender.com

> Portfolio demonstration only. Do not enter real financial or banking information.

## Features

- Account registration, login, logout, and profile/password updates.
- Expense tracking with categories, notes, dates, and recurring flags.
- Rule-based expense category suggestions from descriptions.
- Income tracking by source.
- Dashboard with income, expenses, balance, monthly trends, and category summaries.
- Category budgets and savings goals with deposits.
- CSV and PDF report exports.
- Admin overview and user management.
- Authenticated JSON endpoints for expense, income, and summary data.
- CSRF protection for state-changing form submissions.
- Authentication rate limits on registration and login.

## Technology

Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Limiter, PostgreSQL (hosted), SQLite (local development), Matplotlib, WeasyPrint, Jinja templates, and Tailwind CSS via CDN.

## Project structure

```text
FinFlow/
├── app.py
├── Dockerfile
├── instance/             # Local SQLite database directory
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

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Set a private session key and start the app:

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

Open http://127.0.0.1:5000. Without `DATABASE_URL`, FinFlow uses a local SQLite database at `instance/expenses.db`.

## Configuration

Set these values in your deployment environment. Never commit secrets to Git.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Stable, private Flask session-signing key. |
| `DATABASE_URL` | PostgreSQL connection URL for hosted persistence; optional for local SQLite development. |
| `ADMIN_BOOTSTRAP_TOKEN` | One-time setup secret required when creating the first account in a fresh database. Keep it private. |
| `SESSION_COOKIE_SECURE` | Set to `true` when serving over HTTPS. |
| `FLASK_DEBUG` | Keep `false` in hosted environments. |

The first account in a fresh database becomes the administrator only after the bootstrap token is validated. Later registrations create regular accounts. Admin access is based on the stored user role, not the username.

## Deployment

The live demo is deployed as a Docker-based Render web service and uses a managed Neon PostgreSQL database. The service exposes an unprotected `/health` endpoint for platform health checks.

For a new deployment:
1. Configure the environment variables listed above.
2. Set `DATABASE_URL` to a managed PostgreSQL connection string.
3. Configure the host to build from the repository's `Dockerfile`.
4. Use `/health` as the health-check path.
5. Set `SESSION_COOKIE_SECURE=true` when HTTPS is enabled.
6. Create the initial administrator using the private bootstrap token.

The application currently creates missing tables at startup with SQLAlchemy `create_all()`; it does not yet use schema migrations. Plan and test migrations before changing existing production schemas.

## Automated tests

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite on relevant pushes and pull requests. The latest deployed commit's test workflow completed successfully.

## Limitations and security notes

- This is a portfolio demo, not a regulated financial service. Do not use it for real financial records.
- A SQLite database file is already tracked at `instance/expenses.db`; because this repository is public, anyone can download its contents. Review that file for test accounts or personal records before sharing the repository. Do not put real financial or personal data in it.
- Authentication rate limiting currently uses in-memory storage. Limits reset on process restart and are not shared across multiple instances.
- Database backups and a tested restore process are not configured as part of this repository.
- Schema changes are not managed through migrations yet.
- Expense categorization is keyword-based, not a trained AI model.
- Monthly spending projection is a simple average-based estimate.
- Review privacy, operational monitoring, backups, and production security before any real-world use.

## License

No license file is currently included. Contact the repository owner before reusing or redistributing the code.
