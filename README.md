# AlumniConnect

Alumni Network and Career Mentoring System, developed for the Computational Thinking and Problem Solving with Python course.

**Upcoming final release: v2.0.0.** This version is planned; no release or tag has been created as part of this documentation update.

## Overview and objectives

AlumniConnect helps students find alumni mentors for career guidance, higher studies, internships and technical learning. It brings professional profiles, mentorship requests and account administration into one web application.

The project objectives are to practise Python web development and relational databases, provide useful role-based workflows, protect private contact information, and develop testing and GitHub collaboration skills. It is a first-year B.Tech academic prototype. Mentor suggestions use keyword matching, rather than an AI recommendation model.

Demonstration identities, employers, qualifications, career histories and achievements are synthetic. They are not verified personal records. Reserved `example.com` resources are placeholders.

## Functionalities by role

| Role | Available functionality |
| --- | --- |
| Student | Register, log in, search the alumni directory, view detailed profiles, request mentorship with a purpose and message, track request status, and use explicitly shared contacts after acceptance. |
| Alumni | Log in using an admin-created account, edit their own professional profile, review Received Requests, accept or decline requests, and choose which contact details to share. |
| Admin | Use the administration portal to create alumni, manage student/alumni accounts, edit alumni profiles, reset passwords, control activation, monitor requests and view participation reports. |

All roles use the same login page. Public registration creates student accounts only. Students land in the directory, alumni in their profile editor, and administrators in the admin portal.

### Admin management

The portal provides community counts, recent activity, searchable account lists and a five-step alumni creation form. Admins can activate/deactivate accounts and reset passwords; previous sessions are revoked and mentorship history is preserved. Reports include Chart.js visualizations and an aggregate CSV export. Monitoring is read-only: admins cannot accept requests for alumni and do not receive privately shared mentor contacts in monitoring or exports.

### Alumni directory and detailed profiles

The directory supports name, industry, skills/expertise, company, designation, department, graduation year and mentorship-interest filters. It displays active alumni only, with keyword mentor suggestions and responsive cards.

Profiles have seven sections: Overview, Education, Work Experience, Skills & Expertise, Professional Highlights, Mentorship Areas and Professional Links. They support optional photographs, employment history, skills/tools, certifications, achievements, projects and professional links. Missing information has an empty state or is omitted. Alumni edit their own profiles; administrators can edit any alumni profile. Account activation controls directory visibility.

### Mentorship and private contact sharing

Students select one of eight purposes and enter a message of 1-500 characters. Duplicate requests to the same mentor are blocked. Request pages show Pending, Accepted and Rejected filters.

On acceptance, the receiving alumnus selects at least one valid email, WhatsApp number or LinkedIn profile to share, with an optional message. Login emails are never shared automatically. Only the requesting student sees Copy Email, Send Email, WhatsApp copy/open and Open LinkedIn actions, and only after acceptance with shared contacts. Alumni see the shared details and confirmation without actions that contact themselves.

Declining allows an optional reason and message. Pending/rejected requests never display shared contacts. Older accepted requests without contacts show an explanation; only their receiving alumnus can add contacts once. Private details are available only to the two participants on their request pages, not in the directory, unrelated accounts, admin monitoring or exports. Communication then takes place outside AlumniConnect; there is no internal chat or automatic email delivery.

## Technologies used

| Technology | Purpose |
| --- | --- |
| Python, Flask and Werkzeug | Routes, validation, sessions and password hashing |
| SQLite and SQL | Account, profile and mentorship storage |
| HTML, CSS, JavaScript and Jinja | Responsive pages, templates, dialogs and browser interactions |
| Chart.js | Admin report charts |
| pytest | Automated unit, route, integration and regression tests |
| Git, GitHub and GitHub Actions | Version control, pull requests, review and continuous integration |
| Gunicorn and Render | Deployment configuration |
| Visual Studio Code | Development environment |

## Installation and local execution

