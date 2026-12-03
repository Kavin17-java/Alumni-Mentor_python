# Admin Management implementation and operations

Implemented on the existing v1.0.1 Flask, SQLite and Jinja application in `feature/admin-management`. No commits, pushes, merges or deployments are performed by this change.

## Delivered features

- Shared login for Admin, Student and Alumni; administrators land at `/admin/`. Public registration creates students only. Admin accounts are initialized through a CLI, and alumni accounts through the admin portal.
- Responsive navy administration sidebar, Inter typography, local SVG icons, blue/violet cards, mobile navigation, notifications and confirmation dialogs.
- Overview with live community counts, request status distribution, recent alumni, recent requests and quick actions.
- Alumni management with name/email search and company, industry, department, batch and account status filters. Admins can view and edit profiles, assign replacement passwords, activate and deactivate accounts.
- Five-step alumni creation with optional professional information, manual password entry, password visibility, dynamic previous jobs, skills, certifications, achievements, projects, mentorship areas, custom links and a review preview. Only name, email and matching passwords are required.
- Seven independently editable profile sections shared by admins and alumni. Alumni updates always target the authenticated account. Account status and role fields submitted by alumni are ignored.
- Student search and department, batch and status filters; request counts, registration dates where recorded, account activation and password resets.
- Read-only mentorship monitoring with name and status filters. Alumni retain exclusive ownership of request decisions.
- Reports with Chart.js request, industry, batch and account charts, top mentors and aggregate participation CSV. Exports omit identities, emails, messages and credentials and escape spreadsheet formula prefixes.
- Inactive accounts cannot log in or use existing sessions. Inactive alumni disappear from searches and suggestions and cannot receive requests. Deactivation and password resets revoke older sessions, including after reactivation. No account or mentorship history is deleted.
- Server-side validation, parameterized SQL, password hashing, CSRF tokens and role authorization remain in place. Student/alumni registration and visibility behavior changes are covered by updated regression tests.

## Database migration

The application applies the repeatable migration on startup. You can also explicitly run `python -m flask --app app init-db`. Use the same `DATABASE_PATH` as the existing installation; its default is `instance/alumni.db`.

Back up the existing SQLite file **before starting the updated application**. With Python available, this command uses SQLite's backup API and prints the backup location:

```powershell
python -c "import sqlite3,os; from pathlib import Path; from datetime import datetime; p=Path(os.environ.get('DATABASE_PATH','instance/alumni.db')); assert p.is_file(), 'Existing database not found'; target=p.with_name(p.stem+'-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.db'); source=sqlite3.connect(p); dest=sqlite3.connect(target); source.backup(dest); dest.close(); source.close(); print(target)"
python -m flask --app app init-db
```

`migrations.py` acquires a SQLite write transaction, expands the users role CHECK by rebuilding that table, expands alumni profiles, validates foreign keys and commits atomically. It preserves existing IDs, names, emails, password hashes, profile fields, request messages, dates and statuses. A failed integrity check rolls the migration back. Repeated initialization does not reset account state or profile data. No seeding is necessary to migrate.

New user fields are `active`, `created_at`, `department`, `batch` and `session_version`. New searchable profile columns are `company` and `department`. Batch year becomes optional. Structured optional profile content is stored in the `details` JSON text column: biography, photo URL, location, education, qualifications, experience years, previous jobs, skills, highlights, mentorship areas and links. Core searchable fields remain relational; related users/profiles/requests retain foreign keys. SQLite `user_version` is 2.

Previously hidden profiles (`consent=0`) become inactive during the first legacy migration. Previously visible profiles remain active. The `consent` column and `save_profile` method remain solely for legacy store/seed compatibility; web forms do not read or write visibility consent. `users.active` controls directory visibility. Legacy registration dates were never recorded and display as **Not recorded** rather than invented dates.

## Secure administrator initialization

From the project directory, using your virtual environment:

```powershell
python -m flask --app app create-admin --email admin@example.com --name "Administrator"
```

The command prompts for the password twice with hidden input. Use your own email and a unique password of 8–128 characters. Passwords are hashed before insertion. There is no password command-line argument or public admin registration. Existing emails are rejected; the command never promotes or overwrites an existing account.

For non-interactive provisioning, supply `ADMIN_EMAIL`, `ADMIN_NAME` and `ADMIN_PASSWORD` through your deployment platform's secret environment settings, then run:

