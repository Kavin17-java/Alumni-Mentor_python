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

For non-interactive provisioning, the CLI also accepts `ADMIN_EMAIL`, `ADMIN_NAME` and `ADMIN_PASSWORD` from private deployment environment settings. Add `--if-missing` for repeated startup provisioning: an existing administrator with that email is left completely unchanged, including password, activation and sessions. An email belonging to a student or alumnus is rejected without promoting or modifying that account. Without the flag, duplicate emails still produce an error as before. Never record actual values in the repository, screenshots or test logs. Admin Settings requires the current password before changing the administrator password and signing out existing sessions. Student/alumni replacement passwords are communicated privately outside the application; no email delivery or self-service recovery is implemented.

Keep `ADMIN_EMAIL` and `ADMIN_PASSWORD` configured if startup must recreate an administrator after temporary storage is replaced. Changing `ADMIN_PASSWORD` does not reset an existing administrator's password; use Admin Settings to change it. After storage loss, the new account uses the environment password. For one-time provisioning on persistent storage, the password can be removed afterward if it is no longer needed for recovery.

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

### Why the localhost administrator is missing on Render

Localhost and Render use separate SQLite files. The ignored `instance/` directory and `*.db` files are not transferred through Git. `create_app()` initializes the schema, but does not create accounts or run the admin CLI. `admin.py` contains protected management routes, not account initialization. Both `seed.py` and `seed_expanded.py` create only fictional student and alumni accounts. Therefore, available demo accounts do not imply that an administrator was created. The documented Gunicorn start command never invokes `create-admin`, and environment variables alone do not invoke it either.

The existing CLI already reads admin credentials from the environment, validates them and uses Werkzeug's salted password hash. The small `--if-missing` addition makes that existing command suitable for every startup; previously a second execution failed on the unique email. No new account creation endpoint, automatic seed, schema change or database reset is needed.

There is no checked-in `render.yaml`, Procfile or Dockerfile. The repository describes Render settings in documentation; inspect the service dashboard for its actual current commands. These instructions do not claim access to the deployed service or its database.

### Render configuration, step by step

1. When you decide to deploy this change, make the reviewed `app.py` update available on the branch Render builds. The original deployed code will not recognize `--if-missing`. No commit, push or deployment is performed by this change.
2. Open the Render Dashboard and select the existing AlumniConnect **Web Service**.
3. Open **Environment**, select **Edit** if shown, then **Add variable**. Enter values directly into Render's private settings, without shell quotes:

   | Key | Value |
   | --- | --- |
   | `ADMIN_EMAIL` | Your administrator email, different from any existing student/alumni email. |
   | `ADMIN_PASSWORD` | A unique random password of 8-128 characters; preferably at least 16. Never use a demo password. |
   | `SECRET_KEY` | Keep the existing stable secret, or set a long random value if absent. |
   | `SESSION_COOKIE_SECURE` | `true` for Render HTTPS. |
   | `DATABASE_PATH` | Keep the current value/path to preserve access to existing records. If unset, the app uses `instance/alumni.db`. |

   `ADMIN_NAME` is already supported but is not needed for the start command below, which supplies the display name `Administrator`. Choose **Save only** while preparing the remaining settings. Environment changes take effect on the next deployment; see [Render's environment instructions](https://render.com/docs/configure-environment-variables).

4. Open **Settings**, find **Build & Deploy**, and keep the standard **Build Command**:

   ```sh
   pip install -r requirements.txt
   ```

   If the service currently has a deliberate demo-seeding step, retain it as appropriate for your demonstration; neither seed script creates the administrator. Do not add a database reset or replace the current database. The repository cannot establish how the deployed demo records were populated.

5. Set **Start Command** to this single line, then save the setting when ready:

   ```sh
   python -m flask --app app create-admin --if-missing --name Administrator && gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT
   ```

   If the existing start command also runs a demo seed, keep that step before the admin command. The command above needs only `ADMIN_EMAIL` and `ADMIN_PASSWORD` for admin creation. It uses the same database setting for provisioning and serving. `&&` starts Gunicorn only after successful provisioning. No password appears in the command or provisioning output. Do not add shell tracing or print the environment.

6. When you choose to apply the changes, use **Manual Deploy > Deploy latest commit** with the reviewed code available. Saving some service settings can also trigger a deploy; perform these dashboard changes only when ready. In startup logs expect either `Administrator created. Sign in at /login.` or `Administrator already exists. Existing account unchanged.` A conflicting student/alumni email fails safely; configure a different `ADMIN_EMAIL`.
7. Open the deployed `/login`, enter your configured credentials and confirm that you reach `/admin/`. After a later restart, provisioning should skip the existing administrator. Existing passwords are never synchronized from environment variables.

### Temporary filesystem and persistent storage

Keep admin provisioning in the **start command**, so it runs again when the database is recreated. Render's default filesystem is temporary: without persistent storage, database changes are lost on redeploys/restarts. This command restores only the configured administrator to a fresh database; it cannot recover lost students, alumni, profiles or requests. Retain the private admin environment variables for this recovery.

To preserve all records, Render supports persistent disks on paid services. Back up and transfer the existing database before changing its location or attaching storage over its directory. After arranging that transfer, a disk mounted at `/var/data` can use `DATABASE_PATH=/var/data/alumni.db`. Merely changing the path creates a separate database and does not migrate records. A disk is available only at runtime, so do not provision its database in the build or pre-deploy command. See [Render's disk documentation](https://render.com/docs/disks) and the backup section above.

Keep secrets and database files out of Git. This review did not change hosting configuration or verify live availability.

## Limitations

The portal is an academic implementation with simple analytics and unpaginated tables. Chart.js and Inter use external resources; chart availability and fonts depend on the network, with fallback text/fonts. Dynamic repeated fields and previews require JavaScript. Profile photographs are external URLs with initials as fallback. Contact sharing and detailed profiles are implemented in the current project; internal messaging, automatic email and self-service password recovery are not.
