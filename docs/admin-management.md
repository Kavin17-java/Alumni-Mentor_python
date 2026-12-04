# Admin management and operations

This guide describes the current administration portal. Installation is in the [README](../README.md), and current results and manual checks are in [Testing and verification](testing.md).

## Account and administration workflows

- All roles share `/login`. Public registration creates students only; administrators use `/admin/`. Admin accounts are created through the CLI, and alumni through Add Alumni.
- The overview shows community counts, request statuses, recent alumni, recent requests and quick actions.
- Alumni management supports name/email search and company, industry, department, batch and status filters. Admins can view/edit profiles, activate/deactivate accounts and reset passwords.
- The five-step alumni creation form requires name, email and matching passwords. Professional fields are optional. It supports work entries, skills, certifications, achievements, projects, mentorship areas, links and a preview that excludes passwords. Passwords are entered manually; Show/Hide remains available.
- Admins and alumni use seven independently editable profile sections. Alumni edits target only the authenticated account and cannot change role or activation.
- Student management supports search, department/batch/status filters, request counts, recorded registration dates, activation and password resets.
- Mentorship monitoring is read-only. Only the receiving alumnus can accept/decline a request; admin monitoring excludes private shared contacts and response messages.
- Reports show account, request, industry and batch charts, top mentors and an aggregate participation CSV. Exports omit identities, emails, messages and credentials and escape spreadsheet formula prefixes.
- Deactivation blocks login and existing sessions, removes alumni from the directory/suggestions and prevents new requests. Reactivation requires a fresh login. Password resets also revoke previous sessions. Account and mentorship history are retained.

## Secure administrator setup

After creating the virtual environment and installing requirements as in the README:

```powershell
.venv\Scripts\python.exe -m flask --app app create-admin --email admin@example.com --name "Administrator"
```

Replace the reserved example address for your local installation. The CLI prompts twice for a hidden password of 8-128 characters. Passwords are hashed before storage; duplicate emails are rejected without overwriting or promoting an account. There is no public admin registration or password command-line argument.

For non-interactive provisioning, the CLI also accepts `ADMIN_EMAIL`, `ADMIN_NAME` and `ADMIN_PASSWORD` from private deployment environment settings. Remove the provisioning password afterward. Never record actual values in the repository, screenshots or test logs. Admin Settings requires the current password before changing the administrator password and signing out existing sessions. Student/alumni replacement passwords are communicated privately outside the application; no email delivery or self-service recovery is implemented.

## Database backup and migration

The default path is `instance/alumni.db`; set `DATABASE_PATH` before starting the app to use another file. Back up an existing database before startup, because initialization runs automatically. With the virtual environment activated, the following uses SQLite's backup API and a timestamped destination:

```powershell
python -c "import sqlite3,os; from pathlib import Path; from datetime import datetime; p=Path(os.environ.get('DATABASE_PATH','instance/alumni.db')); assert p.is_file(), 'Existing database not found'; target=p.with_name(p.stem+'-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.db'); source=sqlite3.connect(p); dest=sqlite3.connect(target); source.backup(dest); dest.close(); source.close(); print(target)"
python -m flask --app app init-db
```

`migrations.py` uses a transaction, checks foreign keys and rolls back on failure. Repeated initialization preserves existing account/profile/request IDs, password hashes, status, messages and dates. No database reset or seeding is needed. The current SQLite `user_version` is **3**, including the mentorship fields described in the [mentorship guide](mentorship-enhancements.md).

The account fields include activation, recorded creation date, department, batch and session version. Company/department and other searchable profile values remain relational; optional structured profile content uses `alumni_profiles.details` JSON text. The three main tables remain `users`, `alumni_profiles` and `mentorship_requests`.

The original consent field remains only for legacy seed/store compatibility. During the legacy upgrade, hidden profiles become inactive once. Current web forms do not expose alumni visibility consent: administrators control `users.active`. Missing historical registration dates display as Not recorded.

## Optional local demonstration data

`python seed_expanded.py` adds 5 fictional students, 15 fictional alumni (one inactive) and 10 sample requests to a fresh demonstration database. Existing emails are skipped; sample requests are created only between accounts created in that execution. Rerunning does not reset passwords, rename accounts, reactivate users, overwrite profiles or alter requests. An existing account without a profile is left for an administrator to complete.

Use a separate local database and synthetic data only. Seed credentials are public fixtures, never suitable for real accounts. The [demo maintenance guide](demo-profile-enhancement.md) explains optional profile enrichment and generated-wording refresh.

## Testing evidence

The complete current result and role-specific manual checklist are in [Testing and verification](testing.md). Admin tests cover access control, account creation/editing, validation, activation/session handling, reports/CSV, CLI initialization, migrations and preservation of existing records.

The earlier [admin pytest log](test-evidence/admin-results.txt), [refinement log](test-evidence/admin-refinements-results.txt) and [browser log](test-evidence/admin-browser-results.txt) are historical evidence. The browser log includes a password generator that was later removed; it is not a current feature or current manual pass. Historical screenshots: [desktop overview](test-evidence/admin-overview-desktop.png), [mobile overview](test-evidence/admin-overview-mobile.png), [creation preview](test-evidence/admin-wizard-preview.png).

## Deployment

The repository's deployment instructions use:

```text
Build: pip install -r requirements.txt
Start: gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT
```

Store a stable random `SECRET_KEY` in the host's secret environment settings. Set `SESSION_COOKIE_SECURE=true` for HTTPS and `DATABASE_PATH` to persistent SQLite storage. Keep secrets and database files out of Git. Initialize the administrator in the running service using the same database path.

Back up and transfer an existing database before changing its path; choosing a new path does not transfer data. Startup migrations cannot preserve a database on storage that is replaced during redeployment. Check the host's current [disk documentation](https://render.com/docs/disks), [environment settings](https://render.com/docs/configure-environment-variables) and [shell documentation](https://render.com/docs/ssh) when deploying. This review did not change hosting configuration or verify live availability.

## Limitations

The portal is an academic implementation with simple analytics and unpaginated tables. Chart.js and Inter use external resources; chart availability and fonts depend on the network, with fallback text/fonts. Dynamic repeated fields and previews require JavaScript. Profile photographs are external URLs with initials as fallback. Contact sharing and detailed profiles are implemented in the current project; internal messaging, automatic email and self-service password recovery are not.