```text
python -m flask --app app create-admin
```

Remove `ADMIN_PASSWORD` from the provisioning environment after successful creation. No real admin account or fixed deployment password is included in this repository. Additional administrators use the same CLI. An administrator can change their own password under Settings after verifying their current password.

## Run locally

On Windows PowerShell, from the existing project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app create-admin --email admin@example.com --name "Administrator"
python app.py
```

Reuse an existing environment/account when present; administrator initialization is a one-time step. Open `http://127.0.0.1:5000/login`. A fresh database starts empty. Students register normally; use Add Alumni for alumni credentials. On systems that block environment activation, replace `python` with `.\.venv\Scripts\python.exe`.

Optional demonstration data: `python seed_expanded.py`. It adds fictional accounts only when their emails do not exist and creates sample requests only between accounts created by that execution. Repeated execution does not rename accounts, reset passwords, modify profiles, reactivate accounts or alter existing requests. Existing accounts without profiles are deliberately left for an administrator to complete. The demo password documented in README is for fictional student/alumni accounts only. Never seed a real deployment with demo credentials.

## Validation and evidence

Run the complete suite:

```powershell
python -m pytest -v
```

Actual result: **47 passed**. Initial output: [admin-results.txt](test-evidence/admin-results.txt). The password-control and section-highlight refinement run is recorded separately in [admin-refinements-results.txt](test-evidence/admin-refinements-results.txt). `pytest.ini` restricts discovery to the project's `tests` directory so ignored database and temporary browser tooling directories are not collected as tests.

The workspace sandbox denied pytest's default system temporary directory. The recorded run used the existing virtual environment on PATH and these temporary path overrides, with no test omissions:

```powershell
$env:PATH = "$PWD\.venv\Scripts;$env:PATH"
$env:PYTEST_ADDOPTS = '--basetemp=instance/pytest-final-security -o cache_dir=instance/pytest-cache'
python -m pytest -v
```

Additional verification used headless Chrome against an isolated SQLite database with CSRF enabled, at 1440px desktop and 390px mobile widths. It exercised login, charts, required-field validation, wizard navigation and state preservation, password visibility, dynamic rows, skill addition/removal, preview, creation, name filtering, cancellation/confirmation of deactivation, success notifications and mobile sidebar keyboard dismissal. No JavaScript errors occurred. All three static JavaScript files also passed `node --check`; Node is only a verification tool and is not an application dependency. Browser tooling is temporary under ignored `instance/` and is not needed to run the app or pytest.

The initial browser record includes password generation, which was subsequently removed. Passwords are now entered manually; Show/Hide and confirmation validation remain. Admin Settings uses New password / Confirm new password and omits credential-sharing guidance. Only the current profile section receives the filled active highlight.

Browser record: [admin-browser-results.txt](test-evidence/admin-browser-results.txt). Screenshots: [desktop overview](test-evidence/admin-overview-desktop.png), [mobile overview](test-evidence/admin-overview-mobile.png), [creation preview](test-evidence/admin-wizard-preview.png). All accounts shown are fictional.

## Manual testing checklist

- [ ] Back up a copy of an existing database; migrate twice. Verify account IDs, hashes and existing mentorship history survive. Verify old hidden profiles become inactive once.
- [ ] Create an administrator using the hidden CLI prompt. Check duplicate-email rejection. Verify all roles use the shared login and land on the appropriate page.
- [ ] Register a student. Verify the registration page has no alumni/admin option; forged role submissions do not create those roles.
- [ ] Open `/admin/`, add/edit alumni, student management, reports, CSV and settings as an anonymous user, student and alumnus. Confirm access is denied.
- [ ] Create an alumnus with only required fields. Repeat with all five steps, multiple work entries, removable skills/highlights, custom mentorship areas and optional links. Confirm previous-step navigation retains information and the preview excludes passwords.
- [ ] Try duplicate emails, mismatched/short passwords, invalid years and unsafe URLs. Confirm useful errors, preserved non-secret fields and no partial account creation.
- [ ] Log in with the assigned alumni credentials. Edit each of the seven sections and verify other sections remain unchanged. Confirm directory entries reflect changes.
- [ ] Search/filter alumni by each available field; view and edit profiles. Test student filters, status, recorded dates and request counts.
- [ ] Cancel and then confirm password reset/deactivation dialogs. Verify new passwords work, old passwords fail, previous sessions lose access and original passwords are never shown.
- [ ] Deactivate an alumnus. Verify exclusion from directory/suggestions and rejection of new requests, while existing history remains. Reactivate and verify a fresh login works.
- [ ] Deactivate a student. Confirm login and prior sessions are blocked while mentorship history remains.
- [ ] Send, accept and reject mentorship requests as their respective owners. Verify admin monitoring updates but offers no decision actions.
- [ ] Verify overview/report counts after creating/deactivating accounts and responding to requests. Download CSV and inspect aggregate-only content.
- [ ] Change the administrator password in Settings. Verify the old password and other admin sessions stop working.
- [ ] Test sidebar selection, mobile opening/closing/Escape, keyboard navigation, horizontally scrollable tables, notifications and charts on desktop/tablet/mobile.

