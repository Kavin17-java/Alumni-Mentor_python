# AlumniConnect

A three-person student project for career mentoring. Python, Flask, SQLite and HTML/CSS.

## Local setup (Windows)

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe app.py
`

Open http://127.0.0.1:5000. After the database branch is merged, run `.venv\Scripts\python.exe seed.py` to add fictional demo accounts. The initial starter is a preview only; all three feature PRs are needed for the final demo.

## Team contributions
- templates, CSS, frontend tests.
- Flask routes, permissions, backend tests.
- SQLite schema, database operations, seed and database tests.

Replace member labels with real names and add real PR links, screenshots, verified test results and deployment URL before submission. Record AI-assisted development and checks in each member's docs file.

## Limitations
Demo only: simple keyword matching, no email verification, chat, notifications or password reset. Use fictional users. Render default storage may reset; persistent SQLite requires a suitable persistent disk. Set SECRET_KEY on deployment, use HTTPS and do not enable debug. Start command: `gunicorn app:app`.

## Render administrator setup

Local administrator accounts are stored in the local SQLite database and are not uploaded to Render. Both demo seed scripts create only students and alumni. The existing `flask create-admin` command accepts `ADMIN_EMAIL`, `ADMIN_NAME` and `ADMIN_PASSWORD`; setting variables alone does not run it.

For repeatable startup, configure private `ADMIN_EMAIL` and `ADMIN_PASSWORD` values on Render and use:

```sh
python -m flask --app app create-admin --if-missing --name Administrator && gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT
```

This requires the updated `app.py` with `--if-missing` support. It creates a missing administrator with a securely hashed password, preserves existing accounts and rejects student/alumni email collisions. Keep the variables configured to recover the administrator if Render recreates the database. This does not recover other data lost from temporary storage.

See [the exact Render configuration steps and storage notes](docs/admin-management.md#render-configuration-step-by-step). Keep the existing database path; back up and transfer data before switching to persistent storage. No deployment is performed automatically as part of this fix.