Install Python 3.12 and Git. Clone or download this repository from GitHub, then open PowerShell in the project folder. GitHub Actions uses Python 3.12; the final local test environment is recorded in [Testing and verification](docs/testing.md).

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m flask --app app init-db
.venv\Scripts\python.exe -m flask --app app create-admin --email admin@example.com --name "Administrator"
.venv\Scripts\python.exe app.py
```

Replace the example admin email with your own local account address. Administrator creation prompts twice for a hidden password; do not put passwords in commands or commit them. Create the administrator once. Students register in the browser; administrators create alumni through Add Alumni.

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Stop the development server with `Ctrl+C`. On Linux/macOS, use `.venv/bin/python` instead of `.venv\Scripts\python.exe`.

The default database is `instance/alumni.db`; `DATABASE_PATH` can select another file. Startup also applies the repeatable migration. The current schema version is 3, with three main tables: `users`, `alumni_profiles` and `mentorship_requests`. Back up an existing database before starting an updated application. See [admin operations](docs/admin-management.md) for backup and deployment instructions.

Optional: run `.venv\Scripts\python.exe seed_expanded.py` against a separate local demonstration database. It adds fictional students, alumni and sample requests without overwriting existing accounts. Seed credentials are public test fixtures and must never be used for real accounts. [Demo profile maintenance](docs/demo-profile-enhancement.md) explains the optional preview/apply tools; normal startup does not enrich existing profiles automatically.

## Automated testing

Run the complete suite from the project folder:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

If the system temporary folder is inaccessible, use a fresh workspace-local directory:

```powershell
.venv\Scripts\python.exe -m pytest -q --basetemp=instance/pytest-local-check -p no:cacheprovider
```

Use the temporary path only for disposable test data: pytest clears an existing `--basetemp` directory. This option changes temporary storage and caching, not test selection.

**Final local run (4 December 2026): 194 passed in 117.91 seconds.** All manual checks for Student, Alumni and Admin are recorded as passed based on user confirmation received on 4 December 2026, including the alumni self-email correction. The coverage summary, manual results and regression record are maintained in [Testing and verification](docs/testing.md), with [actual final pytest output](docs/test-evidence/final-results.txt). Historical feature-stage totals are not the current submission result.

## Team contributions

The following responsibilities preserve the existing team record.

| Team member | GitHub username | Branch | Responsibility |
| --- | --- | --- | --- |
| Kathyayini Ravikumar | `kathyayini2101-pro` | `feature/database` | SQLite database, schema, sample data and database testing |
| Karthikeyini | `kar20thiv-creator` | `feature/frontend` | HTML templates, CSS, user interface and frontend testing |
| Kavin R | `Kavin17-java` | `feature/backend` | Flask routes, authentication, validation, mentorship workflow and backend testing |

All three members contributed through individual branches, commits, pull requests, peer reviews and testing. Detailed existing records: [Database](docs/database.md), [Frontend](docs/frontend.md), [Backend](docs/backend.md). Later project enhancements are documented by feature without assigning new individual contributions.

## GitHub collaboration and continuous integration

Development integrated the database, Flask backend and frontend through the feature branches listed above. Subsequent work used `feature/admin-management`, `feature/alumni-profiles` and `feature/mentorship-enhancements`.

The collaboration workflow is to create a feature branch, make focused changes, run pytest, open a pull request, obtain peer review, address feedback and integrate the reviewed work. Git history and pull requests provide the development record. Required peer approvals and branch protection depend on repository settings and are not asserted by this documentation.

[GitHub Actions](.github/workflows/tests.yml) installs `requirements.txt` and runs the full pytest suite on pushes and pull requests using Python 3.12. The final local result does not claim a new remote Actions run. This documentation update does not commit, push, merge or create a release.

## Prompt engineering and AI assistance

The project used structured prompts to support planning, code drafting, debugging, test design and documentation. Prompts specified the task, roles, constraints and expected output, then were refined using errors and review feedback. AI assistance, including Codex for the contact-action correction and this documentation review, is acknowledged.

For example, the contact-action task specified student-only actions after acceptance, preserved privacy and database behavior, required regression tests, and prohibited unrelated changes. This documentation task similarly restricts edits to documentation and requires actual test evidence. These constraints make suggested changes easier to review.

AI-generated suggestions require checking against source code, local execution, automated tests and human review. Responsibility for understanding and submitting the project remains with the team. No private credentials or personal contact records should be supplied in prompts or published in evidence.

## Project files and further documentation

| Location | Contents |
| --- | --- |
| `app.py`, `routes.py`, `admin.py` | Application setup, member routes and administration |
| `db.py`, `schema.sql`, `migrations.py` | SQLite operations, schema and migrations |
| `profiles.py`, `mentorship.py` | Shared profile and request validation |
| `templates/`, `static/` | Page templates, styles, icons and JavaScript |
| `seed*.py`, `demo_profiles.py`, `enhance_demo_profiles.py` | Fictional demonstration data and maintenance |
| `tests/` | Automated tests |
| `docs/` | Feature guides, contributions and testing evidence |

Further reading: [admin management](docs/admin-management.md), [directory and profiles](docs/alumni-profiles.md), [mentorship](docs/mentorship-enhancements.md), [route/data contract](docs/contract.md), and [evidence index](docs/test-evidence/README.md).

## Deployment and limitations

The previously documented deployment address is [AlumniConnect on Render](https://alumni-mentor-python.onrender.com); availability was not rechecked during this documentation review. The deployment configuration uses `pip install -r requirements.txt` and `gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT`. Configure a stable `SECRET_KEY`, `SESSION_COOKIE_SECURE=true` for HTTPS, and persistent SQLite storage through `DATABASE_PATH` in the host's private settings. See [deployment notes](docs/admin-management.md#deployment).

Keep local databases, environment files, passwords and secret values out of the public repository. Use fictional data in screenshots and remove credentials from captured output. Private sharing restricts what the application displays; it cannot prevent a recipient from copying information after receiving it.

Directory matching and reports are intentionally simple and unpaginated. External photos, fonts, charts and contact applications depend on their hosts/browser. The application does not verify contact ownership or deliver messages. Persistent storage and backups are necessary to retain SQLite data across hosting restarts or redeployments. This is an educational prototype, not a production alumni service.