## Render configuration

Runtime requirements are unchanged. Keep the build command `pip install -r requirements.txt`. Use this start command instead of automatically seeding on every deployment:

```sh
gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT
```

Configure a stable random `SECRET_KEY`, `SESSION_COOKIE_SECURE=true` for HTTPS and `DATABASE_PATH` pointing at persistent storage, for example `/var/data/alumni.db` with a disk mounted at `/var/data`. Generate a key locally with `python -c "import secrets; print(secrets.token_hex(32))"` and store it in Render's secret environment settings, not a committed file. Keep the key stable across starts.

Render's default filesystem is ephemeral. Persistent disks require a paid service and preserve only files beneath their mount path. Back up and transfer an existing database before changing its path or deploying; attaching a disk does not move the old file. Disks are available to the running service, not build/pre-deploy commands. Run administrator initialization in the running service's Shell using the same database path. See [Render persistent disks](https://render.com/docs/disks), [environment variables](https://render.com/docs/configure-environment-variables) and [Shell access](https://render.com/docs/ssh).

Startup applies migrations automatically. A single worker is sufficient for this academic SQLite application. No cloud configuration or live database is changed by the implementation. Deploying without persistent storage will still lose administrator-created records when the ephemeral filesystem is replaced; migrations cannot prevent that hosting behavior.

## Scope and limitations

- The detailed student-facing alumni dashboard, new private contact-sharing workflow and internal messaging remain outside this branch as requested. The existing student directory and request workflow continue to work.
- Passwords are assigned/reset by an administrator and shared privately outside the app. There is no email delivery, self-service recovery or forced first-login password change in this feature.
- Chart.js 4.4.7 and Inter load from public CDNs. Counts and server-side forms remain usable when external assets are unavailable; charts show a fallback message and typography uses system fonts. Dynamic repeated fields and the enhanced review experience require JavaScript; the core creation form is available without it.
- Photographs are external URLs, never temporary local uploads. Remote image availability depends on the supplied host.
- Account tables are searchable but not paginated; analytics are intentionally simple for an academic project. Registration dates for migrated accounts remain unknown.

## Complete file inventory

New application and test files:

```text
admin.py
migrations.py
profiles.py
pytest.ini
static/admin.css
static/admin.js
static/charts.js
static/icons.svg
static/profile.css
static/profile.js
templates/profile_fields.html
templates/admin/base.html
templates/admin/overview.html
templates/admin/users.html
templates/admin/alumni_form.html
templates/admin/alumni_edit.html
templates/admin/alumni_view.html
templates/admin/password.html
templates/admin/requests.html
templates/admin/reports.html
templates/admin/chart_scripts.html
templates/admin/settings.html
tests/test_admin.py
```

Modified application, documentation and regression files:

```text
app.py
db.py
routes.py
schema.sql
seed.py
seed_expanded.py
templates/base.html
templates/directory.html
templates/index.html
templates/profile.html
templates/register.html
tests/test_frontend.py
tests/test_integration.py
README.md
docs/contract.md
```

New documentation and evidence:

```text
docs/admin-management.md
docs/test-evidence/admin-results.txt
docs/test-evidence/admin-refinements-results.txt
docs/test-evidence/admin-browser-results.txt
docs/test-evidence/admin-overview-desktop.png
docs/test-evidence/admin-overview-mobile.png
docs/test-evidence/admin-wizard-preview.png
```

Ignored local runtime artifacts are under `instance/`: the existing migrated database, isolated pytest databases/cache, temporary browser tooling/check script, browser QA databases and original screenshots. They are not application source or committed deliverables. `requirements.txt` and the GitHub Actions workflow need no dependency or runtime changes.
