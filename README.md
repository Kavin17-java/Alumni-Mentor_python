# AlumniConnect v2.0.1

**Alumni Network and Career Mentoring System**

Final academic submission for Computational Thinking and Problem Solving with Python.

## Project overview and objectives

AlumniConnect connects students with alumni for career guidance, higher studies, internships and technical learning. It combines an alumni directory, professional profiles, mentorship requests and an administration portal.

The project objectives are to:

- Apply Python programming and relational database concepts to a practical problem.
- Help students find mentors through search, filters and keyword suggestions.
- Provide separate student, alumni and administrator workflows.
- Protect account access and share mentor contacts through accepted requests.
- Practise testing, peer review and collaborative development with GitHub.

This is an educational prototype. Demo identities, employers, qualifications and career histories are fictional.

## Live website

[https://alumni-mentor-python.onrender.com](https://alumni-mentor-python.onrender.com)

## Functionalities

All roles use `/login`. Public registration creates students only. Administrators create alumni through the portal; administrator accounts are created through the command line.

| Role | Functionalities |
| --- | --- |
| Student | Register, log in and log out; search active alumni; view detailed profiles; request mentorship with a purpose and message; track request status; use contacts explicitly shared after acceptance. |
| Alumni | Log in; edit their own professional profile; review received requests; accept or decline requests; select email, WhatsApp or LinkedIn details to share; provide an optional response message. |
| Administrator | Access the admin portal; create alumni; manage student/alumni accounts; edit alumni profiles; activate/deactivate accounts; reset member passwords; monitor requests; view charts and export aggregate participation reports; change their own password. |

### Directory and profiles

- Filter by name, industry, skills/expertise, company, designation, department, graduation year and mentorship interest.
- Receive suggestions based on keyword matching across professional fields.
- View seven sections: Overview, Education, Work Experience, Skills & Expertise, Professional Highlights, Mentorship Areas and Professional Links.
- Display active alumni in the directory; administrators control account activation.

### Mentorship and privacy

- Students select a purpose and enter a message of 1–500 characters. Duplicate requests to the same mentor are blocked.
- Only the receiving alumnus can accept or decline. Acceptance requires at least one valid contact method; the login email is not shared automatically.
- Shared contacts and private response messages are restricted to participants' request pages. Pending/rejected requests, unrelated accounts, admin monitoring and exports exclude these details.
- Students see contact actions after acceptance. Alumni see shared details and confirmation without buttons for contacting themselves.
- Deactivation and password resets revoke previous sessions while preserving request history.
- Administrators monitor requests without accepting or declining on behalf of alumni.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python and Flask | Application setup, routes, validation and sessions |
| Werkzeug | Password hashing and verification |
| SQLite and SQL | Account, profile and mentorship storage |
| HTML, CSS, JavaScript and Jinja | Templates, responsive pages, forms and interactions |
| Chart.js | Administrator report charts |
| pytest | Unit, route, integration and regression tests |
| Git, GitHub and GitHub Actions | Version control, collaboration and continuous integration |
| Gunicorn and Render | Web application hosting |

Python 3.12 is used by GitHub Actions. Dependency ranges are defined in [requirements.txt](requirements.txt).

## Project folder structure

```text
Alumni-Mentor_python/
├── app.py                      # Flask setup and database/admin CLI commands
├── routes.py                   # Public, student and alumni routes
├── admin.py                    # Administration portal
├── db.py                       # SQLite data operations
├── schema.sql                  # Database schema
├── migrations.py               # Repeatable database upgrades
├── profiles.py                 # Profile fields and validation
├── mentorship.py               # Request and contact-sharing validation
├── seed.py                     # Small fictional dataset
├── seed_expanded.py            # Expanded fictional dataset
├── demo_profiles.py            # Demo profile content
├── demo_profile_legacy.py       # Earlier generated demo content recognition
├── enhance_demo_profiles.py    # Optional demo profile maintenance
├── templates/                  # Jinja templates, including admin pages
├── static/                     # CSS, JavaScript and icons
├── tests/                      # Automated tests
├── docs/                       # Feature guides, contributions and test evidence
├── .github/workflows/tests.yml # GitHub Actions test workflow
├── requirements.txt
├── pytest.ini
└── README.md
```

The default runtime database is `instance/alumni.db`. The instance directory, database files, virtual environment and environment files are excluded from Git.

## Local installation and execution

Install Python 3.12 and Git. From PowerShell:

```powershell
git clone https://github.com/Kavin17-java/Alumni-Mentor_python.git
cd Alumni-Mentor_python
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m flask --app app init-db
.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Stop the development server with Ctrl+C. Activation is unnecessary when using the explicit virtual environment interpreter path above.

On Linux/macOS, use `.venv/bin/python` in place of `.venv\Scripts\python.exe`.

Startup also initializes the database and applies repeatable migrations. Existing records are preserved; back up an existing database before running an updated version. `DATABASE_PATH` selects another SQLite file. The current schema version is 3, with three main tables: `users`, `alumni_profiles` and `mentorship_requests`.

## Demo database initialization

For an isolated local demonstration, stop the server and run these commands in the same PowerShell session:

```powershell
$env:DATABASE_PATH = Join-Path (Get-Location) 'instance/alumni-demo.db'
.venv\Scripts\python.exe seed_expanded.py
.venv\Scripts\python.exe app.py
```

On a fresh database, the expanded seed creates:

- 5 fictional student accounts.
- 15 fictional alumni accounts, including one inactive account.
- 10 sample requests across pending, accepted and rejected states.

The seed prints the public demo login password. Use it only for fictional demonstration accounts. Neither seed script creates an administrator. Existing accounts and profiles are not overwritten; sample requests are added only between accounts created during that execution. `seed.py` is an alternative smaller dataset; running both scripts is unnecessary.

Keep the same `DATABASE_PATH` when creating a demo administrator or restarting the demo. To return to the default database, stop the server and run `Remove-Item Env:DATABASE_PATH` in that session.

Optional enrichment is documented in [Demo profile maintenance](docs/demo-profile-enhancement.md); preview changes before applying them.

## Secure administrator setup

Run this once against the intended database, using your own administrator email in place of the reserved example address:

```powershell
.venv\Scripts\python.exe -m flask --app app create-admin --email admin@example.com --name "Administrator"
```

- The command prompts twice for a hidden password of 8–128 characters and stores a password hash.
- Sign in through `/login` to access `/admin/`.
- There is no public administrator registration. Duplicate emails are rejected without promoting or overwriting accounts.
- Private deployment settings can supply `ADMIN_EMAIL`, `ADMIN_NAME` and `ADMIN_PASSWORD`. Variables alone do not execute account creation.
- `--if-missing` supports repeated startup provisioning: an existing administrator remains unchanged; a student/alumni email collision is rejected.
- Changing `ADMIN_PASSWORD` does not reset an existing administrator's password. Use Admin Settings for that change.

Never put actual administrator passwords or secret keys in commands, source files, screenshots, prompts or commits. Operations and backup guidance are in [Admin management](docs/admin-management.md).

## Automated testing

Run the complete suite from the project root:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

**v2.0.1 verification, 5 December 2026: 207 tests passed in 100.73 seconds.** Environment: Windows, Python 3.14.6, Flask 3.1.3 and pytest 9.2.0. The run included all tests, with no failures or skips.

Coverage includes authentication, role authorization, CSRF protection, database validation and migrations, filters, profiles, mentorship decisions, contact privacy, activation, session revocation, reports, seed preservation and repeatable administrator provisioning.

The verification used temporary fixture databases, a fresh base directory under the ignored instance directory, and disabled pytest caching to accommodate workspace restrictions. These options do not filter tests. If needed, use a fresh disposable directory for the same workaround:

```powershell
$testDirectory = 'instance/pytest-readme-' + [guid]::NewGuid().ToString('N')
.venv\Scripts\python.exe -m pytest -q --basetemp $testDirectory -p no:cacheprovider --tb=short
```

The [v2.0.0 testing record](docs/testing.md) and [saved output](docs/test-evidence/final-results.txt) record the earlier **194-test** run on 4 December 2026. They are historical evidence, separate from the v2.0.1 result above. Local results do not establish a new GitHub Actions run or live deployment verification.

## Manual testing

**17 checks completed successfully for v2.0.0**, based on the completion confirmation recorded on 4 December 2026.

| Area | Checks | Scope |
| --- | --- | --- |
| Student | 6 | Registration/login, filters, profiles, request validation, accepted contact actions, pending/rejected privacy |
| Alumni | 5 | Profile editing, received requests, contact selection, shared-details display without self-contact actions, decline/legacy requests |
| Administrator | 4 | Access control, alumni management, password resets and activation, monitoring/reports/settings |
| Shared behavior | 2 | Role navigation and privacy, responsive layouts and keyboard/dialog behavior |
| **Total** | **17** | **Completed for v2.0.0** |

The [full manual checklist](docs/testing.md#manual-and-browser-testing-records) identifies these as user-confirmed passes. This revision does not claim a new manual run for v2.0.1. Browser/device details and exact execution dates were not supplied in that record.

## GitHub collaboration and continuous integration

The team developed the database, backend and frontend on `feature/database`, `feature/backend` and `feature/frontend`. Later branches included `feature/demo-data`, `feature/admin-management`, `feature/alumni-profiles`, `feature/mentorship-enhancements` and `fix/render-admin-initialization`.

The collaboration process used focused commits, feature branches, pull requests, peer review and integration into `main`. The [frontend contribution record](docs/frontend.md#github-collaboration) explicitly records peer approval through a pull request. Merge commits verify integration; individual reviewer identities and branch-protection settings are not established by those commits alone.

Examples in Git history include [frontend PR #3](https://github.com/Kavin17-java/Alumni-Mentor_python/pull/3), [admin PR #7](https://github.com/Kavin17-java/Alumni-Mentor_python/pull/7), [profiles PR #8](https://github.com/Kavin17-java/Alumni-Mentor_python/pull/8), [mentorship PR #9](https://github.com/Kavin17-java/Alumni-Mentor_python/pull/9), [documentation PR #10](https://github.com/Kavin17-java/Alumni-Mentor_python/pull/10) and [Render administrator fix PR #11](https://github.com/Kavin17-java/Alumni-Mentor_python/pull/11).

[GitHub Actions](.github/workflows/tests.yml) runs on pushes and pull requests. It uses Ubuntu and Python 3.12, installs the requirements and executes `python -m pytest -q`.

## Team member contributions

These contributions are supported by member documentation and commit history. Later enhancement authorship follows the recorded commit author.

| Team member | Verified contributions | Repository evidence |
| --- | --- | --- |
| Karthikeyini Venkataraghavan | Frontend templates, CSS, navigation, student/alumni pages and frontend tests; frontend integration testing; later pull request integration. | [Frontend record](docs/frontend.md); commits `6cae0bd`, `4a375cf`, `edcf221`; frontend PR #3 and merge commits for PRs #8–#11. |
| Kavin R | Flask routes, registration/login, validation, search, mentorship handling, backend/integration tests and README documentation. | [Backend record](docs/backend.md); commits `9cc3eaa`, `8ad1f22`, `9fc31b3`, `2d258c6`; backend integration commit `1218ca3`. |
| Kathyayini Ravikumar | SQLite schema and operations, keyword matching, seed data and database tests; expanded demo data, UI refinements, admin portal, detailed profiles, mentorship/privacy enhancements, final documentation and Render administrator initialization tests. | [Database record](docs/database.md); commits `b7cc58e`, `1023217`, `cf29e34`, `06153ab`, `e5bfed9`, `179c144`, `6d30a08`, `92f004f`, `3220359`. |

## Render deployment

Use a Render Python Web Service connected to the repository branch containing the final application code.

**Build command:**

```sh
pip install -r requirements.txt
```

**Start command with repeatable administrator provisioning:**

```sh
python -m flask --app app create-admin --if-missing --name Administrator && gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT
```

Set these variables in Render's private environment settings:

| Variable | Configuration |
| --- | --- |
| `SECRET_KEY` | A long, random, stable secret for signed sessions; keep the value private. |
| `SESSION_COOKIE_SECURE` | Set to `true` for HTTPS hosting. |
| `ADMIN_EMAIL` | An administrator email distinct from existing student/alumni accounts. |
| `ADMIN_PASSWORD` | A unique strong password meeting the application's length requirements; never a demo password. |
| `DATABASE_PATH` | The intended SQLite file; the default is `instance/alumni.db`. |

The CLI and Gunicorn must use the same database path. The startup command creates a missing administrator before serving requests and preserves an existing administrator. Local administrators are not uploaded because local SQLite files are excluded from Git. Keep debug mode disabled.

Render's temporary filesystem does not provide durable SQLite storage. Use suitable persistent storage and backups to retain records. For a disk mounted at `/var/data`, the database can use `/var/data/alumni.db`; back up and transfer existing records before changing paths. A new path alone does not migrate data. Startup provisioning can recreate the administrator after storage loss but cannot recover other records; retain the private admin variables if this recovery is needed.

See [Render configuration and storage guidance](docs/admin-management.md#render-configuration-step-by-step). Demo seeding is optional and intended only for fictional demonstration databases. This revision does not change hosting settings or verify live availability.

## Version history and final release

| Version | Milestone |
| --- | --- |
| v0.1.0 | Initial project structure. |
| v0.2.0 | SQLite database integration. |
| v0.3.0 | Flask backend integration. |
| v0.4.0 | Frontend integration. |
| v0.5.0 | Expanded fictional data and testing records. |
| v1.0.0 | Integrated project documentation. |
| v1.0.1 | Frontend styling and responsive improvements. |
| v2.0.0 | Admin management, detailed profiles, enhanced mentorship/privacy and contact-action correction; 194 automated tests passed and 17 manual checks completed. |
| **v2.0.1** | **Final submission: repeatable Render administrator initialization, 207 passing automated tests and corrected README documentation.** |

Tags through v1.0.1 are present in the inspected repository. v2.0.0 is documented as a submission milestone; v2.0.1 is the final submission version described here. This README update does not create a tag or publish a GitHub release.

## Prompt engineering and AI assistance acknowledgement

AI assistance, including Codex, supported planning, code drafting, debugging, test design and documentation. Prompts specified tasks, roles, constraints and expected outputs, then were refined using errors, test results and review feedback.

For example, the mentorship correction required student-only contact actions after acceptance while preserving privacy and request behavior. This README task required repository-verified contributions, valid Markdown, protected credentials and edits limited to this file.

AI suggestions were checked against source code, automated tests and human review. The team remains responsible for understanding, validating and submitting the work. The application's mentor suggestions use keyword matching and do not call an AI recommendation service.

## Current project limitations

- This academic prototype uses SQLite, simple keyword matching and unpaginated lists; large-scale institutional use has not been validated.
- Email verification, self-service password recovery, internal chat, automatic notifications and meeting scheduling are not implemented.
- Communication uses external applications. Contact validation checks syntax, not ownership or reachability.
- JavaScript, browser permissions and external services affect dialogs, clipboard actions, photographs, fonts and charts.
- Intended recipients can copy shared contacts after access is granted.
- Persistent storage and backups are required to retain hosted records; administrator provisioning alone does not restore lost data.
- Synthetic demo accounts and profile content do not establish verified alumni identities.

## Project files and further documentation

- [Administrator management and operations](docs/admin-management.md)
- [Alumni directory and detailed profiles](docs/alumni-profiles.md)
- [Mentorship workflow and privacy](docs/mentorship-enhancements.md)
- [Route and data contract](docs/contract.md)
- [Demo profile maintenance](docs/demo-profile-enhancement.md)
- [v2.0.0 testing and manual checklist](docs/testing.md)
- [Historical test evidence index](docs/test-evidence/README.md)
